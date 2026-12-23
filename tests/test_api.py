"""Reading Sony's answer: states, incidents, notices, and what is not as expected."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.psn_status.api import (
    STATUS_URL,
    NetworkStatus,
    PsnStatusClient,
    PsnStatusError,
    _text,
    parse_status,
)
from custom_components.psn_status.const import COUNTRIES, FEATURE_NAMES, REGIONS, SERVICE_KEYS

from .common import MODIFIED, STATUS, FakePsn, report


def read(fake: FakePsn, language: str = "de") -> NetworkStatus:
    """Germany's part of the answer."""
    return parse_status(fake.data, "DE", language)


def test_real_answer() -> None:
    """Every service is known and in operation, in the order of the page."""
    status = parse_status(STATUS, "DE", "de", MODIFIED)
    assert tuple(status.services) == SERVICE_KEYS
    assert {s.state for s in status.services.values()} == {"operational"}
    assert [f.name for f in status.services["account"].features] == [
        *("Anmelden", "Konto erstellen", "Kontodetails bearbeiten")
    ]
    assert status.unknown == status.notices == ()
    assert status.updated == MODIFIED


def test_real_outage() -> None:
    """The outage of the store in Russia, which stands on three levels, is one incident, and
    says nothing about other countries."""
    status = parse_status(STATUS, "RU", "de")
    store = status.services["store"]
    assert store.state == "outage"
    assert [i.id for i in store.incidents] == ["5ea803e2-62d5-426e-8841-b59e29303f32"]
    assert store.incidents[0].since == "2026-11-19T05:56:50+00:00"
    assert store.incidents[0].message
    assert "PlayStation 5" in store.incidents[0].devices
    assert store.incidents[0].features == tuple(f.name for f in store.affected)
    assert status.services["account"].state == "operational"
    assert status.notices == ()


def test_services_of_a_country() -> None:
    """Italy has no PlayStation Direct."""
    assert "direct" not in parse_status(STATUS, "IT", "it").services


@pytest.mark.parametrize(
    ("kind", "state"),
    [
        ("Outage", "outage"),
        ("outage", "outage"),
        ("Degraded", "degraded"),
        ("Maintenance", "maintenance"),
        ("SomethingNew", None),
    ],
)
def test_states(kind: str, state: str | None) -> None:
    """Each kind of report is a state; an unknown kind is not good news, and is named."""
    fake = FakePsn()
    fake.set("store", kind)
    status = read(fake)
    assert status.services["store"].state == state
    assert status.services["account"].state == "operational"
    assert status.unknown == (() if state else ("a kind of report about PlayStation_Store",))


def test_worst_report_counts() -> None:
    """A service is as bad as its worst report, also when only a feature has it."""
    fake = FakePsn()
    fake.set("account", "Maintenance")
    features = fake.service("account")["resources"]
    features[1]["status"] = [report("Outage", statusId="x")]
    features[2]["status"] = [report("Degraded", statusId="y")]
    service = read(fake).services["account"]
    assert service.state == "outage"
    assert [f.state for f in service.affected] == ["maintenance", "outage", "degraded"]
    assert [i.features for i in service.incidents] == [
        *(("Anmelden",), ("Konto erstellen",), ("Kontodetails bearbeiten",))
    ]
    assert service.main_incident.state == "outage"


def test_incident_details() -> None:
    """Times in one form, devices and message in the language."""
    fake = FakePsn()
    fake.set("account", "Outage", endDate="2026-12-22T14:00:00+02:00")
    found = read(fake).services["account"].incidents[0]
    assert found.since == "2026-12-22T10:30:00+00:00"
    assert found.estimated_end == "2026-12-22T12:00:00+00:00"
    assert found.message == "Wir arbeiten daran."
    assert found.devices == ("PlayStation 5", "PlayStation 4")


@pytest.mark.parametrize(
    ("language", "name"),
    [
        ("de", "Anmelden"),
        ("de-CH", "Anmelden"),
        ("fr", "Connexion"),
        ("es-419", "Iniciar sesión"),
        ("en", "Sign In"),
        ("eo", "Sign In"),
        (None, "Sign In"),
    ],
)
def test_feature_names(language: str | None, name: str) -> None:
    """In the language of Home Assistant, also where the country does not speak it."""
    service = parse_status(STATUS, "DE", language).services["account"]
    assert service.features[0].name == name


def test_feature_names_are_sonys() -> None:
    """Every feature has a name in every language, and ours are the ones of the real answer."""
    for table in FEATURE_NAMES.values():
        assert list(table) == list(FEATURE_NAMES["de"])
    for code, language in (("DE", "de"), ("IT", "it")):
        row = next(c for c in STATUS["countries"] if c["countryCode"] == code)
        for service in row["services"]:
            for feature in service["resources"]:
                sonys = " ".join(feature["i18n"][f"{language}-{code}"].split())
                assert FEATURE_NAMES[language][feature["resourceName"]] == sonys


def test_message_without_the_language() -> None:
    """A message is only in the languages of the country: English first, else what there is."""
    fake = FakePsn()
    fake.set("account", "Outage")
    assert read(fake, "fr").services["account"].incidents[0].message == "Wir arbeiten daran."
    texts = {"de-DE": "Hallo", "en-GB": "Hello"}
    fake.set("account", "Outage", message={"messages": texts})
    assert read(fake, "fr").services["account"].incidents[0].message == "Hello"


async def test_announced_maintenance(hass: HomeAssistant) -> None:
    """It is a notice with its times filled in, and not a state of the service."""
    await hass.config.async_set_time_zone("Europe/Berlin")
    fake = FakePsn()
    fake.announce("store")
    status = read(fake)
    assert status.services["store"].state == "operational"
    [notice] = status.notices
    assert notice.is_maintenance
    assert notice.services == ("store",)
    assert (notice.start, notice.end) == ("2026-12-24T08:00:00+00:00", "2026-12-24T11:00:00+00:00")
    assert notice.message == "Von 2026-12-24 09:00 bis 2026-12-24 12:00."


def test_notice_of_the_network() -> None:
    """A report of the country that no service has, such as trouble at internet providers."""
    fake = FakePsn()
    fake.notice()
    fake.set("store", "Outage")
    fake.country()["status"].append(report("Outage", statusId="store-Outage"))
    [notice] = read(fake).notices
    assert (notice.id, notice.is_maintenance, notice.message) == ("net", False, "Netz")


@pytest.mark.parametrize(
    "broken",
    [
        {"status": "x", "i18n": "x"},
        {"status": [None, 1, {}], "i18n": {"de-DE": 5}},
        {"status": [{"startDate": 5, "devices": 7, "message": "x"}]},
        {"status": [{"startDate": "0001-01-01T00:00:00+14:00", "message": {"messages": []}}]},
        {"status": [{"statusId": {}, "devices": [{"deviceLocalized": 3}]}]},
        {"resourceName": None, "i18n": None},
    ],
)
def test_odd_parts_are_skipped(broken: dict[str, Any]) -> None:
    """A part in another form does not break the rest."""
    fake = FakePsn()
    fake.service("account")["resources"][0].update(broken)
    services = read(fake).services
    assert services["store"].state == "operational"
    assert services["account"].state in ("operational", None)


def test_service_without_status() -> None:
    """No list of reports is not good news."""
    fake = FakePsn()
    del fake.service("store")["status"]
    assert read(fake).services["store"].state is None


def test_escaped_tags_go_too() -> None:
    """Escaped markup does not turn into real markup in the attributes."""
    assert _text("A &lt;img src=x onerror=alert(1)&gt; B &amp; C") == "A B & C"


def test_long_text_is_cut_and_tags_go() -> None:
    """A text without end does not go into the states, and a tag is no text."""
    fake = FakePsn()
    text = "<b>Hallo</b> &amp; " + "x" * 5000
    fake.set("account", "Outage", message={"messages": {"de-DE": text}})
    message = read(fake).services["account"].incidents[0].message
    assert message.startswith("Hallo & x")
    assert len(message) == 500


@pytest.mark.parametrize(
    "answer",
    [
        *(None, [], "x", {}, {"countries": []}, {"countries": [{"countryCode": "US"}]}),
        {"countries": [{"countryCode": "DE", "services": []}]},
        {"countries": [{"countryCode": "DE", "services": [{"serviceId": "PlayStation_Store"}]}]},
    ],
)
def test_no_status_is_an_error(answer: Any) -> None:
    """An answer without a status must not look like good news."""
    with pytest.raises(PsnStatusError):
        parse_status(answer, "DE", "de")


def test_new_service_is_named() -> None:
    """A service this version does not know is noted."""
    fake = FakePsn()
    fake.country()["services"].append({"serviceId": "New", "status": [], "resources": []})
    assert read(fake).unknown == ("service New",)


def test_regions() -> None:
    """No country is in two regions, and those of the answer are known."""
    assert len(COUNTRIES) == sum(len(countries) for countries in REGIONS.values()) == 73
    assert all(COUNTRIES[c["countryCode"]] == "SCEE" for c in STATUS["countries"])


async def test_client(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    """A busy service gets three tries. Afterwards only a changed document is sent again."""
    url = f"{STATUS_URL}/SCEE.json"
    aioclient_mock.get(url, status=503)
    client = PsnStatusClient(async_get_clientsession(hass), "DE", "de")
    with patch("custom_components.psn_status.api.asyncio.sleep", AsyncMock()):
        with pytest.raises(PsnStatusError, match="503"):
            await client.async_get_status()
        assert aioclient_mock.call_count == 3
        aioclient_mock.clear_requests()
        aioclient_mock.get(url, text="<html>")
        with pytest.raises(PsnStatusError):
            await client.async_get_status()
    aioclient_mock.clear_requests()
    aioclient_mock.get(url, json=STATUS, headers={"Last-Modified": MODIFIED})
    first = await client.async_get_status()
    assert first.services["store"].state == "operational"
    assert "If-Modified-Since" not in aioclient_mock.mock_calls[-1][3]
    aioclient_mock.clear_requests()
    aioclient_mock.get(url, status=304)
    assert await client.async_get_status() is first
    assert aioclient_mock.mock_calls[-1][3]["If-Modified-Since"] == MODIFIED
