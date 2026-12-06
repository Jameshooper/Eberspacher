"""Base entity for the Boss Gloss car wash link.

The car wash entities sit on the same device as the schedule, so the control panel finds
them next to the heater.
"""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .bossgloss import CarWashCoordinator
from .const import DOMAIN


class CarWashEntity(CoordinatorEntity[CarWashCoordinator]):
    """An entity read from Boss Gloss."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: CarWashCoordinator, imei: str, device_name: str, key: str
    ) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{imei}_{key}"
        # The same details as the heater entities give, whichever platform comes first.
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, imei)},
            manufacturer="Eberspächer",
            name=device_name,
            serial_number=imei,
        )

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.data is not None
