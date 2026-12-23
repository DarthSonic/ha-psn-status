"""Diagnostics of the PSN Status integration."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .const import CONF_COUNTRY
from .coordinator import PsnStatusConfigEntry, PsnStatusCoordinator


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: PsnStatusConfigEntry
) -> dict[str, Any]:
    """The options, how the setup went, and what the last update returned.

    The integration has no account, so there is nothing secret in it. The country is left out,
    but the language of a message or the services on offer can hint at it, as the time zone does
    that Home Assistant itself writes into the file.
    """
    diagnostics: dict[str, Any] = {
        "options": async_redact_data(dict(entry.options), {CONF_COUNTRY}),
        "setup": {"state": entry.state.value, "reason": entry.reason},
    }
    # Home Assistant sets runtime_data only once the setup succeeded, and removes it on unload.
    coordinator: PsnStatusCoordinator | None = getattr(entry, "runtime_data", None)
    if coordinator is None:
        return diagnostics
    data = coordinator.data
    diagnostics["last_update_success"] = coordinator.last_update_success
    diagnostics["updated"] = data.updated
    diagnostics["unknown"] = list(data.unknown)
    diagnostics["notices"] = [asdict(notice) for notice in data.notices]
    diagnostics["services"] = {
        key: {
            "state": service.state,
            "features": {feature.name: feature.state for feature in service.features},
            "incidents": [asdict(incident) for incident in service.incidents],
        }
        for key, service in data.services.items()
    }
    return diagnostics
