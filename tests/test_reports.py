"""The event entity: what is reported, and above all what is not."""

from __future__ import annotations

from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import EVENT_HOMEASSISTANT_FINAL_WRITE
from homeassistant.core import CoreState, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.psn_status.const import CONF_SERVICES, DOMAIN

from .common import START, FakePsn, entity_id, make_entry, next_update, setup


def listen(hass: HomeAssistant, entry: MockConfigEntry) -> list[dict[str, Any]]:
    """Collect the reports from now on."""
    found: list[dict[str, Any]] = []

    @callback
    def note(event: Any) -> None:
        found.append(dict(event.data["new_state"].attributes))

    async_track_state_change_event(hass, [entity_id(hass, entry, "event", "reports")], note)
    return found


def short(reports: list[dict[str, Any]]) -> list[tuple[str, list[str]]]:
    """Kind and services of each report."""
    return [(r["event_type"], [s["service"] for s in r["services"]]) for r in reports]


async def test_outage_and_back(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """One report for what goes down together, one when it works again."""
    hass.config.language = "de"
    freezer.move_to(START)
    await setup(hass, entry)
    reports = listen(hass, entry)
    psn.set("account", "Outage")
    psn.set("gaming", "Degraded")
    await next_update(hass, freezer)
    await next_update(hass, freezer)  # the same outage is no news
    assert short(reports) == [("outage", ["account", "gaming"])]
    assert reports[0]["names"] == ["Kontoverwaltung", "Spiele und soziale Netzwerke"]
    assert reports[0]["services"][0] == {
        "service": "account",
        "name": "Kontoverwaltung",
        "state": "outage",
        "features": ["Anmelden"],
        "since": "2026-12-22T10:30:00+00:00",
        "estimated_end": None,
        "message": "Wir arbeiten daran.",
    }

    psn.set("account")
    await next_update(hass, freezer)
    assert short(reports)[1:] == [("restored", ["account"])]
    assert reports[1]["services"][0] == {
        "service": "account",
        "name": "Kontoverwaltung",
        "state": "operational",
        "features": [],
        "previous": "outage",
        "minutes": 45,
    }


async def test_worse_once(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """A second report when limited becomes an outage, but none for going back and forth."""
    await setup(hass, entry)
    reports = listen(hass, entry)
    for kind in ("Degraded", "Outage", "Degraded", "Outage"):
        psn.set("store", kind)
        await next_update(hass, freezer)
    assert [r["services"][0]["state"] for r in reports] == ["degraded", "outage"]


async def test_maintenance(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Maintenance is a kind of its own; after an outage in it, the end counts as the outage's."""
    await setup(hass, entry)
    reports = listen(hass, entry)
    for kind in ("Maintenance", None, "Outage", "Maintenance", None):
        psn.set("store", kind)
        await next_update(hass, freezer)
    assert [r["event_type"] for r in reports] == [
        *("maintenance", "restored", "outage", "maintenance", "restored")
    ]
    ends = [r["services"][0]["previous"] for r in reports if r["event_type"] == "restored"]
    assert ends == ["maintenance", "outage"]


async def test_announced(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Announced maintenance is reported once, for its services or for the whole network."""
    await setup(hass, entry)
    reports = listen(hass, entry)
    psn.announce("store")
    await next_update(hass, freezer)
    await next_update(hass, freezer)
    psn.announce(None, statusId="second")
    psn.notice()  # trouble elsewhere is on the dashboard, but no report
    await next_update(hass, freezer)
    assert short(reports) == [("announced", ["store"]), ("announced", [None])]
    assert reports[0]["services"][0]["start"] == "2026-12-24T08:00:00+00:00"
    assert reports[1]["names"] == ["PlayStation Network"]


async def test_first_look_only_learns(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """What is there at the setup is no news; that an outage is over is."""
    psn.set("store", "Outage")
    psn.announce("account")
    await setup(hass, entry)
    event = hass.states.get(entity_id(hass, entry, "event", "reports"))
    assert event.state == "unknown"
    reports = listen(hass, entry)
    psn.set("store")
    await next_update(hass, freezer)
    assert short(reports) == [("restored", ["store"])]


async def test_no_answer_is_no_news(
    hass: HomeAssistant, psn: FakePsn, entry: MockConfigEntry, freezer: FrozenDateTimeFactory
) -> None:
    """Neither a failed update nor a missing service or status is an outage, or its end."""
    await setup(hass, entry)
    reports = listen(hass, entry)
    psn.set("store", "Outage")
    await next_update(hass, freezer)
    psn.down = True
    await next_update(hass, freezer)
    psn.down = False
    row = psn.service("store")
    psn.country()["services"].remove(row)
    await next_update(hass, freezer)
    psn.country()["services"].append(row)
    psn.set("store", "SomethingNew")
    await next_update(hass, freezer)
    psn.set("store", "Outage")
    await next_update(hass, freezer)
    assert short(reports) == [("outage", ["store"])]


def stored(entry: MockConfigEntry, country: str = "DE") -> dict[str, Any]:
    """What an earlier run left: the store was down, and maintenance was announced."""
    return {
        "version": 1,
        "minor_version": 1,
        "key": f"{DOMAIN}.{entry.entry_id}",
        "data": {
            "country": country,
            "services": {
                "store": {"state": "degraded", "outage": "degraded", "since": None},
                "account": {"state": "operational", "outage": None, "since": None},
                "gaming": {"state": "nonsense"},
                "video": 5,
            },
            "announced": ["known", 5],
        },
    }


@pytest.mark.parametrize(
    ("country", "kind", "expected"),
    [
        ("DE", "Degraded", []),
        ("DE", None, [("restored", ["store"])]),
        ("DE", "Maintenance", [("maintenance", ["store"])]),
        ("IT", None, []),
    ],
)
async def test_restart(
    hass: HomeAssistant,
    psn: FakePsn,
    entry: MockConfigEntry,
    hass_storage: dict,
    country: str,
    kind: str | None,
    expected: list,
) -> None:
    """After a restart only what changed meanwhile is reported, and only once all is up. What
    was known about another country does not count."""
    hass_storage[f"{DOMAIN}.{entry.entry_id}"] = stored(entry, country)
    psn.set("store", kind)
    psn.announce("account", statusId="known")
    hass.set_state(CoreState.starting)
    await setup(hass, entry)
    reports = listen(hass, entry)
    assert hass.states.get(entity_id(hass, entry, "event", "reports")).state == "unknown"
    hass.set_state(CoreState.running)
    hass.bus.async_fire("homeassistant_started")
    await hass.async_block_till_done()
    assert short(reports) == expected


async def test_stored_for_the_next_run(
    hass: HomeAssistant,
    psn: FakePsn,
    entry: MockConfigEntry,
    freezer: FrozenDateTimeFactory,
    hass_storage: dict,
) -> None:
    """What was reported is on disk after the shutdown."""
    await setup(hass, entry)
    psn.set("store", "Outage")
    psn.announce("account")
    await next_update(hass, freezer)
    hass.bus.async_fire(EVENT_HOMEASSISTANT_FINAL_WRITE)
    await hass.async_block_till_done()
    data = hass_storage[f"{DOMAIN}.{entry.entry_id}"]["data"]
    assert data["country"] == "DE"
    assert data["services"]["store"]["outage"] == "outage"
    assert data["services"]["account"]["state"] == "operational"
    assert data["announced"] == ["planned"]


async def test_only_chosen_services(
    hass: HomeAssistant, psn: FakePsn, freezer: FrozenDateTimeFactory
) -> None:
    """A service that is not chosen is not reported."""
    entry = await setup(hass, make_entry(**{CONF_SERVICES: ["store"]}))
    reports = listen(hass, entry)
    psn.set("account", "Outage")
    psn.announce("account")
    await next_update(hass, freezer)
    assert reports == []
