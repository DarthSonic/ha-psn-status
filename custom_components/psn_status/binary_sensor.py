"""The problem sensor: is there an outage at one of the chosen services?"""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import PROBLEM_KEY, PROBLEM_STATES
from .coordinator import PsnStatusConfigEntry
from .entity import PsnStatusEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PsnStatusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the problem sensor of a config entry."""
    async_add_entities([PsnProblemSensor(entry.runtime_data, PROBLEM_KEY)])


class PsnProblemSensor(PsnStatusEntity, BinarySensorEntity):
    """On while a chosen service has an outage; maintenance does not count."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    @property
    def is_on(self) -> bool | None:
        """None when no chosen service has a status."""
        states = [s.state for s in self.coordinator.services if s.state is not None]
        return any(state in PROBLEM_STATES for state in states) if states else None
