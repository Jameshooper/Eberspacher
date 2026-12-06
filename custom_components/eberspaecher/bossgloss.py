"""Read-only link to a Boss Gloss car wash membership (oma.bossgloss.fi).

Boss Gloss is a Finnish chain of car washes with monthly wash plans. This signs in to
your own OmaBossGloss account with the same private API that oma.bossgloss.fi uses, and
reads your plan, your latest washes and the car washes with their opening hours. You
choose which car wash is yours, and the control panel shows whether it is open.

It never changes anything on the account: no plan changes, no payments, nothing is
sent but the sign-in and reads. The API is undocumented and may change at any time.
"""

from __future__ import annotations

import asyncio
import logging
import re
from dataclasses import dataclass, field
from datetime import timedelta
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_CARWASH_CUSTOMER,
    CONF_CARWASH_EMAIL,
    CONF_CARWASH_PASSWORD,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

API_URL = "https://customer-api.bossgloss.fi"
PORTAL_URL = "https://oma.bossgloss.fi"
TIMEOUT = aiohttp.ClientTimeout(total=30)
# Plans and washes change seldom; opening hours a few times a day at most.
UPDATE_INTERVAL = timedelta(minutes=30)
RECENT_WASHES = 5
# A customer number only ever goes into a path when it is a plain number.
CUSTOMER_PATTERN = re.compile(r"[0-9]{1,12}")
# Subscriptions that count as your current plan, best first.
ACTIVE_STATES = ("active", "cancelled_active", "awaiting_payment", "payment_failed")


class BossGlossError(Exception):
    """Base error for the Boss Gloss client."""


class BossGlossAuthError(BossGlossError):
    """The email or password was refused."""


class BossGlossConnectionError(BossGlossError):
    """Boss Gloss could not be reached or answered something unexpected."""


class BossGlossCustomerError(BossGlossError):
    """The customer number asked for is not on this account."""


def valid_customer(value: Any) -> str | None:
    """The customer number as text if it is a plain number, else None."""
    text = str(value).strip() if value is not None else ""
    return text if CUSTOMER_PATTERN.fullmatch(text) else None


def _items(data: Any, key: str) -> list[dict[str, Any]]:
    """A list from an answer that is either the list itself or {key: [...]}."""
    if isinstance(data, dict):
        data = data.get(key)
    return [item for item in data if isinstance(item, dict)] if isinstance(data, list) else []


class BossGlossApi:
    """Signs in once, keeps the token and signs in again when it is refused."""

    def __init__(self, session: aiohttp.ClientSession, email: str, password: str) -> None:
        self._session = session
        self._email = email.strip().lower()
        self._password = password
        self._token: str | None = None
        self._lock = asyncio.Lock()

    async def async_login(self) -> None:
        """Sign in with email and password; the token comes back in a header."""
        try:
            async with self._session.post(
                f"{API_URL}/auth/sign-in/email",
                json={"email": self._email, "password": self._password},
                headers={"Accept": "application/json"},
                timeout=TIMEOUT,
                allow_redirects=False,
            ) as resp:
                if resp.status in (400, 401, 403):
                    raise BossGlossAuthError("Invalid email or password")
                if resp.status != 200:
                    raise BossGlossConnectionError(f"Sign-in failed (HTTP {resp.status})")
                token = resp.headers.get("set-auth-token")
                if not token:
                    body = await resp.json(content_type=None)
                    token = body.get("token") if isinstance(body, dict) else None
        except BossGlossError:
            raise
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise BossGlossConnectionError(f"Sign-in failed: {type(err).__name__}") from err
        if not isinstance(token, str) or not token:
            raise BossGlossConnectionError("Sign-in gave no token")
        self._token = token

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        for attempt in (1, 2):
            async with self._lock:
                if self._token is None:
                    await self.async_login()
                token = self._token
            try:
                async with self._session.get(
                    f"{API_URL}{path}",
                    params=params,
                    headers={"Accept": "application/json", "Authorization": f"Bearer {token}"},
                    timeout=TIMEOUT,
                    allow_redirects=False,
                ) as resp:
                    if resp.status == 401 and attempt == 1:
                        self._token = None  # expired: sign in again once
                        continue
                    if resp.status in (401, 403):
                        raise BossGlossAuthError(f"Refused (HTTP {resp.status})")
                    if resp.status != 200:
                        raise BossGlossConnectionError(f"HTTP {resp.status}")
                    return await resp.json(content_type=None)
            except BossGlossError:
                raise
            except (aiohttp.ClientError, TimeoutError, ValueError) as err:
                raise BossGlossConnectionError(type(err).__name__) from err
        raise BossGlossAuthError("Refused")

    async def async_customers(self) -> list[dict[str, Any]]:
        return _items(await self._get("/public/customers"), "customers")

    async def async_subscriptions(self, customer: str) -> list[dict[str, Any]]:
        return _items(
            await self._get(f"/public/customers/{customer}/subscriptions"), "subscriptions"
        )

    async def async_washes(self, customer: str, limit: int = RECENT_WASHES) -> list[dict[str, Any]]:
        data = await self._get(
            f"/public/customers/{customer}/washes", {"page": 1, "limit": limit}
        )
        return _items(data, "washes")

    async def async_stores(self) -> list[dict[str, Any]]:
        return _items(await self._get("/public/stores"), "stores")


async def async_find_customer(api: BossGlossApi, wanted: str | None) -> str:
    """The customer number to use: the one asked for if the account has it, else the first."""
    numbers = [n for c in await api.async_customers() if (n := valid_customer(c.get("id")))]
    if not numbers:
        raise BossGlossConnectionError("The account has no customer number")
    if wanted and wanted in numbers:
        return wanted
    if wanted:
        raise BossGlossCustomerError("That customer number is not on this account")
    return numbers[0]


@dataclass
class CarWashData:
    """What was read from Boss Gloss."""

    customer: str
    subscriptions: list[dict[str, Any]] = field(default_factory=list)
    washes: list[dict[str, Any]] = field(default_factory=list)
    stores: dict[str, dict[str, Any]] = field(default_factory=dict)

    @property
    def plan(self) -> dict[str, Any] | None:
        """The current subscription: the first that is in use."""
        for state in ACTIVE_STATES:
            for sub in self.subscriptions:
                if sub.get("subscription_status") == state:
                    return sub
        return self.subscriptions[0] if self.subscriptions else None

    @property
    def last_wash(self) -> dict[str, Any] | None:
        dated = [w for w in self.washes if isinstance(w.get("started_wash_at"), str)]
        return max(dated, key=lambda w: w["started_wash_at"]) if dated else None

    def store_name(self, number: Any) -> str | None:
        store = self.stores.get(str(number)) if number is not None else None
        return store.get("store_name") if store else None


def store_state(store: dict[str, Any] | None) -> str | None:
    """open, closed, temporarily_closed or permanently_closed."""
    if not store:
        return None
    if store.get("permanently_closed"):
        return "permanently_closed"
    if store.get("temporarily_closed"):
        return "temporarily_closed"
    if store.get("closed_whole_day"):
        return "closed"
    is_open = store.get("is_open")
    if isinstance(is_open, bool):
        return "open" if is_open else "closed"
    return None


def configured(options: dict[str, Any]) -> bool:
    return bool(options.get(CONF_CARWASH_EMAIL) and options.get(CONF_CARWASH_PASSWORD))


def credentials(options: dict[str, Any]) -> tuple[Any, Any, Any]:
    """What a change of needs a reload."""
    return (
        options.get(CONF_CARWASH_EMAIL),
        options.get(CONF_CARWASH_PASSWORD),
        valid_customer(options.get(CONF_CARWASH_CUSTOMER)),
    )


class CarWashCoordinator(DataUpdateCoordinator[CarWashData]):
    """Reads the Boss Gloss account every half hour, and keeps your chosen car wash."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_carwash",
            update_interval=UPDATE_INTERVAL,
        )
        options = entry.options
        self.credentials = credentials(options)
        self.api = BossGlossApi(
            async_get_clientsession(hass),
            options[CONF_CARWASH_EMAIL],
            options[CONF_CARWASH_PASSWORD],
        )
        self._wanted = valid_customer(options.get(CONF_CARWASH_CUSTOMER))
        self._customer: str | None = None
        self.preferred_store: str | None = None
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.carwash")

    @property
    def portal_url(self) -> str:
        """Your own page on oma.bossgloss.fi, or its front page before the first read."""
        customer = self._customer or self._wanted
        return f"{PORTAL_URL}/{customer}" if customer else PORTAL_URL

    async def async_load(self) -> None:
        saved = await self._store.async_load() or {}
        store = saved.get("store")
        self.preferred_store = str(store) if store is not None else None

    async def async_set_store(self, number: str | None) -> None:
        self.preferred_store = number
        await self._store.async_save({"store": number})
        self.async_update_listeners()

    @callback
    def preferred(self) -> dict[str, Any] | None:
        if self.data is None or self.preferred_store is None:
            return None
        return self.data.stores.get(self.preferred_store)

    async def _async_update_data(self) -> CarWashData:
        try:
            if self._customer is None:
                self._customer = await async_find_customer(self.api, self._wanted)
            customer = self._customer
            subscriptions, washes, stores = await asyncio.gather(
                self.api.async_subscriptions(customer),
                self.api.async_washes(customer),
                self.api.async_stores(),
            )
        except BossGlossAuthError as err:
            raise UpdateFailed(f"Boss Gloss refused the sign-in: {err}") from err
        except BossGlossError as err:
            raise UpdateFailed(f"Boss Gloss could not be read: {err}") from err
        by_number = {
            str(s["store_number"]): s
            for s in stores
            if s.get("store_number") is not None and s.get("store_name")
        }
        # The car wash on your plan is the natural first choice.
        data = CarWashData(customer, subscriptions, washes, by_number)
        if self.preferred_store is None:
            for sub in [data.plan, *subscriptions]:
                number = (sub or {}).get("store") or (sub or {}).get("store_number")
                if number is not None and str(number) in by_number:
                    self.preferred_store = str(number)
                    break
        return data
