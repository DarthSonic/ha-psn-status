"""Constants of the PSN Status integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "psn_status"

CONF_COUNTRY: Final = "country"
CONF_SERVICES: Final = "services"
CONF_DASHBOARD: Final = "dashboard"
DEFAULT_DASHBOARD: Final = True

# Sony's status page reads the status again after the same time.
SCAN_INTERVAL: Final = timedelta(minutes=5)

# The regions of the status page, one document each, with their countries.
REGIONS: Final[dict[str, tuple[str, ...]]] = {
    "SCEA": (
        *("US", "CA", "MX", "CL", "AR", "BR", "PE", "CO", "PA", "CR", "EC", "GT", "SV", "PY"),
        *("HN", "NI", "UY", "BO"),
    ),
    "SCEE": (
        *("GB", "IE", "BE", "LU", "NL", "FR", "DE", "AT", "CH", "IT", "PT", "DK", "FI", "NO"),
        *("SE", "AU", "NZ", "ES", "RU", "AE", "ZA", "PL", "GR", "SA", "CZ", "TR", "IN", "HR"),
        *("SI", "KW", "IL", "UA", "BG", "HU", "QA", "RO", "BH", "LB", "OM", "MT", "CY", "SK"),
        "IS",
    ),
    "SCEJA": ("HK", "TW", "SG", "MY", "ID", "TH", "CN", "KR", "JP", "RS", "PH", "VN"),
}
COUNTRIES: Final[dict[str, str]] = {
    country: region for region, countries in REGIONS.items() for country in countries
}

# The services by Sony's id, in the order of the status page. The keys name the entities and
# stand in the options, the events and the blueprint. Not every country has video and direct.
SERVICES: Final[dict[str, str]] = {
    "Account_Management": "account",
    "Gaming_And_Social": "gaming",
    "PlayStation_Video": "video",
    "PlayStation_Store": "store",
    "PlayStation_Direct": "direct",
}
SERVICE_KEYS: Final[tuple[str, ...]] = tuple(SERVICES.values())

STATE_OPERATIONAL: Final = "operational"
STATE_DEGRADED: Final = "degraded"
STATE_OUTAGE: Final = "outage"
STATE_MAINTENANCE: Final = "maintenance"
STATES: Final = [STATE_OPERATIONAL, STATE_DEGRADED, STATE_OUTAGE, STATE_MAINTENANCE]
PROBLEM_STATES: Final = (STATE_DEGRADED, STATE_OUTAGE)

OVERALL_KEY: Final = "overall"
PROBLEM_KEY: Final = "problem"
REPORTS_KEY: Final = "reports"

# What the event entity reports.
EVENT_OUTAGE: Final = "outage"
EVENT_MAINTENANCE: Final = "maintenance"
EVENT_ANNOUNCED: Final = "announced"
EVENT_RESTORED: Final = "restored"
EVENT_TYPES: Final = [EVENT_OUTAGE, EVENT_MAINTENANCE, EVENT_ANNOUNCED, EVENT_RESTORED]

STORE_VERSION: Final = 1

NETWORK_NAME: Final = "PlayStation Network"

# Sony names the features only in the languages of the chosen country. These are Sony's own
# words from the countries that speak these languages, for a Home Assistant in one of them.
FEATURE_NAMES: Final[dict[str, dict[str, str]]] = {
    "de": {
        "Sign In": "Anmelden",
        "Create Account": "Konto erstellen",
        "Edit Account Details": "Kontodetails bearbeiten",
        "Challenges": "Herausforderungen",
        "Game Help": "Spielhilfe",
        "Game Streaming": "Spiele-Streaming",
        "Tournaments": "Turniere",
        "Trophies": "Trophäen",
        "Purchase": "Kaufen",
        "Download": "Herunterladen",
        "Browse": "Durchsuchen",
        "Search": "Suchen",
        "Redeem Voucher": "Gutscheine einlösen",
    },
    "fr": {
        "Sign In": "Connexion",
        "Create Account": "Créer un compte",
        "Edit Account Details": "Modifier les informations du compte",
        "Challenges": "Défis",
        "Game Help": "Aide au jeu",
        "Game Streaming": "Jeu en streaming",
        "Tournaments": "Tournois",
        "Trophies": "Trophées",
        "Purchase": "Acheter",
        "Download": "Télécharger",
        "Browse": "Parcourir",
        "Search": "Rechercher",
        "Redeem Voucher": "Utiliser les promotions",
    },
    "es": {
        "Sign In": "Iniciar sesión",
        "Create Account": "Crear cuenta",
        "Edit Account Details": "Editar información de la cuenta",
        "Challenges": "Desafíos",
        "Game Help": "Ayuda de juego",
        "Game Streaming": "Transmisión en streaming de juegos",
        "Tournaments": "Torneos",
        "Trophies": "Trofeos",
        "Purchase": "Comprar",
        "Download": "Descargar",
        "Browse": "Explorar",
        "Search": "Buscar",
        "Redeem Voucher": "Canjear cupones",
    },
    "it": {
        "Sign In": "Accedi",
        "Create Account": "Crea account",
        "Edit Account Details": "Modifica dettagli account",
        "Challenges": "Sfide",
        "Game Help": "Guida di gioco",
        "Game Streaming": "Streaming di giochi",
        "Tournaments": "Tornei",
        "Trophies": "Trofei",
        "Purchase": "Acquista",
        "Download": "Scarica",
        "Browse": "Sfoglia",
        "Search": "Cerca",
        "Redeem Voucher": "Riscatta codici promozionali",
    },
}

STRATEGY_URL: Final = "/psn_status_frontend"
STRATEGY_FILE: Final = "psn-status-strategy.js"
# The footer of the dashboard, a file of the template.
SUPPORT_FILE: Final = "support-footer.js"
STRATEGY_TYPE: Final = "custom:psn-status"
# The dashboard in the sidebar, at the address the dialog for a new one suggests, too.
DASHBOARD_PATH: Final = "psn-status"
DASHBOARD_TITLE: Final = "PSN Status"
DASHBOARD_ICON: Final = "mdi:lan-check"
