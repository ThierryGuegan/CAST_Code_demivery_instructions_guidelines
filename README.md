# Guide de livraison CAST

Outil qui part des **spécifications d'un client** et produit :

1. la **liste des technologies** à livrer (détection par mots-clés, ajustable à la main) ;
2. pour chaque technologie, **ce qu'il faut livrer** (résumé de la page CAST *Step 1 - Package the source code*) ;
3. les **liens vers la documentation de livraison CAST** : guide par route de build ou plateforme (Maven, Gradle, z/OS, IBM i…) avec un lien direct vers chaque section utile, page *prepare / requirements*, configuration d'analyse, technologies couvertes, extensions des frameworks détectés ;
4. les technologies **sans analyseur dédié** (Delphi, Progress, Natural…), à valider avec CAST.

Sources : <https://doc.castsoftware.com/imaging/onboard/packaging-instructions/>, <https://doc.castsoftware.com/technologies/> et, en complément, l'ancien document <https://doc.castsoftware.com/export-v2/fbp/source-code-delivery-instructions/> (v2-7, 2022 ; la page de packaging actuelle prévaut en cas de contradiction).

## Utilisation

### Page web (`index.html`)

Ouvrir `index.html` dans un navigateur (aucun serveur ni installation nécessaire).

- Coller le texte des spécifications, ou déposer un fichier `.txt`, `.md`, `.csv`, `.docx`, `.xlsx` ou `.pptx`.
- Ajuster la liste dans « Ajuster la liste » (en rouge : technologies détectées).
- **Copier en Markdown** pour coller le résultat dans un e-mail, un ticket Jira ou une page Confluence.

### Ligne de commande

```bash
python3 tools/cast_delivery.py examples/spec-exemple.txt
```

```bash
python3 tools/cast_delivery.py cahier-des-charges.docx inventaire.xlsx --add sql --remove web -o livraison.md
```

Options : `--list` (ids des technologies), `--add` / `--remove` (ids séparés par des virgules), `--format md|json`, `-o fichier`.
Python 3.8+ suffit, sans dépendance.

## Structure

| Fichier | Rôle |
|---|---|
| `data/technologies.json` | Catalogue : mots-clés de détection, liens de documentation, routes de livraison et sections, résumé « à livrer » |
| `src/app.html` | Source de la page web |
| `index.html` | Page autonome générée (catalogue intégré) |
| `tools/build.py` | Régénère `index.html` après modification du catalogue ou de `src/app.html` |
| `tools/cast_delivery.py` | Version ligne de commande |
| `examples/spec-exemple.txt` | Spécification fictive pour tester |

## Mettre à jour le catalogue

Chaque entrée de `data/technologies.json` contient :

- `keywords` : expressions régulières (insensibles à la casse) qui signalent la technologie ;
- `docs` : `[type, titre, chemin]`, chemin relatif à `https://doc.castsoftware.com` ;
- `packaging` : `[ancre, conditions, points à livrer]`, ancre de la page *packaging-instructions* ;
- `routes` (optionnel) : guides de livraison par route (ex. Maven / Gradle / autre). La route est choisie d'après ses `keywords`, sinon la route `default` est proposée « à confirmer ». Chaque section `[titre, ancre, conditions]` n'est affichée que si une condition est remplie (`@id` = technologie détectée, sinon regex sur le texte ; liste vide = toujours) ;
- `legacy` (optionnel) : `[section, points]` tirés du document 2022, affichés en complément, ou à la place quand la page de packaging n'a pas de section ;
- `frameworks` (optionnel) : `[nom, mots-clés, chemin de l'extension]`.

Après modification : `python3 tools/build.py`.

Les liens ont été vérifiés le 16/12/2026 contre le menu de doc.castsoftware.com et les ancres des pages *expected-input* et *packaging-instructions*.
