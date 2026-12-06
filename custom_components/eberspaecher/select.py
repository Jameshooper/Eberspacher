"""Choosing your Boss Gloss car wash."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import EberspaecherConfigEntry
from .bossgloss import CarWashCoordinator
from .carwash_entity import CarWashEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EberspaecherConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """The car wash picker, only when a Boss Gloss account is linked."""
    coordinator = entry.runtime_data
    imei = coordinator.primary_imei
    if coordinator.carwash is None or imei is None:
        return
    name = coordinator.data[imei].name
    async_add_entities([CarWashSelect(coordinator.carwash, imei, name)])


class CarWashSelect(CarWashEntity, SelectEntity):
    """Which Boss Gloss car wash is yours. It only changes what Home Assistant shows:
    nothing is changed on the Boss Gloss account."""

    _attr_translation_key = "carwash"
    _attr_icon = "mdi:car-wash"

    def __init__(self, coordinator: CarWashCoordinator, imei: str, device_name: str) -> None:
        super().__init__(coordinator, imei, device_name, "carwash")

    def _names(self) -> dict[str, str]:
        """store name -> store number, sorted by name. Equal names get their number."""
        stores = self.coordinator.data.stores if self.coordinator.data else {}
        counts: dict[str, int] = {}
        for store in stores.values():
            counts[store["store_name"]] = counts.get(store["store_name"], 0) + 1
        names = {
            (s["store_name"] if counts[s["store_name"]] == 1 else f"{s['store_name']} ({n})"): n
            for n, s in stores.items()
        }
        return dict(sorted(names.items(), key=lambda kv: kv[0].casefold()))

    @property
    def options(self) -> list[str]:
        return list(self._names())

    @property
    def current_option(self) -> str | None:
        wanted = self.coordinator.preferred_store
        return next((name for name, n in self._names().items() if n == wanted), None)

    async def async_select_option(self, option: str) -> None:
        number = self._names().get(option)
        if number is None:
            raise ValueError(f"Unknown car wash: {option}")
        await self.coordinator.async_set_store(number)
