#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["uharfbuzz>=0.40", "pillow>=10", "numpy>=1.26", "shapely>=2", "pyyaml>=6"]
# ///
"""Couvertures de l'édition 2027 du Dictionnaire de Bitcoin.

    uv run design/couverture/build.py                         # tout, dans export/
    uv run design/couverture/build.py --pages-complet 744     # nouveau nombre de pages
    uv run design/couverture/build.py --seulement complet     # un seul livre

Livres : « complet » (7 × 10 po, intérieur couleur premium) et « essentiel » (poche,
5 × 8 po, noir et blanc).  Pour chacun : la jaquette à plat en CMJN pour l'imprimeur et en
RVB pour l'écran, un gabarit de contrôle, la première seule (PDF du livre) et la
couverture de l'ebook.  S'y ajoutent l'image de partage et l'icône du site.  Voir README.md pour les options et les fichiers produits.

Les textes sont convertis en tracés depuis assets/fonts/ : aucune police à installer ni à
incorporer.  Dépendance système : pdftoppm (poppler).
"""
import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import scenes as sc  # noqa: E402
from pdfwriter import write_pdf  # noqa: E402
from portrait import author_photo  # noqa: E402
from scenes import ABRICOT, BRAISE, BRUME, CANOPEE, CRETE, ENCRE, FORET, FORET_SOMBRE, HALO, MANDARINE  # noqa: E402
from typeset import Face, wrap_runs  # noqa: E402

IN = 72.0
ARCHIVO = ROOT / "assets" / "fonts" / "Archivo-Variable.ttf"
BLANC = "#FFFFFF"

# Recettes d'impression : 240 % d'encre au plus
CMJN = {MANDARINE: (0, 0.75, 1, 0), HALO: (0, 0.64, 0.92, 0), ABRICOT: (0, 0.54, 0.80, 0), BRAISE: (0, 0.88, 1, 0.12),
        FORET: (0.90, 0, 0.70, 0.65), FORET_SOMBRE: (0.90, 0, 0.65, 0.85), CANOPEE: (0.80, 0, 0.65, 0.95),
        CRETE: (0.15, 0, 0.80, 0), BRUME: (0.05, 0, 0.15, 0), BLANC: (0, 0, 0, 0), ENCRE: (0, 0, 0, 1)}

TITRE = ("DICTIONNAIRE", "DE BITCOIN")
AUTEUR, ANNEE = "Loïc Morel", "2027"
AIR = 0.045        # espace ajoutée entre les mots des titres étroits, en part du corps
SITE, DEPOT, SITE_AUTEUR = "dictionnaire-bitcoin.com", "github.com/LoicPandul/Dictionnaire-de-Bitcoin", "pandul.fr"

# Épaisseur d'une page en pouces (aide KDP, « Create a paperback cover »)
EPAISSEUR = {"couleur-premium": 0.002347, "couleur-standard": 0.002252, "blanc": 0.002252, "creme": 0.0025}
LIVRES = {
    "complet": dict(edition="complete", coupe=(7.0, 10.0), papier="couleur-premium", pages=730, quatrieme="quatrieme-complet.md",
                    pdf="complete/dictionnaire-de-bitcoin.pdf", miroir=False),
    "essentiel": dict(edition="essentiel", coupe=(5.0, 8.0), papier="blanc", pages=302, quatrieme="quatrieme-essentiel.md",
                      pdf="essentiel/dictionnaire-de-bitcoin-essentiel.pdf", miroir=True),
}
THEMES = {
    "couchant": dict(ciel=MANDARINE, titre=CRETE, annee=MANDARINE, texte=BRUME, accroche=ENCRE, corps=ENCRE, sol=BRUME),
    "geant": dict(ciel=FORET, titre=CRETE, annee=BRUME, texte=BRUME, accroche=CRETE, corps=BRUME, sol=BRUME),
    "gravure": dict(ciel=MANDARINE, titre=ENCRE, annee=ENCRE, texte=ENCRE, accroche=ENCRE, corps=ENCRE, sol=ENCRE),
}

_faces = {}


def face(wdth=100, wght=400):
    if (wdth, wght) not in _faces:
        _faces[wdth, wght] = Face(ARCHIVO, wdth=wdth, wght=wght)
    return _faces[wdth, wght]


def ink(paths, color):
    return {"fill": color, "paths": [p for p in paths if p]}


@dataclass
class Box:
    x0: float
    y0: float
    x1: float
    y1: float

    @property
    def w(self):
        return self.x1 - self.x0

    @property
    def h(self):
        return self.y1 - self.y0

    def inset(self, dx, dy=None):
        dy = dx if dy is None else dy
        return Box(self.x0 + dx, self.y0 + dy, self.x1 - dx, self.y1 - dy)

    def path(self):
        return f"M{self.x0:.2f} {self.y0:.2f} L{self.x1:.2f} {self.y0:.2f} L{self.x1:.2f} {self.y1:.2f} L{self.x0:.2f} {self.y1:.2f}Z"

    def mirror(self, c):
        return Box(2 * c - self.x1, self.y0, 2 * c - self.x0, self.y1)


@dataclass
class Sheet:
    """Une feuille : la jaquette entière, ou la première seule (back et spine vides)."""
    W: float
    H: float
    front: Box
    back: Box | None = None
    spine: Box | None = None
    barcode: Box | None = None
    texts: list = field(default_factory=list)     # (nom, boîte d'encre) de chaque texte, pour le contrôle
    images: list = field(default_factory=list)    # (nom, points par pouce)


# --------------------------------------------------------------------------- formats

def jacket(coupe, pages, papier):
    """Jaquette KDP brochée : fond perdu de 0,125 po, code-barres posé par KDP (2 × 1,2 po,
    à 0,25 po de la tranche et du bas) en bas à droite de la quatrième."""
    b, (tw, th) = 0.125 * IN, (c * IN for c in coupe)
    s = pages * EPAISSEUR[papier] * IN
    x1, x2 = b + tw, b + tw + s
    q = 0.25 * IN
    return Sheet(2 * b + 2 * tw + s, 2 * b + th, Box(x2, b, x2 + tw, b + th), Box(b, b, x1, b + th), Box(x1, b, x2, b + th),
                 Box(x1 - q - 2 * IN, b + th - q - 1.2 * IN, x1 - q, b + th - q))


def single(w, h):
    return Sheet(w, h, Box(0, 0, w, h))


# --------------------------------------------------------------------------- textes

def typo(text):
    """Apostrophe courbe et espaces insécables, pour la couverture seulement."""
    text = text.replace("'", "\u2019")
    text = re.sub(r" ([:;!?»])", "\u00a0\\1", text).replace("« ", "«\u00a0")
    text = text.replace("CC BY-NC-SA 4.0", "CC\u00a0BY-NC-SA\u00a04.0").replace("Plan B Academy", "Plan\u00a0B\u00a0Academy")
    return re.sub(r"(\d) (\d{3}|BIP|schémas|événements|définitions|contenus)", "\\1\u00a0\\2", text)


def ink_box(d):
    n = [float(v) for v in re.findall(r"-?\d+\.\d+", d)]
    return Box(min(n[::2]), min(n[1::2]), max(n[::2]), max(n[1::2])) if n else None


class Writer:
    """Pose des textes en tracés et retient la place de chacun."""

    def __init__(self, sheet, where):
        self.sheet, self.where, self.ops = sheet, where, []

    def put(self, f, text, size, x, y, color, tracking=0.0, transform=None, optical=False, air=0.0):
        """Une ligne, ligne de base en (x, y) ; optical : l'encre commence exactement en x ;
        air : espace ajoutée entre les mots, en part du corps (gros titres étroits)."""
        if optical:
            x -= ink_box(f.path(text[0], size, 0, 0)).x0
        d, u = [], x
        for w, gap in re.findall(r"([^ \u00a0]+)([ \u00a0]?)", text):
            d.append(f.path(w, size, u, y, tracking))
            thin = gap == "\u00a0" and w.isdigit() and len(w) < 3      # le séparateur de milliers reste serré
            u += f.width(w, size, tracking) + f.width(" ", size) + ((0 if thin else air) + tracking) * size
        d = " ".join(d)
        B = ink_box(d)
        if transform:
            a, b, c, dd, e, g = transform
            pts = [(a * u + c * v + e, b * u + dd * v + g) for u in (B.x0, B.x1) for v in (B.y0, B.y1)]
            B = Box(min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        self.sheet.texts.append((self.where, text, B))
        self.ops.append({"fill": color, "paths": [d], "transform": transform})
        return B

    def lines(self, f, text, width, size, air=0.0):
        """Coupe en lignes, sans laisser un mot seul à la fin."""
        words, measure, space = typo(text).split(" "), lambda w: f.width(w, size), f.width(" ", size) + air * size
        out = wrap_runs(words, width, measure, space)
        w = width
        while len(out) > 1 and len(out[-1]) == 1 and w > width * 0.75:
            w -= width * 0.02
            out = wrap_runs(words, w, measure, space)
        return [" ".join(ln) for ln in out]

    def block(self, f, lines, size, lead, x, y, color, air=0.0):
        """Un paragraphe ; y est le haut des capitales.  Renvoie la dernière ligne de base."""
        y += f.cap_height(size)
        for i, ln in enumerate(lines):
            self.put(f, ln, size, x, y + i * lead, color, air=air)
        return y + (len(lines) - 1) * lead


# --------------------------------------------------------------------------- première

def title_size(T):
    f = face(62, 900)
    B = ink_box(f.path(TITRE[0], 100, 0, 0, -0.005))
    return T.w / (B.w / 100)


def title_block(W, T, th, y1, subtitle, bottom=True):
    """Le bloc du titre, au carré : deux lignes, l'édition qui ferme la seconde, et le
    sous-titre à la même largeur.  y1 : ligne de base de « DICTIONNAIRE »."""
    f, s = face(62, 900), title_size(T)
    u = T.w / 432.0
    cap = f.cap_height(s)
    y2 = y1 + cap * 1.135
    W.put(f, TITRE[0], s, T.x0, y1, th["titre"], -0.005, optical=True)
    B = W.put(f, TITRE[1], s, T.x0, y2, th["titre"], -0.005, optical=True, air=AIR)
    # « ÉDITION » et « 2027 », calés à droite sur la largeur restante et sur la hauteur du N
    x = B.x1 + s * 0.16
    w = T.x1 - x
    ys = w / (ink_box(f.path(ANNEE, 100, 0, 0)).w / 100)
    ycap = f.cap_height(ys)
    es = (cap - ycap - 7.5 * u) / (f.cap_height(100) / 100)
    lab = min((face(wd, 750) for wd in range(62, 126, 3)), key=lambda g: abs(ink_box(g.path("ÉDITION", es, 0, 0)).w - w))
    W.put(f, ANNEE, ys, x, y2, th["annee"], optical=True)
    es *= w / ink_box(lab.path("ÉDITION", es, 0, 0)).w
    W.put(lab, "ÉDITION", es, x, y2 - cap + lab.cap_height(es), th["annee"], optical=True)
    # sous-titre à la largeur du titre
    sf = face(88, 560)
    text = typo(subtitle)
    ss = T.w / (ink_box(sf.path(text, 100, 0, 0)).w / 100)
    ys_ = y2 + 13 * u + sf.cap_height(ss) + 6 * u
    W.put(sf, text, ss, T.x0, ys_, th["texte"], optical=True)
    return ys_


def compose_front(sheet, scene, subtitle, mirror, compose_rest=None):
    """La première : renvoie (dessin, textes, ligne de sol, reste).  compose_rest(sol)
    compose la quatrième dès que la ligne de sol est connue, et dit où s'arrête son texte."""
    F, th = sheet.front, THEMES[scene]
    k = F.w / 504.0
    T = F.inset(36 * k)
    W = Writer(sheet, "premiere")
    au, cap = face(75, 800), face(62, 900).cap_height(title_size(T))
    u = T.w / 432.0
    base_author = T.y1
    page = Box(0, 0, sheet.W, sheet.H)
    rest = None
    if scene == "geant":
        end = title_block(W, T, th, T.y0 + cap, subtitle)
        ground = base_author - 58 * k
        rest = compose_rest(ground) if compose_rest else None
        art = sc.geant(F, page, k, end + 26 * k, ground, back=sheet.back)
    else:
        y1 = base_author - 85 * u - cap * 1.135 - 19 * u
        title_block(W, T, th, y1, subtitle)
        ground = y1 - cap - 30 * k
        rest = compose_rest(ground) if compose_rest else None
        if scene == "gravure":
            side = min(T.w, ground + 14 * k - T.y0)
            frame = Box(T.x0, ground + 14 * k - side, T.x1, ground + 14 * k)
            art = [ink([page.path()], MANDARINE)] + sc.gravure(F, frame, k)
            if rest:
                art += sc.frise(sheet.back, rest[1]["haut_du_pied"] - 26 * k, k)
        else:
            c = (F.x0 + F.x1) / 2
            m = (lambda b: b.mirror(c) if b else None) if mirror else (lambda b: b)
            art = sc.couchant(F, m(page), k, ground, fold="right" if mirror else "left", back=m(sheet.back),
                              low=rest[1]["bas_texte_ciel"] if rest else None)
            if mirror:
                art = [{**o, "transform": (-1, 0, 0, 1, 2 * c, 0)} for o in art]
    W.put(au, AUTEUR, 32 * u, T.x0, base_author, th["texte"], optical=True)
    return art, W.ops, ground, rest


# --------------------------------------------------------------------------- tranche

def compose_spine(sheet, scene, ground):
    """La tranche, lue de haut en bas comme en 2026 : le titre dans le ciel, un baobab
    debout sur le sol, puis l'année et l'auteur à l'horizontale."""
    S, th = sheet.spine, THEMES[scene]
    W = Writer(sheet, "tranche")
    k = sheet.front.w / 504.0
    wide = S.w >= 1.15 * IN
    m = max(0.125 * IN, S.w * 0.13)                    # marge aux plis, deux fois la tolérance KDP
    cx, w = (S.x0 + S.x1) / 2, S.w - 2 * m
    if S.w < 0.35 * IN:                                # dos trop mince : il reste nu, sans texte ni arbre
        return [], []
    f, au = face(62, 900), face(75, 800)
    names = [AUTEUR] if wide else AUTEUR.split(" ")
    rows = list(TITRE) if wide else [" ".join(TITRE)]
    unit = max(ink_box(f.path(r, 100, 0, 0, -0.005)).w + 100 * AIR * r.count(" ") for r in rows) / 100
    cap1, gap = f.cap_height(100) / 100, 0.095
    thick = cap1 * len(rows) + gap * (len(rows) - 1)
    y0, base, col = S.y0 + 36 * k, S.y1 - 36 * k, w
    for _ in range(2):                                 # le titre fixe la colonne, l'année et l'auteur la suivent
        ns = min(32 * k, col / max(ink_box(au.path(n, 100, 0, 0)).w / 100 for n in names))
        ys = min(col / (ink_box(f.path(ANNEE, 100, 0, 0)).w / 100), 74 * k)
        base_year = base - (len(names) - 1) * ns * 1.02 - au.cap_height(ns) - 13 * k
        free = base_year - f.cap_height(ys) - 16 * k   # l'arbre se pose au-dessus de l'année
        foot = free if scene != "couchant" else min(ground + 6 * k, free)
        tree_h = min(w / 0.68, (118 if scene == "couchant" else 150) * k)
        size = min((foot - tree_h - 20 * k - y0) / unit, w / thick)
        span = size * thick
        col = span if wide else w
    art = sc.spine_tree(scene, cx, foot, tree_h, k)
    turn = (0, 1, -1, 0, cx, y0)                       # u le long de la tranche, v en travers
    color = ENCRE if scene != "geant" else CRETE
    for i, r in enumerate(rows):
        v = -span / 2 + size * cap1 * (i + 1) + size * gap * i
        W.put(f, r, size, 0, v, color, -0.005, transform=turn, optical=True, air=AIR)
    # au pied : l'année à la largeur de la tranche, puis l'auteur
    for i, n in enumerate(reversed(names)):
        B = ink_box(au.path(n, ns, 0, 0))
        W.put(au, n, ns, cx - B.w / 2, base - i * ns * 1.02, th["texte"], optical=True)
    B = ink_box(f.path(ANNEE, ys, 0, 0))
    W.put(f, ANNEE, ys, cx - B.w / 2, base_year, th["annee"], optical=True)
    return art, W.ops


# --------------------------------------------------------------------------- quatrième

def counts():
    """Les chiffres de la quatrième, lus dans le dépôt et arrondis vers le bas."""
    import yaml
    parts = yaml.safe_load((ROOT / "templates/parts.yaml").read_text(encoding="utf-8"))["parts"]
    where = {c["name"]: p["id"] for p in parts for c in p["categories"]}
    n, schemas = {}, 0
    for meta in (ROOT / "definitions/fr").glob("*/*/metadata.yaml"):
        part = where[yaml.safe_load(re.search(r"^category:.*$", meta.read_text(encoding="utf-8"), re.M).group(0))["category"]]
        n[part] = n.get(part, 0) + 1
        schemas += len(list(meta.parent.glob("assets/image-*.svg")))
    specs = sum(len(re.findall(r"^\s*- (?:number|numero|id):", p.read_text(encoding="utf-8"), re.M))
                for p in (ROOT / "specifications/fr").glob("*.yaml"))
    dates = [d for p in (ROOT / "chronologie/fr").glob("*.yaml")
             for d in re.findall(r"^\s*- date:\s*[\"']?(\d{4})", p.read_text(encoding="utf-8"), re.M)]
    down = lambda v, step: f"{v // step * step:,}".replace(",", "\u00a0")
    raw = {"definitions": sum(n.values()), "courtes": n["technique"] + n["ecosysteme"], "schemas": schemas,
           "specifications": specs, "evenements": len(dates)}
    return {"definitions": down(raw["definitions"], 100), "courtes": down(raw["courtes"], 100), "schemas": down(schemas, 50),
            "specifications": down(specs, 50), "evenements": down(len(dates), 50), "annee_debut": min(dates), "annee_fin": max(dates)}, raw


def parse_back(name, values):
    """quatrieme-*.md : « # » accroche, « > ## » et « > - » cadre des nouveautés, image et
    texte de l'auteur, dernier paragraphe pour la licence."""
    text = (HERE / name).read_text(encoding="utf-8").format(**values)
    out = {}
    for chunk in text.strip().split("\n\n"):
        if chunk.startswith("# "):
            out["accroche"] = chunk[2:]
        elif chunk.startswith("> ## "):
            rows = chunk.split("\n")
            out["cadre"] = (rows[0][5:], [r[4:] for r in rows[1:]])
        elif chunk.startswith("!["):
            m = re.match(r"!\[[^\]]*\]\(([^)]+)\)\s*(.*)", chunk, re.S)
            out["auteur"] = (m.group(1), m.group(2))
        else:
            out["licence"] = chunk
    return out


def compose_back(sheet, scene, content, ground):
    B, th = sheet.back, THEMES[scene]
    k = B.w / 504.0
    T = B.inset(36 * k)
    W = Writer(sheet, "quatrieme")
    ops = []
    bs = max(8.4, 11.2 * k)                            # texte courant
    lead = bs * 1.42
    body, strong, head = face(100, 460), face(100, 640), face(75, 800)
    # accroche
    hs = 40 * k
    lines = W.lines(head, content["accroche"], T.w, hs, AIR)
    y = W.block(head, lines, hs, hs * 1.06, T.x0, T.y0, th["accroche"], AIR)
    # cadre « Nouveau en 2027 »
    y += 27 * k
    name, rows = content["cadre"]
    pad = bs * 1.5
    ind = bs * 1.15
    ents = [W.lines(body, r, T.w - 2 * pad - ind, bs) for r in rows]
    top = y
    hh = bs * 1.45
    yy = top + pad + head.cap_height(hh)
    inner = Writer(sheet, "cadre")
    inner.put(head, typo(name), hh, T.x0 + pad, yy, FORET)
    yy += bs * 1.35
    squares = []
    for e in ents:
        base = yy + body.cap_height(bs)
        r = bs * 0.4                                    # puce carrée, à mi-hauteur d'x
        cy = base - body.x_height(bs) / 2
        squares.append(Box(T.x0 + pad, cy - r / 2, T.x0 + pad + r, cy + r / 2).path())
        yy = inner.block(body, e, bs, lead, T.x0 + pad + ind, yy, ENCRE) + bs * 1.0
    bottom = yy - bs * 1.0 + pad
    ops.append(ink([Box(T.x0, top, T.x1, bottom).path()], CRETE))
    ops.append(ink(squares, FORET))
    ops += inner.ops
    # pied : la licence et les adresses, à gauche du code-barres
    fw = sheet.barcode.x0 - 40 * k - T.x0
    lic = W.lines(body, content["licence"], fw, bs)
    urls = [SITE]
    if strong.width(DEPOT, bs) <= fw:
        urls.append(DEPOT)
    else:
        cut = DEPOT.rindex("/") + 1
        urls += [DEPOT[:cut], DEPOT[cut:]]
    fh = body.cap_height(bs) + (len(lic) - 1) * lead + bs * 1.75 + (len(urls) - 1) * lead
    fy = T.y1 - fh
    # l'auteur : dans le sol s'il y tient, sinon dans le ciel, sous le cadre
    src, bio = content["auteur"]
    dp = bs * 8.3
    tx = T.x0 + dp + 16 * k
    bl = W.lines(body, bio, T.x1 - tx, bs)
    ah = max(dp, body.cap_height(bs) + (len(bl) - 1) * lead + bs * 1.75)
    in_ground = scene == "couchant" and ground + 24 * k + ah + 20 * k <= min(fy, sheet.barcode.y0)
    if in_ground:
        ay = ground + 24 * k + (min(fy, sheet.barcode.y0) - (ground + 24 * k) - ah) * 0.42
    else:
        ay = bottom + 27 * k
    tone = th["sol"] if in_ground else th["corps"]
    ops.append({"image": author_photo(HERE / src, FORET if in_ground or scene != "geant" else CANOPEE,
                                      CMJN[FORET if in_ground or scene != "geant" else CANOPEE]),
                "rect": (T.x0, ay, dp, dp), "paths": []})
    sheet.images.append((src, ops[-1]["image"]["size"][0] / (dp / IN)))
    end = W.block(body, bl, bs, lead, tx, ay, tone)
    W.put(strong, SITE_AUTEUR, bs, tx, end + bs * 1.75, tone)
    end = W.block(body, lic, bs, lead, T.x0, fy, th["sol"])
    for i, u in enumerate(urls):
        W.put(strong, u, bs, T.x0, end + bs * 1.75 + i * lead, th["sol"])
    return ops + W.ops, {"bas_du_cadre": bottom, "auteur_dans_le_sol": in_ground, "corps_texte_pt": round(bs, 1),
                         "bas_texte_ciel": bottom if in_ground else ay + ah, "haut_du_pied": min(fy, sheet.barcode.y0)}


# --------------------------------------------------------------------------- contrôle

def check(sheet, ops, pdf, cmyk_pdf, need_spine=True):
    """Fonds perdus, zones de sécurité, code-barres, encrage, polices : renvoie la liste
    des défauts (vide si tout va bien)."""
    bad = []
    inside = lambda a, b: a.x0 >= b.x0 - 0.01 and a.y0 >= b.y0 - 0.01 and a.x1 <= b.x1 + 0.01 and a.y1 <= b.y1 + 0.01
    zones = {"premiere": sheet.front.inset(0.25 * IN)}
    if sheet.back:
        zones["quatrieme"] = zones["cadre"] = sheet.back.inset(0.25 * IN)
        zones["tranche"] = sheet.spine.inset(0.0625 * IN, 0.25 * IN)
    for where, text, B in sheet.texts:
        if not inside(B, zones[where]):
            bad.append(f"« {text} » sort de la zone sûre ({where})")
        if sheet.barcode and where in ("quatrieme", "cadre"):
            C = sheet.barcode.inset(-0.06 * IN)
            if B.x1 > C.x0 and B.x0 < C.x1 and B.y1 > C.y0 and B.y0 < C.y1:
                bad.append(f"« {text} » mord sur le code-barres")
    for name, ppi in sheet.images:
        if ppi < 300:
            bad.append(f"{name} : {ppi:.0f} ppp à la taille imprimée")
    if sheet.back:
        G, t = ink_box(ops[0]["paths"][0]), ops[0].get("transform") or (1, 0, 0, 1, 0, 0)
        xs = sorted(t[0] * x + t[4] for x in (G.x0, G.x1))
        if xs[0] > 0.01 or xs[1] < sheet.W - 0.01 or G.y0 > 0.01 or G.y1 < sheet.H - 0.01:
            bad.append("le fond ne couvre pas le fond perdu")
        out = subprocess.run(["pdfinfo", str(cmyk_pdf)], capture_output=True, text=True, check=True).stdout
        w, h = (float(v) for v in re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", out).groups())
        if abs(w - sheet.W) > 0.1 or abs(h - sheet.H) > 0.1:
            bad.append(f"page de {w} × {h} pt au lieu de {sheet.W:.1f} × {sheet.H:.1f}")
        fonts = subprocess.run(["pdffonts", str(cmyk_pdf)], capture_output=True, text=True, check=True).stdout.split("\n")[2:]
        if any(f.strip() for f in fonts):
            bad.append("le PDF contient une police : les textes devraient être en tracés")
    for c, recipe in CMJN.items():
        if sum(recipe) > 2.4 + 1e-9:
            bad.append(f"{c} : {sum(recipe):.0%} d'encre")
    return bad


def guides(sheet):
    b, sw = 0.125 * IN, max(sheet.W / 1100, 0.6)
    trim = Box(b, b, sheet.W - b, sheet.H - b)
    folds = [f"M{x:.2f} 0 L{x:.2f} {sheet.H:.2f}" for x in (sheet.spine.x0, sheet.spine.x1)]
    safe = [sheet.back.inset(b).path(), sheet.front.inset(b).path(), sheet.spine.inset(0.0625 * IN, b).path()]
    return [{"stroke": "#00C8FF", "width": sw * 1.5, "paths": [trim.path(), *folds]},
            {"stroke": "#FFFFFF", "width": sw, "dash": [sw * 5, sw * 3], "paths": safe},
            {"stroke": "#FF00E6", "width": sw * 0.7, "paths": [B.path() for _, _, B in sheet.texts]},
            ink([sheet.barcode.path()], BLANC),
            {"stroke": "#000000", "width": sw, "paths": [sheet.barcode.path()]}]


# --------------------------------------------------------------------------- assemblage

def raster(pdf, out, dpi=None, size=None):
    cmd = ["pdftoppm", "-png", "-singlefile"] + (["-r", str(dpi)] if dpi else ["-scale-to-x", str(size[0]), "-scale-to-y", str(size[1])])
    subprocess.run(cmd + [str(pdf), str(out)], check=True)
    return Path(f"{out}.png")


def subtitle_of(edition):
    import yaml
    return yaml.safe_load((ROOT / "templates/editions.yaml").read_text(encoding="utf-8"))["editions"][edition]["subtitle"]


def build_jacket(book, scene, pages, out):
    cfg = LIVRES[book]
    sheet = jacket(cfg["coupe"], pages, cfg["papier"])
    values, raw = counts()
    content = parse_back(cfg["quatrieme"], values)
    art, front, ground, (back, info) = compose_front(sheet, scene, subtitle_of(cfg["edition"]), cfg["miroir"],
                                                     lambda sol: compose_back(sheet, scene, content, sol))
    s_art, spine = compose_spine(sheet, scene, ground)
    ops = art + s_art + front + spine + back
    stem = out / f"couverture-2027-{book}"
    meta = dict(title=f"Dictionnaire de Bitcoin, édition 2027 : couverture ({book})", author=AUTEUR)
    rgb, cmyk = Path(f"{stem}.pdf"), Path(f"{stem}-cmjn.pdf")
    write_pdf(rgb, sheet.W, sheet.H, ops, **meta)
    write_pdf(cmyk, sheet.W, sheet.H, ops, cmyk_map=CMJN, **meta)
    raster(rgb, stem, dpi=150)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        g = Path(tmp) / "g.pdf"
        write_pdf(g, sheet.W, sheet.H, ops + guides(sheet))
        raster(g, f"{stem}-gabarit", dpi=100)
    s = sheet.spine.w / IN
    return {"livre": book, "scene": scene, "coupe_po": list(cfg["coupe"]), "pages": pages, "papier": cfg["papier"],
            "epaisseur_page_po": EPAISSEUR[cfg["papier"]], "dos_po": round(s, 4), "dos_mm": round(s * 25.4, 2), "fond_perdu_po": 0.125,
            "fichier_po": [round(sheet.W / IN, 4), round(sheet.H / IN, 4)], "chiffres": raw, **info,
            "defauts": check(sheet, ops, rgb, cmyk)}


def build_front(book, scene, kind, out):
    """La première seule : page de couverture du PDF, ou couverture de l'ebook (1 600 × 2 560 px)."""
    cfg = LIVRES[book]
    w, h = (c * IN for c in cfg["coupe"])
    if kind == "ebook":
        h = w * 1.6
    sheet = single(w, h)
    art, front, *_ = compose_front(sheet, scene, subtitle_of(cfg["edition"]), cfg["miroir"])
    stem = out / f"couverture-2027-{book}-{kind}"
    pdf = Path(f"{stem}.pdf")
    write_pdf(pdf, w, h, art + front, title=f"Dictionnaire de Bitcoin, édition 2027 ({book})", author=AUTEUR)
    if kind == "ebook":
        from PIL import Image
        png = raster(pdf, stem, size=(1600, 2560))
        Image.open(png).convert("RGB").save(f"{stem}.jpg", quality=93, subsampling=0)
        png.unlink()
        pdf.unlink()
    return {"livre": book, "piece": kind, "defauts": check(sheet, art + front, pdf, None)}


def build_share(out):
    """Image de partage du site (Open Graph), 1 200 × 630 px : le panorama, le titre dans le sol."""
    th, sheet = THEMES["couchant"], single(1200, 630)
    T = Box(64, 48, 64 + 640, 630 - 48)
    f, u = face(62, 900), T.w / 432.0
    cap = f.cap_height(title_size(T))
    W = Writer(sheet, "premiere")
    y1 = T.y1 - 19 * u - cap * 1.135 - 13 * u
    foot = title_block(W, T, th, y1, subtitle_of("complete"))
    au, size = face(75, 800), 44
    W.put(au, AUTEUR, size, 1200 - 64 - ink_box(au.path(AUTEUR, size, 0, 0)).w, foot, th["texte"], optical=True)
    ground, k = y1 - cap - 30, 0.8
    x0 = 664
    art = sc.couchant(Box(x0, 0, x0 + 504 * k, 630), Box(0, 0, 1200, 630), k, ground, back=Box(-20, 0, x0 - 6, 630))
    stem = out / "couverture-2027-partage"
    pdf = Path(f"{stem}.pdf")
    write_pdf(pdf, 1200, 630, art + W.ops)
    raster(pdf, stem, size=(1200, 630))
    pdf.unlink()
    return {"livre": "site", "piece": "partage", "defauts": check(sheet, [], pdf, None)}


def build_icon(out):
    """L'icône du site : un baobab devant le soleil, dans un carré Mandarine."""
    P = sc.Posed(sc.forest([(1, sc.LARGE)])[0], 32, 66, 60)
    layers = [(MANDARINE, "M0 0H64V64H0Z"), (CRETE, sc.g.path(sc.Point(32, 33).buffer(20, 32), 0.02)),
              (CANOPEE, sc.g.path(P.shape.buffer(0.35).buffer(-0.15), 0.12, min_area=0.5))]
    body = "".join(f'<path fill="{c}" d="{d}"/>' for c, d in layers)
    (out / "favicon.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">{body}</svg>\n', encoding="utf-8")
    pdf = out / "favicon.pdf"
    write_pdf(pdf, 64, 64, [ink([Box(0, 0, 64, 64).path()], MANDARINE)] + [ink([d], c) for c, d in layers[1:]])
    for px in (32, 180, 512):
        raster(pdf, out / f"favicon-{px}", size=(px, px))
    pdf.unlink()
    return {"livre": "site", "piece": "icone", "defauts": []}


def run(job):
    fn, args = job
    return {"jaquette": build_jacket, "premiere": build_front, "partage": build_share, "icone": build_icon}[fn](*args)


def pages_of(book, given):
    """Nombre de pages : l'option, sinon le PDF intérieur s'il est construit, sinon la fiche KDP."""
    if given:
        return given, "option"
    pdf = ROOT / "build" / LIVRES[book]["pdf"]
    if pdf.exists():
        out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
        return int(re.search(r"Pages:\s+(\d+)", out).group(1)), str(pdf.relative_to(ROOT))
    return LIVRES[book]["pages"], "docs/edition-2027/kdp/README.md"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pages-complet", type=int, help="nombre de pages du gros broché (défaut : le PDF de build/, sinon 730)")
    ap.add_argument("--pages-essentiel", type=int, help="nombre de pages du poche (défaut : le PDF de build/, sinon 302)")
    ap.add_argument("--scene", choices=THEMES, default="couchant", help="exécution de la première")
    ap.add_argument("--seulement", choices=LIVRES, help="un seul livre")
    ap.add_argument("--pieces", default="jaquette,premiere,ebook,site", help="pièces à produire, séparées par des virgules")
    ap.add_argument("--sortie", default=str(HERE / "export"), help="dossier de sortie")
    a = ap.parse_args()
    out = Path(a.sortie)
    out.mkdir(parents=True, exist_ok=True)
    pieces, jobs, origin = a.pieces.split(","), [], {}
    for book in ([a.seulement] if a.seulement else LIVRES):
        pages, origin[book] = pages_of(book, a.pages_complet if book == "complet" else a.pages_essentiel)
        if "jaquette" in pieces:
            jobs.append(("jaquette", (book, a.scene, pages, out)))
        jobs += [("premiere", (book, a.scene, p, out)) for p in ("premiere", "ebook") if p in pieces]
    if "site" in pieces and not a.seulement:
        jobs += [("partage", (out,)), ("icone", (out,))]
    with ProcessPoolExecutor(max_workers=max(1, min(4, len(jobs)))) as ex:
        done = list(ex.map(run, jobs))
    for d in done:
        if "dos_po" in d:
            d["pages_lues_dans"] = origin[d["livre"]]
    if not a.seulement and "jaquette" in pieces:
        (out / "dimensions.json").write_text(json.dumps([d for d in done if "dos_po" in d], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    failed = False
    for d in done:
        name = f"{d['livre']} ({d.get('piece', 'jaquette')})"
        if "dos_po" in d:
            print(f"{name} : {d['pages']} pages ({d['pages_lues_dans']}), dos {d['dos_po']} po = {d['dos_mm']} mm, fichier {d['fichier_po']} po")
        for x in d["defauts"]:
            failed = True
            print(f"  DÉFAUT {name} : {x}")
        if not d["defauts"]:
            print(f"  {name} : contrôles passés")
    sys.exit(1 if failed else 0)
