"""Coordinator of the PSN Status integration: one update for all entities."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.translation import async_get_translations
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import NetworkStatus, PsnStatusClient, PsnStatusError, Service
from .const import (
    CONF_COUNTRY,
    CONF_SERVICES,
    DOMAIN,
    NETWORK_NAME,
    SCAN_INTERVAL,
    SERVICE_KEYS,
)

_LOGGER = logging.getLogger(__name__)

type PsnStatusConfigEntry = ConfigEntry[PsnStatusCoordinator]


def selected_services(entry: ConfigEntry) -> tuple[str, ...]:
    """The services chosen in the options, in the order of the status page."""
    chosen = entry.options.get(CONF_SERVICES)
    return SERVICE_KEYS if chosen is None else tuple(k for k in SERVICE_KEYS if k in chosen)


class PsnStatusCoordinator(DataUpdateCoordinator[NetworkStatus]):
    """Reads the PlayStation Network status on a schedule and shares it with the entities."""

    config_entry: PsnStatusConfigEntry

    def __init__(self, hass: HomeAssistant, entry: PsnStatusConfigEntry) -> None:
        """Set up the coordinator from a config entry."""
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=SCAN_INTERVAL
        )
        self.selected = selected_services(entry)
        self.country: str = entry.options[CONF_COUNTRY]
        self.client = PsnStatusClient(
            async_get_clientsession(hass), self.country, hass.config.language
        )
        self._names: dict[str, str] = {}
        self._unknown: tuple[str, ...] = ()

    async def _async_setup(self) -> None:
        """Load the names of the services in Home Assistant's language."""
        texts = await async_get_translations(
            self.hass, self.hass.config.language, "entity", [DOMAIN]
        )
        for key in SERVICE_KEYS:
            self._names[key] = texts.get(f"component.{DOMAIN}.entity.sensor.{key}.name", key)

    async def _async_update_data(self) -> NetworkStatus:
        """Fetch the status. When this fails the entities are unavailable: an old status would
        say that all is well while nobody knows."""
        try:
            status = await self.client.async_get_status()
        except PsnStatusError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="cannot_connect",
                translation_placeholders={"error": str(err)},
            ) from err
        if status.unknown and status.unknown != self._unknown:
            _LOGGER.warning(
                "Sony reports what this version does not know: %s", ", ".join(status.unknown)
            )
        self._unknown = status.unknown
        return status

    @property
    def services(self) -> list[Service]:
        """The chosen services of the last answer; not every country has all of them."""
        found = self.data.services
        return [found[key] for key in self.selected if key in found]

    def service_name(self, key: str | None) -> str:
        """The name of a service in Home Assistant's language; without one, of the network."""
        return NETWORK_NAME if key is None else self._names.get(key, key)
