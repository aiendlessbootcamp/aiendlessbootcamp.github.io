# Site de présentation AI Endless Bootcamp

Site statique, publié par GitHub Pages sur https://aiendlessbootcamp.github.io.

## Ajouter ou modifier un module

1. Créer ou modifier `data/modules/<code>.json` (copier un module existant).
2. Pour un nouveau module, ajouter son code dans la liste `ordre` de `data/site.json`.
3. Lancer `python3 build.py`, puis committer. Aucune dépendance à installer.

Les fichiers `index.html`, `404.html`, `modules/*.html`, `sitemap.xml` et `robots.txt` sont générés : ne pas les modifier à la main.

## Où changer quoi

| Besoin | Où |
|---|---|
| Programme, prix, résumé, lien Fondeka d'un module | `data/modules/<code>.json` |
| Formulaires, tarifs, questions, liens de contact | `data/site.json` |
| Apparence (charte graphique v0.1) | `assets/style.css` |
| Structure des pages | `build.py` |

- Un formulaire Tally en brouillon a `"publie": false` : le site affiche alors « Écrire à l'équipe ». Passer à `true` une fois le formulaire publié.
- Un module sans boutique a `"fondeka": null` : le bouton « Réserver ma place » disparaît.
- La date de la prochaine cohorte se calcule seule : premier lundi du mois, entrée possible jusqu'au 15.

Source des programmes : fiches PDF du dépôt `aieb-catalogs`.

© 2026 AI Endless Bootcamp. Tous droits réservés. Contenu propriétaire, voir `LICENSE`.
