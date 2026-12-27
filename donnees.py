"""Données du site et choix de la saison, partagés par build.py et apercus.py. Aucune dépendance."""
import json, os, re, unicodedata
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

R = Path(__file__).resolve().parent
S = json.loads((R / "data/site.json").read_text("utf-8"))
OUVERTURES = json.loads((R / "data/ouvertures.json").read_text("utf-8"))
M = {}
for f in (R / "data/modules").glob("*.json"):
    d = json.loads(f.read_text("utf-8"))
    M[d["id"]] = d  # id : identifiant fixe (ancien code), code : code public de la nomenclature
absents = set(M) ^ set(S["ordre"])
if absents:
    raise SystemExit(f"data/site.json « ordre » et data/modules ne correspondent pas : {sorted(absents)}")
MODS = [M[c] for c in S["ordre"]]

# Adresses web (slugs) : data/slugs.json, modifié seulement par PR. Voir le README.
SLUGS = json.loads((R / "data/slugs.json").read_text("utf-8"))["modules"]
_vus = {}
for c, m in M.items():
    if c not in SLUGS:
        raise SystemExit(f"data/slugs.json : pas de slug pour le module {c}")
    m["slug"], m["anciens"] = SLUGS[c]["slug"], SLUGS[c].get("anciens", [])
    for s in [m["slug"], *m["anciens"]]:
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s):
            raise SystemExit(f"data/slugs.json : slug invalide « {s} » ({c})")
        if s in _vus:
            raise SystemExit(f"data/slugs.json : « {s} » sert à {_vus[s]} et à {c}")
        _vus[s] = c

COULEURS = {"technique": "bleu", "entreprise": "orange", "education": "blanc"}

LUBUMBASHI = timezone(timedelta(hours=2))  # pas d'heure d'été


def aujourdhui():
    """Date du jour à Lubumbashi. AIEB_DATE=AAAA-MM-JJ la remplace, pour essayer une saison à venir."""
    if os.environ.get("AIEB_DATE"):
        return date.fromisoformat(os.environ["AIEB_DATE"])
    return datetime.now(LUBUMBASHI).date()


def ouverture_du_jour(jour=None):
    """Même règle que le script de l'accueil : l'ouverture datée en cours, sinon celle sans dates."""
    j = (jour or aujourdhui()).isoformat()
    return next((o for o in OUVERTURES if "du" in o and o["du"] <= j <= o["au"]),
                next(o for o in OUVERTURES if "du" not in o))


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def habillage(o):
    """Décor d'une ouverture, repris sur les aperçus des modules : fetes, nuit, ou le nom du visuel de saison."""
    if o.get("image"):
        return slug(Path(o["image"]).stem)
    return "fetes" if o.get("decor") == "fetes" else "nuit"


def image_accueil(o):
    return f"assets/apercus/accueil-{slug(o['nom'])}.jpg"


def image_module(m, hab):
    return f"assets/apercus/modules/{m['id'].lower()}-{hab}.jpg"
