"""Dessins vectoriels du site : une illustration par module, le décor des fêtes et le sceau du certificat.

Les couleurs viennent de assets/style.css (classes fa, fb, fc, fd pour les fonds, sa, sb, sc pour les traits) :
un même dessin s'adapte ainsi à la carte bleue, orange ou blanche.
"""
import math, random

L, H = 400, 225


def rond(x, y, r, c):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" class="{c}"/>'


def ligne(x1, y1, x2, y2, c, w=3):
    return f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" class="{c}" stroke-width="{w}"/>'


def trace(d, c, w=5):
    """Trait principal : il se dessine à l'ouverture de la page du module."""
    return f'<path d="{d}" class="{c} trace" pathLength="1" stroke-width="{w}"/>'


def boite(x, y, l, h, c, r=10, w=0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{l}" height="{h}" rx="{r}" class="{c}"' + (f' stroke-width="{w}"' if w else "") + "/>"


def mot(x, y, t, c, taille=22, ancre="middle"):
    return f'<text x="{x}" y="{y}" class="{c}" font-size="{taille}" text-anchor="{ancre}">{t}</text>'


AXES = '<path d="M62 34V184H346" class="sc" stroke-width="4"/>'


def regression():
    h, s = random.Random(4), ""
    for i in range(11):
        x = 88 + i * 23
        d = h.choice((-1, 1)) * h.uniform(10, 30)
        ly = 172 - (x - 62) * .46
        s += ligne(x, ly, x, ly + d, "sc", 2.5) + rond(x, ly + d, 6.5, "fa")
    return AXES + s + trace("M70 168L338 45", "sb", 6)


def neurones():
    couches = [(78, 3), (158, 4), (240, 4), (322, 2)]
    pts = [[(x, 112 + (j - (n - 1) / 2) * 46) for j in range(n)] for x, n in couches]
    s = "".join(ligne(*a, *b, "sc", 2) for p, q in zip(pts, pts[1:]) for a in p for b in q)
    chemin = [pts[0][1], pts[1][0], pts[2][2], pts[3][1]]
    s += trace("M" + "L".join(f"{x} {y}" for x, y in chemin), "sb", 5)
    return s + "".join(rond(*p, 12, "fb" if p in chemin else "fa") for c in pts for p in c)


def graphiques():
    hs = (46, 74, 60, 98, 120)
    s = "".join(boite(76 + i * 34, 184 - v, 22, v, "fb" if i == 4 else "fa", 5) for i, v in enumerate(hs))
    s += '<circle cx="308" cy="92" r="36" class="sc" stroke-width="18"/><path d="M308 56A36 36 0 0 1 338 112" class="sb" stroke-width="18" style="stroke-linecap:butt"/>'
    return AXES + s + ligne(276, 158, 340, 158, "sa", 5)


def logistique():
    h, s = random.Random(9), ""
    for i in range(9):
        s += rond(h.uniform(82, 185), h.uniform(128, 168), 6.5, "fa") + boite(h.uniform(215, 325), h.uniform(46, 88), 13, 13, "fb", 3)
    return AXES + s + ligne(200, 40, 200, 178, "sc tirets", 3) + trace("M70 176C190 176 180 110 200 108S215 40 340 38", "sa", 5)


def attention():
    xs = [58 + i * 57 for i in range(6)]
    arcs = "".join(f'<path d="M{xs[a]} 142C{xs[a]} {142 - h} {xs[b]} {142 - h} {xs[b]} 142" class="sc" stroke-width="3"/>' for a, b, h in ((0, 2, 70), (1, 3, 70), (3, 5, 70), (2, 4, 50)))
    fort = trace(f"M{xs[1]} 142C{xs[1]} 20 {xs[4]} 20 {xs[4]} 142", "sb", 6)
    return arcs + fort + "".join(boite(x - 20, 142, 40, 40, "fb" if i in (1, 4) else "fa", 9) for i, x in enumerate(xs))


def descente():
    s = "".join(f'<ellipse cx="222" cy="118" rx="{r}" ry="{r * .56:.0f}" class="sc" stroke-width="3" transform="rotate(-14 222 118)"/>' for r in (152, 116, 82, 50, 22))
    pas = [(88, 62), (128, 146), (160, 84), (184, 138), (204, 104), (222, 118)]
    return s + trace("M" + "L".join(f"{x} {y}" for x, y in pas), "sb", 5) + "".join(rond(x, y, 6, "fa") for x, y in pas[:-1]) + rond(222, 118, 10, "fb")


def convolution():
    h, s = random.Random(3), ""
    for i in range(6):
        for j in range(6):
            s += boite(44 + i * 24, 42 + j * 24, 20, 20, h.choice(("fc", "fc", "fa")), 4)
    s += '<rect x="89" y="63" width="74" height="74" rx="8" class="sb" stroke-width="5"/>'
    s += ligne(166, 66, 232, 78, "sc", 2.5) + ligne(166, 134, 232, 146, "sc", 2.5)
    for i in range(3):
        for j in range(3):
            s += boite(236 + i * 24, 78 + j * 24, 20, 20, "fb" if (i, j) in ((0, 0), (1, 1), (2, 1)) else "fa", 4)
    return s + ligne(312, 112, 330, 112, "sc", 3) + "".join(rond(348, 72 + j * 27, 9, "fb" if j == 1 else "fa") for j in range(4))


def maturite():
    s = "".join(boite(56 + i * 74, 152 - i * 32, 62, 34 + i * 32, "fb" if i == 3 else ("fa" if i == 2 else "fc"), 8) for i in range(4))
    return s + trace("M66 128C130 118 190 70 300 32", "sa", 5) + '<path d="M284 26L304 31L294 49" class="sa" stroke-width="5"/>'


def personne(x, y, e, c):
    return rond(x, y - 9 * e, 8 * e, c) + f'<path d="M{x - 15 * e} {y + 17 * e}a{15 * e} {15 * e} 0 0 1 {30 * e} 0z" class="{c}"/>'


def candidatures():
    def cv(x, y, a, c, p, t):
        return (f'<g transform="rotate({a} {x + 50} {y + 66})">{boite(x, y, 100, 132, c, 12)}{personne(x + 28, y + 34, 1, p)}'
                + ligne(x + 54, y + 24, x + 84, y + 24, t, 5) + ligne(x + 54, y + 40, x + 76, y + 40, t, 5)
                + "".join(ligne(x + 16, y + 70 + k * 17, x + (84 if k % 2 == 0 else 66), y + 70 + k * 17, t, 5) for k in range(3)) + "</g>")
    return cv(68, 52, -9, "fc", "fd", "sd") + cv(232, 52, 9, "fc", "fd", "sd") + cv(150, 40, 0, "fa", "fb", "sc") + rond(250, 166, 21, "fb") + trace("M241 166L248 174L261 158", "sd", 5)


def equipes():
    p = [(200, 62), (104, 112), (296, 112), (152, 172), (248, 172)]
    liens = "".join(ligne(*p[a], *p[b], "sc", 3) for a, b in ((0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (0, 3), (0, 4)))
    return liens + trace("M104 112L200 62L296 112", "sb", 5) + "".join(rond(x, y, 28, "fb" if i == 0 else "fa") + personne(x, y + 1, .95, "fd") for i, (x, y) in enumerate(p))


def tableur():
    s = boite(50, 44, 178, 138, "fa", 12)
    for i in range(3):
        for j in range(4):
            s += boite(62 + i * 54, 58 + j * 30, 46, 20, "fb" if i == 2 else "fc", 5)
    s += trace("M240 112H282", "sb", 6) + '<path d="M270 98L285 112L270 126" class="sb" stroke-width="6"/>'
    return s + boite(300, 58, 62, 110, "fc", 10) + "".join(boite(311 + k * 15, 152 - v, 10, v, "fa", 3) for k, v in enumerate((28, 46, 66)))


def anomalie():
    ys = [128, 116, 124, 104, 114, 98, 108, 52, 100, 88, 96, 80]
    p = [(74 + i * 24, y) for i, y in enumerate(ys)]
    bande = "M74 148L338 104V56L74 108Z"
    return AXES + f'<path d="{bande}" class="fc" opacity=".45"/>' + trace("M" + "L".join(f"{x} {y}" for x, y in p), "sa", 5) + rond(*p[7], 8, "fb") + f'<circle cx="{p[7][0]}" cy="{p[7][1]}" r="19" class="sb" stroke-width="4"/>'


def agents():
    s = boite(44, 40, 218, 146, "fa", 14) + "".join(rond(64 + k * 16, 58, 4.5, "fb" if k == 0 else "fc") for k in range(3))
    for k, (x, l, c) in enumerate(((64, 70, "sb"), (82, 110, "sc"), (82, 64, "sd"), (100, 92, "sc"), (82, 50, "sb"), (64, 34, "sd"))):
        s += ligne(x, 82 + k * 17, x + l, 82 + k * 17, c, 6)
    s += trace("M262 112H300M300 112L346 58M300 112H352M300 112L346 166", "sb", 4)
    return s + rond(300, 112, 18, "fb") + "".join(rond(x, y, 13, "fa") for x, y in ((346, 58), (356, 112), (346, 166))) + '<path d="M295 105L288 112L295 119M305 105L312 112L305 119" class="sd" stroke-width="3.5"/>'


NIVEAUX = {"A1": "Hello!", "A2": "Let’s go!", "B1": "I think…", "B2": "However,", "C1": "Indeed,", "C2": "Eloquent."}


def langue(niveau):
    k = list(NIVEAUX).index(niveau)
    s = boite(48, 34, 176, 68, "fa", 18) + '<path d="M76 98L70 124L104 100z" class="fa"/>' + mot(136, 78, NIVEAUX[niveau], "fd", 29)
    s += boite(262, 34, 90, 54, "fb", 16) + '<path d="M326 84L334 106L304 86z" class="fb"/>' + mot(307, 71, niveau, "ft", 28)
    return s + "".join(boite(48 + i * 52, 176 - i * 9, 44, 16 + i * 9, "fb" if i == k else ("fa" if i < k else "fc"), 6) for i in range(6))


def memoire():
    s = '<path d="M200 98C168 76 116 74 72 84V180C116 170 168 172 200 192z" class="fa"/><path d="M200 98C232 76 284 74 328 84V180C284 170 232 172 200 192z" class="fc"/>'
    for k in range(4):
        s += f'<path d="M92 {104 + k * 17}C126 {99 + k * 17} 156 {102 + k * 17} 180 {112 + k * 17}" class="sc" stroke-width="4"/>'
        s += f'<path d="M220 {112 + k * 17}C244 {102 + k * 17} 274 {99 + k * 17} 308 {104 + k * 17}" class="sa" stroke-width="4"/>'
    s += '<path d="M200 18L276 46L200 74L124 46z" class="fb"/><path d="M160 60V80C180 94 220 94 240 80V60L200 75z" class="fb"/>'
    return s + trace("M200 46L262 54V88", "sa", 4) + rond(262, 92, 6, "fa")


def reseau(niveau):
    """Série CCNA : un routeur, deux commutateurs et leurs postes ; le badge donne le niveau."""
    r, sw, postes = (176, 52), ((92, 120), (260, 120)), [(52, 182), (116, 182), (220, 182), (284, 182)]
    s = "".join(ligne(*r, x + 30, y, "sc", 3) for x, y in sw)
    s += "".join(ligne(sw[i // 2][0] + 30, sw[i // 2][1] + 24, x + 16, y, "sc", 2.5) for i, (x, y) in enumerate(postes))
    s += trace(f"M{postes[0][0] + 16} {postes[0][1]}L{sw[0][0] + 30} {sw[0][1] + 24}L{r[0]} {r[1]}L{sw[1][0] + 30} {sw[1][1]}L{postes[3][0] + 16} {postes[3][1]}", "sb", 5)
    s += "".join(boite(x, y, 60, 24, "fa", 7) + "".join(rond(x + 12 + k * 12, y + 12, 3, "fd") for k in range(4)) for x, y in sw)
    s += "".join(boite(x, y, 32, 24, "fc", 5) for x, y in postes)
    s += rond(*r, 22, "fb") + '<path d="M164 46H188M182 40L188 46L182 52M188 58H164M170 52L164 58L170 64" class="sd" stroke-width="3"/>'
    return s + boite(318, 34, 56, 44, "fb", 14) + mot(346, 64, f"N{niveau}", "ft", 24)


MOTIFS = {
    "T001A": regression, "T002A": neurones, "T003A": graphiques, "T004A": logistique, "T004B": attention, "T005A": descente, "T005B": convolution,
    "B001A": maturite, "B003A": candidatures, "B003B": equipes, "B004A": tableur, "B004B": anomalie, "B007A": agents, "ES001A": memoire,
    "B009A": graphiques, "B010A": equipes, "B011A": tableur,
}


def illustration(code):
    """Dessin du module ; un nouveau module sans dessin reçoit le réseau de neurones."""
    d = langue(code[4:]) if code.startswith("E006") else reseau(code[-1]) if code.startswith("T008") else MOTIFS.get(code, neurones)()
    return f'<svg class="dessin" viewBox="0 0 {L} {H}" aria-hidden="true">{d}</svg>'


def etoile(x, y, r, k=.28):
    p = (f"{x + (r if i % 2 == 0 else r * k) * math.cos(math.pi * i / 4 - math.pi / 2):.1f},{y + (r if i % 2 == 0 else r * k) * math.sin(math.pi * i / 4 - math.pi / 2):.1f}" for i in range(8))
    return "M" + "L".join(p) + "Z"


def sapin():
    """Sapin d'un seul fil et son cadeau, comme sur les cartes de vœux 2026."""
    cx, haut, bas, demi, tours, n = 330, 62, 300, 118, 6.25, 700

    def pt(t):
        a, r = 2 * math.pi * tours * t + math.pi / 2, demi * t ** .92
        return cx + r * math.cos(a), haut + (bas - haut) * t * .93 + r * .2 * math.sin(a), math.sin(a) >= 0
    P = [pt(i / n) for i in range(n + 1)]
    suites, c = [], [P[0]]
    for a, b in zip(P, P[1:]):
        c.append(b)
        if a[2] != b[2]:
            suites.append((a[2], c)); c = [b]
    suites.append((P[-1][2], c))
    d = lambda c: "M" + "L".join(f"{x:.0f},{y:.0f}" for x, y, _ in c[::3] + [c[-1]])
    arriere = "".join(f'<path d="{d(c)}" stroke="#7E97E6" stroke-width="2.5" opacity=".75"/>' for f, c in suites if not f)
    avant = "".join(f'<path d="{d(c)}" stroke="#FFA766" stroke-width="9"/><path d="{d(c)}" stroke="#01228A" stroke-width="3.2"/>' for f, c in suites if f)
    boules = "".join(f'<circle class="lueur" style="--i:{k}" cx="{x:.0f}" cy="{y:.0f}" r="{5.5 + k}" fill="#fff"/>' for k, (x, y, _) in enumerate(pt((k + 1 + o) / tours + .02) for k, o in enumerate((.1, -.17, .2, -.08, .13))))
    cadeau = ('<path d="M470 246C452 206 408 212 420 238C426 250 454 248 470 246C488 206 532 212 520 238C514 250 486 248 470 246z" fill="none" stroke="#FFB76D" stroke-width="8" stroke-linejoin="round"/>'
              '<rect x="432" y="246" width="76" height="66" rx="9" fill="#fff"/><path d="M470 246V312M432 272H508" stroke="#FF9457" stroke-width="9"/>')
    return ('<svg class="sapin" viewBox="195 12 335 302" aria-hidden="true">'
            f'<g fill="none" stroke-linecap="round" stroke-linejoin="round">{arriere}{avant}</g>{boules}<path d="{etoile(cx, 52, 28, .3)}" fill="#fff"/>{cadeau}</svg>')


def ciel_fetes():
    """Points blancs et étoiles à quatre branches, hors de la zone du texte, en trois plans qui dérivent."""
    h, plans, n = random.Random(12), ["", "", ""], 0
    while n < 54:
        x, y = h.uniform(1, 99), h.uniform(2, 78)
        if x < 55 and 14 < y < 74:
            continue
        n += 1
        if n % 6 == 0:
            plans[2] += f'<svg x="{x:.1f}%" y="{y:.1f}%" overflow="visible"><path class="lueur" style="--i:{n // 6}" d="{etoile(0, 0, 9)}" fill="#FFCE81"/></svg>'
        else:
            r = h.choice((1.4, 2, 2.6))
            plans[int(r > 1.4)] += f'<circle class="lueur" style="--i:{n % 11}" cx="{x:.1f}%" cy="{y:.1f}%" r="{r}" fill="#fff" fill-opacity=".7"/>'
    return f'<svg class="ciel" aria-hidden="true">{"".join(f'<g class="plan p{i}">{p}</g>' for i, p in enumerate(plans))}</svg>'


def rosace(rayon=100, petales=17, k=.36):
    """Guilloché du certificat : un seul fil, sans fin."""
    n = 1400
    tour = 5
    p = []
    for i in range(n):
        a = 2 * math.pi * tour * i / n
        r = rayon * (1 - k / 2 + k / 2 * math.cos(petales / tour * a))
        p.append(f"{r * math.cos(a):.1f},{r * math.sin(a):.1f}")
    return "M" + "L".join(p) + "Z"
