"""Constants of the PSN Status integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "psn_status"

CONF_SCAN_INTERVAL: Final = "scan_interval"

# Minutes between two updates; the options flow allows the range below.
DEFAULT_SCAN_INTERVAL: Final = 30
MIN_SCAN_INTERVAL: Final = 5
MAX_SCAN_INTERVAL: Final = 360
