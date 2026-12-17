# Historique des versions

Le numéro de version est dans le fichier `VERSION`. Il est repris par la page (pied de page, rapports exportés) et par `tools/cast_delivery.py --version`.
Numérotation : `MAJEUR.MINEUR.CORRECTIF`. On augmente le mineur pour un ajout (technologies, fonctions) et le correctif pour une correction.

## 1.6.0 (17/12/2026)
- La ligne « Produit · Généré le · version » n'apparaît plus en tête du rapport affiché : la date de génération et la version sont dans le pied de page ; les exports gardent la ligne complète.
- La page générée s'appelle désormais `guide-livraison-cast.html` (au lieu de `index.html`).
- Cases liées : la technologie **SAP UI5 / Fiori** et l'option **SAPUI5** de Web se cochent et se décochent ensemble ; Web, si elle n'a été cochée que par ce lien, est retirée avec lui (page ; `--select` du CLI pour le cochage). Liens décrits par `linked` dans le catalogue.
- Produit unique **CAST Imaging (V3)** : suppression du choix CAST AIP (V2) (page) et de l'option `--product` (CLI). Les consignes 2022 ne sont reprises que pour les technologies qui n'ont qu'elles.
- Zone de saisie **Réponse aux questions**, juste après les questions générales du rapport ; la réponse est reprise sous ces questions dans les exports, `QUESTIONS.md` et la sélection enregistrée. Option `--answers` du CLI.

## 1.5.0 (17/12/2026)
- Couleurs reprises du *CAST Imaging Requirements Builder* (thèmes clair et sombre), aussi dans le PDF.
- **Questionnaire client** : questions générales et questions par technologie (outil de build, versions, base de données…), dans le rapport, les exports et `QUESTIONS.md`.
- **Notes** générales et par technologie, reprises dans le rapport et les exports.
- Vue **« Sélection uniquement »** : masque les technologies et options non cochées (utile pour les 224 options Java).
- Choix du produit **CAST Imaging (V3)** / **CAST AIP (V2)** : en V3, les consignes 2022 (AIP V2) sont masquées, sauf pour les technologies qui n'ont qu'elles (signalées comme telles).
- **Arborescence de livraison (ZIP)** : un dossier par technologie avec son README, plus `LIVRAISON.md` et `QUESTIONS.md`.
- **Enregistrer / ouvrir la sélection** (fichier JSON), réutilisable par le CLI.
- CLI : `--from`, `--product`, `--note`, `--tech-note`, formats `zip` et `questions` ; le CLI produit exactement le même Markdown et le même ZIP que la page.
- `tools/update_coverage.py` : compare les options avec la liste de couverture CAST (et les ajoute avec `--apply`).
- `tools/check_links.py` : vérifie tous les liens et ancres de la documentation CAST ; contrôle hebdomadaire par GitHub Actions.
- Tests (`tests/`) et intégration continue : intégrité du catalogue, CLI, PDF, outils, `index.html` à jour, test navigateur et parité page/CLI.

## 1.4.0 (17/12/2026)
- Champs **Client** et **Projet** en haut de page, repris dans le rapport, les exports et le nom des fichiers. Options `--client` et `--project` du CLI.
- **Date de génération** et **version de l'outil** en tête du rapport et des exports (Markdown, liste, PDF), et dans le pied de page. Option `--version` du CLI.

## 1.3.0 (17/12/2026)
- 48 technologies sans analyseur CAST dédié, en quatre groupes (langages ; progiciels et ERP ; mainframe, L4G et legacy ; data, BI et infrastructure), avec une consigne de livraison.
- Options mainframe IBM CLIST, FOCUS et NOMAD, reliées à leur extension CAST.

## 1.2.0 (17/12/2026)
- Les 542 technologies de la liste de couverture CAST Imaging V3, regroupées par typologie ; famille SAP (UI5 / Fiori, Hybris) ; versions couvertes.
- Bascule mode clair / mode sombre.
- Exports Markdown, liste et PDF, depuis la page et depuis le CLI (`tools/md2pdf.py`, sans dépendance).

## 1.1.0 (16/12/2026)
- Sélection par cases à cocher (technologies, route de build ou plateforme, options), à la place de la détection par mots-clés.
- Interface en français et en anglais.

## 1.0.0 (16/12/2026)
- Première version : technologies du client et liens vers la documentation de livraison CAST (packaging, guides par route, document de 2022 en complément).
