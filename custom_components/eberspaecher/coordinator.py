"""Data update coordinator for Eberspächer EasyStart Web."""

from __future__ import annotations

import logging
import time
from datetime import date, timedelta
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    EberspaecherApi,
    EberspaecherAuthError,
    EberspaecherConnectionError,
)
from .carcheck import CarCheck
from .learning import DepartureLearner
from .readyonce import ReadyOnce
from .reminder import ReminderManager
from .schedule import ScheduleManager
from .const import (
    CONF_SCHEDULE_DEVICE,
    CALLS_CACHE_SECONDS,
    CONF_IDLE_INTERVAL,
    DEFAULT_IDLE_INTERVAL,
    DEFAULT_MAX_RUNTIME,
    DEFAULT_MIN_RUNTIME,
    DEFAULT_RUNTIME,
    DOMAIN,
    FAILURES_BEFORE_ISSUE,
    LEG_WORK,
    MODE_HEATING,
    SETTLE_DELAY,
    SETTLE_MAX_READS,
    STATE_ON,
    TRANSITIONAL_SUFFIX,
    UPDATE_INTERVAL_ACTIVE,
    UPDATE_INTERVAL_IDLE,
)

if TYPE_CHECKING:
    from .bossgloss import CarWashCoordinator

_LOGGER = logging.getLogger(__name__)


def idle_interval(entry: ConfigEntry) -> timedelta | None:
    """The idle polling interval chosen in the options (None = off)."""
    try:
        minutes = int(entry.options.get(CONF_IDLE_INTERVAL, DEFAULT_IDLE_INTERVAL))
    except (TypeError, ValueError):
        return UPDATE_INTERVAL_IDLE
    return timedelta(minutes=minutes) if minutes > 0 else None


@dataclass
class EberspaecherDevice:
    """One registered device (a modem/controller) and its heaters."""

    imei: str
    name: str
    heaters: dict[int, dict[str, Any]] = field(default_factory=dict)


class EberspaecherCoordinator(DataUpdateCoordinator[dict[str, EberspaecherDevice]]):
    """Fetch devices and heater state from the cloud."""

    config_entry: ConfigEntry

    def __init__(
        self, hass: HomeAssistant, entry: ConfigEntry, api: EberspaecherApi
    ) -> None:
        self.idle_interval = idle_interval(entry)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=self.idle_interval,
        )
        self.api = api
        self._calls: list[dict[str, Any]] = []
        self._calls_fetched_at = 0.0
        self._cancel_refresh: CALLBACK_TYPE | None = None
        # Run time the "Heating" switch uses, per (imei, heater address).
        self.runtimes: dict[tuple[str, int], int] = {}
        # Consecutive follow-up reads made while a heater was in a transitional state.
        self.settle_reads = 0
        # Follow-up reads remaining after a temperature request (counts down to 0).
        self.temperature_reads = 0
        # Failed updates in a row, for the "cloud unreachable" repair issue.
        self._failures = 0
        # The schedules do nothing up to and including this day (the Pause until date).
        self.paused_until: date | None = None
        self.learner = DepartureLearner(hass, entry.entry_id)
        self.scheduler = ScheduleManager(hass, self)
        self.work_scheduler = ScheduleManager(hass, self, LEG_WORK)
        self.reminder = ReminderManager(hass, entry.entry_id)
        self.ready_once = ReadyOnce(hass, self)
        self.car_check = CarCheck(hass, self)
        # The optional Boss Gloss car wash link (None when not signed in).
        self.carwash: CarWashCoordinator | None = None
        # The day each schedule last started the heater, kept over restarts so a restart
        # never lets it start a second time that day.
        self.started_on: dict[str, str] = {}
        self._started_store: Store[dict[str, Any]] = Store(
            hass, 1, f"{DOMAIN}.{entry.entry_id}.schedule"
        )
        # A newly learned time moves the start times.
        self.learner.on_learned = self._learned
        self.learner.async_add_listener(self.scheduler.async_replan)
        self.learner.async_add_listener(self.work_scheduler.async_replan)

    def _learned(self, leg: str, day: Any, minutes: int) -> None:
        """A new or changed departure time was learned: tell the leg it belongs to."""
        scheduler = self.work_scheduler if leg == LEG_WORK else self.scheduler
        scheduler.async_announce_learned(day, minutes)

    @property
    def primary_imei(self) -> str | None:
        """The device the schedule belongs to, where its switch is.

        It is chosen once (see `async_pin_schedule_device`) and kept, so a device list in
        another order never moves the schedule to another car. If that device is no
        longer on the account there is none: the schedule then controls nothing.
        """
        imei = self.config_entry.data.get(CONF_SCHEDULE_DEVICE)
        return imei if imei in (self.data or {}) else None

    @callback
    def async_pin_schedule_device(self) -> None:
        """Keep the first device as the schedule's, unless one was kept before."""
        entry = self.config_entry
        if not self.data:
            return
        if kept := entry.data.get(CONF_SCHEDULE_DEVICE):
            if kept not in self.data:
                _LOGGER.warning(
                    "The device the schedule controls is no longer on the account; "
                    "the schedule does nothing until it is back"
                )
            return
        self.hass.config_entries.async_update_entry(
            entry, data={**entry.data, CONF_SCHEDULE_DEVICE: next(iter(self.data))}
        )

    async def async_load_started(self) -> None:
        stored = await self._started_store.async_load()
        days = stored.get("started_on") if isinstance(stored, dict) else None
        if not isinstance(days, dict):
            return
        for leg, day in days.items():
            try:
                self.started_on[str(leg)] = date.fromisoformat(str(day)).isoformat()
            except ValueError:
                continue

    @callback
    def async_note_started(self, leg: str, day: date) -> None:
        """A schedule started the heater today."""
        self.started_on[leg] = day.isoformat()
        self._started_store.async_delay_save(lambda: {"started_on": dict(self.started_on)}, 5)

    @property
    def _issue_id(self) -> str:
        return f"cloud_unreachable_{self.config_entry.entry_id}"

    async def _async_update_data(self) -> dict[str, EberspaecherDevice]:
        try:
            if not self._calls or time.monotonic() - self._calls_fetched_at > CALLS_CACHE_SECONDS:
                self._calls = await self.api.async_get_calls()
                self._calls_fetched_at = time.monotonic()

            result: dict[str, EberspaecherDevice] = {}
            for call in self._calls:
                imei = str(call["imei"])
                name = call.get("name") or call.get("description") or f"EasyStart {imei[-4:]}"
                heaters = await self.api.async_get_heaters(imei)
                _LOGGER.debug("Raw heaters for %s...%s: %s", imei[:4], imei[-4:], heaters)
                result[imei] = EberspaecherDevice(
                    imei=imei, name=str(name), heaters=_index_heaters(imei, heaters)
                )
        except EberspaecherAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except EberspaecherConnectionError as err:
            self._failures += 1
            if self._failures == FAILURES_BEFORE_ISSUE:
                ir.async_create_issue(
                    self.hass,
                    DOMAIN,
                    self._issue_id,
                    is_fixable=False,
                    severity=ir.IssueSeverity.WARNING,
                    translation_key="cloud_unreachable",
                    translation_placeholders={"error": str(err)},
                )
            raise UpdateFailed(str(err)) from err

        self._failures = 0
        ir.async_delete_issue(self.hass, DOMAIN, self._issue_id)
        self.reminder.observe(result)
        self.car_check.observe(result)

        heaters = [h for device in result.values() for h in device.heaters.values()]
        transitional = any(
            str(h.get("heaterState") or "").endswith(TRANSITIONAL_SUFFIX) for h in heaters
        )
        # Poll faster only while something is running or about to.
        active = transitional or any(h.get("state") == STATE_ON for h in heaters)
        self.update_interval = UPDATE_INTERVAL_ACTIVE if active else self.idle_interval

        # The heater is starting or stopping: re-read soon, a limited number of times.
        if transitional and self.settle_reads < SETTLE_MAX_READS:
            self.settle_reads += 1
            self.async_schedule_refresh(SETTLE_DELAY)
        elif not transitional:
            self.settle_reads = 0

        # After a temperature request, keep polling until a value appears or retries run out.
        if self.temperature_reads > 0:
            temp_missing = any(
                h.get("lastMeasuredTemperature") is None
                for device in result.values()
                for h in device.heaters.values()
            )
            _LOGGER.debug(
                "Temperature retry: reads_remaining=%d, temp_missing=%s",
                self.temperature_reads,
                temp_missing,
            )
            if temp_missing:
                self.temperature_reads -= 1
                self.async_schedule_refresh(SETTLE_DELAY)
            else:
                self.temperature_reads = 0

        return result

    def _capabilities(self, imei: str, address: int) -> list[dict[str, Any]]:
        device = (self.data or {}).get(imei)
        heater = device.heaters.get(address, {}) if device else {}
        caps = heater.get("capabilities")
        return [c for c in caps if isinstance(c, dict)] if isinstance(caps, list) else []

    def runtime_limits(
        self, imei: str, address: int, mode: str = MODE_HEATING
    ) -> tuple[int, int, int]:
        """Return (min, max, default) run time in minutes for a heater and mode.

        A mode without limits of its own uses the heating limits, and those fall
        back to built-in defaults.
        """
        for wanted in (mode, MODE_HEATING):
            for cap in self._capabilities(imei, address):
                tr = cap.get("targetRuntime")
                if cap.get("operationMode") == wanted and isinstance(tr, dict):
                    low = _to_int(tr.get("minimumValue"), DEFAULT_MIN_RUNTIME)
                    high = _to_int(tr.get("maximumValue"), DEFAULT_MAX_RUNTIME)
                    if high < low:
                        low, high = DEFAULT_MIN_RUNTIME, DEFAULT_MAX_RUNTIME
                    default = min(
                        max(_to_int(tr.get("defaultValue"), DEFAULT_RUNTIME), low), high
                    )
                    return low, high, default
        return DEFAULT_MIN_RUNTIME, DEFAULT_MAX_RUNTIME, DEFAULT_RUNTIME

    def supports_mode(self, imei: str, address: int, mode: str) -> bool:
        """Whether the heater lists this operation mode (True when it lists none)."""
        modes = {c.get("operationMode") for c in self._capabilities(imei, address)}
        return not modes or mode in modes

    def lists_mode(self, imei: str, address: int, mode: str) -> bool:
        """Whether the heater explicitly lists this operation mode."""
        return any(c.get("operationMode") == mode for c in self._capabilities(imei, address))

    @callback
    def async_schedule_refresh(self, delay: int) -> None:
        """Re-read the state shortly after a command (replaces any pending refresh)."""
        if self._cancel_refresh:
            self._cancel_refresh()

        async def _refresh(_now: Any) -> None:
            self._cancel_refresh = None
            await self.async_refresh()

        self._cancel_refresh = async_call_later(self.hass, delay, _refresh)

    async def async_shutdown(self) -> None:
        """Cancel any pending delayed refresh."""
        if self._cancel_refresh:
            self._cancel_refresh()
            self._cancel_refresh = None
        ir.async_delete_issue(self.hass, DOMAIN, self._issue_id)
        await self._started_store.async_save({"started_on": dict(self.started_on)})
        await super().async_shutdown()


def _to_int(value: Any, default: int) -> int:
    """Return value as a positive int, or the default if it is missing or unusable."""
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return number if number > 0 else default


def _index_heaters(imei: str, heaters: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    """Key heaters by bus address, skipping (and logging) any that have no usable one."""
    indexed: dict[int, dict[str, Any]] = {}
    for idx, heater in enumerate(heaters):
        raw = heater.get("address", idx + 1)
        try:
            address = int(raw)
        except (TypeError, ValueError):
            _LOGGER.warning(
                "Skipping heater on device ending %s with unusable address %r",
                imei[-4:],
                raw,
            )
            continue
        indexed[address] = heater
    return indexed
