"""Client for the PlayStation Network status, as Sony's own status page reads it.

The page https://status.playstation.com loads one JSON document per region. It lists countries,
each with its services, their features (resources) and, on every level, what is reported: a list
that is empty while all is well. The interface is not documented. An outage has been seen in
real answers; degraded, maintenance and announcements are known from the code of the page only.
"""

from __future__ import annotations

import asyncio
import html
import json
import re
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from typing import Any, NamedTuple

import aiohttp
from homeassistant.util import dt as dt_util

from .const import (
    COUNTRIES,
    FEATURE_NAMES,
    SERVICES,
    STATE_DEGRADED,
    STATE_MAINTENANCE,
    STATE_OPERATIONAL,
    STATE_OUTAGE,
)

STATUS_URL = "https://status.playstation.com/data/statuses/region"
RETRIES = 3
TIMEOUT = aiohttp.ClientTimeout(total=30)
HEADERS = {"User-Agent": "HomeAssistant-PsnStatus", "Accept": "application/json"}

_STATES = {
    "outage": STATE_OUTAGE,
    "degraded": STATE_DEGRADED,
    "maintenance": STATE_MAINTENANCE,
}
# Maintenance that is announced: the page shows it as a reminder, not as a state.
_ANNOUNCED = "tbone.preMaintenance"

# A text from the service longer than this is cut.
_MAX_TEXT = 500
_TAG = re.compile(r"</?[a-zA-Z][^<>]*>")


class PsnStatusError(Exception):
    """The service could not be read."""


@dataclass(frozen=True, kw_only=True)
class Incident:
    """Something Sony reports, with the features of the service it is about."""

    id: str
    # None for a kind this version does not know.
    state: str | None
    since: str | None = None
    estimated_end: str | None = None
    message: str | None = None
    devices: tuple[str, ...] = ()
    features: tuple[str, ...] = ()


@dataclass(frozen=True, kw_only=True)
class Feature:
    """One thing a service does, such as signing in."""

    name: str
    state: str | None


@dataclass(frozen=True, kw_only=True)
class Service:
    """A service, as bad as the worst of its incidents; None when Sony gives no status."""

    key: str
    state: str | None
    features: tuple[Feature, ...] = ()
    incidents: tuple[Incident, ...] = ()

    @property
    def is_affected(self) -> bool:
        """Whether there is an outage or maintenance."""
        return self.state not in (None, STATE_OPERATIONAL)

    @property
    def affected(self) -> list[Feature]:
        """The features that do not work as they should."""
        return [f for f in self.features if f.state not in (None, STATE_OPERATIONAL)]

    @property
    def main_incident(self) -> Incident | None:
        """The worst incident, the first one of several."""
        known = [i for i in self.incidents if i.state is not None]
        return max(known, key=lambda i: _ORDER.index(i.state), default=None)

    @property
    def since(self) -> str | None:
        """When the first of the incidents began."""
        return min((i.since for i in self.incidents if i.since), default=None)


@dataclass(frozen=True, kw_only=True)
class Notice:
    """What Sony reports about the network apart from the state of the services."""

    id: str
    # Maintenance that is announced, or anything else, such as trouble at internet providers.
    is_maintenance: bool
    start: str | None = None
    end: str | None = None
    message: str | None = None
    devices: tuple[str, ...] = ()
    # The services it is about; empty when Sony names none.
    services: tuple[str, ...] = ()


@dataclass(frozen=True, kw_only=True)
class NetworkStatus:
    """The answer of the service for one country."""

    updated: str | None = None
    services: dict[str, Service] = field(default_factory=dict)
    notices: tuple[Notice, ...] = ()
    # Services and kinds of reports this version does not know, for the log and the diagnostics.
    unknown: tuple[str, ...] = ()


class Answer(NamedTuple):
    """A document with the time of its last change."""

    data: Any
    modified: str | None


def _pick(names: dict[str, Any], language: str) -> Any:
    """The entry for a language; the service has only full locales, such as de-DE."""
    tag = language.lower()
    base = {"nb": "no", "nn": "no"}.get(tag.split("-")[0], tag.split("-")[0])
    found = {locale.lower(): value for locale, value in names.items()}
    if tag in found:
        return found[tag]
    for prefix in (tag, base):
        for locale, value in found.items():
            if locale.startswith(f"{prefix}-"):
                return value
    return None


def _dicts(value: Any) -> Iterator[dict[str, Any]]:
    """The objects of a list; anything else is skipped."""
    if isinstance(value, list):
        yield from (item for item in value if isinstance(item, dict))


def _text(value: Any) -> str | None:
    """A text of the service without tags, or None when it is empty or something else."""
    if not isinstance(value, str):
        return None
    if not (text := " ".join(_TAG.sub(" ", html.unescape(value)).split())):
        return None
    return text if len(text) <= _MAX_TEXT else f"{text[: _MAX_TEXT - 1]}…"


def _texts(value: Any) -> dict[str, str]:
    """Texts by locale."""
    if not isinstance(value, dict):
        return {}
    return {str(key): text for key, raw in value.items() if (text := _text(raw))}


def _time(value: Any) -> str | None:
    """A time as UTC in one form, so that times compare as text; None when it is none."""
    if not isinstance(value, str):
        return None
    try:
        moment = datetime.fromisoformat(value.strip())
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    try:
        return moment.astimezone(UTC).replace(microsecond=0).isoformat()
    except OverflowError:
        return None


def _local(value: str | None) -> str:
    """A time for a text, in the time zone of Home Assistant."""
    moment = dt_util.parse_datetime(value) if value else None
    return dt_util.as_local(moment).strftime("%Y-%m-%d %H:%M") if moment else "?"


def _message(raw: dict[str, Any], language: str, start: str | None, end: str | None) -> str | None:
    """The text of a report. Without one in the language or English, the country's own."""
    message = raw.get("message")
    texts = _texts(message.get("messages")) if isinstance(message, dict) else {}
    text = _pick(texts, language) or _pick(texts, "en") or next(iter(texts.values()), None)
    if text is None:
        return None
    text = text.replace("##datetime-startDate##", _local(start))
    return text.replace("##datetime-endDate##", _local(end))


def _device(raw: dict[str, Any], language: str) -> str | None:
    """The name of a device; "Web" and "Other" have translations."""
    names = {
        str(item.get("locale")): name
        for item in _dicts(raw.get("deviceLocalized"))
        if (name := _text(item.get("deviceLongName")))
    }
    return _pick(names, language) or _text(raw.get("deviceName"))


def _is_announced(raw: dict[str, Any]) -> bool:
    message = raw.get("message")
    return isinstance(message, dict) and message.get("messageKey") == _ANNOUNCED


def _report_id(raw: dict[str, Any]) -> str:
    """The id of a report. The same report stands at the country, the service and the feature."""
    if isinstance(number := raw.get("statusId"), str | int) and number:
        return str(number)
    message = raw.get("message")
    key = message.get("messageKey") if isinstance(message, dict) else None
    return json.dumps([raw.get("statusType"), raw.get("startDate"), key], default=str)


def _details(raw: dict[str, Any], language: str) -> tuple[str | None, str | None, Any, Any]:
    """Begin, end, message and devices of a report."""
    start, end = _time(raw.get("startDate")), _time(raw.get("endDate"))
    devices = (_device(item, language) for item in _dicts(raw.get("devices")))
    return start, end, _message(raw, language, start, end), tuple(d for d in devices if d)


def _incident(raw: dict[str, Any], language: str) -> Incident:
    since, end, message, devices = _details(raw, language)
    return Incident(
        id=_report_id(raw),
        state=_STATES.get(str(raw.get("statusType")).strip().lower()),
        since=since,
        estimated_end=end,
        message=message,
        devices=devices,
    )


def _feature_name(raw: dict[str, Any], language: str) -> str | None:
    """Sony's name in the language, ours when the country does not speak it, else English."""
    names, own = _texts(raw.get("i18n")), _text(raw.get("resourceName"))
    table = FEATURE_NAMES.get(language.lower().split("-")[0], {})
    return _pick(names, language) or table.get(own or "") or _pick(names, "en") or own


def _state(reports: Any, incidents: list[Incident]) -> str | None:
    """The state behind a list of reports: an empty list is good news, a missing one is none."""
    if incidents:
        return worst([incident.state for incident in incidents])
    return STATE_OPERATIONAL if isinstance(reports, list) else None


def _service(key: str, raw: dict[str, Any], language: str) -> Service:
    """A service, as bad as what is reported about it and its features."""

    def read(owner: dict[str, Any]) -> list[Incident]:
        rows = _dicts(owner.get("status"))
        return [_incident(row, language) for row in rows if not _is_announced(row)]

    found = {incident.id: incident for incident in read(raw)}
    affected: dict[str, list[str]] = {}
    features: list[Feature] = []
    for item in _dicts(raw.get("resources")):
        if (name := _feature_name(item, language)) is None:
            continue
        incidents = read(item)
        features.append(Feature(name=name, state=_state(item.get("status"), incidents)))
        for incident in incidents:
            found.setdefault(incident.id, incident)
            affected.setdefault(incident.id, []).append(name)
    incidents = [replace(i, features=tuple(affected.get(i.id, ()))) for i in found.values()]
    return Service(
        key=key,
        state=_state(raw.get("status"), incidents),
        features=tuple(features),
        incidents=tuple(incidents),
    )


def _notices(country: dict[str, Any], language: str) -> tuple[Notice, ...]:
    """What is reported for the country and is not the state of a service."""
    of_services: set[str] = set()
    rows: dict[str, dict[str, Any]] = {}
    about: dict[str, list[str]] = {}
    for raw in _dicts(country.get("services")):
        key = SERVICES.get(str(raw.get("serviceId")))
        for owner in (raw, *_dicts(raw.get("resources"))):
            for report in _dicts(owner.get("status")):
                number = _report_id(report)
                if not _is_announced(report):
                    of_services.add(number)
                    continue
                rows.setdefault(number, report)
                if key and key not in about.setdefault(number, []):
                    about[number].append(key)
    for report in _dicts(country.get("status")):
        number = _report_id(report)
        if _is_announced(report) or number not in of_services:
            rows.setdefault(number, report)
    notices = []
    for number, report in rows.items():
        start, end, message, devices = _details(report, language)
        notices.append(
            Notice(
                id=number,
                is_maintenance=_is_announced(report),
                start=start,
                end=end,
                message=message,
                devices=devices,
                services=tuple(about.get(number, ())),
            )
        )
    return tuple(notices)


# From good to bad. A problem counts as more than maintenance, which is planned.
_ORDER = (STATE_OPERATIONAL, STATE_MAINTENANCE, STATE_DEGRADED, STATE_OUTAGE)


def worst(states: list[str | None]) -> str | None:
    """The worst of some states; None when none is known."""
    known = [state for state in states if state is not None]
    return max(known, key=_ORDER.index) if known else None


def parse_status(
    data: Any, country: str, language: str | None, updated: str | None = None
) -> NetworkStatus:
    """Read the answer for a country. One without any known service is an error, not good news."""
    language = (language or "en").replace("_", "-")
    if not isinstance(data, dict):
        raise PsnStatusError("Unexpected response")
    row = next((c for c in _dicts(data.get("countries")) if c.get("countryCode") == country), None)
    if row is None:
        raise PsnStatusError("Unexpected response: the country is missing")
    services: dict[str, Service] = {}
    unknown: list[str] = []
    for raw in _dicts(row.get("services")):
        number = _text(raw.get("serviceId"))
        key = SERVICES.get(number or "")
        if key is None:
            unknown.append(f"service {number}")
            continue
        services[key] = _service(key, raw, language)
        if any(incident.state is None for incident in services[key].incidents):
            unknown.append(f"a kind of report about {number}")
    if not any(service.state for service in services.values()):
        raise PsnStatusError("Unexpected response: no service with a status")
    return NetworkStatus(
        updated=updated,
        # In the order of const.SERVICES, whatever the answer's is.
        services={key: services[key] for key in SERVICES.values() if key in services},
        notices=_notices(row, language),
        unknown=tuple(unknown),
    )


class PsnStatusClient:
    """Reads the PlayStation Network status for one country.

    Takes Home Assistant's aiohttp session (async_get_clientsession). It tries IPv6 and IPv4
    side by side, so a host with a dead IPv6 route does not wait minutes for a timeout, as
    libraries built on requests do.
    """

    def __init__(self, session: aiohttp.ClientSession, country: str, language: str | None) -> None:
        """Create a client."""
        self._session = session
        self._country = country
        self._language = language
        self._url = f"{STATUS_URL}/{COUNTRIES.get(country, 'SCEA')}.json"
        self._last: NetworkStatus | None = None

    async def _request(self, url: str, since: str | None) -> Answer | None:
        """Ask the service, with a few retries when it is busy or unreachable.

        None when the document has not changed since the given time: it has up to 240 KB and
        changes only when Sony reports something.
        """
        headers = {**HEADERS, "If-Modified-Since": since} if since else HEADERS
        last_error: Exception | None = None
        for attempt in range(RETRIES):
            try:
                async with self._session.get(url, timeout=TIMEOUT, headers=headers) as response:
                    if since and response.status == 304:
                        return None
                    if response.status >= 500 or response.status == 429:
                        last_error = PsnStatusError(f"{url} returned {response.status}")
                    else:
                        response.raise_for_status()
                        data = await response.json(content_type=None)
                        return Answer(data, response.headers.get("Last-Modified"))
            except aiohttp.ClientResponseError as err:
                # Its text names the address, after a redirect a different one.
                last_error = PsnStatusError(f"{url} returned {err.status}")
            except (TimeoutError, aiohttp.ClientError, ValueError) as err:
                last_error = err
            if attempt < RETRIES - 1:
                await asyncio.sleep(2**attempt)
        # Without the region at its end: the text is in the diagnostics.
        text = str(last_error).replace(url, STATUS_URL)
        raise PsnStatusError(text or type(last_error).__name__) from last_error

    async def async_get_status(self) -> NetworkStatus:
        """The status of all services."""
        last = self._last
        answer = await self._request(self._url, last.updated if last else None)
        if answer is not None:
            last = parse_status(answer.data, self._country, self._language, answer.modified)
        assert last is not None
        self._last = last
        return last
