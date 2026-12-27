# Site de présentation AI Endless Bootcamp

Site statique, publié par GitHub Pages sur https://aiendlessbootcamp.github.io.

## Ajouter ou modifier un module

1. Créer ou modifier `data/modules/<id>.json` (copier un module existant).
2. Pour un nouveau module, ajouter son `id` dans la liste `ordre` de `data/site.json`.
3. Lancer `python3 build.py`, puis committer. Aucune dépendance à installer.

Les fichiers `index.html`, `404.html`, `modules/*.html`, `sitemap.xml`, `robots.txt` et `assets/apercus/` sont générés : ne pas les modifier à la main.

## Identifiant et code d'un module

Chaque fiche a deux clés :

- `id` : l'identifiant fixe du module (par exemple `T001A`). Il donne le nom du fichier de données, le dessin et l'image d'aperçu ; l'ancienne adresse `modules/t001a.html` redirige vers la page du module. Il ne change jamais, pour que les liens déjà partagés restent valables.
- `code` : le code public, selon la nomenclature des écoles (par exemple `T06-001A`), affiché sur le site, les aperçus et les certificats. Règle complète : `aieb-catalogs/schools/schools-and-chairs.md`.

`suite`, `ordre` et `objectifs` (dans `data/site.json`) désignent un module par son `id`. `delivrer.py` accepte l'un ou l'autre.

## Adresse web d'un module (slug)

L'adresse d'une fiche est `modules/<slug>.html`, avec un slug parlant pour les moteurs de recherche : le code public en minuscules, puis le titre anglais (par exemple `e02-006b1-independent-english-communication-cefr-b1`).

- Tous les slugs sont dans `data/slugs.json`, rangés par `id`. On ne les change que par une PR.
- Changer un slug : écrire le nouveau dans `slug` et garder l'ancien dans `anciens`. `build.py` fait de chaque ancienne adresse une page de redirection, non indexée, pour que les liens déjà partagés (messages, QR codes, formulaires Tally) restent valables.
- Nouveau module : ajouter son entrée dans `data/slugs.json`. `build.py` s'arrête si un module n'a pas de slug, si un slug est mal formé (lettres a-z, chiffres, tirets) ou s'il sert à deux modules.

## Changer l'ouverture de l'accueil

La première section de l'accueil change selon la date. Tout est dans `data/ouvertures.json`, une entrée par ouverture :

- `titre`, `texte`, `complement` (paragraphe mis en avant au-dessus du texte, facultatif). `{cohorte}` est remplacé par la date du prochain départ.
- `du` et `au` (AAAA-MM-JJ, inclus) : la période d'affichage. L'ouverture sans dates s'affiche le reste de l'année ; il en faut une.
- `decor` : `nuit` (lune, dunes et drapeaux), `fetes` (sapin, boule de Noël et cadeau) ou `aucun`. Un nouveau décor s'ajoute dans `SCENES`, dans `build.py`.
- `image` : à la place du décor, un visuel de saison sans texte, au format 16:9 avec les personnages à droite, par exemple `assets/saisons/2027-s1-elan.webp`.

Lancer ensuite `python3 build.py`.

## Aperçus de partage

Quand on partage une page sur WhatsApp, Facebook, LinkedIn ou X, l'aperçu vient de sa balise `og:image`. Les réseaux sociaux ne lisent pas le JavaScript : `build.py` choisit donc l'image de la saison en cours le jour où il tourne (heure de Lubumbashi).

- Accueil : une image par ouverture de `data/ouvertures.json`, avec son titre et son décor (`assets/apercus/accueil-*.jpg`). L'ouverture sans dates reprend `assets/partage.jpg`.
- Module : une image par module et par décor de saison, avec sa famille, son titre, son résumé, son prix et son dessin (`assets/apercus/modules/<code>-<saison>.jpg`).
- `python3 apercus.py` prépare ces images (dépendances : `python3 -m pip install -r requirements.txt`, et la bibliothèque cairo, `brew install cairo` sur Mac). Il ne refait que celles dont les données ont changé et ignore les saisons passées. Lancer ensuite `python3 build.py`.
- `AIEB_DATE=2027-01-11 python3 build.py` montre les aperçus d'une saison à venir, pour vérifier.
- Le workflow `.github/workflows/apercus.yml` fait tout cela chaque nuit et après chaque changement des données : l'aperçu de l'accueil change de lui-même avec la saison.
- Les polices des aperçus sont dans `assets/polices` (licence SIL OFL).
- Les réseaux gardent un aperçu en cache. Pour le rafraîchir : [Facebook Sharing Debugger](https://developers.facebook.com/tools/debug/) (« Scrape Again »), [LinkedIn Post Inspector](https://www.linkedin.com/post-inspector/). WhatsApp n'a pas d'outil : partager l'adresse avec un paramètre nouveau, par exemple `…/modules/e006a1.html?v=2`.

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
| Programme, prix, résumé, lien Fondeka d'un module | `data/modules/<id>.json` |
| Adresse web (slug) d'un module | `data/slugs.json` |
| Formulaires, tarifs, questions, liens de contact | `data/site.json` |
| Ouverture de l'accueil | `data/ouvertures.json` |
| Illustration d'un module, décor des fêtes | `dessins.py` |
| Image d'aperçu de partage | `apercus.py`, puis `build.py` |
| Modèle de certificat | fonction `certificat` de `build.py` |
| Apparence (charte graphique v0.1) | `assets/style.css` |
| Structure des pages | `build.py` |

- Un formulaire Tally en brouillon a `"publie": false` : le site affiche alors « Écrire à l'équipe ». Passer à `true` une fois le formulaire publié.
- Un module sans boutique a `"fondeka": null` : le bouton « Réserver ma place » disparaît.
- La date de la prochaine cohorte se calcule seule : premier lundi du mois, entrée possible jusqu'au 15.

Source des programmes : fiches PDF du dépôt `aieb-catalogs`.

© 2026 AI Endless Bootcamp. Tous droits réservés. Contenu propriétaire, voir `LICENSE`.
