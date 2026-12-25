# Site de présentation AI Endless Bootcamp

Site statique, publié par GitHub Pages sur https://aiendlessbootcamp.github.io.

## Ajouter ou modifier un module

1. Créer ou modifier `data/modules/<code>.json` (copier un module existant).
2. Pour un nouveau module, ajouter son code dans la liste `ordre` de `data/site.json`.
3. Lancer `python3 build.py`, puis committer. Aucune dépendance à installer.

Les fichiers `index.html`, `404.html`, `modules/*.html`, `sitemap.xml` et `robots.txt` sont générés : ne pas les modifier à la main.

## Changer la bannière de l'accueil

Tout est dans `data/bannieres.json`, une entrée par bannière :

- `titre`, `texte`, `bouton`, `lien` : le contenu. `{cohorte}` est remplacé par la date du prochain départ.
- `du` et `au` (AAAA-MM-JJ, inclus) : la période d'affichage. Le visiteur voit toutes les bannières en cours ce jour-là. Une bannière sans dates s'affiche le reste du temps.
- `decor` : `fetes` (sapin et boule de Noël, avec la boule dans l'ouverture de la page), `calendrier` (prochain départ) ou `aucun`.
- `image` : à la place du décor et du texte, une image préparée ailleurs, par exemple `assets/bannieres/rentree.jpg`. Le `titre` devient alors son texte de remplacement.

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
| Bannières de l'accueil | `data/bannieres.json` |
| Illustration d'un module, décor des fêtes | `dessins.py` |
| Modèle de certificat | fonction `certificat` de `build.py` |
| Apparence (charte graphique v0.1) | `assets/style.css` |
| Structure des pages | `build.py` |

- Un formulaire Tally en brouillon a `"publie": false` : le site affiche alors « Écrire à l'équipe ». Passer à `true` une fois le formulaire publié.
- Un module sans boutique a `"fondeka": null` : le bouton « Réserver ma place » disparaît.
- La date de la prochaine cohorte se calcule seule : premier lundi du mois, entrée possible jusqu'au 15.

Source des programmes : fiches PDF du dépôt `aieb-catalogs`.

© 2026 AI Endless Bootcamp. Tous droits réservés. Contenu propriétaire, voir `LICENSE`.
