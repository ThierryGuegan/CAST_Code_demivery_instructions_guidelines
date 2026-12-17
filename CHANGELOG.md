# Historique des versions

Le numéro de version est dans le fichier `VERSION`. Il est repris par la page (pied de page, rapports exportés) et par `tools/cast_delivery.py --version`.
Numérotation : `MAJEUR.MINEUR.CORRECTIF`. On augmente le mineur pour un ajout (technologies, fonctions) et le correctif pour une correction.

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
