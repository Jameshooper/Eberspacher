"""Sensors for Eberspächer EasyStart Web."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import UnitOfTemperature, UnitOfTime
from datetime import datetime

from homeassistant.core import HomeAssistant, callback
from homeassistant.const import EntityCategory
from homeassistant.util import dt as dt_util
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_change

from typing import Any

from . import EberspaecherConfigEntry
from .bossgloss import CarWashCoordinator, store_state
from .carwash_entity import CarWashEntity
from .const import LEG_HOME, LEG_WORK, WEEKDAYS
from .entity import EberspaecherEntity
from .util import parse_temperature


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EberspaecherConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create the status, remaining-time and temperature sensors per heater."""
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = []
    for imei, device in coordinator.data.items():
        for address in device.heaters:
            entities.append(EberspaecherStatusSensor(coordinator, imei, address))
            entities.append(EberspaecherRemainingSensor(coordinator, imei, address))
            entities.append(EberspaecherTemperatureSensor(coordinator, imei, address))
    # The reminder is one per account, so its sensor goes on the first device only.
    first = coordinator.primary_imei
    if first is not None:
        entities.append(EberspaecherLastHeatedSensor(coordinator, first))
        entities.append(EberspaecherLearnedSensor(coordinator, first, LEG_HOME))
        entities.append(EberspaecherLearnedSensor(coordinator, first, LEG_WORK))
        if coordinator.carwash is not None:
            name = coordinator.data[first].name
            for cls in (CarWashPlanSensor, CarWashLastSensor, CarWashOpenSensor):
                entities.append(cls(coordinator.carwash, first, name))
    async_add_entities(entities)


class EberspaecherStatusSensor(EberspaecherEntity, SensorEntity):
    """Raw heater state reported by the cloud (e.g. OFF, ACTIVATION_REQUESTED)."""

    _attr_translation_key = "status"
    _attr_icon = "mdi:information-outline"
    _attr_entity_registry_enabled_default = False

    def __init__(self, coordinator, imei: str, address: int) -> None:
        super().__init__(coordinator, imei, address, "status")

    @property
    def native_value(self) -> str | None:
        return self.heater.get("heaterState")


class EberspaecherRemainingSensor(EberspaecherEntity, SensorEntity):
    """Minutes left of the current run."""

    _attr_translation_key = "remaining"
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES

    def __init__(self, coordinator, imei: str, address: int) -> None:
        super().__init__(coordinator, imei, address, "remaining")

    @property
    def native_value(self) -> int:
        operation = self.heater.get("currentOperation") or {}
        remaining = operation.get("remainingRuntime")
        return int(remaining) if isinstance(remaining, (int, float)) else 0


class EberspaecherTemperatureSensor(EberspaecherEntity, SensorEntity):
    """Last temperature the device reported (updated by the Request temperature button)."""

    _attr_translation_key = "temperature"
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    def __init__(self, coordinator, imei: str, address: int) -> None:
        super().__init__(coordinator, imei, address, "temperature")

    @property
    def native_value(self) -> float | None:
        return parse_temperature(self.heater.get("lastMeasuredTemperature"))


class EberspaecherLastHeatedSensor(EberspaecherEntity, SensorEntity):
    """When the heater last ran in heating mode, as seen by Home Assistant."""

    _attr_translation_key = "last_heated"
    _attr_icon = "mdi:history"
    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(self, coordinator, imei: str) -> None:
        super().__init__(coordinator, imei, None, "last_heated")

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(
            self.coordinator.reminder.async_add_listener(self.async_write_ha_state)
        )

    @property
    def native_value(self) -> datetime | None:
        return self.coordinator.reminder.last_heated


class EberspaecherLearnedSensor(EberspaecherEntity, SensorEntity):
    """The ready-by time learned for today, with the learned time of every weekday."""

    _attr_icon = "mdi:school-outline"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, imei: str, leg: str) -> None:
        super().__init__(coordinator, imei, None, f"learned_{leg}")
        self._attr_translation_key = f"learned_{leg}"
        self._leg = leg

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(
            self.coordinator.learner.async_add_listener(self.async_write_ha_state)
        )
        # The state is today's time, so it changes at midnight even without polling.
        self.async_on_remove(
            async_track_time_change(self.hass, self._async_new_day, hour=0, minute=0, second=10)
        )

    @callback
    def _async_new_day(self, _now: datetime) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self) -> str | None:
        learner = self.coordinator.learner
        if not learner.config.enabled:
            return None
        today = dt_util.now().date()
        scheduler = (
            self.coordinator.scheduler if self._leg == LEG_HOME else self.coordinator.work_scheduler
        )
        if learner.learned_minutes(self._leg, today.weekday(), today) is None:
            return None
        return scheduler.config_for(today).ready_by.strftime("%H:%M")

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        learner = self.coordinator.learner
        today = dt_util.now().date()
        learned = {}
        for index, day in enumerate(WEEKDAYS):
            found = learner.learned_time(self._leg, index, today)
            learned[day] = found.strftime("%H:%M") if found else None
        return {
            "learned": learned,
            "samples": {
                day: len(learner.samples(self._leg, index, today))
                for index, day in enumerate(WEEKDAYS)
            },
        }


# --- Boss Gloss car wash (read-only) -----------------------------------------

STORE_STATES = ["open", "closed", "temporarily_closed", "permanently_closed"]
STORE_FIELDS = (
    "address",
    "opening_time",
    "closing_time",
    "opening_times",
    "google_maps_url",
    "max_height",
    "max_width",
    "max_tire_width",
    "ground_clearance_min",
    "store_event",
    "store_event_at",
)


class CarWashPlanSensor(CarWashEntity, SensorEntity):
    """Your Boss Gloss wash plan, for example a monthly membership."""

    _attr_translation_key = "carwash_plan"
    _attr_icon = "mdi:card-account-details-outline"

    def __init__(self, coordinator: CarWashCoordinator, imei: str, device_name: str) -> None:
        super().__init__(coordinator, imei, device_name, "carwash_plan")

    @property
    def native_value(self) -> str | None:
        plan = self.coordinator.data.plan if self.coordinator.data else None
        return ((plan or {}).get("plan") or {}).get("id")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data
        plan = data.plan if data else None
        if not plan:
            return {"portal_url": self.coordinator.portal_url}
        details = plan.get("plan") or {}
        vehicle = " ".join(
            str(plan[k]) for k in ("vehicle_make", "vehicle_model") if plan.get(k)
        ) or plan.get("vehicle_name")
        return {
            "status": plan.get("subscription_status"),
            "price": details.get("price"),
            "billing_interval": details.get("billing_interval"),
            "billing_interval_length": details.get("billing_interval_length"),
            "vehicle": vehicle,
            "agreement_end": plan.get("agreement_end"),
            "next_plan": (plan.get("next_plan") or {}).get("id") or plan.get("next_plan_id"),
            "next_plan_from": plan.get("next_plan_transition_at"),
            "plans": len(data.subscriptions),
            "portal_url": self.coordinator.portal_url,
        }


class CarWashLastSensor(CarWashEntity, SensorEntity):
    """When the car was last washed at Boss Gloss."""

    _attr_translation_key = "carwash_last"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:car-wash"

    def __init__(self, coordinator: CarWashCoordinator, imei: str, device_name: str) -> None:
        super().__init__(coordinator, imei, device_name, "carwash_last")

    @property
    def native_value(self) -> datetime | None:
        wash = self.coordinator.data.last_wash if self.coordinator.data else None
        when = dt_util.parse_datetime(wash["started_wash_at"]) if wash else None
        if when is not None and when.tzinfo is None:
            when = when.replace(tzinfo=dt_util.get_default_time_zone())
        return when

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data
        wash = data.last_wash if data else None
        if not wash:
            return {}
        store = wash.get("store_name") or data.store_name(
            wash.get("store_number", wash.get("store"))
        )
        return {
            "car_wash": store,
            "lane": wash.get("lane"),
            "plan": wash.get("plan_id"),
            "recent_washes": len(data.washes),
        }


class CarWashOpenSensor(CarWashEntity, SensorEntity):
    """Whether your chosen car wash is open now, with its hours."""

    _attr_translation_key = "carwash_open"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STORE_STATES
    _attr_icon = "mdi:store-clock-outline"

    def __init__(self, coordinator: CarWashCoordinator, imei: str, device_name: str) -> None:
        super().__init__(coordinator, imei, device_name, "carwash_open")

    @property
    def native_value(self) -> str | None:
        return store_state(self.coordinator.preferred())

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        store = self.coordinator.preferred()
        if not store:
            return {}
        return {"car_wash": store.get("store_name")} | {
            key: store[key] for key in STORE_FIELDS if store.get(key) is not None
        }
