"""Setting up and unloading an entry, the sensors, and what happens when the service fails."""

from __future__ import annotations

import json

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.psn_status.const import CONF_COUNTRY, CONF_SERVICES, DOMAIN, SERVICE_KEYS

from .common import FakePsn, entity_id, make_entry, next_update, setup, state


def sensors(hass: HomeAssistant, entry: MockConfigEntry) -> set[str]:
    """The keys of the sensors in the registry."""
    found = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    return {e.unique_id.removeprefix(f"{entry.entry_id}_") for e in found if e.domain == "sensor"}


async def test_setup_and_unload(hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry) -> None:
    """A sensor per service, the overall status and the outage sensor."""
    hass.config.language = "de"
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    for key in ("overall", *SERVICE_KEYS):
        assert state(hass, entry, key) == "operational"
    assert state(hass, entry, "problem", "binary_sensor") == "off"
    attributes = hass.states.get(entity_id(hass, entry, "sensor", "account")).attributes
    assert attributes["features"][0] == "Anmelden"
    assert attributes["affected_features"] == attributes["incidents"] == []
    assert len(json.dumps(dict(attributes))) < 16000

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_outage(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """An outage shows at its service, in the overall status and in the outage sensor."""
    hass.config.language = "de"
    await setup(hass, entry)
    psn.set("account", "Outage", count=2)
    psn.set("store", "Maintenance")
    await next_update(hass, freezer)
    assert state(hass, entry, "account") == "outage"
    assert state(hass, entry, "store") == "maintenance"
    assert state(hass, entry, "overall") == "outage"
    assert state(hass, entry, "problem", "binary_sensor") == "on"
    overall = hass.states.get(entity_id(hass, entry, "sensor", "overall"))
    assert overall.attributes["affected_services"] == ["Kontoverwaltung", "PlayStation Store"]
    account = hass.states.get(entity_id(hass, entry, "sensor", "account"))
    assert account.attributes["affected_features"] == ["Anmelden", "Konto erstellen"]
    assert account.attributes["incidents"] == [
        {
            "features": ["Anmelden", "Konto erstellen"],
            "state": "outage",
            "since": "2026-12-22T10:30:00+00:00",
            "estimated_end": None,
            "message": "Wir arbeiten daran.",
            "devices": ["PlayStation 5", "PlayStation 4"],
        }
    ]

    psn.set("account")
    await next_update(hass, freezer)
    assert state(hass, entry, "overall") == "maintenance"
    assert state(hass, entry, "problem", "binary_sensor") == "off"


async def test_notices(hass: HomeAssistant, psn: FakePsn) -> None:
    """Announced maintenance is an attribute, but not for services that are not chosen."""
    psn.announce("store")
    entry = await setup(hass, make_entry())
    overall = hass.states.get(entity_id(hass, entry, "sensor", "overall"))
    assert overall.state == "operational"
    [notice] = overall.attributes["notices"]
    assert notice["kind"] == "maintenance"
    assert notice["services"] == ["PlayStation Store"]
    assert notice["start"] == "2026-12-24T08:00:00+00:00"
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, CONF_SERVICES: ["account"]}
    )
    await hass.config_entries.async_reload(entry.entry_id)
    overall = hass.states.get(entity_id(hass, entry, "sensor", "overall"))
    assert overall.attributes["notices"] == []


async def test_only_chosen_services(hass: HomeAssistant, psn: FakePsn) -> None:
    """Other services have no sensor and do not count; the sensor of one left out goes."""
    entry = make_entry()
    psn.set("gaming", "Outage")
    await setup(hass, entry)
    assert state(hass, entry, "overall") == "outage"
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, CONF_SERVICES: ["store", "account"]}
    )
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert state(hass, entry, "overall") == "operational"
    assert state(hass, entry, "problem", "binary_sensor") == "off"
    assert sensors(hass, entry) == {"overall", "store", "account"}


async def test_other_country(hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry) -> None:
    """A service the country does not have gets no sensor, and loses the one it had."""
    await setup(hass, entry)
    assert "direct" in sensors(hass, entry)
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_COUNTRY: "IT"})
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert sensors(hass, entry) == {"overall", *SERVICE_KEYS} - {"direct"}
    assert state(hass, entry, "overall") == "operational"


async def test_service_without_status(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """A service without a status is unknown, not fine, and so is one that goes missing."""
    del psn.service("store")["status"]
    await setup(hass, entry)
    assert state(hass, entry, "store") == "unknown"
    assert state(hass, entry, "account") == "operational"
    psn.country()["services"].remove(psn.service("gaming"))
    await next_update(hass, freezer)
    assert state(hass, entry, "gaming") == "unknown"


async def test_unreachable_at_start_retries(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry
) -> None:
    """When the service fails at the start, Home Assistant tries again later."""
    psn.down = True
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_failed_update(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Without an answer the status is unavailable; the next good one brings it back."""
    await setup(hass, entry)
    psn.down = True
    await next_update(hass, freezer)
    for key in ("overall", "account"):
        assert state(hass, entry, key) == "unavailable"
    assert state(hass, entry, "problem", "binary_sensor") == "unavailable"
    psn.down = False
    await next_update(hass, freezer)
    assert state(hass, entry, "overall") == "operational"


async def test_unknown_service_is_logged_once(
    hass: HomeAssistant,
    psn: FakePsn,
    entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A service Sony adds shows up in the log."""
    psn.country()["services"].append({"serviceId": "New", "status": [], "resources": []})
    await setup(hass, entry)
    await next_update(hass, freezer)
    assert caplog.text.count("does not know: service New") == 1


async def test_remove_deletes_the_store(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry, hass_storage: dict
) -> None:
    """Nothing stays behind when the entry is removed."""
    hass_storage[f"{DOMAIN}.{entry.entry_id}"] = {"version": 1, "data": {}}
    await setup(hass, entry)
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert f"{DOMAIN}.{entry.entry_id}" not in hass_storage
