"""Fixtures and helpers of this project's tests (loaded as a plugin by tests/conftest.py)."""

from __future__ import annotations

import copy
import json
from collections.abc import Generator
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.psn_status.api import Answer, PsnStatusClient, PsnStatusError
from custom_components.psn_status.const import (
    CONF_COUNTRY,
    CONF_DASHBOARD,
    CONF_SERVICES,
    DOMAIN,
    SCAN_INTERVAL,
    SERVICE_KEYS,
    SERVICES,
)

FIXTURES = Path(__file__).parent / "fixtures"
# A real answer, made by scripts/capture_fixtures.py: all is well in Germany and Italy, while
# Russia has an outage.
STATUS: dict[str, Any] = json.loads((FIXTURES / "status_scee.json").read_text("utf-8"))
IDS = {key: number for number, key in SERVICES.items()}
START = "2026-12-22 11:00:00+00:00"
MODIFIED = "Tue, 22 Dec 2026 11:00:00 GMT"


def device(name: str) -> dict[str, Any]:
    """A device as in the real answer."""
    names = {"deviceShortName": name, "deviceLongName": name, "locale": "de-DE"}
    return {"deviceName": name, "deviceLocalized": [names]}


def report(kind: str = "Outage", **more: Any) -> dict[str, Any]:
    """A report. Its form is the one of the real outage in the fixture. The kinds Degraded and
    Maintenance and the field endDate are known from the code of Sony's page only."""
    return {
        "statusId": "5ea803e2",
        "startDate": "2026-12-22T10:30:00.091+00:00",
        "createdDate": "2026-12-22T10:30:00.091+00:00",
        "modifiedDate": "2026-12-22T10:30:00.091+00:00",
        "statusType": kind,
        "devices": [device("PlayStation 5"), device("PlayStation 4")],
        "message": {
            "messageKey": "tbone.playStationStore.outage",
            "messages": {"de-DE": "Wir arbeiten daran."},
        },
        **more,
    }


# The message of announced maintenance, with the placeholders the code of the page fills in.
ANNOUNCED = {
    "messageKey": "tbone.preMaintenance",
    "messages": {"de-DE": "Von ##datetime-startDate## bis ##datetime-endDate##."},
}


class FakePsn:
    """Sony's service: a real answer that tests change."""

    def __init__(self) -> None:
        """Start with everything in operation in Germany."""
        self.data = copy.deepcopy(STATUS)
        self.down = False
        self.calls = 0

    def country(self, code: str = "DE") -> dict[str, Any]:
        """A country in the answer."""
        return next(row for row in self.data["countries"] if row["countryCode"] == code)

    def service(self, key: str) -> dict[str, Any]:
        """A service of Germany in the answer."""
        return next(row for row in self.country()["services"] if row["serviceId"] == IDS[key])

    def set(self, key: str, kind: str | None = None, count: int = 1, **more: Any) -> None:
        """Report something about a service and its first features; without a kind, nothing."""
        row = self.service(key)
        found = [report(kind, **{"statusId": f"{key}-{kind}", **more})] if kind else []
        row["status"] = found
        for index, feature in enumerate(row["resources"]):
            feature["status"] = copy.deepcopy(found) if index < count else []

    def announce(self, key: str | None, **more: Any) -> None:
        """Announce maintenance of a service, or of the whole network."""
        found = report(
            "Maintenance",
            **{
                "statusId": "planned",
                "startDate": "2026-12-24T08:00:00+00:00",
                "endDate": "2026-12-24T11:00:00+00:00",
                "message": ANNOUNCED,
                **more,
            },
        )
        self.country()["status"].append(found)
        if key:
            self.service(key)["status"].append(copy.deepcopy(found))

    def notice(self) -> None:
        """Report trouble that is not at Sony."""
        message = {"messageKey": "tbone.internet.wide.outage", "messages": {"de-DE": "Netz"}}
        self.country()["status"].append(report("Degraded", statusId="net", message=message))

    async def answer(self) -> Answer:
        """Stand in for the request."""
        self.calls += 1
        if self.down:
            raise PsnStatusError("unreachable")
        return Answer(copy.deepcopy(self.data), MODIFIED)


@pytest.fixture
def psn(hass: HomeAssistant) -> Generator[FakePsn]:
    """The service, answering the client, and a Home Assistant in Germany."""
    fake = FakePsn()
    hass.config.country = "DE"

    async def request(_client: PsnStatusClient, _url: str, _since: str | None) -> Answer:
        return await fake.answer()

    with patch.object(PsnStatusClient, "_request", request):
        yield fake


def make_entry(**options: Any) -> MockConfigEntry:
    """A config entry with the default options."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="PSN Status",
        data={},
        options={
            CONF_COUNTRY: "DE",
            CONF_SERVICES: list(SERVICE_KEYS),
            CONF_DASHBOARD: True,
            **options,
        },
    )


@pytest.fixture
def entry() -> MockConfigEntry:
    """A config entry with the default options."""
    return make_entry()


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> MockConfigEntry:
    """Add an entry and set it up."""
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def next_update(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    """Let the time of one update pass."""
    freezer.tick(SCAN_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


def entity_id(hass: HomeAssistant, entry: MockConfigEntry, domain: str, key: str) -> str:
    """The entity id behind a key, found by its unique id."""
    found = er.async_get(hass).async_get_entity_id(domain, DOMAIN, f"{entry.entry_id}_{key}")
    assert found is not None, key
    return found


def state(hass: HomeAssistant, entry: MockConfigEntry, key: str, domain: str = "sensor") -> str:
    """The state of an entity."""
    return hass.states.get(entity_id(hass, entry, domain, key)).state
