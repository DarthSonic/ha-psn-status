"""Capture a small, trimmed answer of the PlayStation Network status as a test fixture.

Run it when Sony changes the answer, then re-run the tests:

    .venv/Scripts/python.exe -I scripts/capture_fixtures.py tests/fixtures

It keeps three countries: Germany has every service, Italy has no PlayStation Direct, and Russia
had an outage of the PlayStation Store on 23 December 2026, the only real one in the tests. A
second argument names a saved answer to trim instead of a new one.
"""

from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path
from typing import Any

URL = "https://status.playstation.com/data/statuses/region/SCEE.json"
COUNTRIES = ("DE", "IT", "RU")


def main(out: Path, saved: Path | None) -> None:
    if saved:
        text = saved.read_text("utf-8")
    else:
        request = urllib.request.Request(
            URL, headers={"User-Agent": "HomeAssistant-PsnStatus", "Accept": "application/json"}
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            text = response.read().decode("utf-8-sig")
    data: dict[str, Any] = json.loads(text)
    data["countries"] = [c for c in data["countries"] if c["countryCode"] in COUNTRIES]
    # The region repeats what its countries report.
    data["status"] = []
    out.mkdir(parents=True, exist_ok=True)
    path = out / "status_scee.json"
    text = json.dumps(data, indent=1, ensure_ascii=False)
    path.write_text(text + "\n", "utf-8", newline="\n")
    print(path.name, path.stat().st_size)


if __name__ == "__main__":
    main(
        Path(sys.argv[1] if len(sys.argv) > 1 else "tests/fixtures"),
        Path(sys.argv[2]) if len(sys.argv) > 2 else None,
    )
