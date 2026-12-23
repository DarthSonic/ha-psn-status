# PSN Status pour Home Assistant

[English](https://github.com/DarthSonic/ha-psn-status/blob/main/README.md) · [Deutsch](https://github.com/DarthSonic/ha-psn-status/blob/main/README.de.md) · **Français** · [Español](https://github.com/DarthSonic/ha-psn-status/blob/main/README.es.md) · [Italiano](https://github.com/DarthSonic/ha-psn-status/blob/main/README.it.md)

Shows whether the PlayStation Network is up in Home Assistant: Sony's own status of every PSN service, with a dashboard and a blueprint that reports outages and when they are over

<!-- ha-marketplace:exclude-start -->
[![Ouvrez votre instance Home Assistant et ce dépôt dans le Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-psn-status&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Ouvrez votre instance Home Assistant et configurez PSN Status.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=psn_status)

> [!TIP]
> **Gratuit et open source.** Si l'intégration vous est utile, vous pouvez soutenir son développement, sur GitHub ou, sans compte, sur Ko-fi :
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-psn-status/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Ce qu'elle fait.** Une ligne par fonction, en commençant par ce qu'elle apporte.

Nécessite Home Assistant 2026.11 ou plus récent.

## Installation

**Marketplace :** utilisez le premier bouton ci-dessus, ou ouvrez *Paramètres → Marketplace* et
ajoutez `https://github.com/DarthSonic/ha-psn-status` comme dépôt personnalisé de type *Intégration*. Le Marketplace demande
d'abord de connecter un compte GitHub. Installez ensuite *PSN Status* et redémarrez
Home Assistant.

**À la main :** copiez `custom_components/psn_status` dans le dossier `custom_components` de votre
configuration et redémarrez Home Assistant.

## Configuration

Utilisez le deuxième bouton ci-dessus, ou ouvrez *Paramètres → Appareils et services → Ajouter une
intégration* et choisissez *PSN Status*. Les options de l'entrée règlent la fréquence des mises à jour.

## Entités

| Entité | Affiche |
| --- | --- |
| *Nombre* | Le nombre d'éléments, avec les éléments en attribut pour les cartes du tableau de bord |

## Aide

Un bug ou une idée ? [Ouvrez une issue](https://github.com/DarthSonic/ha-psn-status/issues) et, pour un bug, joignez les
diagnostics (*Paramètres → Appareils et services → PSN Status → ⋮ → Télécharger les
diagnostics*).

Si l'intégration vous est utile, vous pouvez soutenir son développement via
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) ou, sans compte GitHub,
sur [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Développement

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

Sous Linux, lancez `pytest`. `sideload.ps1` copie l'intégration par SSH sur un Home Assistant pour
un test avant une version. Ce README existe en plusieurs langues ; une modification va dans toutes,
et `tests/test_repo_consistency.py` échoue tant qu'il manque à l'une une section, un lien, une
image, un tableau ou un bloc de code des autres.

## Licence

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->
