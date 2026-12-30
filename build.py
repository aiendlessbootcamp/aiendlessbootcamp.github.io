#!/usr/bin/env python3
"""Génère le site AIEB à partir de data/. Aucune dépendance : python3 build.py

Un module = un fichier data/modules/<code>.json. Les pages HTML sont générées : ne pas les modifier à la main.
"""
import hashlib, json, math, random, re, sys
from html import escape as e
from pathlib import Path
from urllib.parse import quote

from dessins import ciel_fetes, illustration, rosace, sapin

from donnees import COULEURS, M, MODS, OUVERTURES, R, S, habillage, image_accueil, image_module, ouverture_du_jour

JOUR = ouverture_du_jour()  # saison en cours : elle choisit les images d'aperçu (les réseaux sociaux ne lisent pas le JavaScript)


V = hashlib.sha1(b"".join((R / "assets" / n).read_bytes() for n in ("style.css", "site.js", "verifier.js"))).hexdigest()[:8]  # évite un style périmé en cache


# Icônes au trait, 24 × 24
ICONES = {
    "accueil": '<path d="M4 11 12 4l8 7v8a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z"/>',
    "modules": '<rect x="4" y="4" width="7" height="7" rx="2"/><rect x="13" y="4" width="7" height="7" rx="2"/><rect x="4" y="13" width="7" height="7" rx="2"/><rect x="13" y="13" width="7" height="7" rx="2"/>',
    "parcours": '<rect x="4" y="5" width="16" height="15" rx="3"/><path d="M4 10h16M8.5 3v4M15.5 3v4"/>',
    "tarifs": '<path d="M12.5 4H19a1 1 0 0 1 1 1v6.5l-8.3 8.200a1.5 1.5 0 0 1-2.1 0l-5.3-5.300a1.5 1.5 0 0 1 0-2.100z"/><circle cx="15.8" cy="8.2" r="1.3"/>',
    "contact": '<path d="M20 11.5a7.5 7.5 0 0 1-11 6.600L4 19.5l1.4-4.5A7.5 7.5 0 1 1 20 11.5z"/>',
    "memoire": '<path d="m3 9.5 9-4.5 9 4.5-9 4.5z"/><path d="M7 11.800V16c2.8 2.3 7.2 2.3 10 0v-4.200M21 9.5V15"/>',
    "modele": '<circle cx="6" cy="6" r="2"/><circle cx="6" cy="18" r="2"/><circle cx="18" cy="12" r="2.5"/><path d="m7.8 7 7.9 3.800M7.8 17l7.9-3.800M6 8v8"/>',
    "donnees": '<path d="M5 20v-7M12 20V5M19 20v-10"/>',
    "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M13.5 5l-3 14"/>',
    "langue": '<path d="M4 5h10a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1H8l-4 3z"/><path d="M18 9h1a1 1 0 0 1 1 1v10l-3.5-3H12a1 1 0 0 1-1-1"/>',
    "equipe": '<path d="M5 20V5a1 1 0 0 1 1-1h7a1 1 0 0 1 1 1v15M14 10h4a1 1 0 0 1 1 1v9M3 20h18M8 8h3M8 12h3M8 16h3"/>',
    "mail": '<rect x="3.5" y="5.5" width="17" height="13" rx="2.5"/><path d="m4.5 7.5 7.5 6 7.5-6"/>',
    "boutique": '<path d="M5.5 8h13l1 12h-15zM9 10.5V7a3 3 0 0 1 6 0v3.5"/>',
    "certificat": '<circle cx="12" cy="9" r="5"/><path d="m9 13.5-1.5 7L12 18l4.5 2.5-1.5-7"/>',
    "bouclier": '<path d="M12 3 5 6v5.500c0 4.200 2.900 7.700 7 9.500 4.100-1.800 7-5.300 7-9.500V6z"/><path d="m9 12 2.200 2.200L15.500 10"/>',
    "personne": '<circle cx="12" cy="8" r="3.500"/><path d="M5 20c1-3.800 3.900-5.500 7-5.500s6 1.700 7 5.500"/>',
    "horloge": '<circle cx="12" cy="12" r="8"/><path d="M12 7.500V12l3 2"/>',
    "stop": '<circle cx="12" cy="12" r="8"/><path d="m6.500 6.500 11 11"/>',
}


def ic(n):
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICONES[n]}</svg>'


def cellule(href, icone, titre, sous, teinte="bleu"):
    """Ligne d'action, comme dans une application : icône, texte, chevron."""
    return f'<a class="cellule" href="{href}"><span class="app {teinte}-app">{ic(icone)}</span><span class="txt"><strong>{titre}</strong><span>{sous}</span></span></a>'


def apercu(rel, alt):
    """Image d'aperçu de partage (1200 × 630), suivie de son empreinte pour que les réseaux sociaux la rechargent."""
    f = R / rel
    if not f.exists():
        print(f"Aperçu manquant : {rel}. Lancer python3 apercus.py ; image par défaut en attendant.", file=sys.stderr)
        f, rel, alt = R / "assets/partage.jpg", "assets/partage.jpg", "AI Endless Bootcamp : apprendre l’IA par la pratique"
    return f"{S['url']}/{rel}?v={hashlib.sha1(f.read_bytes()).hexdigest()[:8]}", alt


APERCU_ACCUEIL = apercu(image_accueil(JOUR), f"AI Endless Bootcamp : {JOUR['titre']}")


def page(titre, desc, corps, base, chemin, classe="", barre="", image=None):
    ici = "" if classe == "accueil" else f"{base}index.html"
    onglets = "".join(f'<a href="{ici}#{a}"{" aria-current=true" if classe == "fiche" and a == "modules" else ""}>{ic(i)}<span>{t}</span></a>' for a, i, t in (
        ("contenu", "accueil", "Accueil"), ("modules", "modules", "Modules"), ("parcours", "parcours", "Parcours"), ("tarifs", "tarifs", "Tarifs"), ("contact", "contact", "Contact")))
    url = f"{S['url']}/{chemin}"
    img, alt = image or APERCU_ACCUEIL
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titre)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="{ {'accueil': '#0D111D', 'fiche': '#E3EBFB'}.get(classe, '#01228A') }">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="AI Endless Bootcamp">
<meta property="og:title" content="{e(titre)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{e(img)}">
<meta property="og:image:secure_url" content="{e(img)}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(titre)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{e(img)}">
<meta name="twitter:image:alt" content="{e(alt)}">
<link rel="icon" href="{base}assets/icone.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap">
<link rel="stylesheet" href="{base}assets/style.css?v={V}">
</head>
<body class="{classe}">
<a class="skip" href="#contenu">Aller au contenu</a>
<header class="top"><div class="wrap">
  <a class="brand" href="{base}index.html"><img src="{base}assets/logo-rond.png" alt="AI Endless Bootcamp, accueil" width="60" height="60"></a>
  <nav aria-label="Navigation principale">{onglets}</nav>
</div></header>
<main id="contenu">
{corps}
</main>
{barre}
<footer><div class="wrap">
  <p>© 2026 AI Endless Bootcamp. Tous droits réservés.<br>Né à Lubumbashi, ouvert au monde entier.</p>
  <p class="liens"><a href="{S['whatsapp_chaine']}">Chaîne WhatsApp</a> <a href="{S['youtube']}">YouTube</a> <a href="{S['linkedin']}">LinkedIn</a> <a href="{base}paiement.html">Réserver et payer</a> <a href="{base}paiement.html#dons">Faire un don</a> <a href="{base}codes.html">Nos codes</a> <a href="{base}confidentialite.html">Vos données</a></p>
</div></footer>
<script src="{base}assets/site.js?v={V}"></script>
</body>
</html>
"""
    # Tout lien vers un autre site s'ouvre dans un nouvel onglet : le visiteur garde celui d'AIEB.
    return re.sub(r'<a (?=[^>]*href="https?://)', '<a target="_blank" rel="noopener" ', html)


def y(cx, rx, ry, x):
    """Hauteur (en %) d'une colline elliptique à l'abscisse x (en %)."""
    return ry * math.sqrt(max(0, 1 - ((x - cx) / rx) ** 2))


def collines(liste, drapeaux):
    """Dunes de l'accueil. liste : (cx, rx, ry) en %. drapeaux : (x, index colline, html)."""
    svg = "".join(
        f'<ellipse cx="{cx}" cy="100" rx="{rx}" ry="{ry}" fill="url(#g{i})"/>' for i, (cx, rx, ry) in enumerate(liste))
    # Lumière sur la crête, puis fondu vers le fond de la page.
    grad = "".join(
        f'<linearGradient id="g{i}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{100 - ry}" y2="100">'
        '<stop stop-color="#A56C45"/><stop offset=".45" stop-color="#5A3C35"/><stop offset="1" stop-color="#1B1A28"/></linearGradient>'
        for i, (_, _, ry) in enumerate(liste))
    dr = "".join(f'<div class="mat" style="left:{x:.1f}%;bottom:{y(*liste[i], x) - 1:.1f}%">{h}</div>' for x, i, h in drapeaux)
    return f'<div class="collines"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><defs>{grad}</defs>{svg}</svg>{dr}</div>'


def etoiles(n=130):
    """Ciel étoilé, identique à chaque génération, en trois plans qui dérivent à des vitesses différentes."""
    h, plans = random.Random(2027), ["", "", ""]
    for i in range(n):
        plans[i % 3] += f'<circle cx="{h.uniform(0, 100):.1f}%" cy="{h.uniform(0, 100) ** 1.15 / 100 ** .15:.1f}%" r="{h.choice([.6, .6, .8, .8, 1.1, 1.6])}" opacity="{h.uniform(.3, .95):.2f}"/>'
    return f'<svg class="etoiles" aria-hidden="true" fill="#fff">{"".join(f'<g class="plan p{i}">{p}</g>' for i, p in enumerate(plans))}</svg>'


def carte(t, c, i):
    if c["lien"] == "mail":
        lien = f'href="mailto:{S["email"]}?subject={quote("Offre " + c["nom"] + ", " + t["onglet"].lower())}"'
    else:
        lien = f'href="#modules" data-filtre="{c["lien"]}"'
    rec = c.get("recommande")
    return (f'<li class="carte {("blanc", "bleu", "orange")[i]}" style="--i:{i}">' + ('<span class="badge">Recommandé</span>' if rec else "")
            + f'<h4>{c["nom"]}</h4><p class="montant">{c["prix"]}</p><p class="detail">{c["detail"]}</p>'
            f'<ul>{"".join(f'<li style="--j:{j}">{x}</li>' for j, x in enumerate(c["inclus"]))}</ul><a class="btn" {lien}>{c["action"]}</a></li>')


def form_url(m):
    f = S["formulaires"][m["formulaire"]]
    if f["publie"]:
        return f"https://tally.so/r/{f['id']}?utm_source=site&utm_medium=web&utm_campaign={m['id'].lower()}", f["bouton"]
    return f"mailto:{S['email']}?subject=Module%20{m['code']}", "Écrire à l’équipe"


def lien_paiement(m):
    """Lien Fondeka du prix du module (data/site.json, « paiement »), ou None si ce prix n'en a pas."""
    return S["paiement"].get(str(m["prix_usd"]))


def boutons(m, base="../"):
    """Test de niveau, puis réservation : la page de paiement explique les trois étapes et ouvre le bon lien Fondeka."""
    u, t = form_url(m)
    b = f'<a class="btn plein" href="{e(u)}">{t}</a>'
    if lien_paiement(m):
        b += f'<a class="btn vide" href="{base}paiement.html#{m["code"]}">Réserver ma place</a>'
    return b


COHORTE = '<span data-cohorte>le premier lundi de chaque mois</span>'


def scene_nuit(cle):
    """Lune, dunes et drapeaux : l'ouverture habituelle."""
    fam = S["familles"]
    dr = [(x, i, f'<a class="drapeau" href="#modules" data-filtre="{k}">{fam[k]["nom"]}</a>')
          for (x, i), k in zip([(9, 0), (44, 1), (74, 1)], fam)]
    return etoiles(), '<div class="lune" aria-hidden="true"><img src="assets/monogramme-blanc.png" alt=""></div>' + collines([(14, 34, 34), (66, 52, 56)], dr)


def scene_fetes(cle):
    """Nuit bleue, boule de Noël, sapin et collines orange : le dessin des cartes de vœux."""
    gauche, droite, x = (18, 40, 40), (74, 64, 60), 78
    sol = "".join(f'<ellipse cx="{cx}" cy="100" rx="{rx}" ry="{ry}" fill="url(#{cle}{i})"/>' for i, (cx, rx, ry) in enumerate((gauche, droite)))
    grad = "".join(f'<linearGradient id="{cle}{i}"><stop stop-color="{a}"/><stop offset="1" stop-color="{z}"/></linearGradient>' for i, (a, z) in enumerate((("#FF8A47", "#FF9C58"), ("#FFA05C", "#FFBE78"))))
    return ciel_fetes(), (
        '<div class="boule" aria-hidden="true"><i></i><span><img src="assets/monogramme-blanc.png" alt=""></span></div>'
        f'<div class="collines" aria-hidden="true"><svg viewBox="0 0 100 100" preserveAspectRatio="none"><defs>{grad}</defs>{sol}</svg>'
        f'<div class="pied" style="left:{x}%;bottom:{y(*droite, x) - 3:.1f}%">{sapin()}</div></div>')


def scene_image(chemin):
    """Visuel de saison sans texte (16:9, personnages à droite) sous un ciel qui bouge."""
    return f'<img class="saison" src="{e(chemin)}" alt="" loading="lazy">' + ciel_fetes(), ""


SCENES = {"nuit": scene_nuit, "fetes": scene_fetes, "aucun": lambda cle: ("", "")}


def ouverture(rang, o, titre=None, texte=None, plus=None, actions=None):
    """Une ouverture de data/ouvertures.json. Sans dates, elle s'affiche quand aucune ouverture datée n'est en cours.
    Une autre page peut reprendre le décor de la saison avec son propre titre, son texte et ses boutons."""
    dates = f' data-du="{o["du"]}" data-au="{o["au"]}" hidden' if "du" in o else ""
    decor = "image" if o.get("image") else o["decor"]
    ciel, scene = scene_image(o["image"]) if decor == "image" else SCENES.get(decor, SCENES["aucun"])(f"s{rang}-")
    titre = titre or re.sub(r" ([!?])", r"&nbsp;\1", e(o["titre"])).replace("par la pratique", "par&nbsp;la&nbsp;pratique")
    if plus is None:
        plus = f'<p class="chapo plus">{e(o["complement"]).replace(" :", "&nbsp;:").replace("{cohorte}", COHORTE)}</p>' if o.get("complement") else ""
    actions = actions or '<a class="btn plein" href="#modules">Choisir mon module</a><a class="btn vide" href="#tarifs">Voir les tarifs</a>'
    return f"""<div class="hero s-{decor}"{dates}>{ciel}<div class="wrap">
  <h1>{titre}</h1>
  {plus}<p class="chapo">{texte or e(o["texte"])}</p>
  <div class="actions">{actions}</div>
</div>
{scene}
</div>"""


# Choisit l'ouverture du jour avant l'affichage de la page
CHOIX = """<script>{
  const t = new Date(), j = [t.getFullYear(), t.getMonth() + 1, t.getDate()].map(n => String(n).padStart(2, '0')).join('-');
  const o = [...document.querySelectorAll('.hero')], jour = o.find(n => n.dataset.du <= j && j <= n.dataset.au);
  if (jour) o.forEach(n => { n.hidden = n !== jour; });
  if (jour?.matches('.s-fetes, .s-image')) document.querySelector('meta[name=theme-color]').content = '#01228A';
}</script>"""




def produit(m):
    """Carte d'un module, sur le modèle des cartes de tarifs ; une couleur par famille."""
    h = "mentorat" if m["id"] == "ES001A" else "pratique"
    inclus = [f"{len(m['ateliers'])} ateliers", f"{m['heures']} h de {h}", f"{m['duree'].capitalize()}, en ligne", "Projet et certificat"]
    return (f'<li class="carte produit {COULEURS[m["famille"]]}" data-famille="{m["famille"]}">'
            f'<div class="visuel">{illustration(m["id"])}</div><p class="entete"><span>{S["familles"][m["famille"]]["nom"]}</span><span class="code">{m["code"]}</span></p>'
            f'<h3><a href="modules/{m["slug"]}.html">{e(m["titre"])}</a></h3>'
            f'<p class="montant" data-compte>{m["prix_usd"]} $</p><p class="detail">{e(m["resume"])}</p>'
            f'<ul>{"".join(f'<li style="--j:{j}">{x}</li>' for j, x in enumerate(inclus))}</ul>'
            f'<span class="btn" aria-hidden="true">Découvrir</span></li>')


def accueil():
    fam = S["familles"]
    produits = "".join(produit(m) for m in sorted(MODS, key=lambda m: list(fam).index(m["famille"])))
    tout = "Technique, entreprise et éducation : choisissez votre point de départ."
    filtres = f'<button type="button" data-filtre="tous" data-phrase="{tout}" aria-pressed="true">Tous</button>' + "".join(
        f'<button type="button" data-filtre="{k}" data-phrase="{e(v["phrase"])}" aria-pressed="false">{v["nom"]}</button>' for k, v in fam.items())
    dessin = {"ES001A": "memoire", "T001A": "modele", "T003A": "donnees", "B007A": "code", "E006A1": "langue", "B001A": "equipe"}
    buts = "".join(
        f'<li>{cellule(f"modules/{M[c]['slug']}.html", dessin.get(c, "modules"), e(t), e(M[c]["titre"]), COULEURS[M[c]["famille"]])}</li>' for t, c in S["objectifs"])
    onglets = "".join(
        f'<button type="button" data-tarif="{t["cle"]}" aria-pressed="{"true" if i == 0 else "false"}">{t["onglet"]}</button>' for i, t in enumerate(S["tarifs"]))
    tarifs = "".join(
        f'<section class="offre" data-offre="{t["cle"]}"><h3>{t["onglet"]}</h3><p>{t["note"]}</p><ul class="cartes">{"".join(carte(t, c, i) for i, c in enumerate(t["cartes"]))}</ul></section>'
        for t in S["tarifs"])
    faq = "".join(f"<details><summary>{q}</summary><p>{r}</p></details>" for q, r in S["questions"]).replace(" ?", "&nbsp;?")
    corps = f"""
{"".join(ouverture(i, o) for i, o in enumerate(OUVERTURES))}{CHOIX}

<section class="buts"><div class="wrap">
  <h2>Que voulez-vous réussir&nbsp;?</h2>
  <ul>{buts}</ul>
</div></section>

<section id="modules"><div class="wrap">
  <h2>Nos {len(MODS)} modules</h2>
  <div class="flottant"><div class="filtres" role="group" aria-label="Filtrer les modules">{filtres}</div></div>
  <p class="note" id="note-modules" aria-live="polite">{tout}</p>
  <p class="note-codes"><a href="codes.html">Comprendre nos codes</a>, comme T06-001A&nbsp;: la catégorie, l’école, le sujet et le niveau.</p>
  <ul class="produits">{produits}</ul>
</div></section>

<section id="parcours" class="nuit"><div class="wrap">
  <h2>Un mois, un module, un projet</h2>
  <p class="chapo">Une nouvelle cohorte démarre le premier lundi de chaque mois. Prochain départ&nbsp;: {COHORTE}.</p>
  <div class="agenda">
  <div class="jour"><span data-mois>Chaque mois</span><b data-jour>1<sup>er</sup></b><span data-semaine>lundi</span></div>
  <ol class="mois">
    <li class="long"><strong>Semaines 1 à 3</strong><h3>Ateliers pratiques</h3><p>70&nbsp;% de pratique et 30&nbsp;% de théorie, en direct avec un mentor. Chaque séance reste disponible en replay.</p></li>
    <li><strong>Semaine 4</strong><h3>Projet et certificat</h3><p>Vous réalisez un projet concret. Une fois validé, il vous donne droit à votre certificat.</p></li>
  </ol></div>
  <p class="petit">L’accompagnement mémoire (E01-S001A) dure deux mois, avec 40 heures de mentorat.</p>
</div></section>

<section id="tarifs"><div class="wrap">
  <div class="tete"><h2>Des tarifs clairs</h2><div class="filtres" role="group" aria-label="Choisir un public">{onglets}</div></div>
  {tarifs}
</div></section>

<section id="questions"><div class="wrap deux">
  <h2>Vos questions</h2><div class="liste">{faq}</div>
</div></section>

<section id="contact" class="fin"><div class="wrap deux">
  <h2>Avancez avec nous</h2>
  <div><p>Où que vous soyez dans le monde, suivez la chaîne pour être prévenu des prochaines cohortes, ou écrivez-nous pour une entreprise, une école ou un groupe.</p>
  <div class="contacts">{cellule(S['whatsapp_chaine'], "contact", "Suivre la chaîne WhatsApp", "Les cohortes et les nouveautés")}{cellule("mailto:" + S['email'], "mail", "Écrire à l’équipe", S['email'].replace("@", "<wbr>@"), "orange")}{cellule("paiement.html", "boutique", "Réserver et payer", "Paiement Fondeka, puis code sur WhatsApp", "blanc")}</div></div>
</div></section>
"""
    return page("AI Endless Bootcamp : apprendre l’IA par la pratique",
                f"{len(MODS)} modules courts en IA, data, entreprise et anglais, avec un mentor et des cas réels. En ligne, ouverts à tous, où que vous soyez.", corps, "", "", "accueil")


def signature(nom, titre):
    return f'<p><b></b><strong>{nom}</strong>{titre}</p>'


def certificat(m, partenaire=None):
    """Modèle de certificat, montré en exemple sur la page du module.

    partenaire (facultatif, clé « partenaire » de la fiche du module) : nom, logo, signataire, titre.
    """
    mentorat = m["id"] == "ES001A"
    p = partenaire
    logo = "" if not p else f'<span>avec</span><img src="{e(p["logo"])}" alt="">' if p.get("logo") else f'<span>avec</span><i>{e(p["nom"])}</i>'
    return f"""<div class="certif" role="img" aria-label="Exemple de certificat pour le module {e(m['titre'])}">
  <div class="c-texte">
    <div class="c-logos"><img src="../assets/logo-certificat.png" alt="">{logo}</div>
    <p class="c-titre">Certificat de réussite</p>
    <p class="c-petit">décerné à</p>
    <p class="c-nom">Votre prénom et nom</p>
    <p class="c-petit">pour avoir validé {"l’accompagnement" if mentorat else "le module"}</p>
    <p class="c-module">{e(m['titre_en'])}</p>
    <p class="c-detail">{m['heures']} heures de {"mentorat" if mentorat else "pratique"}, {len(m['ateliers'])} ateliers et un projet validé&nbsp;:</p>
    <ul>{"".join(f"<li>{e(a['titre'])}</li>" for a in m["ateliers"])}</ul>
    <p class="c-detail">Délivré le <strong>jour, mois, année</strong></p>
    <div class="c-bas">{signature("Nathan Bangwa", "Fondateur, AI Endless Bootcamp")}{signature(e(p["signataire"]), e(p["titre"])) if p else ""}</div>
  </div>
  <div class="c-sceau"><svg viewBox="-110 -110 220 220"><path d="{rosace(104)}"/><path d="{rosace(74, 13, .3)}"/><circle r="45"/></svg><img src="../assets/monogramme-blanc.png" alt=""><div class="c-qr"><img src="../assets/qr-exemple.svg" alt=""><p>AIEB-EXEMPLE<span>Scannez pour vérifier</span></p></div></div>
  <span class="c-exemple">Exemple</span>
</div>"""


def fiche(m):
    n = len(m["ateliers"])
    etapes = "".join(f'<li style="--i:{i}"><a class="etape" href="#atelier-{i}"><b>{i}</b><span>{e(a["titre"])}</span></a></li>' for i, a in enumerate(m["ateliers"], 1))
    at = "".join(
        f'<details id="atelier-{i}"{" open" if i == 1 else ""}><summary><span class="n">{i}</span>{e(a["titre"])}</summary><dl>'
        + "".join(f'<dt>{e(p["titre"])}</dt><dd>{e(p["texte"])}</dd>' for p in a["points"]) + "</dl></details>"
        for i, a in enumerate(m["ateliers"], 1))
    ex = f' Le module vous prépare aussi à l’examen {m["examen"]}.' if m.get("examen") else ""
    suite = ""
    if m.get("suite"):
        s = M[m["suite"]]
        suite = f'<section class="suite"><div class="wrap"><h2>Et après&nbsp;?</h2>{cellule(s["slug"] + ".html", "modules", e(s["titre"]), e(s["resume"]), COULEURS[s["famille"]])}</div></section>'
    h = f'{m["heures"]} heures de {"mentorat" if m["id"] == "ES001A" else "pratique"}'
    corps = f"""
<div class="hero"><div class="wrap">
  <div class="presente">
    <div>
      <p class="fil"><a href="../index.html#modules">Modules</a> <span>{S['familles'][m['famille']]['nom']}, <a class="code-lien" href="../codes.html" title="Comprendre ce code">{m['code']}</a></span></p>
      <h1>{e(m['titre'])}</h1>
      <p class="chapo">{e(m['resume'])}</p>
      <div class="actions">{boutons(m)}</div>
    </div>
    <div class="visuel {COULEURS[m['famille']]}">{illustration(m['id'])}</div>
  </div>
  <ol class="etapes" aria-label="Votre progression">{etapes}<li style="--i:{n + 1}"><a class="etape but" href="#certificat"><b>{ic("certificat")}</b><span>Projet et certificat</span></a></li></ol>
</div></div>
<div class="feuille"><div class="wrap corps">
  <div>
    <section class="fc"><h2>Ce que vous saurez faire</h2><ul class="coches">{"".join(f"<li>{e(o)}</li>" for o in m["objectifs"])}</ul></section>
    <section><h2>Le programme en {n} ateliers</h2><div class="liste">{at}</div></section>
    <section id="certificat" class="fc"><h2>Projet et certificat</h2><p>Vous terminez par une évaluation et un projet. Une fois validés, ils vous donnent droit au certificat «&nbsp;{e(m['titre_en'])}&nbsp;».{ex}</p>
    <button type="button" class="agrandir" aria-label="Agrandir l’exemple de certificat">{certificat(m, m.get("partenaire"))}</button>
    <p class="petit-lien">Le QR code ouvre la <a href="../verifier.html#AIEB-EXEMPLE">page de vérification</a>.</p></section>
  </div>
  <aside><dl>
    <div class="prix"><dt>Prix</dt><dd><b data-compte>{m['prix_usd']} $</b><span>par personne</span></dd></div>
    <div><dt>Volume</dt><dd>{h}, sur {m['duree']}</dd></div>
    <div><dt>Prochain départ</dt><dd>{COHORTE}</dd></div>
    <div class="large"><dt>Format</dt><dd>En ligne, 15 personnes au maximum</dd></div>
    <div class="large"><dt>Pour qui</dt><dd>{e(m['pour_qui'])}</dd></div>
  </dl><div class="actions">{boutons(m)}</div>{'<p class="paie">Paiement en ligne par Fondeka, puis envoi du code de transaction sur WhatsApp. <a href="../paiement.html#' + m['code'] + '">Les trois étapes</a></p>' if lien_paiement(m) else ""}</aside>
</div></div>
{suite}
"""
    u, t = form_url(m)
    barre = f'<div class="barre"><p><b>{m["prix_usd"]} $</b><span>{m["heures"]} h, {m["duree"]}</span></p><a class="btn" href="{e(u)}">{t.replace("Réserver mon cadrage", "Mon cadrage")}</a></div>'
    return page(f"{m['titre']} ({m['code']}) | AI Endless Bootcamp", m["resume"], corps, "../", f"modules/{m['slug']}.html", "fiche", barre,
                apercu(image_module(m, habillage(JOUR)), f"{m['titre']} ({m['code']}), module AI Endless Bootcamp"))


def redirection(m):
    """Ancienne adresse d'un module : renvoie vers son slug actuel (data/slugs.json), sans être indexée."""
    cible = f"{S['url']}/modules/{m['slug']}.html"
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>{e(m['titre'])} ({m['code']}) | AI Endless Bootcamp</title>
<link rel="canonical" href="{cible}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={m['slug']}.html">
<script>location.replace("{m['slug']}.html" + location.search + location.hash)</script>
</head><body><p>Cette page a changé d’adresse : <a href="{m['slug']}.html">{e(m['titre'])}</a>.</p></body></html>
"""


(R / "modules").mkdir(exist_ok=True)
for vieux in (R / "modules").glob("*.html"):
    vieux.unlink()
(R / "index.html").write_text(accueil(), "utf-8")
for m in MODS:
    (R / f"modules/{m['slug']}.html").write_text(fiche(m), "utf-8")
    for ancien in m["anciens"]:
        (R / f"modules/{ancien}.html").write_text(redirection(m), "utf-8")
(R / "404.html").write_text(page("Page introuvable | AI Endless Bootcamp", "Cette page n’existe pas.",
    '<div class="hero"><div class="wrap"><h1>Cette page n’existe pas.</h1><p class="chapo">Le module a peut-être changé d’adresse. Retrouvez-le dans le catalogue.</p><div class="actions"><a class="btn plein" href="/index.html#modules">Voir les modules</a></div></div></div>', "/", "404.html"), "utf-8")
(R / "verifier.html").write_text(page("Vérifier un certificat | AI Endless Bootcamp", "Contrôlez l’authenticité d’un certificat AI Endless Bootcamp avec son numéro et le nom inscrit.",
    f"""<div class="hero"><div class="wrap verif"><h1>Vérifier un certificat</h1>
<p class="chapo">Saisissez le numéro et le nom tels qu’ils figurent sur le certificat. Le QR code remplit le numéro pour vous.</p>
<form id="verif"><label>Numéro du certificat<input name="numero" required autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="AIEB-…"></label>
<label>Prénom et nom du titulaire<input name="nom" required autocomplete="off"></label>
<button class="btn" type="submit">Vérifier</button><div id="resultat" role="status"></div></form>
<p class="aide">Un doute&nbsp;? Écrivez-nous à <a href="mailto:{S['email']}">{S['email']}</a>. Le nom saisi reste sur votre appareil.</p></div></div>
<script>const MODULES = {json.dumps({**{m["id"]: m["titre_en"] for m in MODS}, **{a: m["titre_en"] for m in MODS for a in m.get("alias", [])}, **{m["code"]: m["titre_en"] for m in MODS}}, ensure_ascii=False)}</script>
<script src="assets/verifier.js?v={V}" defer></script>""", "", "verifier.html"), "utf-8")
def site(cle):
    """{{site:paiement.120}} : une valeur de data/site.json."""
    v = S
    for k in cle.split("."):
        v = v[k]
    return v


def anciens_codes():
    """Tableau des anciens codes des modules du site, et de leur code actuel."""
    lignes = "".join(f'<tr><td>{" ou ".join([m["id"], *m.get("alias", [])])}</td><td><strong>{m["code"]}</strong></td><td>{e(m["titre_en"])}</td></tr>'
                     for m in MODS if m["id"] != m["code"])
    return f'<table class="codes-table"><thead><tr><th>Ancien code</th><th>Code actuel</th><th>Module</th></tr></thead><tbody>{lignes}</tbody></table>'


def gabarit(nom):
    """Texte d'une page tiré de data/<nom>.html, avec ses raccourcis : {{email}}, {{site:…}}, {{cellule:…}}, {{ic:…}}, {{anciens-codes}}."""
    texte = (R / f"data/{nom}.html").read_text("utf-8").replace("{{email}}", S["email"]).replace("{{anciens-codes}}", anciens_codes())
    texte = re.sub(r"\{\{site:([a-z0-9_.]+)\}\}", lambda x: site(x[1]), texte)
    texte = re.sub(r"\{\{cellule:([^|]*)\|([^|]*)\|([^|]*)\|([^|}]*)(?:\|([^}]*))?\}\}", lambda x: cellule(x[1], x[2], x[3], x[4], x[5] or "bleu"), texte)
    return re.sub(r"\{\{ic:([a-z]+)\}\}", lambda x: ic(x[1]), texte)


def vie_privee():
    """Page « Vos données » : l'ouverture de la saison en cours, puis le texte de data/confidentialite.html."""
    haut = "".join(ouverture(i, o, "Vos données",
                             "Ce que nous recueillons quand vous remplissez un formulaire, nous écrivez sur WhatsApp, suivez une formation ou payez dans notre boutique, ce que nous en faisons, et comment le retirer.",
                             '<p class="chapo plus">Mise à jour le 25 décembre 2026.</p>',
                             f'<a class="btn plein" href="#droits">Voir vos droits</a><a class="btn vide" href="mailto:{S["email"]}">Écrire à l’équipe</a>')
                   for i, o in enumerate(OUVERTURES))
    texte = gabarit("confidentialite")
    return page("Vos données | AI Endless Bootcamp", "Ce qu’AI Endless Bootcamp recueille, pourquoi, combien de temps, et comment le corriger ou le faire supprimer.",
                haut + CHOIX + texte, "", "confidentialite.html", "accueil vie-privee")


def paiement():
    """Page « Réserver et payer » : les trois étapes, les liens Fondeka par prix et les dons. #<code> choisit le module."""
    haut = "".join(ouverture(i, o, "Réservez votre place",
                             "Vous payez en ligne par Fondeka, vous nous envoyez sur WhatsApp le code de transaction, et nous activons votre module.",
                             '<p class="chapo plus" id="choix" hidden></p>',
                             f'<a class="btn plein" href="#etapes">Voir les trois étapes</a><a class="btn vide" href="#dons">Faire un don</a>')
                   for i, o in enumerate(OUVERTURES))
    choix = {c: {"titre": m["titre"], "prix": m["prix_usd"], "code": m["code"], "lien": lien_paiement(m)}
             for m in MODS if lien_paiement(m) for c in [m["id"], m["code"], *m.get("alias", [])]}
    script = f"<script>const CHOIX = {json.dumps(choix, ensure_ascii=False)}</script>" + """<script>{
  const m = CHOIX[decodeURIComponent(location.hash.slice(1)).toUpperCase()], c = document.getElementById('choix');
  if (m) {
    c.textContent = `Votre module : ${m.titre} (${m.code}), ${m.prix} $.`; c.hidden = false;
    document.querySelectorAll('[data-prix]').forEach(n => n.classList.toggle('choisi', n.dataset.prix == m.prix));
    document.querySelectorAll('[data-code]').forEach(n => { n.textContent = m.code; });
  }
}</script>"""
    return page("Réserver et payer | AI Endless Bootcamp", "Réservez votre place en trois étapes : paiement en ligne par Fondeka, code de transaction sur WhatsApp, activation de votre module. Et pour soutenir AIEB, faites un don.",
                haut + CHOIX + gabarit("paiement") + script, "", "paiement.html", "accueil texte", image=apercu("assets/dons.jpg", "Aidez plus de personnes à prendre leur élan : faites un don à AI Endless Bootcamp"))


def codes():
    """Page « Nos codes » : la nomenclature des modules, des écoles et des catégories."""
    haut = "".join(ouverture(i, o, "Un code, toute une histoire.",
                             "Chaque module porte un code court. Il dit pour qui il est pensé, dans quelle école il s’inscrit, son sujet et son niveau.",
                             "", '<a class="btn plein" href="#lire">Lire un code</a><a class="btn vide" href="index.html#modules">Voir les modules</a>')
                   for i, o in enumerate(OUVERTURES))
    return page("Nos codes | AI Endless Bootcamp", "Comment lire le code d’un module AI Endless Bootcamp : catégorie, école, série, niveau, version et cohorte. Nos écoles suivent la classification des domaines d’études de l’UNESCO.",
                haut + CHOIX + gabarit("codes"), "", "codes.html", "accueil texte")


(R / "confidentialite.html").write_text(vie_privee(), "utf-8")
(R / "paiement.html").write_text(paiement(), "utf-8")
(R / "codes.html").write_text(codes(), "utf-8")
urls = [""] + [f"modules/{m['slug']}.html" for m in MODS]
urls += ["paiement.html", "codes.html", "confidentialite.html"]
(R / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{S['url']}/{u}</loc></url>\n" for u in urls) + "</urlset>\n", "utf-8")
(R / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {S['url']}/sitemap.xml\n", "utf-8")
print(f"{len(MODS)} modules, {len(urls) + 2} pages, aperçus de la saison « {JOUR['nom']} »")
