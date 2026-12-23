"""Client for PlayStation Network status."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

# The example endpoint of the template: replace it with the service's own.
STATUS_URL = "https://api.example.com/v1/status"
RETRIES = 3
TIMEOUT = aiohttp.ClientTimeout(total=30)
HEADERS = {"User-Agent": "HomeAssistant-PsnStatus", "Accept": "application/json"}


class PsnStatusError(Exception):
    """The service could not be read."""


class PsnStatusClient:
    """Reads PlayStation Network status.

    Takes Home Assistant's aiohttp session (async_get_clientsession). It tries IPv6 and IPv4
    side by side, so a host with a dead IPv6 route does not wait minutes for a timeout, as
    libraries built on requests do.
    """

    def __init__(self, session: aiohttp.ClientSession) -> None:
        """Create a client."""
        self._session = session

    async def _request(self, method: str, url: str, **kwargs: Any) -> Any:
        """Ask the service, with a few retries when it is busy or unreachable."""
        headers = dict(HEADERS)
        last_error: Exception | None = None
        for attempt in range(RETRIES):
            try:
                async with self._session.request(
                    method, url, timeout=TIMEOUT, headers=headers, **kwargs
                ) as response:
                    if response.status >= 500 or response.status == 429:
                        last_error = PsnStatusError(f"{url} returned {response.status}")
                    else:
                        response.raise_for_status()
                        return await response.json(content_type=None)
            except (TimeoutError, aiohttp.ClientError, ValueError) as err:
                last_error = err
            if attempt < RETRIES - 1:
                await asyncio.sleep(2**attempt)
        raise PsnStatusError(str(last_error)) from last_error

    async def async_get_status(self) -> dict[str, Any]:
        """The current values of the service."""
        data = await self._request("GET", STATUS_URL)
        if not isinstance(data, dict):
            raise PsnStatusError("Unexpected response")
        return data
