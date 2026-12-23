# PSN Status for Home Assistant

**English** · [Deutsch](https://github.com/DarthSonic/ha-psn-status/blob/main/README.de.md) · [Français](https://github.com/DarthSonic/ha-psn-status/blob/main/README.fr.md) · [Español](https://github.com/DarthSonic/ha-psn-status/blob/main/README.es.md) · [Italiano](https://github.com/DarthSonic/ha-psn-status/blob/main/README.it.md)

Shows whether the PlayStation Network is up in Home Assistant: Sony's own status of every PSN service, with a dashboard and a blueprint that reports outages and when they are over

<!-- ha-marketplace:exclude-start -->
[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-psn-status&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Open your Home Assistant instance and start setting up PSN Status.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=psn_status)

> [!TIP]
> **Free and open source.** If the integration is useful to you, you can support its development, on GitHub or, without an account, on Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-psn-status/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **What it does.** One line per feature, starting with the benefit for the user.

Requires Home Assistant 2026.11 or later.

## Installation

**Marketplace:** use the first button above, or open *Settings → Marketplace* and add
`https://github.com/DarthSonic/ha-psn-status` as a custom repository of the type *Integration*. The Marketplace asks you to
connect a GitHub account first. Then install *PSN Status* and restart Home Assistant.

**Manual:** copy `custom_components/psn_status` into the `custom_components` folder of your
configuration and restart Home Assistant.

## Setup

Use the second button above, or open *Settings → Devices & services → Add integration* and pick
*PSN Status*. The options of the entry set how often it updates.

## Entities

| Entity | Shows |
| --- | --- |
| *Count* | The number of items, with the items as an attribute for dashboard cards |

## Support

Found a bug or have an idea? [Open an issue](https://github.com/DarthSonic/ha-psn-status/issues) and, for a bug, attach the
diagnostics (*Settings → Devices & services → PSN Status → ⋮ → Download diagnostics*).

If the integration is useful to you, you can support its development through
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) or, without a GitHub account,
on [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Development

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

On Linux run `pytest`. `sideload.ps1` copies the integration to a Home Assistant over SSH for a
test before a release. This README comes in several languages; a change goes into all of them, and `tests/test_repo_consistency.py` fails while one lacks a section, link, picture, table or code block of the others.

## License

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->
