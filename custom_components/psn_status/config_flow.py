"""Config and options flow of the PSN Status integration."""

from __future__ import annotations

from typing import Any

import probatio
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    CountrySelector,
    CountrySelectorConfig,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import PsnStatusClient, PsnStatusError
from .const import (
    CONF_COUNTRY,
    CONF_DASHBOARD,
    CONF_SERVICES,
    COUNTRIES,
    DEFAULT_DASHBOARD,
    DOMAIN,
    SERVICE_KEYS,
)
from .coordinator import selected_services

_COUNTRY = CountrySelector(CountrySelectorConfig(countries=list(COUNTRIES)))


class PsnStatusConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up PSN Status."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Confirm, when Sony has a status for the country of Home Assistant; else choose one."""
        country = self.hass.config.country
        if country not in COUNTRIES:
            return await self.async_step_country(user_input)
        errors: dict[str, str] = {}
        if user_input is not None:
            if result := await self._async_create(country):
                return result
            errors["base"] = "cannot_connect"
        return self.async_show_form(step_id="user", errors=errors)

    async def async_step_country(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the country: Home Assistant has none, or Sony has no status for it."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if result := await self._async_create(user_input[CONF_COUNTRY]):
                return result
            errors["base"] = "cannot_connect"
        schema = probatio.Schema({probatio.Required(CONF_COUNTRY): _COUNTRY})
        return self.async_show_form(
            step_id="country",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )

    async def _async_create(self, country: str) -> ConfigFlowResult | None:
        """Check that the service answers, then add the entry; None when it does not."""
        client = PsnStatusClient(
            async_get_clientsession(self.hass), country, self.hass.config.language
        )
        try:
            await client.async_get_status()
        except PsnStatusError:
            return None
        return self.async_create_entry(
            title="PSN Status",
            data={},
            options={
                CONF_COUNTRY: country,
                CONF_SERVICES: list(SERVICE_KEYS),
                CONF_DASHBOARD: DEFAULT_DASHBOARD,
            },
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> PsnStatusOptionsFlow:
        """Options of an entry."""
        return PsnStatusOptionsFlow()


class PsnStatusOptionsFlow(OptionsFlowWithReload):
    """The country, the services to watch and the dashboard; a change reloads the entry."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show and save the options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            chosen = [key for key in SERVICE_KEYS if key in user_input[CONF_SERVICES]]
            if chosen:
                return self.async_create_entry(
                    data={
                        CONF_COUNTRY: user_input[CONF_COUNTRY],
                        CONF_SERVICES: chosen,
                        CONF_DASHBOARD: user_input[CONF_DASHBOARD],
                    }
                )
            errors[CONF_SERVICES] = "no_service"
        options = self.config_entry.options
        schema = probatio.Schema(
            {
                probatio.Required(CONF_COUNTRY, default=options[CONF_COUNTRY]): _COUNTRY,
                probatio.Required(
                    CONF_SERVICES, default=list(selected_services(self.config_entry))
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=list(SERVICE_KEYS),
                        multiple=True,
                        mode=SelectSelectorMode.LIST,
                        translation_key="service",
                    )
                ),
                probatio.Required(
                    CONF_DASHBOARD, default=options.get(CONF_DASHBOARD, DEFAULT_DASHBOARD)
                ): BooleanSelector(),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
