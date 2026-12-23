"""Coordinator of the PSN Status integration: one update for all entities."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import PsnStatusClient, PsnStatusError
from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

type PsnStatusConfigEntry = ConfigEntry[PsnStatusCoordinator]


class PsnStatusCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Reads PlayStation Network status on a schedule and shares the answer with the entities."""

    config_entry: PsnStatusConfigEntry

    def __init__(self, hass: HomeAssistant, entry: PsnStatusConfigEntry) -> None:
        """Set up the coordinator from a config entry."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(
                minutes=entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
            ),
        )
        session = async_get_clientsession(hass)
        self.client = PsnStatusClient(session)

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch the current values; Home Assistant keeps the last ones when this fails."""
        try:
            return await self.client.async_get_status()
        except PsnStatusError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="cannot_connect",
                translation_placeholders={"error": str(err)},
            ) from err
