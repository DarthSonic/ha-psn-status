# PSN Status para Home Assistant

[English](https://github.com/DarthSonic/ha-psn-status/blob/main/README.md) · [Deutsch](https://github.com/DarthSonic/ha-psn-status/blob/main/README.de.md) · [Français](https://github.com/DarthSonic/ha-psn-status/blob/main/README.fr.md) · **Español** · [Italiano](https://github.com/DarthSonic/ha-psn-status/blob/main/README.it.md)

Shows whether the PlayStation Network is up in Home Assistant: Sony's own status of every PSN service, with a dashboard and a blueprint that reports outages and when they are over

<!-- ha-marketplace:exclude-start -->
[![Abre tu instancia de Home Assistant y este repositorio en el Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-psn-status&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Abre tu instancia de Home Assistant y configura PSN Status.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=psn_status)

> [!TIP]
> **Gratis y de código abierto.** Si la integración te resulta útil, puedes apoyar su desarrollo, en GitHub o, sin cuenta, en Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-psn-status/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Qué hace.** Una línea por función, empezando por lo que aporta al usuario.

Requiere Home Assistant 2026.11 o posterior.

## Instalación

**Marketplace:** usa el primer botón de arriba, o abre *Ajustes → Marketplace* y añade
`https://github.com/DarthSonic/ha-psn-status` como repositorio personalizado del tipo *Integración*. El Marketplace pide primero
conectar una cuenta de GitHub. Después instala *PSN Status* y reinicia Home Assistant.

**A mano:** copia `custom_components/psn_status` en la carpeta `custom_components` de tu
configuración y reinicia Home Assistant.

## Configuración

Usa el segundo botón de arriba, o abre *Ajustes → Dispositivos y servicios → Añadir integración* y
elige *PSN Status*. Las opciones de la entrada fijan cada cuánto se actualiza.

## Entidades

| Entidad | Muestra |
| --- | --- |
| *Número* | El número de elementos, con los elementos como atributo para tarjetas del panel |

## Ayuda

¿Has encontrado un error o tienes una idea? [Abre una issue](https://github.com/DarthSonic/ha-psn-status/issues) y, si es un
error, adjunta los diagnósticos (*Ajustes → Dispositivos y servicios → PSN Status → ⋮ →
Descargar diagnósticos*).

Si la integración te resulta útil, puedes apoyar su desarrollo a través de
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) o, sin cuenta de GitHub,
en [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Desarrollo

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

En Linux ejecuta `pytest`. `sideload.ps1` copia la integración por SSH a un Home Assistant para
probarla antes de una versión. Este README está en varios idiomas; un cambio va a todos, y
`tests/test_repo_consistency.py` falla mientras a uno le falte una sección, enlace, imagen, tabla o
bloque de código de los demás.

## Licencia

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->
