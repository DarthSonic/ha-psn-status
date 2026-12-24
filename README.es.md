# PSN Status para Home Assistant

[English](https://github.com/DarthSonic/ha-psn-status/blob/main/README.md) · [Deutsch](https://github.com/DarthSonic/ha-psn-status/blob/main/README.de.md) · [Français](https://github.com/DarthSonic/ha-psn-status/blob/main/README.fr.md) · **Español** · [Italiano](https://github.com/DarthSonic/ha-psn-status/blob/main/README.it.md)

¿Es tu consola o se ha caído la PlayStation Network? Home Assistant muestra lo que Sony informa de cada servicio,
desde el inicio de sesión hasta la Store, y te avisa cuando algo falla y cuando vuelve a funcionar.

<!-- ha-marketplace:exclude-start -->
[![Abre tu instancia de Home Assistant y este repositorio en el Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-psn-status&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Abre tu instancia de Home Assistant y configura PSN Status.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=psn_status)
[![Abre tu instancia de Home Assistant e importa el blueprint de notificaciones.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-psn-status%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fpsn_status%2Fpsn_status_reports.yaml)

![El panel durante una interrupción de ejemplo: qué está afectado, desde cuándo y en qué dispositivos, y debajo los cinco servicios con su estado](https://raw.githubusercontent.com/DarthSonic/ha-psn-status/main/docs/images/dashboard.jpg)

> [!TIP]
> **Gratis y de código abierto.** Si la integración te resulta útil, puedes apoyar su desarrollo, en GitHub o, sin cuenta, en Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-psn-status/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Sin cuenta, sin clave de API, con un clic.** La integración lee los mismos datos que la [página de estado de Sony](https://status.playstation.com).
- **Un sensor por servicio.** Gestión de cuentas, juegos y redes sociales, PlayStation Video, Store y Direct: hasta cinco servicios según el país, con las funciones afectadas como atributo. Elige los que te interesan.
- **Saber cuándo se ha acabado.** Un blueprint avisa de las interrupciones y de cuándo vuelve el servicio, con lo que ha durado. También del mantenimiento, si quieres, ya cuando Sony lo anuncia.
- **Notificaciones donde quieras.** Móviles, entidades de notificación, televisores, Alexa, texto a voz, una notificación persistente o tus propias acciones.
- **Sin falsas alarmas.** Si el servicio de estado de Sony no responde, no es una interrupción ni el final de una. Un reinicio de Home Assistant no repite nada.
- **Panel incluido.** Está en la barra lateral nada más configurar la integración.
- **En cinco idiomas.** Español, inglés, alemán, francés e italiano. Las correcciones son bienvenidas en una [issue](https://github.com/DarthSonic/ha-psn-status/issues).

Requiere Home Assistant 2026.11 o posterior.

**¿Está caída la red de Xbox?** [Xbox Status para Home Assistant](https://github.com/DarthSonic/ha-xbox-status) muestra el estado de todos los servicios de Xbox y avisa de las interrupciones.

**¿Qué juegos son nuevos?** [Xbox Game Pass para Home Assistant](https://github.com/DarthSonic/ha-game-pass) y [PlayStation Plus para Home Assistant](https://github.com/DarthSonic/ha-playstation-plus) muestran los juegos nuevos, anunciados y retirados.

## Instalación

**Marketplace:** usa el primer botón de arriba, o abre *Ajustes → Marketplace* y añade
`https://github.com/DarthSonic/ha-psn-status` como repositorio personalizado del tipo *Integración*. El Marketplace pide primero
conectar una cuenta de GitHub. Después instala *PSN Status* y reinicia Home Assistant.

**A mano:** copia `custom_components/psn_status` en la carpeta `custom_components` de tu
configuración y reinicia Home Assistant.

## Configuración

*Ajustes → Dispositivos y servicios → Añadir integración → PSN Status*, o el segundo botón de arriba. Toma el país
de Home Assistant y solo lo pregunta si no hay ninguno configurado o Sony no lo incluye. *Configurar* en la página de la integración cambia estos valores:

| Opción | Valor inicial | Qué hace |
| --- | --- | --- |
| País | el de Home Assistant | Sony indica el estado de cada país. Elige el de tu cuenta de PlayStation. |
| Servicios | todos | Tienen un sensor y cuentan para el estado general, el sensor de interrupción y los avisos. |
| Panel en la barra lateral | activado | Muestra el panel listo para usar. |

## Entidades

| Entidad | Muestra |
| --- | --- |
| *Estado general* | El peor estado de tus servicios; `affected_services` nombra los afectados, `notices` el mantenimiento anunciado y otras notas |
| *Interrupción* (sensor binario) | Activado mientras Sony informa de una interrupción de uno de tus servicios, pero no por mantenimiento |
| *Gestión de cuentas*, *PlayStation Store* y hasta tres más | El estado del servicio, con `affected_features`, `incidents` y `features` |
| *Avisos (evento)* | Emite `outage`, `maintenance`, `announced` o `restored`, con los servicios en `names` y `services` |

El estado es uno de estos:

| Estado | Significado |
| --- | --- |
| `operational` | Operativo |
| `degraded` | Funciona con limitaciones |
| `outage` | Interrupción |
| `maintenance` | Mantenimiento en curso |

`incidents`, `features` y `notices` no se guardan en la base de datos del recorder.

## Conviene saber

- **Muestra lo que informa Sony.** Una interrupción aparece cuando Sony la publica en su página de estado. Puede ser más tarde de lo que tú la notas, y Sony no publica todas las interrupciones breves. Los problemas de tu propia conexión no están ahí.
- **El multijugador en línea no tiene estado propio.** Sony no lo incluye. El inicio de sesión pertenece a la gestión de cuentas; los desafíos, los torneos y el juego en streaming pertenecen a juegos y redes sociales.
- **Se comprueba cada cinco minutos,** tan a menudo como la propia página de estado.
- **De lo que ya falla no se avisa.** Una interrupción que ya existe al configurar la integración aparece en los sensores y en el panel, pero solo su final envía un mensaje.
- **El idioma de los textos.** Las funciones se nombran en el idioma de Home Assistant si es uno de los cinco. Sony escribe sus mensajes solo en los idiomas de tu país.
- **La interfaz no está documentada.** Sony puede cambiarla en cualquier momento. Las entidades dejan entonces de estar disponibles y el registro indica el fallo, hasta una actualización de la integración.
- **Lo que sale de tu red:** una petición a `status.playstation.com` para la parte del mundo en la que está tu país, nada más sobre ti.

## Notificaciones

Importa el blueprint con el tercer botón de arriba, o en *Ajustes → Automatizaciones y escenas → Blueprints* con
esta dirección:

```
https://github.com/DarthSonic/ha-psn-status/blob/main/blueprints/automation/psn_status/psn_status_reports.yaml
```

Crea una automatización a partir de él, elige los servicios, de qué avisar y los destinos que quieras, y el idioma de
los mensajes. *Ejecutar* en el editor de automatizaciones envía un mensaje de prueba.

Sin el blueprint, usa tú mismo la entidad de evento como disparador. Su identificador sigue el idioma que tenía
Home Assistant al configurarla, así que en español es `event.psn_status_avisos`:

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

## Panel

*PSN Status* aparece en la barra lateral en cuanto configuras la integración. Arriba está lo que Sony informa
ahora mismo: las funciones afectadas, desde cuándo, hasta cuándo puede durar y los dispositivos. Debajo están tus
servicios; un clic abre la lista de sus funciones.

Si en su lugar aparece *Timeout waiting for strategy element*, la página ya estaba abierta al configurar la
integración, o se cargó mientras Home Assistant arrancaba. Recárgala una vez; cierra la app y vuelve a abrirla.

![En un móvil: todo operativo, y una interrupción de ejemplo con las funciones de un servicio](https://raw.githubusercontent.com/DarthSonic/ha-psn-status/main/docs/images/phone.jpg)

El pie tiene dos pequeños enlaces para apoyar el proyecto. Su *x* lo oculta durante 30 días.

Este panel no se puede editar. Para tener uno propio, desactiva *Panel en la barra lateral* en las opciones y elige
*Ajustes → Paneles → Añadir panel → PSN Status* (en *Paneles de control de la comunidad*). Ese se ajusta en su
configuración en bruto: `title` cambia el título y `sponsor: false` quita el pie:

```yaml
strategy:
  type: custom:psn-status
  sponsor: false
```

El resumen y los servicios (`custom:psn-status-services`) también existen como tarjetas para cualquier panel:

```yaml
type: custom:psn-status-overview
```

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
