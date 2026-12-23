"""The config flow and the options flow."""

from __future__ import annotations

import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.psn_status.const import (
    CONF_COUNTRY,
    CONF_DASHBOARD,
    CONF_SERVICES,
    DOMAIN,
    SERVICE_KEYS,
)

from .common import FakePsn, setup


async def start(hass: HomeAssistant) -> dict:
    """Open the config flow."""
    return await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})


async def test_user_creates_entry(hass: HomeAssistant, psn: FakePsn) -> None:
    """One click: the country of Home Assistant, every service and the dashboard."""
    result = await start(hass)
    assert (result["type"], result["step_id"]) == (FlowResultType.FORM, "user")
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"] == {
        CONF_COUNTRY: "DE",
        CONF_SERVICES: list(SERVICE_KEYS),
        CONF_DASHBOARD: True,
    }


@pytest.mark.parametrize("country", [None, "EG"])
async def test_country_is_asked(hass: HomeAssistant, psn: FakePsn, country: str | None) -> None:
    """Without a country, or with one Sony has no status for, the user chooses."""
    hass.config.country = country
    result = await start(hass)
    assert (result["type"], result["step_id"]) == (FlowResultType.FORM, "country")
    psn.down = True
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_COUNTRY: "IT"})
    assert result["errors"] == {"base": "cannot_connect"}
    psn.down = False
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_COUNTRY: "IT"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["options"][CONF_COUNTRY] == "IT"


async def test_user_error_then_success(hass: HomeAssistant, psn: FakePsn) -> None:
    """An unreachable service shows on the form; the next try succeeds."""
    psn.down = True
    result = await start(hass)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}

    psn.down = False
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_single_entry(hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry) -> None:
    """A second entry is refused (single_config_entry in the manifest)."""
    entry.add_to_hass(hass)
    result = await start(hass)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_options(hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry) -> None:
    """The services are saved in the order of the page, and the entry reloads with them."""
    await setup(hass, entry)
    calls = psn.calls
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    chosen = {CONF_COUNTRY: "IT", CONF_DASHBOARD: False}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {**chosen, CONF_SERVICES: []}
    )
    assert result["errors"] == {CONF_SERVICES: "no_service"}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {**chosen, CONF_SERVICES: ["store", "account"]}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {**chosen, CONF_SERVICES: ["account", "store"]}
    assert psn.calls == calls + 1, "the reload fetches again"
    assert entry.runtime_data.selected == ("account", "store")
    assert entry.runtime_data.country == "IT"
