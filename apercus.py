#!/usr/bin/env python3
"""Images d'aperçu de partage (1200 × 630) : une par ouverture de l'accueil, une par module et par saison.

WhatsApp, Facebook, LinkedIn et X lisent la balise og:image d'une page, jamais son JavaScript.
build.py choisit donc, le jour de la génération, l'image de la saison en cours ; ce script les prépare toutes.

    python3 -m pip install -r requirements.txt   # cairosvg et pillow (cairosvg demande la bibliothèque cairo)
    python3 apercus.py                           # puis python3 build.py

Seules les images dont les données ont changé sont refaites (empreintes dans assets/apercus/empreintes.json).
Les ouvertures déjà passées sont ignorées.
"""
import hashlib, io, json, os, re, shutil, tempfile
from datetime import date
from pathlib import Path

R = Path(__file__).resolve().parent
POLICES = R / "assets/polices"

# Les dessins d'anglais contiennent du texte : cairo doit trouver Space Grotesk, même s'il n'est pas installé sur la machine.
_conf = Path(tempfile.gettempdir()) / "aieb-fontconfig.conf"
_conf.write_text(
    '<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
    + "".join(f'<include ignore_missing="yes">{p}</include>' for p in (
        "/etc/fonts/fonts.conf", "/opt/homebrew/etc/fonts/fonts.conf", "/usr/local/etc/fonts/fonts.conf"))
    + f"<dir>{POLICES}</dir><cachedir>{Path(tempfile.gettempdir()) / 'aieb-fontconfig-cache'}</cachedir></fontconfig>", "utf-8")
os.environ.setdefault("FONTCONFIG_FILE", str(_conf))

try:
    import cairosvg
    from PIL import Image, ImageDraw, ImageFont
except ImportError as err:
    raise SystemExit(f"{err}. Installer les dépendances : python3 -m pip install -r requirements.txt")

from dessins import ciel_fetes, illustration, sapin
from donnees import COULEURS, MODS, OUVERTURES, S, aujourdhui, habillage, image_accueil, image_module

L, H = 1200, 630
DOSSIER = R / "assets/apercus"
EMPREINTES = DOSSIER / "empreintes.json"
VERSION = "1"  # à changer pour tout refaire après une retouche du dessin des cartes


def police(nom, taille):
    return ImageFont.truetype(str(POLICES / nom), taille)


TITRE = lambda t: police("SpaceGrotesk-Bold.ttf", t)
TEXTE = lambda t: police("Inter-Regular.ttf", t)
GRAS = lambda t: police("Inter-SemiBold.ttf", t)


def lignes(d, texte, f, largeur, maxi):
    """Coupe le texte en lignes ; « … » si tout ne tient pas. Pas de coupure avant « ! ? : »."""
    texte = re.sub(r" ([!?:;»])", "\u00a0\\1", texte)
    mots, out, cour = texte.split(" "), [], ""
    for m in mots:
        essai = f"{cour} {m}".strip()
        if d.textlength(essai, font=f) <= largeur or not cour:
            cour = essai
        else:
            out.append(cour)
            cour = m
    out.append(cour)
    if len(out) > maxi:
        out = out[:maxi]
        while d.textlength(out[-1] + "…", font=f) > largeur:
            out[-1] = out[-1].rsplit(" ", 1)[0]
        out[-1] = out[-1].rstrip(",;: ") + "…"
    return out


def ecrire(d, xy, texte, f, couleur, largeur, maxi=3, interligne=1.12):
    """Écrit un paragraphe ; renvoie l'ordonnée sous la dernière ligne."""
    x, y = xy
    pas = round(f.size * interligne)
    for ligne in lignes(d, texte, f, largeur, maxi):
        d.text((x, y), ligne, font=f, fill=couleur)
        y += pas
    return y


def bouton(d, x, y, texte, fond, couleur, bord=None):
    f = GRAS(22)
    l = d.textlength(texte, font=f) + 56
    d.rounded_rectangle((x, y, x + l, y + 58), radius=12, fill=fond, outline=bord, width=2 if bord else 0)
    d.text((x + 28, y + 29), texte, font=f, fill=couleur, anchor="lm")
    return x + l


def logo(img, x, y, taille, cerne=False):
    """Logo rond de la marque, avec un liseré blanc sur les fonds bleus comme sur le site."""
    if cerne:
        ImageDraw.Draw(img).ellipse((x - 3, y - 3, x + taille + 2, y + taille + 2), fill="#FFFFFF")
    lg = Image.open(R / "assets/logo-rond.png").convert("RGBA").resize((taille, taille), Image.LANCZOS)
    img.alpha_composite(lg, (x, y))


def raster(svg):
    png = cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=L, output_height=H)
    return Image.open(io.BytesIO(png)).convert("RGBA")


# ---------- Décors (SVG 1200 × 630) ----------

def ciel(svg_ciel):
    """Le ciel de dessins.py est en pourcentages : on le pose tel quel sur toute la carte."""
    return svg_ciel.replace('<svg class="ciel" aria-hidden="true">', f'<svg x="0" y="0" width="{L}" height="{H}">').replace(' class="lueur"', "")


def collines_fetes(haut=150):
    """Les deux collines orange de l'accueil des fêtes, au bas de la carte."""
    y0 = H - haut
    g = ('<linearGradient id="c0"><stop stop-color="#FF8A47"/><stop offset="1" stop-color="#FF9C58"/></linearGradient>'
         '<linearGradient id="c1"><stop stop-color="#FFA05C"/><stop offset="1" stop-color="#FFBE78"/></linearGradient>')
    e = "".join(f'<ellipse cx="{cx * L / 100:.0f}" cy="{H}" rx="{rx * L / 100:.0f}" ry="{ry * haut / 100:.0f}" fill="url(#c{i})" stroke="#fff" stroke-width="3"/>'
                for i, (cx, rx, ry) in enumerate(((18, 40, 40), (74, 64, 60))))
    return f"<defs>{g}</defs>{e}", y0


def fond_fetes(sapin_visible=True):
    sol, _ = collines_fetes(190 if sapin_visible else 120)
    rond = '<circle cx="-40" cy="-10" r="260" fill="#1F4BDB" opacity=".45"/>'
    arbre = ""
    if sapin_visible:
        s = sapin().replace('<svg class="sapin" viewBox="195 12 335 302" aria-hidden="true">', '<svg x="880" y="300" width="250" height="226" viewBox="195 12 335 302" overflow="visible">').replace(' class="lueur"', "")
        arbre = s
    return f'<rect width="{L}" height="{H}" fill="#01228A"/>{rond}{ciel(ciel_fetes())}{sol}{arbre}'


def boule():
    """Boule de Noël suspendue, avec le monogramme, comme sur l'accueil des fêtes."""
    return ('<defs><linearGradient id="bo" x1="0" y1="1" x2="1" y2="0"><stop stop-color="#FF7A3C"/><stop offset="1" stop-color="#FFCE81"/></linearGradient></defs>'
            '<rect x="779" y="0" width="2" height="200" fill="#FFCE81"/><rect x="767" y="188" width="26" height="16" rx="4" fill="#fff"/>'
            '<circle cx="780" cy="272" r="72" fill="url(#bo)"/>')


def fond_elan_module():
    """Saison « élan » pour une carte de module : le ciel bleu, ses halos et les collines, sans les personnages."""
    halos = "".join(f'<circle cx="980" cy="330" r="{r}" fill="#fff" opacity=".035"/>' for r in (520, 380, 250))
    sol, _ = collines_fetes(120)
    return (f'<defs><linearGradient id="fe" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0A41E6"/><stop offset="1" stop-color="#01248E"/></linearGradient></defs>'
            f'<rect width="{L}" height="{H}" fill="url(#fe)"/>{halos}{ciel(ciel_fetes())}{sol}')


def fond_nuit():
    """Nuit étoilée et dunes, l'ouverture habituelle de l'accueil."""
    import random
    h = random.Random(2027)
    pts = ((h.uniform(0, L), h.uniform(0, H * .8), h.choice([.6, .8, 1.1, 1.6]), h.uniform(.3, .95)) for _ in range(160))
    et = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{o:.2f}"/>' for x, y, r, o in pts
                 if not (x < 660 and 110 < y < 500))  # pas d'étoile derrière le texte
    g = "".join(f'<linearGradient id="d{i}" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#A56C45"/><stop offset=".45" stop-color="#5A3C35"/><stop offset="1" stop-color="#1B1A28"/></linearGradient>' for i in range(2))
    dunes = (f'<ellipse cx="{.14 * L:.0f}" cy="{H}" rx="{.34 * L:.0f}" ry="70" fill="url(#d0)" stroke="#F3CFA0" stroke-opacity=".6" stroke-width="2"/>'
             f'<ellipse cx="{.66 * L:.0f}" cy="{H}" rx="{.52 * L:.0f}" ry="110" fill="url(#d1)" stroke="#F3CFA0" stroke-opacity=".6" stroke-width="2"/>')
    return (f'<defs><linearGradient id="nu" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#090C15"/><stop offset=".6" stop-color="#0F1526"/><stop offset="1" stop-color="#1B1A28"/></linearGradient>{g}</defs>'
            f'<rect width="{L}" height="{H}" fill="url(#nu)"/>{et}{dunes}')


def fond_module(hab):
    if hab == "fetes":
        return fond_fetes(sapin_visible=False)
    if hab == "nuit":
        return fond_nuit()
    return fond_elan_module()


# ---------- Carte du dessin d'un module ----------

PALETTES = {  # repris de assets/style.css (.visuel, .orange .visuel, .blanc .visuel)
    "bleu": {"da": "#FFFFFF", "db": "#FFB35F", "dc": "#4F78F0", "dd": "#01228A", "fond": "#01228A", "point": ("#FFFFFF", .13)},
    "orange": {"da": "#0F1E3D", "db": "#0637D2", "dc": "#F2B277", "dd": "#FFF3E4", "fond": "#FFF3E4", "point": ("#B45A14", .16)},
    "blanc": {"da": "#0637D2", "db": "#FF9A4D", "dc": "#A9BFF5", "dd": "#E3EBFF", "fond": "#E3EBFF", "point": ("#0637D2", .14)},
}


def carte_dessin(code, teinte, x, y, l, h):
    p = PALETTES[teinte]
    style = (f".fa{{fill:{p['da']}}}.fb{{fill:{p['db']}}}.fc{{fill:{p['dc']}}}.fd{{fill:{p['dd']}}}.ft{{fill:#0F1E3D}}"
             ".sa,.sb,.sc,.sd{fill:none;stroke-linecap:round;stroke-linejoin:round}"
             f".sa{{stroke:{p['da']}}}.sb{{stroke:{p['db']}}}.sc{{stroke:{p['dc']}}}.sd{{stroke:{p['dd']}}}.tirets{{stroke-dasharray:2 10}}"
             "text{font-family:'Space Grotesk',sans-serif;font-weight:700}")
    couleur, op = p["point"]
    motif = (f'<pattern id="pt" width="22" height="22" patternUnits="userSpaceOnUse" x="{x}" y="{y}">'
             f'<circle cx="11" cy="11" r="1.6" fill="{couleur}" opacity="{op}"/></pattern>')
    dl = l - 40
    dh = dl * 225 / 400
    dessin = illustration(code).replace('<svg class="dessin" viewBox="0 0 400 225" aria-hidden="true">',
                                         f'<svg x="{x + 20}" y="{y + (h - dh) / 2:.0f}" width="{dl}" height="{dh:.0f}" viewBox="0 0 400 225">')
    return (f'<defs><style>{style}</style>{motif}<filter id="om" x="-20%" y="-20%" width="140%" height="160%">'
            '<feDropShadow dx="0" dy="18" stdDeviation="20" flood-color="#000" flood-opacity=".35"/></filter></defs>'
            f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="26" fill="{p["fond"]}" filter="url(#om)"/>'
            f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="26" fill="url(#pt)"/>{dessin}')


# ---------- Cartes ----------

def carte_accueil(o):
    """Ouverture de l'accueil : décor de la saison, titre, texte et les deux boutons."""
    hab = habillage(o)
    if hab == "nuit":
        return Image.open(R / "assets/partage.jpg").convert("RGBA")  # capture de l'accueil habituel
    if hab == "fetes":
        img = raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{H}">{fond_fetes()}{boule()}</svg>')
        mono = Image.open(R / "assets/monogramme-blanc.png").convert("RGBA").resize((98, 39), Image.LANCZOS)
        img.alpha_composite(mono, (731, 253))
        largeur_titre, largeur_texte = 560, 560
    else:
        fond = Image.open(R / o["image"]).convert("RGBA")
        fond = fond.resize((L, round(fond.height * L / fond.width)), Image.LANCZOS)
        img = fond.crop((0, fond.height - H, L, fond.height))
        voile = Image.new("RGBA", (L, H))
        dv = ImageDraw.Draw(voile)
        for x in range(640):  # lisibilité du texte sur le ciel
            dv.line((x, 0, x, H), fill=(1, 36, 142, round(110 * (1 - x / 640))))
        img.alpha_composite(voile)
        largeur_titre, largeur_texte = 520, 500
    d = ImageDraw.Draw(img)
    logo(img, 40, 34, 64, cerne=True)
    y = ecrire(d, (48, 140), o["titre"], TITRE(88), "#FFFFFF", largeur_titre, 2, 1.0) + 26
    y = ecrire(d, (50, y), o["texte"], TEXTE(26), "#E6EDFB", largeur_texte, 3, 1.38) + 30
    x = bouton(d, 50, y, "Choisir mon module", "#FFB76D", "#0F1E3D")
    bouton(d, x + 16, y, "Voir les tarifs", None, "#FFFFFF", "#FFFFFF")
    return img


FAMILLE_PASTILLE = {"bleu": ("#FFFFFF", "#01228A"), "orange": ("#FFB95C", "#0F1E3D"), "blanc": ("#DCE6FF", "#01228A")}


def carte_module(m, hab):
    """Carte d'un module : sa famille, son titre, son résumé, son prix et son dessin, sur le décor de la saison."""
    teinte = COULEURS[m["famille"]]
    cx, cy, cl, ch = 700, 150, 450, 300
    img = raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{H}">{fond_module(hab)}{carte_dessin(m["code"], teinte, cx, cy, cl, ch)}</svg>')
    d = ImageDraw.Draw(img)
    logo(img, 48, 40, 52, cerne=True)
    d.text((114, 66), "AI Endless Bootcamp", font=GRAS(22), fill="#FFFFFF", anchor="lm")
    # Pastille de la famille et code du module
    fond, encre = FAMILLE_PASTILLE[teinte]
    pastille = f"{S['familles'][m['famille']]['nom']}  ·  {m['code']}"
    f = GRAS(20)
    lp = d.textlength(pastille, font=f) + 36
    d.rounded_rectangle((48, 128, 48 + lp, 170), radius=21, fill=fond)
    d.text((66, 149), pastille, font=f, fill=encre, anchor="lm")
    # Le titre tient sur deux lignes : la police diminue s'il le faut.
    taille = next((t for t in (56, 50, 46) if len(lignes(d, m["titre"], TITRE(t), 610, 9)) <= 2), 44)
    y = ecrire(d, (46, 196), m["titre"], TITRE(taille), "#FFFFFF", 610, 3, 1.04) + 18
    # Bas de carte : prix et format, comme sur la page du module ; le résumé prend la place qui reste.
    bas = H - 150
    place = max(1, min(3, int((bas - 46 - 34 - y) // 33)))
    ecrire(d, (48, y), m["resume"], TEXTE(24), "#E6EDFB", 590, place, 1.38)
    h = "mentorat" if m["code"] == "ES001A" else "pratique"
    d.text((48, bas), f"{m['prix_usd']} $", font=TITRE(46), fill="#FFFFFF", anchor="ls")
    lprix = d.textlength(f"{m['prix_usd']} $", font=TITRE(46))
    d.text((48 + lprix + 18, bas - 4), f"{m['heures']} h de {h}, {m['duree']}, en ligne", font=TEXTE(22), fill="#E6EDFB", anchor="ls")
    return img


def ecrire_jpeg(img, chemin):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(chemin, "JPEG", quality=86, optimize=True, progressive=True)


def empreinte(*parts):
    h = hashlib.sha1(VERSION.encode())
    for p in parts:
        h.update(p if isinstance(p, bytes) else json.dumps(p, ensure_ascii=False, sort_keys=True).encode())
    return h.hexdigest()[:16]


def main():
    jour = aujourdhui()
    vues = [o for o in OUVERTURES if "au" not in o or o["au"] >= jour.isoformat()]
    code = (R / "apercus.py").read_bytes() + (R / "dessins.py").read_bytes()
    anciennes = json.loads(EMPREINTES.read_text("utf-8")) if EMPREINTES.exists() else {}
    nouvelles, faites = {}, 0

    def produire(rel, cle, fabrique):
        nonlocal faites
        nouvelles[rel] = cle
        if anciennes.get(rel) == cle and (R / rel).exists():
            return
        ecrire_jpeg(fabrique(), R / rel)
        faites += 1

    for o in vues:
        extra = (R / o["image"]).read_bytes() if o.get("image") else (R / "assets/partage.jpg").read_bytes() if habillage(o) == "nuit" else b""
        produire(image_accueil(o), empreinte(o, code, extra), lambda o=o: carte_accueil(o))
    for hab in dict.fromkeys(habillage(o) for o in vues):
        for m in MODS:
            produire(image_module(m, hab), empreinte(m, S["familles"], hab, code), lambda m=m, hab=hab: carte_module(m, hab))

    # Les images qui ne servent plus (saison passée, module retiré) sont supprimées.
    for vieux in DOSSIER.rglob("*.jpg"):
        if str(vieux.relative_to(R)) not in nouvelles:
            vieux.unlink()
    EMPREINTES.write_text(json.dumps(dict(sorted(nouvelles.items())), ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"{faites} aperçu(s) refait(s), {len(nouvelles)} en tout. Lancer ensuite python3 build.py")


if __name__ == "__main__":
    main()
