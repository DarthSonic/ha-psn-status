# PSN Status for Home Assistant

**English** · [Deutsch](https://github.com/DarthSonic/ha-psn-status/blob/main/README.de.md) · [Français](https://github.com/DarthSonic/ha-psn-status/blob/main/README.fr.md) · [Español](https://github.com/DarthSonic/ha-psn-status/blob/main/README.es.md) · [Italiano](https://github.com/DarthSonic/ha-psn-status/blob/main/README.it.md)

Is it your console, or is the PlayStation Network down? Home Assistant shows what Sony reports for each
service, from sign-in to the store, and tells you when something breaks and when it works again.

<!-- ha-marketplace:exclude-start -->
[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-psn-status&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Open your Home Assistant instance and start setting up PSN Status.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=psn_status)
[![Open your Home Assistant instance and import the notification blueprint.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-psn-status%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fpsn_status%2Fpsn_status_reports.yaml)

![The dashboard during an example outage: what is affected, since when, on which devices, and below it all five services with their status](https://raw.githubusercontent.com/DarthSonic/ha-psn-status/main/docs/images/dashboard.jpg)

> [!TIP]
> **Free and open source.** If the integration is useful to you, you can support its development, on GitHub or, without an account, on Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-psn-status/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **No account, no API key, one click.** The integration reads the same data as [Sony's status page](https://status.playstation.com).
- **A sensor for each service.** Account management, gaming and social, PlayStation Video, Store and Direct: up to five services, depending on the country, with the affected features as an attribute. Choose the ones you care about.
- **Know when it is over.** A blueprint reports outages and when the service works again, with how long it took. Maintenance too, if you like, also when Sony announces it.
- **Notifications anywhere.** Phones, notify entities, TVs, Alexa, text-to-speech, a persistent notification or your own actions.
- **No false alarms.** If Sony's status service does not answer, that is neither an outage nor the end of one. A restart of Home Assistant repeats nothing.
- **Dashboard included.** It is in the sidebar right after the setup.
- **In five languages.** English, German, French, Spanish and Italian. Corrections are welcome in an [issue](https://github.com/DarthSonic/ha-psn-status/issues).

Requires Home Assistant 2026.11 or later.

**Is the Xbox network down?** [Xbox Status for Home Assistant](https://github.com/DarthSonic/ha-xbox-status) shows the status of every Xbox service and reports outages.

**Which games are new?** [Xbox Game Pass for Home Assistant](https://github.com/DarthSonic/ha-game-pass) and [PlayStation Plus for Home Assistant](https://github.com/DarthSonic/ha-playstation-plus) show new, announced and removed games.

## Installation

**Marketplace:** use the first button above, or open *Settings → Marketplace* and add
`https://github.com/DarthSonic/ha-psn-status` as a custom repository of the type *Integration*. The Marketplace asks you to
connect a GitHub account first. Then install *PSN Status* and restart Home Assistant.

**Manual:** copy `custom_components/psn_status` into the `custom_components` folder of your
configuration and restart Home Assistant.

## Setup

*Settings → Devices & services → Add integration → PSN Status*, or the second button above. It takes the
country of Home Assistant and asks for one only if none is set or Sony has no status for it. *Configure* on the integration's page changes these:

| Option | Default | What it does |
| --- | --- | --- |
| Country | that of Home Assistant | Sony reports the status for each country. Choose the one of your PlayStation account. |
| Services | all | These get a sensor and count for the overall status, the outage sensor and the reports. |
| Dashboard in the sidebar | on | Shows the ready-made dashboard. |

## Entities

| Entity | Shows |
| --- | --- |
| *Overall status* | The worst status of your services; `affected_services` names the affected ones, `notices` has announced maintenance and other notices |
| *Outage* (binary sensor) | On while Sony reports an outage of one of your services, but not for maintenance |
| *Account management*, *PlayStation Store* and up to three more | The status of the service, with `affected_features`, `incidents` and `features` |
| *Reports (event)* | Fires `outage`, `maintenance`, `announced` or `restored`, with the services in `names` and `services` |

The status is one of these:

| Status | Meaning |
| --- | --- |
| `operational` | Up and running |
| `degraded` | Works with limits |
| `outage` | An outage |
| `maintenance` | Maintenance that is under way |

`incidents`, `features` and `notices` are not written to the recorder database.

## Good to know

- **It shows what Sony reports.** An outage appears once Sony puts it on its status page. That can be later than you notice it, and Sony does not list every short outage. Problems of your own connection are not in it.
- **Online multiplayer has no status of its own.** Sony does not list it. Signing in belongs to account management; challenges, tournaments and game streaming belong to gaming and social.
- **Checked every five minutes,** as often as the status page itself.
- **What is already broken is not reported.** An outage that is there when you set the integration up shows in the sensors and the dashboard, but only its end sends a message.
- **The language of the texts.** The features are named in the language of Home Assistant if it is one of the five. Sony writes its messages only in the languages of your country.
- **The interface is not documented.** Sony can change it at any time. The entities are then unavailable, and the log says what failed, until an update of the integration.
- **What leaves your network:** a request to `status.playstation.com` for the part of the world your country is in, nothing else about you.

## Notifications

Import the blueprint with the third button above, or under *Settings → Automations & scenes → Blueprints*
with this address:

```
https://github.com/DarthSonic/ha-psn-status/blob/main/blueprints/automation/psn_status/psn_status_reports.yaml
```

Then create an automation from it, choose the services, what to report and any mix of targets, and pick the
language of the messages. *Run* in the automation editor sends a test message.

Without the blueprint, trigger on the event entity yourself:

```yaml
triggers:
  - trigger: event.received
    target:
      entity_id: event.psn_status_reports
    options:
      event_type: [outage, restored]
actions:
  - action: notify.notify
    data:
      title: "PSN: {{ trigger.to_state.attributes.event_type }}"
      message: "{{ trigger.to_state.attributes.names | join(', ') }}"
```

## Dashboard

*PSN Status* appears in the sidebar as soon as the integration is set up. At the top is what Sony reports
right now: the affected features, since when, until when it may last, and the devices. Below are your services;
a click opens the list of their features.

If it says *Timeout waiting for strategy element* instead, the page was already open when the integration was
set up, or it loaded while Home Assistant was still starting. Reload it once; close and reopen the app.

![On a phone: everything up and running, and an example outage with the features of a service](https://raw.githubusercontent.com/DarthSonic/ha-psn-status/main/docs/images/phone.jpg)

The footer has two small links to support the project. Its *x* hides it for 30 days.

This dashboard cannot be edited. For one of your own, turn off *Dashboard in the sidebar* in the options, then
choose *Settings → Dashboards → Add dashboard → PSN Status* (under *Community dashboards*). You adjust it in
its raw configuration: `title` changes the title, and `sponsor: false` leaves the footer out:

```yaml
strategy:
  type: custom:psn-status
  sponsor: false
```

The overview and the services (`custom:psn-status-services`) are also cards of their own for any dashboard:

```yaml
type: custom:psn-status-overview
```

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
