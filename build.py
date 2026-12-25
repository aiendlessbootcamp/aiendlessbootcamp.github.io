#!/usr/bin/env python3
"""Génère le site AIEB à partir de data/. Aucune dépendance : python3 build.py

Un module = un fichier data/modules/<code>.json. Les pages HTML sont générées : ne pas les modifier à la main.
"""
import hashlib, json, math, random, re
from html import escape as e
from pathlib import Path
from urllib.parse import quote

R = Path(__file__).resolve().parent
S = json.loads((R / "data/site.json").read_text("utf-8"))
M = {}
for f in (R / "data/modules").glob("*.json"):
    d = json.loads(f.read_text("utf-8"))
    M[d["code"]] = d
absents = set(M) ^ set(S["ordre"])
if absents:
    raise SystemExit(f"data/site.json « ordre » et data/modules ne correspondent pas : {sorted(absents)}")
MODS = [M[c] for c in S["ordre"]]


V = hashlib.sha1(b"".join((R / "assets" / n).read_bytes() for n in ("style.css", "site.js"))).hexdigest()[:8]  # évite un style périmé en cache


def page(titre, desc, corps, base, chemin, classe=""):
    url = f"{S['url']}/{chemin}"
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titre)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="{'#0D111D' if classe == 'accueil' else '#01228A'}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="AI Endless Bootcamp">
<meta property="og:title" content="{e(titre)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{S['url']}/assets/partage.jpg">
<meta name="twitter:card" content="summary_large_image">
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
  <nav aria-label="Navigation principale">
    <a href="{base}index.html#modules">Modules</a>
    <a href="{base}index.html#deroulement">Déroulement</a>
    <a href="{base}index.html#tarifs">Tarifs</a>
    <a href="{base}index.html#contact">Contact</a>
  </nav>
</div></header>
<main id="contenu">
{corps}
</main>
<footer><div class="wrap">
  <p>© 2026 AI Endless Bootcamp. Tous droits réservés.<br>Lubumbashi, RD Congo</p>
  <p class="liens"><a href="{S['whatsapp_chaine']}">Chaîne WhatsApp</a> <a href="{S['youtube']}">YouTube</a> <a href="{S['linkedin']}">LinkedIn</a> <a href="{S['boutique']}">Boutique</a></p>
</div></footer>
<script src="{base}assets/site.js?v={V}"></script>
</body>
</html>
"""


def y(cx, rx, ry, x):
    """Hauteur (en %) d'une colline elliptique à l'abscisse x (en %)."""
    return ry * math.sqrt(max(0, 1 - ((x - cx) / rx) ** 2))


def collines(liste, drapeaux, nuit=False):
    """liste : (cx, rx, ry) en %. drapeaux : (x, index colline, html). nuit : dunes sombres de l'accueil."""
    svg = "".join(
        f'<ellipse cx="{cx}" cy="100" rx="{rx}" ry="{ry}" fill="url(#g{i})"/>' for i, (cx, rx, ry) in enumerate(liste))
    if nuit:
        # Lumière sur la crête, puis fondu vers le fond de la page.
        grad = "".join(
            f'<linearGradient id="g{i}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{100 - ry}" y2="100">'
            '<stop stop-color="#A56C45"/><stop offset=".45" stop-color="#5A3C35"/><stop offset="1" stop-color="#1B1A28"/></linearGradient>'
            for i, (_, _, ry) in enumerate(liste))
    else:
        grad = "".join(
            f'<linearGradient id="g{i}"><stop stop-color="#FA9253"/><stop offset="1" stop-color="#FFB76D"/></linearGradient>'
            for i in range(len(liste)))
    dr = "".join(f'<div class="mat" style="left:{x:.1f}%;bottom:{y(*liste[i], x) - 1:.1f}%">{h}</div>' for x, i, h in drapeaux)
    return f'<div class="collines"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><defs>{grad}</defs>{svg}</svg>{dr}</div>'


def etoiles(n=130):
    """Ciel étoilé, identique à chaque génération."""
    h = random.Random(2027)
    c = "".join(
        f'<circle cx="{h.uniform(0, 100):.1f}%" cy="{h.uniform(0, 100) ** 1.15 / 100 ** .15:.1f}%" r="{h.choice([.6, .6, .8, .8, 1.1, 1.6])}" opacity="{h.uniform(.3, .95):.2f}"/>'
        for _ in range(n))
    return f'<svg class="etoiles" aria-hidden="true" fill="#fff">{c}</svg>'


def carte(t, c, i):
    if c["lien"] == "mail":
        lien = f'href="mailto:{S["email"]}?subject={quote("Offre " + c["nom"] + ", " + t["onglet"].lower())}"'
    else:
        lien = f'href="#modules" data-filtre="{c["lien"]}"'
    rec = c.get("recommande")
    return (f'<li class="carte" style="--i:{i}">' + ('<span class="badge">Recommandé</span>' if rec else "")
            + f'<h4>{c["nom"]}</h4><p class="montant">{c["prix"]}</p><p class="detail">{c["detail"]}</p>'
            f'<ul>{"".join(f'<li style="--j:{j}">{x}</li>' for j, x in enumerate(c["inclus"]))}</ul><a class="btn" {lien}>{c["action"]}</a></li>')


def form_url(m):
    f = S["formulaires"][m["formulaire"]]
    if f["publie"]:
        return f"https://tally.so/r/{f['id']}?utm_source=site&utm_medium=web&utm_campaign={m['code'].lower()}", f["bouton"]
    return f"mailto:{S['email']}?subject=Module%20{m['code']}", "Écrire à l’équipe"


def boutons(m):
    u, t = form_url(m)
    b = f'<a class="btn plein" href="{e(u)}">{t}</a>'
    if m["fondeka"]:
        b += f'<a class="btn vide" href="{m["fondeka"]}">Réserver ma place</a>'
    return b


COHORTE = '<span data-cohorte>le premier lundi de chaque mois</span>'


def titre_visuel(t):
    """Titre anglais sur deux tons, comme sur les visuels Fondeka."""
    if g := re.fullmatch(r"(.+) (CEFR \w\d)", t):
        return f"<em>{g[2]}</em>{e(g[1])}"
    if g := re.fullmatch(r"(Advanced) (.+)", t):
        return f"{e(g[2])}<em>{g[1]}</em>"
    if g := re.fullmatch(r"(.+?) (Fundamentals|with \w+|for Enterprises)", t):
        return f"{e(g[1])}<em>{g[2]}</em>"
    return e(t)


def produit(m):
    f = S["familles"][m["famille"]]["nom"]
    h = "mentorat" if m["code"] == "ES001A" else "pratique"
    return (f'<li class="produit" data-famille="{m["famille"]}">'
            f'<div class="visuel" aria-hidden="true"><span class="fam">{f}</span><span class="pastille"><img src="assets/monogramme-blanc.png" alt=""></span>'
            f'<div class="vt{' haut' if ' CEFR ' in m['titre_en'] else ''}"><p class="t" lang="en">{titre_visuel(m["titre_en"])}</p><p class="v">{len(m["ateliers"])} ateliers<br>{m["heures"]} h de {h}</p></div><span class="c">{m["code"]}</span></div>'
            f'<div class="infos"><h3><a href="modules/{m["code"].lower()}.html">{e(m["titre"])}</a></h3><p>{e(m["resume"])}</p>'
            f'<div class="bas"><b>{m["prix_usd"]} $</b><span class="voir" aria-hidden="true">Découvrir</span></div></div></li>')


def accueil():
    fam = S["familles"]
    dr = [(x, i, f'<a class="drapeau" href="#modules" data-filtre="{k}">{fam[k]["nom"]}</a>')
          for (x, i), k in zip([(9, 0), (44, 1), (74, 1)], fam)]
    produits = "".join(produit(m) for m in sorted(MODS, key=lambda m: list(fam).index(m["famille"])))
    tout = "Technique, entreprise et éducation : choisissez votre point de départ."
    filtres = f'<button type="button" data-filtre="tous" data-phrase="{tout}" aria-pressed="true">Tous</button>' + "".join(
        f'<button type="button" data-filtre="{k}" data-phrase="{e(v["phrase"])}" aria-pressed="false">{v["nom"]}</button>' for k, v in fam.items())
    buts = "".join(
        f'<li><a href="modules/{c.lower()}.html"><strong>{e(t)}</strong><span>{e(M[c]["titre"])}</span></a></li>' for t, c in S["objectifs"])
    onglets = "".join(
        f'<button type="button" data-tarif="{t["cle"]}" aria-pressed="{"true" if i == 0 else "false"}">{t["onglet"]}</button>' for i, t in enumerate(S["tarifs"]))
    tarifs = "".join(
        f'<section class="offre" data-offre="{t["cle"]}"><h3>{t["onglet"]}</h3><p>{t["note"]}</p><ul class="cartes">{"".join(carte(t, c, i) for i, c in enumerate(t["cartes"]))}</ul></section>'
        for t in S["tarifs"])
    faq = "".join(f"<details><summary>{q}</summary><p>{r}</p></details>" for q, r in S["questions"]).replace(" ?", "&nbsp;?")
    corps = f"""
<div class="hero">{etoiles()}<div class="wrap">
  <h1>Apprendre l’IA, par&nbsp;la&nbsp;pratique.</h1>
  <p class="chapo">Des modules courts, un mentor et des cas réels, pour bâtir des solutions qui améliorent l’économie locale.</p>
  <div class="actions"><a class="btn plein" href="#modules">Choisir mon module</a><a class="btn vide" href="#tarifs">Voir les tarifs</a></div>
</div>
<div class="lune" aria-hidden="true"><img src="assets/monogramme-blanc.png" alt=""></div>
{collines([(14, 34, 34), (66, 52, 56)], dr, nuit=True)}
</div>

<section class="buts"><div class="wrap">
  <h2>Que voulez-vous réussir&nbsp;?</h2>
  <ul>{buts}</ul>
</div></section>

<section id="modules"><div class="wrap">
  <div class="tete"><h2>Nos {len(MODS)} modules</h2><div class="filtres" role="group" aria-label="Filtrer les modules">{filtres}</div></div>
  <p class="note" id="note-modules" aria-live="polite">{tout}</p>
  <ul class="produits">{produits}</ul>
</div></section>

<section id="deroulement" class="nuit"><div class="wrap">
  <h2>Un mois, un module, un projet</h2>
  <p class="chapo">Une nouvelle cohorte démarre le premier lundi de chaque mois. Prochain départ&nbsp;: {COHORTE}.</p>
  <ol class="mois">
    <li class="long"><strong>Semaines 1 à 3</strong><h3>Ateliers pratiques</h3><p>70&nbsp;% de pratique et 30&nbsp;% de théorie, en direct avec un mentor. Chaque séance reste disponible en replay.</p></li>
    <li><strong>Semaine 4</strong><h3>Projet et certificat</h3><p>Vous réalisez un projet concret. Une fois validé, il vous donne droit à votre certificat.</p></li>
  </ol>
  <p class="petit">L’accompagnement mémoire (ES001A) dure deux mois, avec 40 heures de mentorat.</p>
</div></section>

<section id="tarifs"><div class="wrap">
  <div class="tete"><h2>Des tarifs clairs</h2><div class="filtres" role="group" aria-label="Choisir un public">{onglets}</div></div>
  {tarifs}
</div></section>

<section id="questions"><div class="wrap deux">
  <h2>Vos questions</h2><div>{faq}</div>
</div></section>

<section id="contact" class="fin"><div class="wrap deux">
  <h2>Avancez avec nous</h2>
  <div><p>Suivez la chaîne WhatsApp pour être prévenu des prochaines cohortes, ou écrivez-nous pour une entreprise, une école ou un groupe.</p>
  <div class="actions"><a class="btn marine" href="{S['whatsapp_chaine']}">Suivre la chaîne WhatsApp</a></div>
  <p><a href="mailto:{S['email']}">{S['email']}</a></p></div>
</div></section>
"""
    return page("AI Endless Bootcamp : apprendre l’IA par la pratique",
                f"{len(MODS)} modules courts en IA, data, entreprise et anglais, avec un mentor et des cas réels. En ligne, depuis Lubumbashi.", corps, "", "", "accueil")


def fiche(m):
    n = len(m["ateliers"])
    col = (56, 62, 74)
    xs = [12 + i * (76 / n) for i in range(n + 1)]
    dr = [(x, 0, f'<a class="drapeau num" style="--i:{i}" href="#atelier-{i+1}" aria-label="Atelier {i+1}">{i+1}</a>') for i, x in enumerate(xs[:-1])]
    dr.append((xs[-1], 0, '<a class="drapeau fin-parcours" href="#certificat">Certificat</a>'))
    at = "".join(
        f'<details id="atelier-{i}"{" open" if i == 1 else ""}><summary><span class="n">{i}</span>{e(a["titre"])}</summary><dl>'
        + "".join(f'<dt>{e(p["titre"])}</dt><dd>{e(p["texte"])}</dd>' for p in a["points"]) + "</dl></details>"
        for i, a in enumerate(m["ateliers"], 1))
    ex = f' Le module vous prépare aussi à l’examen {m["examen"]}.' if m.get("examen") else ""
    suite = ""
    if m.get("suite"):
        s = M[m["suite"]]
        suite = f'<section class="suite"><div class="wrap"><p>Et après&nbsp;?</p><a href="{s["code"].lower()}.html"><strong>{e(s["titre"])}</strong><span>{e(s["resume"])}</span></a></div></section>'
    h = f'{m["heures"]} heures de {"mentorat" if m["code"] == "ES001A" else "pratique"}'
    corps = f"""
<div class="hero"><div class="wrap">
  <p class="fil"><a href="../index.html#modules">{S['familles'][m['famille']]['nom']}</a> <span>{m['code']}</span></p>
  <h1>{e(m['titre'])}</h1>
  <p class="chapo">{e(m['resume'])}</p>
  <div class="actions">{boutons(m)}</div>
</div>
{collines([col], dr)}
</div>
<div class="wrap corps">
  <div>
    <section><h2>Ce que vous saurez faire</h2><ul class="coches">{"".join(f"<li>{e(o)}</li>" for o in m["objectifs"])}</ul></section>
    <section><h2>Le programme en {n} ateliers</h2>{at}</section>
    <section id="certificat"><h2>Projet et certificat</h2><p>Vous terminez par une évaluation et un projet. Une fois validés, ils vous donnent droit au certificat «&nbsp;{e(m['titre_en'])}&nbsp;».{ex}</p></section>
  </div>
  <aside><dl>
    <div class="prix"><dt>Prix</dt><dd><b data-compte>{m['prix_usd']} $</b><span>par personne</span></dd></div>
    <div><dt>Volume</dt><dd>{h}, sur {m['duree']}</dd></div>
    <div><dt>Prochain départ</dt><dd>{COHORTE}</dd></div>
    <div><dt>Format</dt><dd>En ligne, 15 personnes au maximum</dd></div>
    <div><dt>Pour qui</dt><dd>{e(m['pour_qui'])}</dd></div>
  </dl><div class="actions">{boutons(m)}</div></aside>
</div>
{suite}
"""
    return page(f"{m['titre']} ({m['code']}) | AI Endless Bootcamp", m["resume"], corps, "../", f"modules/{m['code'].lower()}.html", "fiche")


(R / "modules").mkdir(exist_ok=True)
for vieux in (R / "modules").glob("*.html"):
    vieux.unlink()
(R / "index.html").write_text(accueil(), "utf-8")
for m in MODS:
    (R / f"modules/{m['code'].lower()}.html").write_text(fiche(m), "utf-8")
(R / "404.html").write_text(page("Page introuvable | AI Endless Bootcamp", "Cette page n’existe pas.",
    '<div class="hero"><div class="wrap"><h1>Cette page n’existe pas.</h1><p class="chapo">Le module a peut-être changé d’adresse. Retrouvez-le dans le catalogue.</p><div class="actions"><a class="btn plein" href="/index.html#modules">Voir les modules</a></div></div></div>', "/", "404.html"), "utf-8")
urls = [""] + [f"modules/{m['code'].lower()}.html" for m in MODS]
(R / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{S['url']}/{u}</loc></url>\n" for u in urls) + "</urlset>\n", "utf-8")
(R / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {S['url']}/sitemap.xml\n", "utf-8")
print(f"{len(MODS)} modules, {len(urls) + 1} pages")
