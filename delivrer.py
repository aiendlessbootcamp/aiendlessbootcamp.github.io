#!/usr/bin/env python3
"""Délivre des certificats : numéro au hasard, QR code, PDF, et empreintes dans data/certificats.json.

    python3 delivrer.py liste.csv dossier-prive [--signature signature.png] [--essai]

liste.csv : colonnes nom, email, module, date (AAAA-MM-JJ). Le dossier privé reçoit les PDF et registre-prive.csv
(noms, e-mails, numéros) : il doit rester hors de ce dépôt, qui est public. --essai n'écrit rien dans data/.

Outils nécessaires : pip install qrcode playwright (et un Chromium pour Playwright, ou son chemin dans CHROMIUM).
"""
import argparse, base64, csv, hashlib, json, os, re, secrets, sys, unicodedata
from datetime import date
from html import escape
from pathlib import Path

R = Path(__file__).resolve().parent
REGISTRE = R / "data/certificats.json"
ADRESSE = json.loads((R / "data/site.json").read_text("utf-8"))["url"] + "/verifier.html#"
ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"  # sans 0, 1, I, O : pas de confusion à la lecture
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
COLONNES = ["nom", "email", "module", "date", "numero", "verification", "pdf"]
# Un module se désigne par son code public (T06-001A) ou par son identifiant fixe (T001A, nom de sa page).
MODULES = {}
for f in (R / "data/modules").glob("*.json"):
    d = json.loads(f.read_text("utf-8"))
    MODULES[d["id"]] = MODULES[d["code"]] = d
SLUGS = json.loads((R / "data/slugs.json").read_text("utf-8"))["modules"]


def empreinte(t):
    return hashlib.sha256(t.encode()).hexdigest()


def normal(nom):
    """Même règle que assets/verifier.js : sans accent, en minuscules, espaces simples."""
    t = re.sub("[\u0300-\u036f]", "", unicodedata.normalize("NFD", nom)).lower()
    return re.sub("[^a-z0-9]+", " ", t).strip()


def numero(module):
    return f"AIEB-{module}-" + "-".join("".join(secrets.choice(ALPHABET) for _ in range(4)) for _ in range(3))


def en_clair(jour):
    d = date.fromisoformat(jour)
    return f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"


def qr(texte):
    import qrcode
    q = qrcode.QRCode(border=3, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(texte); q.make(fit=True)
    m = q.get_matrix()
    d = "".join(f"M{x} {y}h1v1h-1z" for y, r in enumerate(m) for x, v in enumerate(r) if v)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(m)} {len(m)}" shape-rendering="crispEdges"><path fill="#fff" d="M0 0h{len(m)}v{len(m)}H0z"/><path fill="#0F1E3D" d="{d}"/></svg>'
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def lire(chemin):
    """Contrôle toute la liste avant de délivrer quoi que ce soit."""
    with open(chemin, newline="", encoding="utf-8-sig") as f:
        lignes = [{k: (v or "").strip() for k, v in x.items() if k} for x in csv.DictReader(f)]
    erreurs, vus = [], set()
    for i, x in enumerate(lignes, 2):
        m = MODULES.get(x.get("module", "").upper())
        x["module"] = m["code"] if m else x.get("module", "").upper()
        x["page"] = SLUGS[m["id"]]["slug"] if m else ""
        if not normal(x.get("nom", "")):
            erreurs.append(f"ligne {i} : nom vide ou sans lettre latine")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", x.get("email", "")):
            erreurs.append(f"ligne {i} : e-mail incorrect")
        if not m or not (R / f"modules/{x['page']}.html").exists():
            erreurs.append(f"ligne {i} : module inconnu « {x['module']} »")
        try:
            date.fromisoformat(x.get("date", ""))
        except ValueError:
            erreurs.append(f"ligne {i} : date attendue au format AAAA-MM-JJ")
        cle = (normal(x.get("nom", "")), x["module"])
        if cle in vus:
            erreurs.append(f"ligne {i} : même personne et même module deux fois")
        vus.add(cle)
    if erreurs or not lignes:
        sys.exit("Rien n'a été délivré.\n" + "\n".join(erreurs or ["La liste est vide."]))
    return lignes


REMPLIR = """x => {
  const n = document.querySelector('.certif');
  n.querySelector('.c-exemple').remove();
  n.querySelector('.c-nom').textContent = x.nom;
  [...n.querySelectorAll('.c-detail')].pop().querySelector('strong').textContent = x.jour;
  n.querySelector('.c-qr img').src = x.qr;
  n.querySelector('.c-qr p').firstChild.textContent = x.numero;
  if (x.signature) {
    const s = new Image(); s.src = x.signature; s.style.cssText = 'position:absolute;bottom:.2cqw;left:.5cqw;height:155%;width:auto;max-width:none';
    const b = n.querySelector('.c-bas b'); b.style.position = 'relative'; b.append(s);
  }
  document.body.className = ''; document.body.replaceChildren(n);
  document.title = `Certificat ${x.numero}`;
  return Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode())]).then(() => {
    const t = n.querySelector('.c-texte'), nom = n.querySelector('.c-nom');
    // Un nom long rétrécit pour rester sur une ligne, à gauche du sceau.
    const trait = document.createRange(); trait.selectNodeContents(nom);
    const trop = () => trait.getBoundingClientRect().width > n.clientWidth * .54;
    nom.style.whiteSpace = 'nowrap';
    for (let c = 3.6; trop() && c > 1.8; c -= .1) nom.style.fontSize = `${c}cqw`;
    return t.scrollHeight <= t.clientHeight && !trop();
  });
}"""
STYLE = "@page{size:297mm 210mm;margin:0}html,body{margin:0;background:#fff}.certif{width:297mm!important;height:210mm;aspect-ratio:auto!important;border-radius:0!important;box-shadow:none!important;-webkit-print-color-adjust:exact;print-color-adjust:exact}"


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("liste"); a.add_argument("dossier"); a.add_argument("--signature"); a.add_argument("--essai", action="store_true")
    o = a.parse_args()
    sortie = Path(o.dossier).resolve()
    if sortie == R or R in sortie.parents:
        sys.exit("Le dossier privé doit être hors du dépôt public.")
    lignes = lire(o.liste)
    sortie.mkdir(parents=True, exist_ok=True)
    prive = sortie / ("registre-essai.csv" if o.essai else "registre-prive.csv")
    if prive.exists():
        with open(prive, newline="", encoding="utf-8") as f:
            deja = {(normal(x["nom"]), x["module"]) for x in csv.DictReader(f)}
        doubles = [x["nom"] for x in lignes if (normal(x["nom"]), x["module"]) in deja]
        if doubles and not o.essai:
            sys.exit("Rien n'a été délivré. Déjà certifiés pour ce module : " + ", ".join(doubles))
    signature = o.signature and "data:image/png;base64," + base64.b64encode(Path(o.signature).read_bytes()).decode()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        nav = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        onglet = nav.new_page(viewport={"width": 1123, "height": 794})
        for x in lignes:
            x["numero"] = numero(x["module"])
            x["verification"] = ADRESSE + x["numero"]
            x["pdf"] = f"certificat-{x['numero']}.pdf"
            onglet.goto((R / f"modules/{x['page']}.html").as_uri())
            onglet.add_style_tag(content=STYLE)
            tient = onglet.evaluate(REMPLIR, {"nom": x["nom"], "jour": en_clair(x["date"]), "qr": qr(x["verification"]), "numero": x["numero"], "signature": signature})
            if not tient:
                sys.exit(f"Rien n'a été inscrit au registre : le certificat de {x['nom']} déborde, à corriger d'abord.")
            onglet.pdf(path=sortie / x["pdf"], prefer_css_page_size=True, print_background=True)
        nav.close()
    # Les registres ne changent qu'une fois tous les PDF réussis.
    neuf = not prive.exists()
    with open(prive, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLONNES, extrasaction="ignore")
        if neuf:
            w.writeheader()
        w.writerows(lignes)
    if not o.essai:
        reg = json.loads(REGISTRE.read_text("utf-8"))
        for x in lignes:
            reg[empreinte(x["numero"])] = {"statut": "valide", "module": x["module"], "date": x["date"], "nom": empreinte(f"{x['numero']}|{normal(x['nom'])}")}
        REGISTRE.write_text(json.dumps(reg, indent=1) + "\n", "utf-8")
    print(f"{len(lignes)} certificat(s) dans {sortie}" + (" (essai, registre public inchangé)" if o.essai else ""))
    if not signature:
        print("Attention : aucune signature n'a été ajoutée.")


if __name__ == "__main__":
    main()
