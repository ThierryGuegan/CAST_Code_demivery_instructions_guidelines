# Guide de livraison CAST / CAST delivery guide

Outil qui aide à préparer la livraison du code source d'une application pour CAST Imaging.
On **coche les technologies** de l'application, on choisit pour chacune la **route de build ou la plateforme** (Maven, Gradle, z/OS, Micro Focus, IBM i…) et les **options** utilisées (CICS, IMS, Db2, frameworks…). L'outil liste alors :

1. **ce qu'il faut livrer** (résumé de la page CAST *Step 1 - Package the source code*, complété par l'ancien document *Source Code Delivery Instructions* de 2022) ;
2. le **guide de livraison** de la route choisie, avec un lien direct vers chaque section utile selon les options cochées ;
3. la **documentation CAST** : prepare / requirements, configuration d'analyse, technologies couvertes, extensions des frameworks cochés ;
4. les technologies **sans analyseur dédié**, à valider avec CAST.

Interface et contenu en **français et en anglais** ; thème **auto, clair ou sombre**.

Sources : <https://doc.castsoftware.com/imaging/onboard/packaging-instructions/>, <https://doc.castsoftware.com/technologies/> et, en complément, <https://doc.castsoftware.com/export-v2/fbp/source-code-delivery-instructions/> (v2-7, 2022 ; la page de packaging actuelle prévaut en cas de contradiction).

## Page web (`index.html`)

Ouvrir `index.html` dans un navigateur (aucun serveur ni installation).

- Cocher les technologies ; pour chacune, choisir la route / plateforme et cocher les options.
- Facultatif : « Pré-cocher depuis des spécifications » coche ce qui est reconnu par mots-clés dans un texte ou un fichier (.txt, .docx, .xlsx, .pptx…). La sélection reste à vérifier.
- **Copier en Markdown** pour un e-mail, un ticket Jira ou une page Confluence (dans la langue affichée).
- La sélection, la langue et le thème sont mémorisés dans le navigateur.

## Ligne de commande

```bash
python3 tools/cast_delivery.py --list
```

```bash
python3 tools/cast_delivery.py --select jee:maven+web,db,hibernate --select sql --select mainframe:zos+cics,db2 -o livraison.md
```

```bash
python3 tools/cast_delivery.py --from-spec cahier-des-charges.docx --lang en
```

Syntaxe : `--select ID[:ROUTE][+OPTION,OPTION…]` (répétable). Autres options : `--from-spec FICHIER`, `--lang fr|en`, `--format md|json`, `-o fichier`. Python 3.8+, sans dépendance.

## Structure

| Fichier | Rôle |
|---|---|
| `data/technologies.json` | Catalogue : technologies, routes et sections, options, résumés « à livrer », liens, mots-clés de pré-cochage |
| `src/app.html` | Source de la page web |
| `index.html` | Page autonome générée (catalogue intégré) |
| `tools/build.py` | Régénère `index.html` après modification du catalogue ou de `src/app.html` |
| `tools/cast_delivery.py` | Version ligne de commande |
| `examples/` | Spécification fictive et rapport généré |

## Mettre à jour le catalogue

Les textes sont soit une chaîne (identique dans les deux langues), soit `{"fr": "...", "en": "..."}`. Chaque technologie contient :

- `docs` : `[type, titre, chemin]`, chemin relatif à `https://doc.castsoftware.com` ;
- `packaging` : `[ancre, conditions, points à livrer]`, ancre de la page *packaging-instructions* ;
- `legacy` (optionnel) : `[section, points]` du document 2022 ;
- `routes` (optionnel) : `{id, name, path, support, note, default, keywords, sections}` ; chaque section vaut `[titre, ancre, conditions]` ;
- `options` (optionnel) : `{id, label, keywords, path, default}` ; `path` = page de l'extension CAST ;
- `keywords` : expressions régulières utilisées seulement pour le pré-cochage.

Conditions : liste vide = toujours ; `@id` = technologie cochée ; `#id` = option cochée de la même technologie ; `route:id` = route choisie.

Après modification : `python3 tools/build.py`.

Les liens ont été vérifiés le 16/12/2026 contre le menu de doc.castsoftware.com et les ancres des pages *expected-input* et *packaging-instructions*.
