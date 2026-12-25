# Site de présentation AI Endless Bootcamp

Site statique, publié par GitHub Pages sur https://aiendlessbootcamp.github.io.

## Ajouter ou modifier un module

1. Créer ou modifier `data/modules/<code>.json` (copier un module existant).
2. Pour un nouveau module, ajouter son code dans la liste `ordre` de `data/site.json`.
3. Lancer `python3 build.py`, puis committer. Aucune dépendance à installer.

Les fichiers `index.html`, `404.html`, `modules/*.html`, `sitemap.xml` et `robots.txt` sont générés : ne pas les modifier à la main.

## Changer l'ouverture de l'accueil

La première section de l'accueil change selon la date. Tout est dans `data/ouvertures.json`, une entrée par ouverture :

- `titre`, `texte`, `complement` (paragraphe mis en avant au-dessus du texte, facultatif). `{cohorte}` est remplacé par la date du prochain départ.
- `du` et `au` (AAAA-MM-JJ, inclus) : la période d'affichage. L'ouverture sans dates s'affiche le reste de l'année ; il en faut une.
- `decor` : `nuit` (lune, dunes et drapeaux), `fetes` (sapin, boule de Noël et cadeau) ou `aucun`. Un nouveau décor s'ajoute dans `SCENES`, dans `build.py`.
- `image` : à la place du décor, un visuel de saison sans texte, au format 16:9 avec les personnages à droite, par exemple `assets/saisons/2027-s1-elan.webp`.

Lancer ensuite `python3 build.py`.

## Certificats

- Le modèle est la fonction `certificat` de `build.py`. Une clé `partenaire` (`nom`, `logo`, `signataire`, `titre`) dans la fiche d'un module ajoute son logo et une deuxième signature.
- `verifier.html` contrôle un certificat à partir de `data/certificats.json`. Ce dépôt est public : le registre ne contient **aucun nom ni numéro en clair**, seulement des empreintes SHA-256.
- Une entrée : clé = empreinte du numéro ; `nom` = empreinte de `numéro|nom normalisé` (sans accent, en minuscules) ; `module` ; `date` (AAAA-MM-JJ) ; `statut` = `valide`, `annule` ou `exemple`.
- Délivrer : `python3 delivrer.py liste.csv dossier-prive --signature signature.png`, avec les colonnes `nom,email,module,date`. Le dossier privé reçoit les PDF et la liste nominative ; il reste hors de ce dépôt, comme la signature. Committer ensuite `data/certificats.json`. L'option `--essai` ne touche pas au registre public.
- Annuler : retrouver le numéro dans la liste privée, puis passer le `statut` de son empreinte à `annule`.
- Le numéro doit être long et tiré au hasard, sinon les empreintes pourraient être devinées.

## Où changer quoi

| Besoin | Où |
|---|---|
| Programme, prix, résumé, lien Fondeka d'un module | `data/modules/<code>.json` |
| Formulaires, tarifs, questions, liens de contact | `data/site.json` |
| Ouverture de l'accueil | `data/ouvertures.json` |
| Illustration d'un module, décor des fêtes | `dessins.py` |
| Modèle de certificat | fonction `certificat` de `build.py` |
| Apparence (charte graphique v0.1) | `assets/style.css` |
| Structure des pages | `build.py` |

- Un formulaire Tally en brouillon a `"publie": false` : le site affiche alors « Écrire à l'équipe ». Passer à `true` une fois le formulaire publié.
- Un module sans boutique a `"fondeka": null` : le bouton « Réserver ma place » disparaît.
- La date de la prochaine cohorte se calcule seule : premier lundi du mois, entrée possible jusqu'au 15.

Source des programmes : fiches PDF du dépôt `aieb-catalogs`.

© 2026 AI Endless Bootcamp. Tous droits réservés. Contenu propriétaire, voir `LICENSE`.
