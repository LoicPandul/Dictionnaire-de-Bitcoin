#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["uharfbuzz>=0.40", "pillow>=10", "numpy>=1.26"]
# ///
"""Couvertures de l'édition 2027 du Dictionnaire de Bitcoin.

Décline la même couverture pour les deux livres imprimés chez KDP : le broché complet
(7 × 10 po, couleur standard) et le poche « essentiel » (5 × 8 po, noir et blanc), avec
leur quatrième, leur tranche et leur fond perdu ; puis la première de chaque ebook, l'image
de partage du site et des aperçus.

    uv run design/couverture/build.py              # livres français
    uv run design/couverture/build.py --lang en    # livres anglais, dans export/en/

Le dessin est le même dans chaque langue ; les textes sont dans TEXTES et dans quatrieme-*.md.

Le nombre de pages, qui fixe la tranche, est lu dans les livres construits (build/) ;
--pages-complet et --pages-essentiel le donnent à la main.

Sorties dans design/couverture/export/, pour <livre> = complet ou essentiel :
  couverture-2027-<livre>-cmjn.pdf     à déposer chez KDP (CMJN, recettes de la charte)
  couverture-2027-<livre>.pdf, .png    même couverture en RVB, et son aperçu à 150 ppp
  couverture-2027-<livre>-licence-ouverte-cmjn.pdf, .png   variante du pied de quatrième
  couverture-2027-<livre>-gabarit.png  coupe, plis, zones sûres, code-barres
  couverture-2027-<livre>-kindle.jpg   première de l'ebook (1 600 × 2 560)
  couverture-2027-partage.png (1 200 × 630), favicon.svg et favicon-32/180/512.png,
  apercus/, dimensions.json
Une traduction a les mêmes fichiers, nommés couverture-2027-<langue>-…, sans la variante du pied
de quatrième, ni l'image de partage et le favicon, qui sont ceux du site.

Dépendances système : pdftoppm et pdfinfo (poppler).  Aucune police installée
n'est nécessaire : les textes sont convertis en tracés depuis assets/fonts/.
"""
import argparse
import json
import math
import random
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import banian_reel  # noqa: E402
import baobab  # noqa: E402
from arbres import VARIANTS  # noqa: E402
from banyan import GENESIS, smooth_noise  # noqa: E402
from crown import Crown  # noqa: E402
from pdfwriter import write_pdf  # noqa: E402
from typeset import Face, Profile, wrap_runs  # noqa: E402

IN = 72.0
ARCHIVO = ROOT / "assets" / "fonts" / "Archivo-Variable.ttf"
ARCHIVO_IT = ROOT / "assets" / "fonts" / "Archivo-Italic-Variable.ttf"

# Charte 2027 (design/charte-2027.md, section 2) : hex écran et recettes CMJN
MANDARINE, FORET, CANOPEE = "#FD550A", "#015D47", "#0B2E25"
BLANC, CRETE, ENCRE = "#FFFFFF", "#E0F354", "#0B231D"
CMJN = {MANDARINE: (0, 0.75, 1, 0), FORET: (0.90, 0, 0.70, 0.65), CANOPEE: (0.80, 0, 0.65, 0.95),
        BLANC: (0, 0, 0, 0), CRETE: (0.15, 0, 0.80, 0), ENCRE: (0, 0, 0, 1)}
TEXTE = ENCRE   # les textes posés sur la Mandarine (5,09 : 1)

AUTHOR = "Loïc Morel"
YEAR = "2027"
URLS = ("github.com/LoicPandul/Dictionnaire-de-Bitcoin", "pandul.fr")

# Les deux livres imprimés, les mêmes dans chaque langue
LIVRES = {
    "complet": {"coupe": (7.0, 10.0), "papier": "couleur standard"},
    "essentiel": {"coupe": (5.0, 8.0), "papier": "blanc"},
}
# Ce que la couverture écrit, par langue.  `titre` : les mots de chacune des deux lignes.  Les
# sous-titres sont ceux de templates/editions.yaml et de templates/<langue>/book.yaml.
# `licence_ouverte` : la formule du pied de la quatrième (quatrieme-*.md), et sa variante ; sans
# cette clé, la langue n'a pas de variante.
TEXTES = {
    "fr": {
        "titre": (("DICTIONNAIRE",), ("DE", "BITCOIN")),
        "edition": f"Édition {YEAR}",
        "document": f"Dictionnaire de Bitcoin, édition {YEAR} : couverture",
        "site": "dictionnaire-bitcoin.com",
        "licence_ouverte": ("Un projet ouvert sous licence", "Un projet sous licence ouverte"),
        "complet": {"sous_titre": "Tout le vocabulaire technique de Bitcoin", "quatrieme": "quatrieme-complet.md",
                    "pdf": "build/complete/dictionnaire-de-bitcoin.pdf"},
        "essentiel": {"sous_titre": "L'essentiel en définitions courtes", "quatrieme": "quatrieme-essentiel.md",
                      "pdf": "build/essentiel/dictionnaire-de-bitcoin-essentiel.pdf"},
    },
    "en": {
        "titre": (("BITCOIN",), ("DICTIONARY",)),
        "edition": f"{YEAR} edition",
        "document": f"Bitcoin Dictionary, {YEAR} edition: cover",
        "site": "dictionnaire-bitcoin.com/en",
        "complet": {"sous_titre": "The complete technical vocabulary of Bitcoin", "quatrieme": "quatrieme-complet-en.md",
                    "pdf": "build/en/complete/bitcoin-dictionary.pdf"},
        "essentiel": {"sous_titre": "The essentials in short definitions", "quatrieme": "quatrieme-essentiel-en.md",
                      "pdf": "build/en/essentiel/bitcoin-dictionary-essentials.pdf"},
    },
}
LANGUE = "fr"
# Le titre français fixe le corps et la chasse du titre ; une traduction garde le corps, dont dépend
# le dessin de l'arbre, et élargit la chasse jusqu'à la même largeur.
TITRE_REPERE, CHASSE_TITRE = TEXTES["fr"]["titre"][0][0], 62
# Épaisseur d'une page, en pouces : https://kdp.amazon.com/en_US/help/topic/G201953020, confirmée par
# https://kdp.amazon.com/cover-calculator (1,351 po pour 600 pages en couleur standard).
EPAISSEUR = {"blanc": 0.002252, "creme": 0.0025, "couleur standard": 0.002252, "couleur premium": 0.002347}

MERKLE_NODES = True     # disques aux fourches (les nœuds de l'arbre de Merkle)
ARBRE = "allee"          # allee, grandidieri, digitata (baobab.py) ; d (banian_reel.py), a, b, c (arbres.py), merkle (version 1)

_faces = {}


def face(wdth=100, wght=400, italic=False):
    key = (wdth, wght, italic)
    if key not in _faces:
        _faces[key] = Face(ARCHIVO_IT if italic else ARCHIVO, wdth=wdth, wght=wght)
    return _faces[key]


def textes():
    return TEXTES[LANGUE]


def chasse(texte, size, largeur, wght, mini, maxi=125, tracking=0.0):
    """Chasse d'Archivo, entre `mini` et `maxi`, qui donne à `texte` la largeur voulue."""
    for _ in range(20):
        milieu = (mini + maxi) / 2
        if Face(ARCHIVO, wdth=milieu, wght=wght).width(texte, size, tracking) > largeur:
            maxi = milieu
        else:
            mini = milieu
    return mini


def chasse_titre(size, tw, tracking):
    """Chasse du titre de la première : sa plus longue ligne prend la largeur `tw`."""
    if LANGUE == "fr":
        return CHASSE_TITRE
    ligne = max((" ".join(mots) for mots in textes()["titre"]), key=len)
    return chasse(ligne, size, tw, 900, CHASSE_TITRE, tracking=tracking)


def op(paths, fill=TEXTE, transform=None):
    return {"fill": fill, "paths": [p for p in paths if p], "transform": transform}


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

    def inset(self, l, t, r, b):
        return Box(self.x0 + l, self.y0 + t, self.x1 - r, self.y1 - b)

    def path(self):
        return f"M{self.x0:.2f} {self.y0:.2f} L{self.x1:.2f} {self.y0:.2f} L{self.x1:.2f} {self.y1:.2f} L{self.x0:.2f} {self.y1:.2f}Z"


@dataclass
class Layout:
    name: str
    W: float
    H: float
    back: Box | None       # face visible (après coupe, ou sur le carton du relié)
    back_text: Box | None  # zone des textes
    spine: Box | None
    spine_text: Box | None
    front: Box
    front_text: Box
    barcode: Box | None
    guides: list            # (type, géométrie) pour le gabarit de contrôle
    info: dict
    title_ratio: float = 1.0  # largeur du titre / largeur de la zone de texte
    subtitle: str = ""
    back_text_md: str = ""    # texte de la quatrième, dans la syntaxe de quatrieme-*.md


# --------------------------------------------------------------------------- formats

def paperback(name, pages, licence_ouverte=False):
    livre, mots = LIVRES[name], textes()[name]
    b, (tw, th), paper = 0.125, livre["coupe"], livre["papier"]
    pages += pages % 2                    # KDP arrondit au nombre pair supérieur
    s = pages * EPAISSEUR[paper]
    W, H = (2 * b + 2 * tw + s) * IN, (th + 2 * b) * IN
    xb0, xs0, xs1, xf1 = b * IN, (b + tw) * IN, (b + tw + s) * IN, (b + 2 * tw + s) * IN
    y0, y1 = b * IN, (b + th) * IN
    back, spine, front = Box(xb0, y0, xs0, y1), Box(xs0, y0, xs1, y1), Box(xs1, y0, xf1, y1)
    e = tw / 5.5                          # marges à l'échelle du format ; 0,39 po au moins
    m, mi = max(0.42 * e, 0.39) * IN, max(0.375 * e, 0.39) * IN
    barcode = Box(xs0 - 2.25 * IN, y1 - 1.45 * IN, xs0 - 0.25 * IN, y1 - 0.25 * IN)
    q = 0.125 * IN
    guides = [("trim", Box(xb0, y0, xf1, y1)), ("fold", xs0), ("fold", xs1),
              ("safe", back.inset(q, q, q, q)), ("safe", front.inset(q, q, q, q)),
              ("safe", spine.inset(0.0625 * IN, q, 0.0625 * IN, q)), ("barcode", barcode)]
    info = {"format": "KDP broché", "coupe_po": [tw, th], "fond_perdu_po": b, "pages": pages, "papier": paper,
            "tranche_po": round(s, 4), "taille_fichier_po": [round(W / IN, 4), round(H / IN, 4)]}
    text = (HERE / mots["quatrieme"]).read_text(encoding="utf-8")
    if licence_ouverte:
        assert textes()["licence_ouverte"][0] in text, f"pied de la quatrième à relire : {mots['quatrieme']}"
        text = text.replace(*textes()["licence_ouverte"])
    return Layout(name, W, H, back, back.inset(m, m, m, m), spine, spine.inset(q, m, q, m),
                  front, front.inset(mi, m, m, m), barcode, guides, info,
                  subtitle=typo(mots["sous_titre"]), back_text_md=text)


def kindle(name):
    # 1 600 × 2 560 px, rapport 1,6.
    W, H = 5.5 * IN, 5.5 * 1.6 * IN
    front = Box(0, 0, W, H)
    m = 0.42 * IN
    return Layout(f"{name}-kindle", W, H, None, None, None, None, front, front.inset(m, m, m, m), None, [],
                  {"format": "Kindle", "pixels": [1600, 2560]}, subtitle=typo(textes()[name]["sous_titre"]))


def share():
    # Image de partage du site (Open Graph), 1 200 × 630 px rendue à 2 px par point.
    W, H = 600.0, 315.0
    front = Box(0, 0, W, H)
    return Layout("partage", W, H, None, None, None, None, front, front.inset(150, 24, 150, 26), None, [],
                  {"format": "Open Graph", "pixels": [1200, 630]}, subtitle=typo(textes()["complet"]["sous_titre"]))


# --------------------------------------------------------------------------- première

def compose_front(L):
    """Titre, année, sous-titre, auteur.  Renvoie (ops, piliers, sol des piliers, zones libres, info)."""
    T = L.front_text
    tr = -0.005
    tw = T.w * L.title_ratio
    size = tw / face(CHASSE_TITRE, 900).width(TITRE_REPERE, 1, tr)
    ft = face(chasse_titre(size, tw, tr), 900)
    sub_f, au_f = face(75, 620), face(75, 800)
    sub_size = min(size * 0.36, tw / sub_f.width(L.subtitle, 1))
    au_size = size * 0.5                   # l'auteur dans la police du titre, lisible en vignette
    base_au = T.y1
    base_sub = base_au - size * 0.74
    base2 = base_sub - size * 0.58
    base1 = base2 - size * 0.86
    x_end = T.x0 + tw
    # les mots d'une ligne (« DE BITCOIN ») sont séparés d'un espace élargi d'un tiers
    gap = ft.width(" ", size) * 1.35
    lignes = []
    for mots, base in zip(textes()["titre"], (base1, base2)):
        x, ligne = T.x0, []
        for mot in mots:
            ligne += ft.glyphs(mot, size, x, base, tr)
            x += ft.width(mot, size, tr) + gap
        lignes.append(ligne)
    g1, g2 = lignes
    # l'édition, sur la ligne de l'auteur, calée à droite du titre
    y_size = au_size * 0.62
    ed = textes()["edition"]
    year = au_f.path(ed, y_size, x_end - au_f.width(ed, y_size), base_au)

    prof = Profile([p for g in g1 for p in g[4]])
    pillars = []
    for ch, _, _, _, polys in g1:          # un fût sur chaque I de la première ligne
        if ch == "I":
            xs = [p[0] for poly in polys for p in poly]
            ys = [p[1] for poly in polys for p in poly]
            # le pied du tronc s'arrête un peu au-dessus du I (de l'air entre l'arbre et le titre)
            pillars.append(((min(xs) + max(xs)) / 2, max(xs) - min(xs), min(ys) - size * (0.26 if ARBRE == "merkle" else 0.38)))

    def ink_left(f, text, s):                 # bord gauche de l'encre de la première lettre
        return min(p[0] for poly in f.glyphs(text[0], s, 0, 0)[0][4] for p in poly)

    # sous-titre et auteur alignés à l'œil sur l'encre de la première lettre du titre, pas sur la chasse
    x0 = T.x0 + ink_left(ft, textes()["titre"][0][0], size)
    if LANGUE != "fr":                     # une traduction s'arrête à l'encre de la dernière lettre du titre
        droite = max(p[0] for g in g1 + g2 for poly in g[4] for p in poly)
        encre = [p[0] for g in sub_f.glyphs(L.subtitle, sub_size, 0, 0) for poly in g[4] for p in poly]
        sub_size *= min(1, (droite - x0) / (max(encre) - min(encre)))
    x_sub, x_au = x0 - ink_left(sub_f, L.subtitle, sub_size), x0 - ink_left(au_f, AUTHOR, au_size)
    ops = [op([" ".join(g[3] for g in g1 + g2)]), op([year]),
           op([sub_f.path(L.subtitle, sub_size, x_sub, base_sub)]),
           op([au_f.path(AUTHOR, au_size, x_au, base_au)])]
    clear = [Box(T.x0 - 6, prof.min - 2, x_end + 6, L.H)]
    elargi = {} if LANGUE == "fr" else {"titre_chasse": round(chasse_titre(size, tw, tr), 1)}
    return ops, pillars, prof.min, clear, {"titre_corps_pt": round(size, 1), **elargi, "annee_corps_pt": round(y_size, 1)}


# --------------------------------------------------------------------------- quatrième

def parse_back(text):
    """Blocs de quatrieme-*.md : « # » accroche, « ## » intertitre, « - » liste,
    « > tête | catégorie » puis « >> » version courte et « > » extrait de la
    version développée, « ![](photo) texte » portrait et texte sur l'auteur.  Le
    dernier paragraphe (la licence et l'adresse du dépôt) va en pied de page."""
    blocks = []
    for chunk in text.strip().split("\n\n"):
        lines = chunk.strip().split("\n")
        if lines[0].startswith("> ## "):            # carte Crête : un intertitre et sa liste
            blocks.append(("carte", (lines[0][5:].strip(), [ln[4:] for ln in lines[1:] if ln.startswith("> - ")])))
            continue
        if lines[0].startswith("> "):
            head, cat = [t.strip() for t in lines[0][2:].split("|")]
            short = " ".join(ln[3:] for ln in lines[1:] if ln.startswith(">> "))
            long = " ".join(ln[2:] for ln in lines[1:] if ln.startswith("> "))
            blocks.append(("extrait", (head, cat, short, long)))
            continue
        if all(ln.startswith("- ") for ln in lines):
            blocks.append(("liste", [ln[2:] for ln in lines]))
            continue
        text = " ".join(lines).strip()
        m = re.match(r"!\[[^\]]*\]\(([^)]+)\)\s*(.*)", text)
        if m:
            blocks.append(("auteur", (m.group(1), m.group(2))))
            continue
        if text.startswith("# "):
            blocks.append(("lead", text[2:]))
        elif text.startswith("## "):
            blocks.append(("h", text[3:]))
        else:
            blocks.append(("p", text))
    return blocks


def words_with_style(text):
    """Mots séparés par des espaces ; chaque mot est une liste de segments
    (texte, italique), car « *sidechains*… » mélange deux styles sans espace."""
    words, italic = [], False
    for token in text.split(" "):
        runs = []
        for part in re.split(r"(\*)", token):
            if part == "*":
                italic = not italic
            elif part:
                runs.append((part, italic))
        if runs:
            words.append(runs)
    return words


def wrap_no_widow(words, width, measure, space):
    """Coupe en lignes sans laisser un mot seul sur la dernière ligne."""
    lines = wrap_runs(words, width, measure, space)
    w = width
    while len(lines) > 1 and len(lines[-1]) == 1 and w > width * 0.8:
        w -= width * 0.02
        lines = wrap_runs(words, w, measure, space)
    return lines


def set_runs(lines, x0, y, size, leading, faces):
    """Tracés d'un paragraphe composé au fer à gauche ; renvoie (chemins, y final)."""
    space = faces[False].width(" ", size)
    paths = []
    for line in lines:
        x, base, parts = x0, y + size * 0.95, []
        for j, word in enumerate(line):
            if j:
                x += space
            for t, it in word:
                parts.append(faces[it].path(t, size, x, base))
                x += faces[it].width(t, size)
        paths.append(" ".join(parts))
        y += leading
    return paths, y


def typo(text):
    """Apostrophes typographiques pour la couverture (le livre garde l'apostrophe droite)."""
    return text.replace("'", "\u2019")


def compose_back(L, unit):
    """Quatrième de couverture, depuis quatrieme-*.md : accroche, liste sur une carte
    Crête, quelques mots sur l'auteur, et en pied, à gauche du code-barres, la licence et
    l'adresse du site et du dépôt."""
    T = L.back_text
    lead_f = h_f = face(75, 800)
    body = {False: face(100, 470), True: face(100, 470, italic=True)}
    strong = {False: face(92, 580), True: face(92, 580, italic=True)}
    bs = unit * 0.16                      # corps du texte : 10,5 pt sur le broché
    lead_size, h_size = unit * 0.47, bs * 1.28
    lead_lead, leading = lead_size * 1.04, bs * 1.42
    col = T.w

    def meas(word, s=bs, f=body):
        return sum(f[it].width(t, s) for t, it in word)

    def wrap(text, width, s=bs, f=body):
        return wrap_no_widow(words_with_style(typo(text)), width, lambda w: meas(w, s, f), f[False].width(" ", s))

    indent = bs * 1.15
    u_f, us = face(100, 600), bs * 0.95
    blocks = parse_back(L.back_text_md)
    foot_text = blocks.pop()[1] if blocks and blocks[-1][0] == "p" else None
    # chaque bloc : (type, contenu, hauteur visible, blanc imposé après ou None)
    items = []
    for kind, content in blocks:
        if kind == "lead":
            lines = wrap_runs(typo(content).split(" "), col, lambda t: lead_f.width(t, lead_size), lead_f.width(" ", lead_size))
            items.append(("lead", lines, lead_size * 0.74 + (len(lines) - 1) * lead_lead, None))
        elif kind == "extrait":
            head, cat, short, long = content
            pad, es = bs * 1.15, bs * (1.0 if long else 1.15)
            inner = col - 2 * pad
            hs, ls = es * (2.9 if long else 2.6), (es * 0.88 if long else 0)   # tête dans la police du titre, étiquettes
            slines, llines = wrap(short, inner, es, strong), (wrap(long, inner, es) if long else [])
            lead_e = es * 1.36
            hgt = (pad * 0.85 + hs + es * 0.9 + ls * 1.5 + len(slines) * lead_e
                   + ((es * 0.7 + ls * 1.5 + len(llines) * lead_e) if llines else 0) + pad * 0.55)
            items.append(("extrait", (head, cat, slines, llines, pad, es, hs, ls, lead_e, hgt), hgt, None))
        elif kind == "carte":
            head, entries = content
            pad = bs * 1.5
            ents = [wrap(e, col - 2 * pad - indent) for e in entries]
            n = sum(len(e) for e in ents)
            list_h = bs * 0.95 + (n - 1) * leading + (len(ents) - 1) * bs * 0.45
            hgt = pad + h_size * 0.95 + bs * 0.9 + list_h + pad * 0.9
            items.append(("carte", (typo(head), ents, pad, hgt), hgt, None))
        elif kind == "h":
            items.append(("h", typo(content), h_size * 1.25 + bs * 0.2, 0.0))   # collé à son bloc
        elif kind == "liste":
            entries = [wrap(e, col - indent) for e in content]
            n = sum(len(e) for e in entries)
            items.append(("liste", entries, bs * 0.95 + (n - 1) * leading + (len(entries) - 1) * bs * 0.25, None))
        elif kind == "auteur":                 # portrait rond, texte et site à sa droite
            src, text = content
            dp = bs * 7.0                     # portrait carré, 1,03 po sur le broché
            tx = dp + bs * 1.2
            lines = wrap(text, col - tx)
            th = bs * 0.95 + (len(lines) - 1) * leading + bs * 0.75 + us
            items.append(("auteur", (src, dp, tx, lines), max(dp, th), None))
        else:
            lines = wrap(content, col)
            gh = "GitHub" in content            # l'adresse du dépôt suit la phrase qui en parle
            items.append(("p", lines, bs * 0.95 + (len(lines) - 1) * leading, bs * 0.8 if gh else None))
            if gh:
                items.append(("url", URLS[0], us * 0.95, None))
    foot = compose_foot(L, foot_text, bs, leading, body, u_f, us) if foot_text else None
    # le même blanc entre tous les blocs ; un demi-blanc au-dessus de l'accroche
    bottom = min(L.barcode.y0, foot["top"] if foot else L.H) - unit * 0.3   # au-dessus du pied et du code-barres
    fixed = sum(ch for _, _, ch, _ in items) + sum(g for _, _, _, g in items[:-1] if g is not None)
    n_gaps = sum(1 for _, _, _, g in items[:-1] if g is None)
    G = min(bs * 4.2, max(bs * 1.3, (bottom - T.y0 - fixed) / (n_gaps + 0.5)))
    top = T.y0 + 0.5 * G if fixed + G * (n_gaps + 0.5) <= bottom - T.y0 else max(T.y0, bottom - fixed - G * n_gaps)
    items = [(kd, c, ch + (g if g is not None else G)) for kd, c, ch, g in items]
    white, ink, label, card, rose, photo, accent, y = [], [], [], [], [], [], [], top
    lab_f = face(100, 650)
    for kind, content, h in items:
        if kind == "lead":
            for i, line in enumerate(content):
                white.append(lead_f.path(" ".join(line), lead_size, T.x0, y + lead_size * 0.74 + i * lead_lead))
        elif kind == "extrait":
            head, cat, slines, llines, pad, es, hs, ls, lead_e, hgt = content
            x = T.x0 + pad
            card.append(Box(T.x0, y, T.x0 + col, y + hgt).path())
            hy = y + pad * 0.85 + hs * 0.74
            ink.append(face(62, 900).path(head, hs, x, hy))
            # catégorie juste après la tête, sur sa ligne de base
            cs = es * 0.95
            ink.append(lab_f.path(cat, cs, x + face(62, 900).width(head, hs) + es * 1.0, hy))
            yy = hy + es * 0.9
            for name, lines, f in [v for v in (("Version courte", slines, strong), ("Version développée", llines, body)) if v[1]]:
                label.append(lab_f.path(name, ls, x, yy + ls * 1.0))
                yy += ls * 1.5
                ps, yy = set_runs(lines, x, yy, es, lead_e, f)
                ink += ps
                yy += es * 0.7
        elif kind == "carte":
            head, ents, pad, hgt = content
            card.append(Box(T.x0, y, T.x0 + col, y + hgt).path())
            x = T.x0 + pad
            accent.append(h_f.path(head, h_size, x, y + pad + h_size * 0.72))
            yy = y + pad + h_size * 0.95 + bs * 0.9
            r = bs * 0.24
            for e in ents:
                cy = yy + bs * 0.95 - body[False].x_height(bs) / 2
                accent.append(f"M{x:.2f} {cy:.2f} a{r:.2f} {r:.2f} 0 1 0 {2 * r:.2f} 0 "
                              f"a{r:.2f} {r:.2f} 0 1 0 -{2 * r:.2f} 0Z")
                ps, yy = set_runs(e, x + indent, yy, bs, leading, body)
                ink += ps
                yy += bs * 0.45
        elif kind == "h":
            white.append(h_f.path(content, h_size, T.x0, y + h_size * 0.95))
        elif kind == "liste":
            yy = y
            r = bs * 0.24
            for e in content:
                cy = yy + bs * 0.95 - body[False].x_height(bs) / 2
                rose.append(f"M{T.x0:.2f} {cy:.2f} a{r:.2f} {r:.2f} 0 1 0 {2 * r:.2f} 0 "
                            f"a{r:.2f} {r:.2f} 0 1 0 -{2 * r:.2f} 0Z")
                ps, yy = set_runs(e, T.x0 + indent, yy, bs, leading, body)
                white += ps
                yy += bs * 0.25
        elif kind == "url":
            white.append(u_f.path(content, us, T.x0, y + us * 0.95))
        elif kind == "auteur":
            src, dp, tx, lines = content
            ps, yy = set_runs(lines, T.x0 + tx, y, bs, leading, body)
            white += ps
            white.append(u_f.path(URLS[1], us, T.x0 + tx, yy - leading + bs * 0.95 + bs * 0.75 + us * 0.95))
            py = y + bs * 0.95 - body[False].cap_height(bs)    # haut du portrait sur les capitales
            photo.append({"image": author_photo(HERE / src), "rect": (T.x0, py, dp, dp), "paths": []})
        else:
            ps, _ = set_runs(content, T.x0, y, bs, leading, body)
            white += ps
        y += h
    if foot:                              # pied, à gauche du code-barres : la licence et l'adresse du dépôt
        white += foot["paths"]
    ops = [op(card, CRETE), op(white), op(rose, CRETE), op(ink, ENCRE), op(label, FORET), op(accent, FORET)] + photo
    clear = [Box(T.x0 - 8, top - unit * 0.3, T.x0 + col + 8, L.H)]
    return ops, clear, {"quatrieme_haut_pt": round(top, 1), "texte_corps_pt": round(bs, 2)}


ICC_CMJN = ("/usr/share/color/icc/colord/FOGRA39L_coated.icc", "/usr/share/color/icc/ghostscript/default_cmyk.icc")


def author_photo(src, bg=FORET):
    """Portrait de l'auteur, au naturel : vraies couleurs de peau, le visage tel qu'il
    est.  Seul le fond bleu d'origine est détouré et remplacé par un aplat de la charte
    (Forêt), et les reflets bleus du fond sur les cheveux et les contours sont retirés.  Pour
    l'impression, le sujet passe en CMJN par un profil FOGRA39 (240 % d'encre au plus,
    comme le reste de la couverture) et le fond prend la recette exacte de la charte."""
    import numpy as np
    from PIL import Image, ImageCms, ImageFilter
    src_im = Image.open(src).convert("RGB")
    w, h = src_im.size                                    # cadrage sur le visage, cheveux compris
    c = round(min(w, h) * 0.8)
    src_im = src_im.crop(((w - c) // 2, 0, (w - c) // 2 + c, c))
    im = np.asarray(src_im).astype(float) / 255
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    blur = lambda a, rad: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(rad))) / 255
    q = (b - r) / (b + 0.05)                              # le fond : là où le bleu domine le rouge, coins sombres compris
    m = blur(np.clip((q - 0.3) / 0.2, 0, 1) * np.clip((b - r - 0.03) / 0.04, 0, 1), 1.2)   # (pas les noirs de la barbe)
    # reflets bleus du fond d'origine dans les mèches et sur les contours : près du fond
    # seulement (les iris et le visage n'y sont pas), un pixel plus bleu que rouge reprend
    # la teinte brune des cheveux s'il est sombre, un gris neutre s'il est clair, à
    # luminosité égale
    near = np.clip(blur(m > 0.5, 14) * 4, 0, 1)
    rows = np.arange(c)[:, None] / c                      # le haut des cheveux touche le bord de l'image,
    near = np.maximum(near, ((rows < 0.05) | (rows > 0.88)) * np.ones((1, c)))   # le t-shirt prend le bleu dans ses ombres
    Y = 0.299 * r + 0.587 * g + 0.114 * b
    near = np.maximum(near, (rows < 0.3) * (Y < 0.3))   # et toutes les mèches sombres, au-dessus des sourcils
    wc = np.clip((b - r + 0.03) / 0.06, 0, 1) * (1 - m) * near
    t = np.clip((Y - 0.35) / 0.3, 0, 1)[..., None]
    brown = np.array([1.24, 0.93, 0.73])                  # brun médian des cheveux, rapporté à sa luminosité
    target = Y[..., None] * ((1 - t) * brown + t)
    subject = np.stack([r, g, b], -1) * (1 - wc[..., None]) + target * wc[..., None]
    bg_rgb = np.array([int(bg[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    rgb = subject * (1 - m[..., None]) + bg_rgb * m[..., None]
    rgb8 = (np.clip(rgb, 0, 1) * 255 + 0.5).astype("uint8")
    sub8 = Image.fromarray((np.clip(subject, 0, 1) * 255 + 0.5).astype("uint8"))
    icc = next((p for p in ICC_CMJN if Path(p).exists()), None)
    if icc:
        cmyk = np.asarray(ImageCms.profileToProfile(sub8, ImageCms.createProfile("sRGB"), icc,
                                                    renderingIntent=ImageCms.Intent.PERCEPTUAL, outputMode="CMYK")) / 255
    else:                                                 # repli sans profil : conversion simple
        k = 1 - subject.max(-1)
        cmy = (1 - subject - k[..., None]) / np.maximum(1 - k[..., None], 1e-6)
        cmyk = np.concatenate([cmy, k[..., None]], -1)
    tot = cmyk.sum(-1)                                    # 240 % d'encre au plus : on retire du CMJ
    over = np.clip(tot - 2.4, 0, None)
    cmy_sum = np.maximum(cmyk[..., :3].sum(-1), 1e-6)
    cmyk[..., :3] *= (1 - over / cmy_sum)[..., None]
    cmyk = cmyk * (1 - m[..., None]) + np.array(CMJN[bg]) * m[..., None]
    cmyk8 = (np.clip(cmyk, 0, 1) * 255 + 0.5).astype("uint8")
    return {"size": (rgb8.shape[1], rgb8.shape[0]), "rgb": rgb8.tobytes(), "cmyk": cmyk8.tobytes(), "icc": icc}


def compose_foot(L, text, bs, leading, body, u_f, us):
    """Pied de la quatrième, à gauche du code-barres et calé sur son bas : la phrase sur
    la licence, puis l'adresse du site et celle du dépôt, coupée sur ses « / » si elle
    est trop longue."""
    T = L.back_text
    fw = L.barcode.x0 - 0.3 * IN - T.x0
    words = words_with_style(typo(text))
    lines = wrap_no_widow(words, fw, lambda w: sum(body[it].width(t, bs) for t, it in w), body[False].width(" ", bs))
    url, parts = [textes()["site"]], URLS[0].split("/")
    cur = parts[0]
    for p in parts[1:]:
        if u_f.width(cur + "/" + p, us) <= fw:
            cur += "/" + p
        else:
            url.append(cur + "/")
            cur = p
    url.append(cur)
    u_lead = us * 1.3
    last = min(L.barcode.y1 - bs * 0.1, T.y1)            # dernière ligne : bas du code-barres, dans la zone de texte
    top = last - (len(url) - 1) * u_lead - us * 0.95 - bs * 0.8 - len(lines) * leading
    paths, y = set_runs(lines, T.x0, top, bs, leading, body)
    for i, u in enumerate(url):
        paths.append(u_f.path(u, us, T.x0, last - (len(url) - 1 - i) * u_lead))
    return {"paths": paths, "top": top}


# --------------------------------------------------------------------------- tranche

def spine_tree(cx, ground, w, h):
    """Pictogramme du banian de la première : une couronne lobée à fond plat sur trois troncs."""
    rw, top, cb = w / 2, ground - h, ground - h * 0.36
    pts = []
    for i in range(41):
        a = math.pi * i / 40
        c = math.cos(a)
        pts.append((cx - rw * 0.86 * c, cb - (cb - top) * 0.84 * (1 - abs(c) ** 2.1) ** (1 / 2.1)))
    paths = ["M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"]
    r = w * 0.15                                # lobes du feuillage le long du bord
    for i in range(7):
        a = math.pi * (0.06 + 0.88 * i / 6)
        c = math.cos(a)
        x = cx - rw * 0.86 * c
        y = cb - (cb - top) * 0.84 * (1 - abs(c) ** 2.1) ** (1 / 2.1)
        y = min(y, cb - r * 0.6)
        paths.append(f"M{x - r:.2f} {y:.2f} A{r:.2f} {r:.2f} 0 1 0 {x + r:.2f} {y:.2f} A{r:.2f} {r:.2f} 0 1 0 {x - r:.2f} {y:.2f}Z")
    # sous la couronne, l'arbre de la première : (position, largeur) de chaque fût
    stems = {"a": [(0.0, 0.16), (-0.62, 0.05), (-0.3, 0.05), (0.58, 0.05)],
             "b": [(0.0, 0.17)],
             "c": [(-0.55, 0.15), (-0.12, 0.09), (0.22, 0.06), (0.5, 0.035)],
             "d": [(0.0, 0.2), (-0.66, 0.035), (-0.46, 0.03), (0.48, 0.03), (0.68, 0.035)]}.get(ARBRE, [(-0.5, 0.075), (-0.1, 0.075), (0.46, 0.075)])
    for f, sw in stems:
        tw = w * sw
        x = cx + f * rw
        paths.append(f"M{x - tw / 2:.2f} {cb - 1:.2f} L{x + tw / 2:.2f} {cb - 1:.2f} "
                     f"L{x + tw * 0.75:.2f} {ground:.2f} L{x - tw * 0.75:.2f} {ground:.2f}Z")
    return paths


def compose_spine(L, unit, start):
    """Tranche lue de haut en bas.  Tranche large : le titre sur une ligne, sur toute la
    longueur, et dessous l'auteur (au début) et l'année (à la fin).  Tranche étroite :
    une seule ligne, titre puis auteur et année."""
    S, sw = L.spine_text, L.spine.w
    f = face(75, 800)
    y_start = max(S.y0, start)
    title = " ".join(mot for ligne in textes()["titre"] for mot in ligne)
    two = sw >= 0.95 * IN
    cx = (L.spine.x0 + L.spine.x1) / 2
    icon, icon_ops = [], []
    y_end = S.y1
    if two:                                    # petit banian au pied de la tranche
        iw = min(sw * 0.62, 0.95 * IN)
        ih = iw * 0.92
        if ARBRE in baobab.VARIANTS:           # le baobab de la première, en réduction
            ih = iw * (1.05 if ARBRE == "digitata" else 1.2)
            draw = baobab.single if ARBRE == "allee" else baobab.VARIANTS[ARBRE]   # l'allée : son grand arbre seul
            layers = draw(cx - iw / 2, S.y1 - 0.05 * IN, iw, ih, random.Random(int(GENESIS, 16) ^ 0xBA0BAB))
            color = {"astre": CRETE, "fond": FORET, "arbre": CANOPEE, "clair": FORET}
            icon_ops = [op(layers[r], color[r]) for r in ("astre", "fond", "arbre", "clair")]
        elif ARBRE == "d":                     # le banian de la première, en réduction
            ih = iw * 0.78
            layers = banian_reel.draw(cx - iw / 2, S.y1 - 0.05 * IN, iw, ih, random.Random(int(GENESIS, 16) ^ 0xD), 0.3)
            icon_ops = [op(paths, {"fond": FORET, "arbre": CANOPEE, "sillon": FORET}[role])
                        for role, paths in layers]
        else:
            icon = spine_tree(cx, S.y1 - 0.05 * IN, iw, ih)
        y_end = S.y1 - ih - 0.28 * IN
    length = y_end - y_start
    if two:
        ratio, gap = 0.5, 0.3                # corps de la 2e ligne et blanc entre les lignes (en corps)
        size = min(length / f.width(title, 1), (sw - 2 * 0.125 * IN) / (0.72 * (1 + ratio) + gap))
        cap, cap2 = f.cap_height(size), f.cap_height(size * ratio)
        v0 = -(cap + gap * size + cap2) / 2 + cap
        v1 = v0 + gap * size + cap2
        ft = f if LANGUE == "fr" else face(chasse(title, size, length, 800, 75), 800)   # le titre occupe la tranche
        paths = [ft.path(title, size, (length - ft.width(title, size)) / 2, v0),
                 f.path(AUTHOR, size * ratio, 0, v1),
                 f.path(YEAR, size * ratio, length - f.width(YEAR, size * ratio), v1)]
    else:
        ratio = 0.62
        meta = f"{AUTHOR}\u2003{YEAR}"
        size = min((length * 0.96) / (f.width(title, 1) + 1.0 + ratio * f.width(meta, 1)),
                   (sw - 2 * 0.0625 * IN) * 0.62 / 0.72)
        v = f.cap_height(size) / 2
        paths = [f.path(title, size, 0, v),
                 f.path(meta, size * ratio, length - f.width(meta, size * ratio), f.cap_height(size * ratio) / 2)]
    t = (0, 1, -1, 0, cx, y_start)              # repère tourné : u le long de la tranche, v en travers
    ops = [op(paths, transform=t)] + ([op(icon, CANOPEE)] if icon else []) + icon_ops
    clear = [Box(L.spine.x0 - 2, y_start - unit * 0.3, L.spine.x1 + 2, L.H)]
    return ops, clear, {"tranche_titre_pt": round(size, 1), "tranche_deux_lignes": two}


# --------------------------------------------------------------------------- assemblage

def compose(L):
    unit = L.front.w / (5.5 * IN) * 66.0      # corps de titre de référence (avant du broché)
    k = unit / 66.0
    text_ops, pillars, _, clear, info = compose_front(L)
    fr, bk = L.front, L.back
    # Le banian entier tient sur la première : un dôme large à fond plat, aux bouts
    # arrondis.  La quatrième et la tranche restent nues.
    rng = random.Random(int(GENESIS, 16) ^ 2027)
    n_top, n_bot = smooth_noise(rng, 6, 0.02, 0.07), smooth_noise(rng, 5, 0.015, 0.045)
    hh = min(fr.h, fr.w * 1.545)
    T = L.front_text
    xl, xr = T.x0 + 10 * k, T.x0 + T.w * L.title_ratio - 10 * k   # la largeur du titre, feuilles comprises
    # bas de la couronne : plus haut pour les banians, dont on doit voir les branches et les racines
    low = {"a": 0.37, "c": 0.36, "b": 0.39}.get(ARBRE, 0.47)
    if L.name == "partage":
        yt, yb = fr.y0 + 0.04 * hh, fr.y0 + (0.29 - (0.47 - low) * 0.45) * hh
    else:
        yt, yb = fr.y0 + 0.06 * hh, fr.y0 + low * hh
    if ARBRE == "b":                           # dôme plus étroit que le titre, centré
        pad = 0.07 * (xr - xl)
        xl, xr = xl + pad, xr - pad
    elif ARBRE in ("a", "c"):                  # feuilles du bord comprises, dans la largeur du titre
        xl, xr = xl + 12 * k, xr - 12 * k
    H = yb - yt
    cxm, half = (xl + xr) / 2, (xr - xl) / 2 + 6 * k
    ym = yb - (0.45 if ARBRE == "b" else 0.3) * H   # les bouts de l'ombrelle, où le dessus rejoint le dessous

    def shape(x, p):
        a = min(1.0, abs(x - cxm) / half)
        return (1 - a ** p) ** (1 / p)

    # Une couronne en ombrelle, plus large que haute : dessus en dôme, dessous presque
    # plat qui remonte vers les bouts.
    def top(x):
        sh = shape(x, 2.0)
        return ym - (ym - yt) * sh + 10 * k * n_top(x) * sh

    def bottom(x):
        sh = shape(x, 2.0 if ARBRE == "b" else 2.6)
        return ym + (yb - ym) * sh + 7 * k * n_bot(x) * sh

    if bk:
        # la quatrième suit la hauteur quand elle manque (7 × 10 po, plus trapu que 5,5 × 8,5)
        b_ops, b_clear, binfo = compose_back(L, min(unit, bk.h / (8.5 * IN) * 66.0))
        s_ops, s_clear, sinfo = compose_spine(L, unit, L.spine_text.y0)
        text_ops += b_ops + s_ops
        clear += b_clear + s_clear
        info.update(binfo)
        info.update(sinfo)

    def in_clear(x, y):
        return any(B.x0 <= x <= B.x1 and B.y0 <= y <= B.y1 for B in clear)

    if ARBRE in baobab.VARIANTS:               # le baobab (baobab.py)
        gy = sorted(pillars)[0][2]
        y_top = fr.y0 + (0.03 if L.name == "partage" else 0.05) * hh
        Hb = gy - y_top
        Sb = xr - xl
        layers = baobab.VARIANTS[ARBRE](xl, gy, Sb, Hb, random.Random(int(GENESIS, 16) ^ 0xBA0BAB))
        color = {"astre": CRETE, "fond": FORET, "arbre": CANOPEE, "clair": FORET}
        ops = [op([Box(0, 0, L.W, L.H).path()], MANDARINE)] + [op(layers[r], color[r]) for r in ("astre", "fond", "arbre", "clair")]
        return ops + text_ops, info

    if ARBRE == "d":                           # le banian d'après photos (banian_reel.py)
        gy = sorted(pillars)[0][2]
        y_top = fr.y0 + (0.0 if L.name == "partage" else 0.02) * hh
        Hd = gy - y_top
        Sd = min((xr - xl + 20 * k) / 1.12, Hd * 1.08)    # les touffes débordent de 6 % de chaque côté
        x0 = cxm - Sd / 2
        layers = banian_reel.draw(x0, gy, Sd, Hd, random.Random(int(GENESIS, 16) ^ 0xD), k)
        color = {"fond": FORET, "arbre": CANOPEE, "sillon": FORET}
        ops = [op([Box(0, 0, L.W, L.H).path()], MANDARINE)] + [op(paths, color[role]) for role, paths in layers]
        return ops + text_ops, info

    kc = max(0.7, min(k, hh / 612))           # feuilles à l'échelle de la hauteur visible
    crown = Crown(L.W, L.H, top, bottom, scale=kc)
    # un arbre par I ; chacun prend la part de couronne entre les milieux de ses voisins
    trunks = sorted(pillars)
    xs = [x for x, _, _ in trunks]
    edges = [xl + 0.05 * (xr - xl)] + [(a + b) / 2 for a, b in zip(xs, xs[1:])] + [xr - 0.06 * (xr - xl)]
    territories = list(zip(edges, edges[1:]))
    depth = 0.2 * (yb - yt)
    branches, dots, _ = crown.trees(trunks, territories, depth, trunk_part=0.38, nodes=MERKLE_NODES, levels=3,
                                       slim=1.0, root=2.0)
    leaves = crown.edge_leaves(step=10.5, size=23.0, vein=0.7, skip=in_clear)
    # les troncs passent devant le feuillage du bord
    ops = [op([Box(0, 0, L.W, L.H).path()], MANDARINE), op([crown.silhouette()], CANOPEE),
           ]
    # feuilles du bord en deux tons, chacune suivie de sa nervure, dans l'ordre de superposition
    tone = random.Random(2027)
    seq = []
    for t, d in leaves:
        if t == "leaf":
            dark = tone.random() < 0.6
            seq.append((CANOPEE if dark else FORET, d))
        else:
            seq.append((FORET if seq[-1][0] == CANOPEE else CANOPEE, d))
    for col, d in seq:
        if ops[-1]["fill"] == col and ops[-1].get("leaf"):
            ops[-1]["paths"].append(d)
        else:
            ops.append({"fill": col, "paths": [d], "transform": None, "leaf": True})
    if ARBRE == "merkle":
        # l'arbre a la couleur de la couronne ; dans la couronne, ses branches sont
        # redessinées en Crête, à partir de la première fourche (la racine de Merkle)
        sil = crown.silhouette()
        pink, pdots, _ = crown.trees(trunks, territories, depth, trunk_part=0.38, nodes=MERKLE_NODES, wscale=1.3,
                                     trunk=False, levels=3)
        ops.append(op(branches + dots, CANOPEE))
        ops.append({"fill": CRETE, "paths": pink + pdots, "transform": None, "clip": sil})
    else:
        g = {"xl": xl, "xr": xr, "cx": cxm, "yb": yb, "gy": trunks[0][2], "pillars": xs, "k": k}
        ops.append(op(VARIANTS[ARBRE](crown, g, random.Random(int(GENESIS, 16) ^ 0xB)), CANOPEE))
    info.update({"feuilles": sum(1 for t, _ in leaves if t == "leaf")})
    return ops + text_ops, info


def guide_ops(L):
    sw = max(L.W / 900, 0.6)
    trim, folds, hinges, safes, texts = [], [], [], [], []
    for kind, g in L.guides:
        if kind == "trim":
            trim.append(g.path())
        elif kind == "fold":
            folds.append(f"M{g:.2f} 0 L{g:.2f} {L.H:.2f}")
        elif kind == "hinge":
            hinges.append(f"M{g:.2f} 0 L{g:.2f} {L.H:.2f}")
        elif kind == "safe":
            safes.append(g.path())
    for B in (L.front_text, L.back_text, L.spine_text):
        if B:
            texts.append(B.path())
    out = [{"stroke": "#00E5FF", "width": sw, "paths": trim + folds},
           {"stroke": "#00E5FF", "width": sw, "dash": [sw * 4, sw * 3], "paths": hinges},
           {"stroke": "#FFE600", "width": sw, "dash": [sw * 5, sw * 3], "paths": safes},
           {"stroke": "#7CFF6B", "width": sw * 0.8, "paths": texts}]
    if L.barcode:
        out.append(op([L.barcode.path()], BLANC))
        out.append({"stroke": "#000000", "width": sw, "paths": [L.barcode.path()]})
    return [o for o in out if o["paths"]]


def with_isbn(png, L, dpi, out):
    """Aperçu de la quatrième avec un faux code-barres à l'emplacement réservé par KDP."""
    from PIL import Image, ImageDraw
    k = dpi / IN
    im = Image.open(png).convert("RGB")
    d = ImageDraw.Draw(im)
    B = L.barcode
    d.rectangle([B.x0 * k, B.y0 * k, B.x1 * k, B.y1 * k], fill="#FFFFFF")
    x, i = B.x0 * k + 0.2 * IN * k, 0
    while x < B.x1 * k - 0.2 * IN * k:
        w = (1, 2, 1, 3, 1, 1, 2)[i % 7] * k * 0.012 * IN
        d.rectangle([x, B.y0 * k + 0.15 * IN * k, x + w, B.y1 * k - 0.3 * IN * k], fill="#000000")
        x += w + (2, 1, 1, 2, 3)[i % 5] * k * 0.012 * IN
        i += 1
    c = im.crop((round(L.back.x0 * k), round(L.back.y0 * k), round(L.back.x1 * k), round(L.back.y1 * k)))
    c.save(out, optimize=True)


def rasterize(pdf, prefix, dpi=None, scale_to=None):
    cmd = ["pdftoppm", "-png", "-singlefile", "-aa", "yes", "-aaVector", "yes"]
    if dpi:
        cmd += ["-r", str(dpi)]
    if scale_to:
        cmd += ["-scale-to-x", str(scale_to[0]), "-scale-to-y", str(scale_to[1])]
    subprocess.run(cmd + [str(pdf), str(prefix)], check=True)
    return Path(str(prefix) + ".png")


def crop(png, box, dpi, out, size=None):
    from PIL import Image
    im = Image.open(png)
    k = dpi / IN
    c = im.crop((round(box.x0 * k), round(box.y0 * k), round(box.x1 * k), round(box.y1 * k)))
    if size:
        c.thumbnail(size, Image.LANCZOS)
    c.save(out, optimize=True)


def favicon(out, tmp):
    """Favicon : le baobab de la tranche, en silhouette Encre sur un carré Mandarine
    (SVG, et PNG en 32, 180 et 512 px)."""
    # fût et couronne plus larges que sur la couverture, pour qu'il se lise à 32 px
    d = baobab.grandidieri(256, 440, 330, random.Random(int(GENESIS, 16) ^ 0xBA0BAB), scale_w=1.45)
    mound = "M48 442 Q256 410 464 442 L464 458 L48 458Z"
    paths = d["fond"] + d["arbre"] + [mound]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
           f'<rect width="512" height="512" fill="{MANDARINE}"/>'
           f'<path fill="{ENCRE}" d="{" ".join(paths)}"/></svg>\n')
    (out / "favicon.svg").write_text(svg, encoding="utf-8")
    pdf = tmp / "favicon.pdf"
    write_pdf(pdf, 512, 512, [op([Box(0, 0, 512, 512).path()], MANDARINE), op(paths, ENCRE)])
    for px in (32, 180, 512):
        rasterize(pdf, out / f"favicon-{px}", scale_to=(px, px))


# --------------------------------------------------------------------------- main

def page_count(name, given):
    """Pages du livre : celles données à la main, sinon celles du PDF construit."""
    if given:
        return given
    pdf = ROOT / textes()[name]["pdf"]
    if not pdf.exists():
        sys.exit(f"{pdf.relative_to(ROOT)} absent : construire le livre, ou donner --pages-{name}.")
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    return int(re.search(r"^Pages:\s+(\d+)", out, flags=re.MULTILINE).group(1))


def build(args):
    out = Path(args.sortie) if args.sortie else HERE / "export" / ("" if LANGUE == "fr" else LANGUE)
    prefixe = f"couverture-{YEAR}-" + ("" if LANGUE == "fr" else f"{LANGUE}-")
    prev = out / "apercus"
    prev.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    manifest = {"arbre": ARBRE}
    title = textes()["document"]
    pages = {"complet": args.pages_complet, "essentiel": args.pages_essentiel}
    for name in LIVRES:
        L = paperback(name, page_count(name, pages[name]))
        ops, info = compose(L)
        manifest[name] = {**L.info, **info}
        stem = f"{prefixe}{name}"
        pdf = out / f"{stem}.pdf"
        write_pdf(pdf, L.W, L.H, ops, title=title, author=AUTHOR)
        write_pdf(out / f"{stem}-cmjn.pdf", L.W, L.H, ops, cmyk_map=CMJN)   # sans métadonnées : KDP n'en veut pas
        rasterize(pdf, out / stem, dpi=150)
        gpdf = tmp / f"{name}-gabarit.pdf"
        write_pdf(gpdf, L.W, L.H, ops + guide_ops(L), title="gabarit")
        rasterize(gpdf, out / f"{stem}-gabarit", dpi=100)
        big = rasterize(pdf, tmp / f"{name}-200", dpi=200)
        crop(big, L.front, 200, prev / f"{name}-avant.png")
        crop(big, L.front, 200, prev / f"{name}-avant-vignette-160.png", (160, 400))
        with_isbn(big, L, 200, prev / f"{name}-dos-isbn.png")
        crop(big, Box(L.spine.x0 - 6, L.spine.y0, L.spine.x1 + 6, L.spine.y1), 200, prev / f"{name}-tranche.png")
        print(f"{name} : {pdf.name}  {manifest[name]}")
        if "licence_ouverte" not in textes():
            continue
        # variante du pied de la quatrième
        V = paperback(name, page_count(name, pages[name]), licence_ouverte=True)
        ops, _ = compose(V)
        write_pdf(out / f"{stem}-licence-ouverte-cmjn.pdf", V.W, V.H, ops, cmyk_map=CMJN)
        write_pdf(tmp / f"{name}-licence.pdf", V.W, V.H, ops)
        rasterize(tmp / f"{name}-licence.pdf", out / f"{stem}-licence-ouverte", dpi=150)
    ecran = [kindle("complet"), kindle("essentiel")] + ([share()] if LANGUE == "fr" else [])
    for L in ecran:
        ops, info = compose(L)
        manifest[L.name] = {**L.info, **info}
        pdf = tmp / f"{L.name}.pdf"
        write_pdf(pdf, L.W, L.H, ops, title=title, author=AUTHOR)
        if L.name == "partage":
            rasterize(pdf, out / f"{prefixe}partage", scale_to=L.info["pixels"])
        else:
            from PIL import Image
            png = rasterize(pdf, tmp / L.name, scale_to=L.info["pixels"])
            Image.open(png).convert("RGB").save(out / f"{prefixe}{L.name}.jpg", quality=92, dpi=(300, 300))
        print(f"{L.name} : {manifest[L.name]}")
    if LANGUE == "fr":
        favicon(out, tmp)
    (out / "dimensions.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pages-complet", type=int, help="pages du broché complet (défaut : celles du PDF construit)")
    ap.add_argument("--pages-essentiel", type=int, help="pages du poche (défaut : celles du PDF construit)")
    ap.add_argument("--lang", choices=list(TEXTES), default="fr", help="langue de la couverture (défaut : fr)")
    ap.add_argument("--sortie", help="dossier de sortie (défaut : export/, ou export/<langue>/)")
    ap.add_argument("--arbre", choices=[*baobab.VARIANTS, "d", "a", "b", "c", "merkle"], default=ARBRE,
                    help="arbre de la première : allee l'Allée des baobabs (défaut), grandidieri un baobab de "
                         "Grandidier seul, digitata un baobab africain ; d, a, b, c les banians des versions "
                         "précédentes, merkle les trois troncs de la version 1")
    args = ap.parse_args()
    ARBRE, LANGUE = args.arbre, args.lang
    build(args)
