"""Sensors of the PSN Status integration: the overall status and one per service."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import Service, worst
from .const import OVERALL_KEY, STATES
from .coordinator import PsnStatusConfigEntry, PsnStatusCoordinator
from .entity import PsnStatusEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PsnStatusConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors of a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            PsnOverallSensor(coordinator, OVERALL_KEY),
            *(PsnServiceSensor(coordinator, service.key) for service in coordinator.services),
        ]
    )


class PsnOverallSensor(PsnStatusEntity, SensorEntity):
    """The worst status of the chosen services."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATES
    _unrecorded_attributes = frozenset({"notices"})

    @property
    def native_value(self) -> str | None:
        """The status from the last update."""
        return worst([service.state for service in self.coordinator.services])

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The services that do not work as they should, and what else Sony reports."""
        coordinator = self.coordinator
        return {
            "affected_services": [
                coordinator.service_name(s.key) for s in coordinator.services if s.is_affected
            ],
            "notices": [
                {
                    "kind": "maintenance" if notice.is_maintenance else "other",
                    "services": [coordinator.service_name(key) for key in notice.services],
                    "start": notice.start,
                    "estimated_end": notice.end,
                    "message": notice.message,
                    "devices": list(notice.devices),
                }
                for notice in coordinator.data.notices
                # About services that are not chosen: left out, like those services.
                if not notice.services or set(notice.services) & set(coordinator.selected)
            ],
        }


class PsnServiceSensor(PsnStatusEntity, SensorEntity):
    """The status of one service."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATES
    # For the dashboard. What was affected stays in the history.
    _unrecorded_attributes = frozenset({"features", "incidents"})

    def __init__(self, coordinator: PsnStatusCoordinator, key: str) -> None:
        """Set up the sensor of a service."""
        super().__init__(coordinator, key)
        self._key = key

    @property
    def _service(self) -> Service | None:
        return self.coordinator.data.services.get(self._key)

    @property
    def native_value(self) -> str | None:
        """The status from the last update; unknown when Sony gives none."""
        return self._service.state if self._service else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The features of the service, and what Sony reports about the service."""
        service = self._service
        if service is None:
            return {}
        return {
            "affected_features": [feature.name for feature in service.affected],
            "incidents": [
                {
                    "features": list(incident.features),
                    "state": incident.state,
                    "since": incident.since,
                    "estimated_end": incident.estimated_end,
                    "message": incident.message,
                    "devices": list(incident.devices),
                }
                for incident in service.incidents
            ],
            "features": [feature.name for feature in service.features],
        }
