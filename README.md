# Guide de livraison CAST / CAST delivery guide

Outil qui aide à préparer la livraison du code source d'une application pour CAST Imaging.
Le catalogue reprend la liste officielle des technologies couvertes par CAST Imaging V3 (542 frameworks, bibliothèques, SGBD et services, chacun relié à son extension), plus les technologies V2 (PowerBuilder, VB6, Siebel, TIBCO…).
On **coche les technologies** de l'application, on choisit pour chacune la **route de build ou la plateforme** (Maven, Gradle, z/OS, Micro Focus, IBM i…) et les **options** utilisées (CICS, IMS, Db2, frameworks…). L'outil liste alors :

1. **ce qu'il faut livrer** (résumé de la page CAST *Step 1 - Package the source code*, complété par l'ancien document *Source Code Delivery Instructions* de 2022) ;
2. le **guide de livraison** de la route choisie, avec un lien direct vers chaque section utile selon les options cochées ;
3. la **documentation CAST** : prepare / requirements, configuration d'analyse, technologies couvertes, extensions des frameworks cochés ;
4. les technologies **sans analyseur dédié**, à valider avec CAST.

Interface et contenu en **français et en anglais** ; **bascule mode clair / mode sombre** (suit le réglage du système tant qu'on n'a pas basculé).

Sources : <https://doc.castsoftware.com/imaging/onboard/packaging-instructions/>, <https://doc.castsoftware.com/technologies/> et, en complément, <https://doc.castsoftware.com/export-v2/fbp/source-code-delivery-instructions/> (v2-7, 2022 ; la page de packaging actuelle prévaut en cas de contradiction).

## Page web (`guide-livraison-cast.html`)

Ouvrir `guide-livraison-cast.html` dans un navigateur (aucun serveur ni installation).

- Cocher les technologies ; pour chacune, choisir la route / plateforme et cocher les options. Les options principales sont visibles directement, les autres sous « Toutes les technologies couvertes par CAST », avec un filtre.
- **Sans analyseur dédié (à valider avec CAST)** : près de 50 technologies sans analyseur CAST, rangées en quatre groupes (langages ; progiciels et ERP ; mainframe, L4G et legacy ; data, BI et infrastructure). Le rapport rappelle pour elles la consigne de livraison et la validation à faire avec CAST.
- La recherche du haut trouve aussi les frameworks (ex. « Blazor » affiche .NET).
- **Date et version** : chaque rapport indique sa date de génération et la version de l'outil (fichier `VERSION`, historique dans `CHANGELOG.md`).
- **Client / Projet** (en haut de page) : repris en tête du rapport, dans les exports (Markdown, liste, PDF et son pied de page) et dans le nom des fichiers exportés.
- **Produit** : CAST Imaging (V3) uniquement. Les consignes du document 2022 (AIP V2) ne sont reprises que pour les technologies qui n'ont qu'elles (PowerBuilder, VB6, Flex…), signalées comme telles.
- **Sélection uniquement** : n'affiche que les technologies et options cochées (pratique pour relire une longue sélection, par exemple les 224 options Java).
- **Questions à poser au client** : questions générales et questions par technologie retenue (outil de build, versions, éditeur de base de données…), dans le rapport et les exports. Sous les questions générales du rapport, la zone **Réponse aux questions** reçoit les réponses du client ; elles sont reprises dans les exports.
- **Notes** : notes générales (en haut de page) et notes par technologie (sous ses options), reprises dans le rapport et les exports.
- **Exporter en Markdown** (fichier .md) pour un e-mail, un ticket Jira ou une page Confluence (dans la langue affichée).
- **Exporter la liste** : la liste des technologies retenues (avec route et options), en fichier texte.
- **Exporter en PDF** : le même rapport en PDF A4 (texte sélectionnable, liens cliquables, numéros de page), généré dans le navigateur avec jsPDF (chargé depuis cdnjs au premier export).
- **Arborescence (ZIP)** : squelette du dossier de livraison, un sous-dossier par technologie avec un README qui rappelle quoi y déposer, plus `LIVRAISON.md` (le rapport) et `QUESTIONS.md`.
- **Enregistrer la sélection** / **Ouvrir une sélection** : fichier JSON (client, projet, sélection, notes, questions ajoutées) à conserver, à partager ou à passer au CLI (`--from`).
- La sélection, la langue et le thème sont mémorisés dans le navigateur.

## Ligne de commande

```bash
python3 tools/cast_delivery.py --list
```

```bash
python3 tools/cast_delivery.py --select jee:maven+web,db,hibernate --select sql --select mainframe:zos+cics,db2 -o livraison.md
```

```bash
python3 tools/cast_delivery.py --client "ACME" --project "Facturation" --select jee:maven+web,db,hibernate --select sql -o livraison.pdf
```

```bash
python3 tools/cast_delivery.py --select pb --not-covered "Delphi / Pascal" --lang en
```

```bash
python3 tools/cast_delivery.py --from selection-cast-acme.json -o livraison-acme.zip
```

Syntaxe : `--select ID[:ROUTE][+OPTION,OPTION…]` (répétable). `--list-options ID` liste toutes les options d'une technologie. Autres options : `--version`, `--client NOM` et `--project NOM` (en tête du rapport), `--not-covered NOM` (technologie sans analyseur dédié, répétable), `--from FICHIER.json` (sélection enregistrée par la page), `--answers TEXTE` (réponse aux questions générales), `--note TEXTE`, `--tech-note ID=TEXTE` (répétable), `--lang fr|en`, `--format md|pdf|json|zip|questions` (déduit de l'extension de `-o` s'il est absent), `-o fichier`. Le Markdown, le ZIP et le PDF sont les mêmes que ceux de la page. Python 3.10+, sans dépendance.

## Structure

| Fichier | Rôle |
|---|---|
| `data/technologies.json` | Catalogue : technologies, routes et sections, options, résumés « à livrer », liens |
| `src/app.html` | Source de la page web |
| `guide-livraison-cast.html` | Page autonome générée (catalogue intégré) |
| `VERSION`, `CHANGELOG.md` | Version de l'outil et historique des versions |
| `tools/build.py` | Régénère `guide-livraison-cast.html` après modification du catalogue ou de `src/app.html` |
| `tools/cast_delivery.py` | Version ligne de commande |
| `tools/md2pdf.py` | Conversion du rapport Markdown en PDF, sans dépendance (utilisé par `--format pdf`, utilisable seul : `python3 tools/md2pdf.py rapport.md -o rapport.pdf`) |
| `tools/update_coverage.py` | Compare les options avec la liste de couverture CAST ; `--apply` ajoute les nouvelles |
| `tools/check_links.py` | Vérifie les liens et ancres de la documentation CAST |
| `tests/` | Tests (`python3 -m unittest discover -s tests -t .`) et test navigateur (`node tests/smoke.js`, Playwright) |
| `.github/workflows/` | `ci.yml` (tests à chaque push) et `links.yml` (liens et couverture, chaque lundi) |
| `examples/` | Rapports générés pour une sélection d'exemple (FR et EN) |

## Mettre à jour le catalogue

Les textes sont soit une chaîne (identique dans les deux langues), soit `{"fr": "...", "en": "..."}`. Chaque technologie contient :

- `docs` : `[type, titre, chemin]`, chemin relatif à `https://doc.castsoftware.com` ;
- `packaging` : `[ancre, conditions, points à livrer]`, ancre de la page *packaging-instructions* ;
- `legacy` (optionnel) : `[section, points]` du document 2022 ;
- `routes` (optionnel) : `{id, name, path, support, note, default, sections}` ; chaque section vaut `[titre, ancre, conditions]` ;
- `options` (optionnel) : `{id, label, path, main, default}` ; `path` = page de l'extension CAST ; `main` = affichée directement (sinon dans « Toutes les technologies couvertes ») ; `cat` = typologie (id de `option_categories`, absent = « Composants ») ;
- `linked` (racine) : groupes de cases liées (cocher l'une coche les autres ; décocher n'agit que sur la case décochée), `id` pour une technologie, `id#option` pour une option (ex. `["sap-ui5", "web#sapui5"]`) ;
- `not_covered` (racine) : groupes `{id, name, items}` des technologies sans analyseur dédié ; `not_covered_note` : consigne affichée pour elles ;
- `option_categories` (racine) : typologies qui regroupent les options (interface utilisateur, API et services web, messaging, accès aux données…), déduites des catégories de la liste de couverture CAST ;
- `versions` (optionnel) : versions couvertes, reprises de la liste CAST ;
- `questions` : questions à poser au client pour cette technologie (`{fr, en}`) ; `general_questions` (racine) : questions générales ;

Conditions : liste vide = toujours ; `@id` = technologie cochée ; `#id` = option cochée de la même technologie ; `route:id` = route choisie.

Après modification : `python3 tools/build.py`, puis les tests.

Suivre les évolutions de CAST :

```bash
python3 tools/update_coverage.py
```

```bash
python3 tools/check_links.py
```

`update_coverage.py` liste, par technologie, les frameworks apparus dans la liste de couverture CAST et ceux qui n'y figurent plus ; `--apply` ajoute les nouveaux au catalogue (libellé, typologie et lien déduits), les disparus sont seulement signalés. `check_links.py` télécharge chaque page de documentation citée et vérifie son code HTTP et les ancres utilisées.

Liste des technologies couvertes : <https://doc.castsoftware.com/imaging/covered-technos/> (fichier de données de la page, récupéré le 17/12/2026).

Les liens ont été vérifiés le 16/12/2026 contre le menu de doc.castsoftware.com et les ancres des pages *expected-input* et *packaging-instructions*.
