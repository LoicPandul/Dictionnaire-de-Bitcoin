#!/usr/bin/env python3
"""
Génération du PDF d'une édition via XeLaTeX (ou Tectonic, son équivalent autonome).

Deux brochés Amazon KDP, choisis par l'édition (clé `format` de templates/editions.yaml) :
  - `couleur` : 7 × 10 po (17,78 × 25,4 cm), intérieur couleur, papier blanc ; l'édition complète,
    composée en deux colonnes ;
  - `poche` : 5 × 8 po (12,7 × 20,32 cm), intérieur noir et blanc ; l'édition « essentiel ».

Chaque édition sort en deux variantes de même pagination :
  - `impression` : fond perdu de 3,2 mm (onglets, bandeaux de lettre), encres CMJN de la charte ;
  - `ecran` : au format de coupe, marges égales, couleurs RVB, couverture, alphabet cliquable au
    bord de chaque page.

Le préambule LaTeX (polices, colonnes, onglets, schémas) est dans templates/livre/preambule.tex ;
ce module calcule les mesures, assemble le texte et compile.
"""

import re
import shutil
import subprocess
from dataclasses import dataclass, replace
from datetime import datetime
from math import pi, sin
from pathlib import Path
from typing import List, Optional

import pymupdf

from ..config import (BASE_DIR, BUILD_DIR, DEFINITIONS_ROOT, FONTS_DIR, PICTOGRAMS_DIR, TEMPLATES_DIR,
                      find_tex_engine)
from ..core import langue
from ..core.book import Book, Edition, Section
from ..core.langue import t
from . import images, marges, reperes
from .latex import SCHEMA_RE, bookmark, clean_content, escape, inline, lien, markdown_to_latex, title
from .typographie import guillemets, ordinaux

# Marge intérieure minimale d'un broché KDP selon le nombre de pages. Les trois autres demandent
# 0,375 po (9,6 mm) avec fond perdu, comptés ici depuis la coupe : c'est la lecture la plus stricte.
# Avec fond perdu, la page livrée gagne 3,2 mm en largeur et 6,4 mm en hauteur. Source : aide KDP,
# « Set Trim Size, Bleed, and Margins », https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6
KDP_GUTTER_MM = ((150, 9.6), (300, 12.7), (500, 15.9), (700, 19.1), (828, 22.3))
KDP_MIN_PAGES, KDP_MAX_PAGES = 24, 828
BLEED = 3.175
SAFE = 9.6               # rien d'utile plus près de la coupe (mm) ; vérifié sur le PDF par marges.py
MENU = 13.0              # variante écran : largeur de la colonne du menu, au bord droit (mm)

VARIANTS = ("impression", "ecran")
MAX_PASSES = 9           # passes LaTeX au plus, pour stabiliser les numéros de page des renvois


def kdp_gutter(pages: int) -> float:
    """Marge intérieure minimale (mm) exigée par KDP pour ce nombre de pages."""
    return next((mm for limit, mm in KDP_GUTTER_MM if pages <= limit), KDP_GUTTER_MM[-1][1])


@dataclass(frozen=True)
class PdfFormat:
    id: str
    label: str
    color: bool              # intérieur couleur (sinon noir et blanc)
    isbn_key: str
    trim: tuple              # format de coupe : largeur, hauteur (mm)
    inner: float             # marge intérieure (mm), relevée si KDP en exige plus
    outer: float             # marge extérieure (mm)
    top: float               # du haut de la page au titre courant (mm)
    bottom: float
    columns: int
    gutter: float            # blanc entre les colonnes (mm)
    code_chars: tuple        # caractères par ligne d'un bloc de code : colonne, pleine largeur
    body: tuple              # corps et interlignage du texte courant (pt)
    code_inline: float
    code_block: tuple
    vedette: tuple
    meta: tuple
    renvoi: tuple
    note: tuple
    table: tuple
    legende: tuple
    index: tuple
    index_columns: int
    index_gutter: float      # blanc entre les colonnes de l'index (mm)
    guide: tuple
    folio: tuple
    intertitre: tuple        # lettre, année ou série dans la colonne
    lettre: float            # lettre du bandeau
    bandeau: float           # hauteur du bandeau de lettre (mm)
    partie: float            # titre d'ouverture de partie
    entry_gap: str           # blanc entre deux entrées
    schema: tuple            # largeur et hauteur maximales d'un schéma (mm)
    picto: str               # hauteur du pictogramme de catégorie
    screen: bool = False     # variante à lire à l'écran

    @property
    def bleed(self) -> float:
        return 0.0 if self.screen else BLEED

    @property
    def menu(self) -> float:
        """Colonne du menu, au bord droit de la variante écran (mm)."""
        return MENU if self.screen else 0.0

    @property
    def paper(self) -> tuple:
        """Page livrée : fond perdu sur trois côtés, jamais du côté de la reliure."""
        return self.trim[0] + self.bleed, self.trim[1] + 2 * self.bleed

    @property
    def text_width(self) -> float:
        return self.trim[0] - self.inner - self.outer

    def for_screen(self) -> "PdfFormat":
        """Même bloc de texte, donc même pagination, centré dans la page."""
        side = (self.inner + self.outer) / 2
        return replace(self, screen=True, inner=side, outer=side, label=f"{self.label}, écran")


FORMATS = {
    "couleur": PdfFormat(
        id="couleur", label="7 × 10 po, couleur", color=True, isbn_key="isbn_paperback",
        trim=(177.8, 254.0), inner=20, outer=14.5, top=9.5, bottom=12, columns=2, gutter=6,
        code_chars=(40, 84), body=(9, 11.8), code_inline=8, code_block=(7.4, 9.6), vedette=(11, 12.6),
        meta=(7.5, 9.6), renvoi=(7.5, 10), note=(8.2, 10.4), table=(7.5, 9.5), legende=(7.4, 9.4),
        index=(7.5, 9.2), index_columns=2, index_gutter=6, guide=(9, 11), folio=(10, 12), intertitre=(26, 27), lettre=124,
        bandeau=50, partie=58, entry_gap="8.5pt", schema=(105.4, 92), picto="2.7mm",
    ),
    "poche": PdfFormat(
        id="poche", label="5 × 8 po, noir et blanc", color=False, isbn_key="isbn_pocket",
        trim=(127.0, 203.2), inner=16.2, outer=14.8, top=8.7, bottom=10.5, columns=1, gutter=5,
        code_chars=(58, 58), body=(9, 11.5), code_inline=8, code_block=(7.4, 9.6), vedette=(10.5, 12),
        meta=(7.5, 9.6), renvoi=(7.5, 10), note=(8, 10), table=(7.5, 9.5), legende=(7.4, 9.4),
        index=(7.5, 9.1), index_columns=2, index_gutter=4, guide=(8.5, 10), folio=(9, 11), intertitre=(24, 25), lettre=91,
        bandeau=40, partie=42, entry_gap="8.5pt", schema=(95, 85), picto="2.7mm",
    ),
}

# Couleurs de la charte (section 2) : hexadécimal à l'écran, recettes CMJN telles quelles à
# l'impression (convertir l'hexadécimal donnerait des teintes ternes), gris en noir et blanc.
COLORS = {
    #             écran      impression couleur        impression noir et blanc
    "encre":     ("0B231D", "0,0,0,1",                "0"),
    "foret":     ("015D47", "0.90,0,0.70,0.65",       "0"),
    "canopee":   ("0B2E25", "0.80,0,0.65,0.95",       "0"),
    "mandarine": ("FD550A", "0,0.75,1,0",             "0.88"),
    "crete":     ("E0F354", "0.15,0,0.80,0",          "1"),
    "ecorce":    ("4F5F58", "0.40,0.15,0.35,0.65",    "0.30"),
    "galet":     ("D2D9C9", "0.12,0.04,0.18,0.06",    "0.80"),
    "codebg":    ("F1F3EC", "0,0,0,0.07",             "0.93"),
}
# Couleur de l'onglet de chaque partie : la tranche du livre fermé montre où commence chacune.
TAB_COLORS = {"technique": "foret", "ecosysteme": "mandarine", "personnes": "crete",
              "chronologie": "canopee", "bip": "mandarine", "bolt": "foret"}


# Noms polyglossia des langues du livre : celle du texte, puis celle des passages dans l'autre langue
POLYGLOSSIA = {"fr": ("french", "english"), "en": ("english", "french")}


def _colors(fmt: PdfFormat) -> str:
    out = []
    for name, (screen, ink, gray) in COLORS.items():
        if not fmt.color:
            out.append(rf"\definecolor{{{name}}}{{gray}}{{{gray}}}")
        elif fmt.screen:
            out.append(rf"\definecolor{{{name}}}{{HTML}}{{{screen}}}")
        else:
            out.append(rf"\definecolor{{{name}}}{{cmyk}}{{{ink}}}")
    if fmt.screen and fmt.color:
        out.append(r"\color{encre}")
    return "\n".join(out)


def _fs(size, leading) -> str:
    return rf"\fontsize{{{size}}}{{{leading}}}\selectfont "


def _tabs(fmt: PdfFormat) -> str:
    """Onglets. Imprimé : une barre au bord extérieur, jusque dans le fond perdu, à la hauteur de
    la lettre, et la lettre à côté, dans la zone sûre. Écran : tout l'alphabet, cliquable, dans une
    colonne unie sur toute la hauteur, où les bandeaux de lettre s'arrêtent."""
    top, bottom = fmt.paper[1] - fmt.bleed - 22, fmt.bleed + 14
    if fmt.screen:
        size = 7.5
        left, middle = rf"\papierl-{fmt.menu}", rf"\papierl-{fmt.menu / 2}"
        return rf"""\newcommand{{\navcase}}[3]{{\pgfmathsetmacro{{\navy}}{{{top}-(#1-0.5)*min(({top - bottom})/\navnombre,8.4)}}%
  \ifx\ongletno\empty\else\ifnum#1<\ongletno\else\ifnum#1>\ongletfin\else
    \fill[mandarine] ({left}+1.5,\navy-3.1) rectangle (\papierl-1.5,\navy+3.1);\fi\fi\fi
  \node[anchor=center] at ({middle},\navy) {{\hyperlink{{#3}}{{\makebox[8mm]{{\strut\categoriefont{_fs(size, size)}\color{{encre}}#2}}}}}};}}
\newcommand{{\navpage}}[3]{{\node[anchor=center] at ({middle},#1) {{\hyperlink{{#2}}{{\strut\vedettefont{_fs(7, 7)}\color{{encre}}#3}}}};}}
\newcommand{{\dessineonglets}}{{\ifx\navliens\empty\else\dessin{{%
  \fill[codebg] ({left},0) rectangle (\papierl,\papierh);
  \navpage{{{fmt.paper[1] - 6}}}{{sommaire}}{{{t("sommaire")}}}
  \navpage{{{fmt.paper[1] - 10.5}}}{{index}}{{{t("index")}}}
  \navliens}}\fi}}"""
    # Une année ou un numéro de BIP est plus long qu'une lettre : écrit debout, le long de l'onglet,
    # il tient entre la zone que l'imprimeur peut rogner et le texte. Sur une page où commencent
    # plusieurs lettres, les onglets vont de la première à la dernière, toutes deux nommées.
    size = 9.5 if fmt.columns == 2 else 8
    label = SAFE + 0.05
    return rf"""\gdef\ongletcouleur{{foret}}
\newcommand{{\ongletlettre}}[1]{{\color{{encre}}\sbox{{\guidebox}}{{\categoriefont{_fs(size, size)}#1}}%
  \ifdim\wd\guidebox>4mm \rotatebox{{90}}{{\raisebox{{1.6pt}}[\dimexpr\height+3.4pt\relax]{{\categoriefont{_fs(7, 7)}#1}}}}\else\usebox{{\guidebox}}\fi}}
\newcommand{{\ongleta}}[1]{{\pgfmathsetmacro{{\navy}}{{{top}-(#1-0.5)*({top - bottom})/\navnombre}}}}
\newcommand{{\nommeonglet}}[2]{{\ongleta{{#1}}\ifodd\value{{page}}
    \node[anchor=east] at (\papierl-\perdu-{label},\navy) {{\ongletlettre{{#2}}}};
  \else
    \node[anchor=west] at (\perdu+{label},\navy) {{\ongletlettre{{#2}}}};
  \fi}}
\newcommand{{\dessineonglets}}{{\ifx\ongletno\empty\else\dessin{{%
  \pgfmathsetmacro{{\navh}}{{min(({top - bottom})/\navnombre,10)/2-0.4}}%
  \foreach \n in {{\ongletno,...,\ongletfin}} {{\ongleta{{\n}}\ifodd\value{{page}}
    \fill[\ongletcouleur] (\papierl-\perdu-4.2,\navy-\navh) rectangle (\papierl,\navy+\navh);
  \else
    \fill[\ongletcouleur] (0,\navy-\navh) rectangle (\perdu+4.2,\navy+\navh);
  \fi}}
  \nommeonglet{{\ongletno}}{{\ongletnom}}
  \ifnum\ongletfin>\ongletno \nommeonglet{{\ongletfin}}{{\ongletfinnom}}\fi}}\fi}}"""


def _preamble(fmt: PdfFormat, legal: dict, book: Book) -> str:
    e = book.edition
    b = fmt.bleed
    w, h = fmt.paper
    isbn = legal.get(fmt.isbn_key, "")
    values = {
        "GEOMETRIE": (f"paperwidth={w}mm, paperheight={h}mm, inner={fmt.inner}mm, outer={round(fmt.outer + b, 3)}mm, "
                      f"top={round(fmt.top + b, 3)}mm, bottom={round(fmt.bottom + b, 3)}mm, "
                      "headheight=14pt, headsep=4.2mm, footskip=0pt"),
        "POLICES": (FONTS_DIR / "static").as_posix() + "/",
        "PICTOS": PICTOGRAMS_DIR.as_posix() + "/",
        "CORPS": _fs(*fmt.body), "CORPS_CODE": _fs(fmt.code_inline, fmt.body[1]), "CORPS_BLOC": _fs(*fmt.code_block),
        "CORPS_NOTE": _fs(*fmt.note), "CORPS_LEGENDE": _fs(*fmt.legende), "CORPS_TABLE": _fs(*fmt.table),
        "CORPS_INDEX": _fs(*fmt.index), "CORPS_VEDETTE": _fs(*fmt.vedette), "CORPS_META": _fs(*fmt.meta),
        "CORPS_RENVOI": _fs(*fmt.renvoi), "CORPS_INTERTITRE": _fs(*fmt.intertitre), "CORPS_GUIDE": _fs(*fmt.guide),
        "CORPS_FOLIO": _fs(*fmt.folio), "CORPS_MENTION": f"{fmt.body[0] - 1}", "PICTO": fmt.picto, "ECART_ENTREES": fmt.entry_gap,
        "COULEURS": _colors(fmt),
        "AFFICHAGE": "SinglePage" if fmt.screen else "TwoPageRight",
        "LANGUE": POLYGLOSSIA[langue.code()][0], "AUTRE_LANGUE": POLYGLOSSIA[langue.code()][1],
        "CODE_LANGUE": langue.code(), "SCHEMA_PAGE": t("schema_page"),
        "TITRE_PDF": titre_edition(e), "AUTEUR": legal.get("author", ""),
        "SUJET": f"{e.title}{t('deux_points')}{e.subtitle}",
        "MOTS_CLES": f"Bitcoin, {legal.get('license', '')}" + (f", ISBN {isbn}" if isbn else ""),
        "GOUTTIERE": f"{fmt.gutter}mm",
        "COLONNE": f"{(fmt.text_width - fmt.gutter * (fmt.columns - 1)) / fmt.columns:.2f}mm",
        "SCHEMA_LARGEUR": f"{fmt.schema[0]}mm", "SCHEMA_HAUTEUR": f"{fmt.schema[1]}mm",
        "PAPIER_L": str(round(w, 3)), "PAPIER_H": str(round(h, 3)), "FOND_PERDU": str(b),
        "MARGE_INT": str(fmt.inner), "MARGE_EXT": str(round(fmt.outer + b, 3)),
        "ONGLETS": _tabs(fmt),
        # Imprimé : page blanche s'il le faut pour ouvrir à droite. Écran : la page blanche est
        # sautée, mais son numéro compte, pour garder la pagination du livre.
        "PAGE_DROITE": (r"\renewcommand{\cleardoublepage}{\clearpage\ifodd\c@page\else"
                        + (r"\global\advance\c@page 1\relax" if fmt.screen
                           else r"\hbox{}\thispagestyle{empty}\gdef\ongletno{}\newpage") + r"\fi}"),
        # Coupe et fond perdu déclarés dans le fichier (points PDF), pour l'imprimeur
        "BOITES": "" if fmt.screen else (
            r"\ifodd\value{page}\special{pdf:put @thispage << /TrimBox [0 %s %s %s] >>}"
            r"\else\special{pdf:put @thispage << /TrimBox [%s %s %s %s] >>}\fi"
            % tuple(f"{v * 72 / 25.4:.3f}" for v in (b, fmt.trim[0], b + fmt.trim[1], b, b, w, b + fmt.trim[1]))),
    }
    text = (TEMPLATES_DIR / "livre" / "preambule.tex").read_text(encoding="utf-8")
    text = re.sub(r"@@([A-Z_]+)@@", lambda m: values[m.group(1)], text)
    if fmt.screen:  # folio toujours à droite, du côté de l'alphabet
        text = text.replace(r"\fancyhead[LE]", r"\fancyhead[RE]").replace(
            r"\fancyhead[CE]{\hspace*{9mm}\titrecourant}", r"\fancyhead[CE]{\titrecourant\hspace*{9mm}}").replace(
            r"\makebox[9mm][l]{\foliofont\thepage}", r"\makebox[9mm][r]{\foliofont\thepage}")
    if fmt.columns == 1:  # une colonne : les blocs « pleine largeur » n'ont rien à interrompre
        text += "\n".join([
            r"\renewcommand{\schema}[3]{\preparebande{#1}{#2}{#3}\par\vspace{5pt}\noindent\usebox{\figbande}\par\vspace{2pt}}",
            r"\renewcommand{\debutlarge}{\par}\renewcommand{\finlarge}{\par}", ""])
    if langue.code() == "en":  # même espace après un point qu'entre deux mots ; polyglossia ne le règle qu'en français
        text += "\\let\\nonfrenchspacing\\frenchspacing\n\\AtBeginDocument{\\frenchspacing}\n"
        # Une adresse se coupe après une barre, et au milieu d'un mot en dernier recours seulement.
        text += "\\mathchardef\\UrlBreakPenalty=3000\n\\def\\UrlBigBreaks{\\do\\/}\n"
    return text


# --------------------------------------------------------------------------
# Pages liminaires et finales
# --------------------------------------------------------------------------

def titre_edition(edition: Edition) -> str:
    """« Dictionnaire de Bitcoin, édition 2027 »."""
    return t("titre_edition", titre=edition.title, annee=edition.year) if edition.year else edition.title


def cover_file(edition: Edition) -> Optional[Path]:
    """Première de couverture des versions numériques (clé `cover` de l'édition), si elle existe."""
    path = BASE_DIR / edition.cover if edition.cover else None
    return path if path and path.exists() else None


def _cover_page(book: Book, fmt: PdfFormat) -> str:
    cover = cover_file(book.edition)
    if not (fmt.screen and cover):
        return ""
    # La couverture est plus haute que les pages : la sienne prend ses proportions.
    w, h = fmt.paper
    return rf"""
\clearpage\thispagestyle{{partie}}\pdfbookmark[0]{{{t("couverture")}}}{{couverture}}
\begingroup\setbox0=\hbox{{\includegraphics[width={w}mm]{{{cover.as_posix()}}}}}%
\global\paperheight=\ht0\global\pdfpageheight=\ht0\endgroup
\gdef\decor{{\node[anchor=south west, inner sep=0pt] at (0,0) {{\includegraphics[width={w}mm]{{{cover.as_posix()}}}}};}}
\null\clearpage\global\paperheight={h}mm\global\pdfpageheight={h}mm\setcounter{{page}}{{1}}"""


def _title_page(book: Book, legal: dict, fmt: PdfFormat) -> str:
    e = book.edition
    size = 46 if fmt.columns == 2 else 34
    lines = r"\\ ".join(_title_lines(e.title.upper()))
    return rf"""
\clearpage\thispagestyle{{partie}}
\vspace*{{{fmt.trim[1] * 0.27:.0f}mm}}
{{\raggedright\couverturefont{_fs(size, round(size * 0.94, 1))}\color{{foret}} {lines}\par}}
\vspace{{4mm}}{{\color{{foret}}\hrule height 2pt}}\vspace{{4mm}}
{{\raggedright\categoriefont{_fs(12, 15)}{escape(e.subtitle)}\par}}
\vfill
{{\categoriefont{_fs(11, 14)}{escape(legal.get('author', ''))}\hfill {t("edition", annee=e.year) if e.year else ""}\par}}
\vspace*{{14mm}}
\clearpage"""


def _title_lines(text: str) -> List[str]:
    """« DICTIONNAIRE DE BITCOIN », « BITCOIN DICTIONARY » sur deux lignes, comme sur la couverture."""
    first, _, rest = text.partition(" ")
    return [escape(x) for x in (first, rest) if x]


def _legal_lines(book: Book, legal: dict, fmt: PdfFormat) -> List[str]:
    e = book.edition
    now = datetime.now()
    isbn = legal.get(fmt.isbn_key, "")
    colon = t("deux_points")
    # Seul le titre est en italique : le reste de la formule (« , édition 2027 ») vient de la langue.
    title_line = t("titre_edition", titre=rf"\textit{{{escape(e.title)}}}", annee=e.year) if e.year else rf"\textit{{{escape(e.title)}}}"
    lines = [
        rf"\textbf{{© {e.year or now.year} {escape(legal.get('author', ''))}}}",
        f"{title_line}{colon}{escape(e.subtitle)}",
        t("version_du", date=langue.date(now.year, now.month, now.day)),
        lien(legal.get("github_url", "")),
        t("licence", licence=escape(legal.get('license', '')), url=lien(legal.get('license_url', ''))),
        *([t("credits_images")] if e.illustrated else []),
        f"Lightning{colon}{escape(legal.get('lightning_address', ''))}",
        f"{t('email')}{colon}{escape(legal.get('email', ''))}",
        f"{t('site_web')}{colon}{lien(legal.get('website', ''))}",
        f"GitHub{colon}{lien(legal.get('github_profile', ''))}",
    ]
    if isbn and not fmt.screen:
        lines.append(f"ISBN{colon}{isbn}")
    return lines


def _copyright_page(book: Book, legal: dict, fmt: PdfFormat) -> str:
    body = "\\par\n".join(r"\noindent " + l for l in _legal_lines(book, legal, fmt))
    return rf"""
\clearpage\thispagestyle{{partie}}
\vspace*{{\fill}}
{{\raggedright{_fs(8, 11)}{body}\par}}
\clearpage"""


def _front_title(text: str, anchor: str = "") -> str:
    mark = rf"\hypertarget{{{anchor}}}{{}}\label{{part:{anchor}}}\pdfbookmark[0]{{{bookmark(text)}}}{{l-{anchor}}}" if anchor else ""
    return rf"{{\raggedright{mark}\titrefont{_fs(22, 25)}\color{{foret}}{title(text)}\par}}\vspace{{0.8em}}"


def _front_text(text: str, anchor: str, template: str, book: Book, two_columns: bool = False,
                small: bool = False) -> str:
    path = langue.dossier() / template
    content = path.read_text(encoding="utf-8") if path.exists() else ""
    latex = markdown_to_latex(clean_content(for_edition(content, book.edition.id, "pdf")))
    if two_columns:
        latex = r"\begin{multicols}{2}" + "\n" + latex + "\n" + r"\end{multicols}"
    if small:
        latex = r"{\notesize\listeserree" + "\n" + latex + "\n}"
    return rf"""
\clearpage
{_front_title(text, anchor)}
{latex}
\clearpage"""


def for_edition(content: str, *tags: str) -> str:
    """Garde les passages communs et ceux qui portent sur ce livre. `<!-- pour: complete epub -->` …
    `<!-- fin -->` n'est composé que si l'édition et le support (pdf ou epub) sont tous nommés dans `tags`."""
    return re.sub(r"<!-- pour: ([\w ]+?) -->\n(.*?)<!-- fin -->\n?",
                  lambda m: m.group(2) if set(m.group(1).split()) <= set(tags) else "", content, flags=re.DOTALL)


# --------------------------------------------------------------------------
# Sommaire et index
# --------------------------------------------------------------------------

def _summary(book: Book, fmt: PdfFormat) -> str:
    """Une page : chaque partie, et la page de chacune de ses lettres, années ou centaines."""
    out = [r"\cleardoublepage", _front_title(t("sommaire"), "sommaire")]

    def line(anchor, text):
        return (rf"\par\addpenalty{{-100}}\vspace{{9pt}}\noindent\hyperlink{{part-{anchor}}}{{\vedette{{{title(text)}}}}}"
                rf"\hfill{{\foliofont\pageref*{{part:{anchor}}}}}\par\nopagebreak\vspace{{3pt}}{{\color{{galet}}\hrule height 0.4pt}}\nopagebreak\vspace{{4pt}}")

    for s in book.edition.sections:
        out.append(line(s.id, s.title.upper()))
        groups = reperes.groupes(s)
        # Une case par onglet, sur une grille : 13 lettres par ligne dans le grand format, 9 en poche.
        longest = max(len(g.label) for g in groups)
        per_row = (13 if fmt.columns == 2 else 9) if longest <= 2 else (9 if fmt.columns == 2 else 6)
        cell = int(fmt.text_width / per_row * 100) / 100
        cells = [rf"\makebox[{cell:.2f}mm][l]{{\hyperlink{{{g.id}}}{{\categoriefont{_fs(8.5, 13)}\color{{foret}}{escape(g.label)}}}"
                 rf"\hspace{{1.2mm}}{{{_fs(7.5, 13)}\color{{ecorce}}\pageref*{{nav:{g.id}}}}}}}" for g in groups]
        if len(cells) > 1:
            out.append(r"{\raggedright\noindent " + r"\allowbreak ".join(cells) + r"\par}")
    out.append(line("index", t("index_general_langues").upper()))
    out.append(line("categories", t("index_categories").upper()))
    out.append(r"\par\vspace{14pt}{\raggedright\notesize\color{ecorce}"
               + t("aide_sommaire_specs" if book.edition.has_specs else "aide_sommaire") + r"\par}")
    out.append(r"\clearpage")
    return "\n".join(out)


def _index_open(text: str, anchor: str, intro: str, fmt: PdfFormat) -> str:
    return rf"""
\cleardoublepage\gdef\navliens{{}}\pagestyle{{dictionary}}\thispagestyle{{ouverture}}\markboth{{}}{{}}
\hypertarget{{part-{anchor}}}{{}}{_front_title(text, anchor)}
{{{_fs(8.5, 11)}{intro}\par}}\vspace{{8pt}}\setlength{{\columnsep}}{{{fmt.index_gutter}mm}}"""


def _index_title(text: str) -> str:
    """Titre dans une colonne d'index : la ligne ne finit ni par un tiret ni par « | », et un mot plus long que
    la colonne se coupe après son « _ »."""
    long = max(map(len, text.split()), default=0) > 24
    latex = re.sub(r" ([–|]) ", r"\\signeindex{\1}", title(text))
    return latex.replace(r"\_", r"\_\allowbreak{}") if long else latex


def _index_general(book: Book, fmt: PdfFormat) -> str:
    out = [_index_open(t("index_general"), "index",
                       t("intro_index_specs" if book.edition.has_specs else "intro_index"), fmt)]
    letters = reperes.index_general(book)
    number = {k: ord(k) - 64 if k.isalpha() else "" for k, _ in letters}   # onglets comme au dictionnaire
    cells = "".join(rf"\navcase{{{number[k]}}}{{{k}}}{{idx-{k.lower()}}}" for k, _ in letters if k.isalpha())
    out.append(r"\gdef\navnombre{26}" + (rf"\gdef\navliens{{{cells}}}" if fmt.screen else r"\gdef\ongletcouleur{encre}"))
    out.append(rf"\begin{{multicols}}{{{fmt.index_columns}}}\lignesindex")
    for letter, entries in letters:
        out.append(rf"\titreindex{{2}}{{3pt}}{{\dimexpr\topskip+\baselineskip}}{{\couverturefont{_fs(15, 16)}\color{{foret}}\ancre{{idx-{letter.lower()}}}{letter}}}{{}}")
        for e in entries:
            text = rf"\textenglish{{{_index_title(e.texte)}}}" if e.anglais else _index_title(e.texte)
            tab = f"{{{number[letter]}}}{{{letter if number[letter] else ''}}}"
            mark = rf"\marque{tab}{{{title(e.texte)}}}"   # \textenglish ne passe pas dans une marque
            if e.renvoi:
                out.append(rf"\idxr{{{e.cible}}}{{{text}{mark}}}{{{_index_title(e.renvoi)}}}")
            else:
                out.append(rf"\idx{{{e.cible}}}{{{text}{mark}}}")
    out.append(r"\end{multicols}")
    return "\n".join(out)


def _index_categories(book: Book, fmt: PdfFormat) -> str:
    out = [_index_open(t("index_categories"), "categories", t("intro_categories"), fmt)]
    if fmt.screen:   # pas d'alphabet ici : la colonne garde le sommaire et l'index
        out.append(r"\gdef\navliens{\relax}")
    for part, cats in reperes.index_categories(book):
        # Titre donné à multicols : il ne reste pas seul au bas d'une page (\endgraf : \par y est interdit).
        heading = rf"\vspace{{8pt}}\noindent{{\titrefont{_fs(13, 15)}\color{{foret}}{escape(part.title)}\endgraf}}\vspace{{4pt}}"
        out.append(rf"\begin{{multicols}}{{{fmt.index_columns}}}[{{{heading}}}][9\baselineskip]\lignesindex")
        for cat, defs in cats:
            icon = book.taxonomy.pictogram(cat)
            picto = rf"\picto{{{icon}}}" if icon and (PICTOGRAMS_DIR / f"{icon}.pdf").exists() else ""
            name = escape(book.taxonomy.display(cat))
            out.append(rf"\titreindex{{1}}{{1.5pt}}{{0.7\baselineskip}}{{\categoriefont{_fs(8, 10)}{picto}{name}}}{{\marque{{}}{{}}{{{name}}}}}")
            out += [rf"\idx{{{d.slug}}}{{{_index_title(d.title)}}}" for d in defs]
        out.append(r"\end{multicols}")
    return "\n".join(out)


# --------------------------------------------------------------------------
# Ouvertures de partie et bandeaux de lettre
# --------------------------------------------------------------------------

_MARGES = r"\ifodd\value{page}\def\xg{\margeg}\def\xd{\papierl-\marged}\else\def\xg{\marged}\def\xd{\papierl-\margeg}\fi"


def _navigation(section: Section, fmt: PdfFormat) -> str:
    """Onglets de la section : position de chaque groupe, et liens de la variante écran."""
    groups = reperes.groupes(section)
    alphabetic = section.kind == "dictionary"
    count = 26 if alphabetic else max(len(groups), 1)
    out = [rf"\gdef\navnombre{{{count}}}"]
    if fmt.screen:
        cells = "".join(rf"\navcase{{{_tab_number(section, i, g)}}}{{{escape(g.label)}}}{{{g.id}}}" for i, g in enumerate(groups))
        out.append(rf"\gdef\navliens{{{cells}}}")
    else:
        color = TAB_COLORS.get(section.id, "foret")
        out.append(rf"\gdef\ongletcouleur{{{color if fmt.color else ('encre' if section.id == 'technique' else 'ecorce')}}}")
    return "\n".join(out)


def _tab_number(section: Section, index: int, group) -> int:
    """Une lettre garde la même hauteur dans toutes les parties alphabétiques."""
    if section.kind == "dictionary" and group.label.isalpha():
        return ord(group.label[0]) - 64
    return index + 1


def _part_opener(book: Book, section: Section, fmt: PdfFormat, order: int, total: int) -> str:
    """Page pleine : le ciel et le soleil de la couverture, le titre sous l'horizon."""
    w, h = fmt.paper
    sky = 0.53 if fmt.columns == 2 else 0.44   # part du ciel : la petite page garde plus de place au titre
    horizon = h * (1 - sky)
    radius = fmt.trim[0] * 0.15
    progress = order / max(total - 1, 1)
    sun_x = w * (0.26 + 0.48 * progress)
    sun_y = horizon + radius * (0.55 + 1.5 * sin(pi * (0.12 + 0.76 * progress)))
    n = sum(len(g.items) for g in reperes.groupes(section))
    unit = langue.accorde(n, {"chronology": "evenements", "specs": "documents"}.get(section.kind, "entrees"))
    intro = inline(clean_content(section.intro)) if section.intro else ""
    count = langue.milliers(n, r"\,")
    text = section.title.upper()
    longest = max(len(x) for x in text.split())
    size = min(fmt.partie, fmt.text_width / (longest * 0.5) * 2.83)
    return rf"""
\cleardoublepage\gdef\navliens{{}}\thispagestyle{{frontmatter}}
\pdfbookmark[0]{{{bookmark(section.title)}}}{{p-{section.id}}}%
\hypertarget{{part-{section.id}}}{{}}\label{{part:{section.id}}}
\gdef\decor{{{_MARGES}
  \fill[mandarine] (0,0) rectangle ({w},{h});
  \fill[crete] ({sun_x:.1f},{sun_y:.1f}) circle[radius={radius:.1f}];
  \fill[mandarine] (0,0) rectangle ({w},{horizon:.1f});
  \fill[canopee] (\xg,{horizon - 1.3:.1f}) rectangle (\xd,{horizon:.1f});}}
\vspace*{{{fmt.trim[1] * sky - fmt.top:.1f}mm}}
{{\raggedright\hyphenpenalty=10000\couverturefont{_fs(round(size, 1), round(size * 0.94, 1))}\color{{encre}}{title(text)}\par}}
\vspace{{5mm}}
{{\raggedright\color{{encre}}{_fs(10.5, 15) if fmt.columns == 2 else _fs(9.5, 13)}\rightskip={fmt.text_width * 0.16:.0f}mm plus 1fil\relax {intro}\par}}
\vspace{{4mm}}{{\color{{encre}}\categoriefont{_fs(9.5, 12)}{count} {unit}\par}}
\clearpage
{_navigation(section, fmt)}"""


def _letter_opener(section: Section, group, fmt: PdfFormat, index: int, total: int) -> str:
    """Nouvelle page : la lettre debout sur l'horizon, le soleil avance avec l'alphabet."""
    w, h = fmt.paper
    base = h - fmt.bleed - fmt.bandeau
    radius = fmt.bandeau * 0.25
    t = index / max(total - 1, 1)
    # Le soleil reste dans les marges et passe au-dessus du nombre d'entrées.
    x0, x1 = w * 0.36, w - max(fmt.outer + fmt.bleed, fmt.inner) - radius
    low, high = fmt.bandeau * 0.43, fmt.bandeau - SAFE - radius - 0.1
    sun_x = x0 + (x1 - x0) * t
    sun_y = base + low + (high - low) * sin(pi * t)
    n = len(group.items)
    right = w - fmt.menu
    return rf"""
\clearpage\thispagestyle{{ouverture}}
\gdef\decor{{{_MARGES}
  \fill[mandarine] (0,{base:.1f}) rectangle ({right},{h});
  \fill[crete] ({sun_x:.1f},{sun_y:.1f}) circle[radius={radius:.1f}];
  \fill[canopee] (0,{base:.1f}) rectangle ({right},{base + 2:.1f});
  \node[anchor=base west] at (\xg-0.8,{base + 2:.1f}) {{\couverturefont{_fs(fmt.lettre, fmt.lettre)}\color{{encre}}{group.label}}};
  \node[anchor=base east] at (\xd,{base + 5.2:.1f}) {{\categoriefont{_fs(8.5, 10)}\color{{encre}}{langue.compte(n, "entrees")}}};}}
\hypertarget{{{group.id}}}{{}}\label{{nav:{group.id}}}\pdfbookmark[1]{{{group.titre}}}{{g-{group.id}}}
\vspace*{{{fmt.bandeau - fmt.top - 9.1 + 4.5:.1f}mm}}"""


# --------------------------------------------------------------------------
# Entrées
# --------------------------------------------------------------------------

def _meta_line(book: Book, d, figure: str = "") -> str:
    """Ligne sous le mot vedette : pictogramme, catégorie en casse de phrase, traduction, et la page
    du premier schéma s'il n'est pas sur celle de l'entrée."""
    bits = []
    if d.category:
        picto = book.taxonomy.pictogram(d.category) if book.taxonomy else None
        label = escape(book.taxonomy.display(d.category) if book.taxonomy else d.category)
        icon = rf"\picto{{{picto}}}" if picto and (PICTOGRAMS_DIR / f"{picto}.pdf").exists() else ""
        bits.append(icon + label)
    if d.english_term:
        bits.append(rf"{t('terme_anglais')} \textbf{{{title(d.english_term)}}}")
    elif d.french_term:
        bits.append(rf"{t('terme_francais')} \textbf{{{title(d.french_term)}}}")
    return _meta(bits, d.slug, figure)


def _meta(bits: List[str], slug: str = "", figure: str = "") -> str:
    if not bits:
        return ""
    line = r"\separemeta ".join(bits)
    if figure:
        line = rf"\metaschema{{{line}}}{{{slug}}}{{{figure}}}"
    # \noindent d'abord : une couleur ouverte entre deux paragraphes permettrait d'y couper la page.
    return r"{\raggedright\noindent\metafont " + line + r"\par}\nopagebreak"


def _see_also(targets, label: str = "voir_aussi") -> str:
    """Renvois, chacun avec sa page : les parties ont chacune leur alphabet."""
    if not targets:
        return ""
    def link(target) -> str:
        latex = rf"\renvoi{{{target.slug}}}{{{title(target.title)}}}"
        return rf"\mbox{{{latex}}}" if len(target.title) <= 34 else latex
    links = r"\hspace{2.6mm plus 1mm}".join(map(link, targets))
    return "\n".join([r"\par\nopagebreak\vspace{1pt}",
                      r"{\raggedright\hyphenpenalty=10000\interlinepenalty=10000\noindent\renvoisize{\color{ecorce}"
                      + t(label) + r"}\enspace " + links + r"\par}"])


def _md(content: str, fmt: PdfFormat, d, mentions) -> str:
    """Markdown d'une entrée (images, crédits, renvois du texte et largeur de code du format)."""
    return markdown_to_latex(content, folder=d.path, code_chars=fmt.code_chars, color=fmt.color,
                             credits=d.credits, figure_title=d.title, cmyk=fmt.color and not fmt.screen,
                             slug=d.slug, mentions=mentions)


def _body(content: str, d, fmt: PdfFormat, mentions, see_also: str = "") -> str:
    """Corps d'une entrée ; une note finale tout en italique passe au corps de note.

    Un schéma ne s'ouvre pas avant le premier paragraphe, et les renvois passent avant un schéma
    qui termine l'entrée : une ligne seule sous une bande pleine largeur serait perdue."""
    content = clean_content(content).strip()
    paragraphs = re.split(r"\n\s*\n", content)
    note = ""
    if len(paragraphs) > 1 and re.fullmatch(r"\*[^*\n](?:.|\n)*[^*\n]\*", paragraphs[-1].strip()):
        note = "\n\n{\\notesize " + _md(paragraphs[-1], fmt, d, mentions) + "\\par}"
        content = "\n\n".join(paragraphs[:-1])
    body = _md(content, fmt, d, mentions).strip() + "\n"   # SCHEMA_RE compte sur la fin de ligne
    first = SCHEMA_RE.match(body)
    if first:
        rest = body[first.end():].lstrip()
        lead, sep, tail = rest.partition("\n\n")
        body = lead + "\n\n" + first.group(0) + sep + tail
    figures = list(SCHEMA_RE.finditer(body))
    if (see_also and not note and figures and not body[figures[-1].end():].strip()
            and figures[-1].group(1).startswith(r"\schema")):
        cut = figures[-1].start()
        return _tied(body[:cut]) + "\n" + see_also + "\n\n" + body[cut:]
    if note or not see_also:
        return body + note + ("\n" + see_also if see_also else "")
    return _tied(body) + "\n" + see_also


def _tied(body: str) -> str:
    """Une liste, une citation, un bloc de code ou une formule qui termine l'entrée garde ses renvois
    avec elle : LaTeX permettrait sinon de couper la page entre les deux."""
    body = body.rstrip()
    body = re.sub(r"(\\end\{(?:itemize|enumerate|quote)\})$", r"\\listeliee\1", body)
    if body.endswith(r"\end{codeblock}"):
        head, _, block = body.rpartition(r"\begin{codeblock}")
        return head + r"\liersuite\begin{codeblock}" + block
    head, sep, last = body.rpartition("\n")
    return head + sep + r"\liersuite" + last if last.startswith(r"\formule") else body


def _head(anchor: str, text: str, tab: int, tab_label: str, first: bool) -> str:
    command = "entreesuite" if first else "entree"
    return rf"\{command}{{{anchor}}}{{{title(text)}}}{{{tab}}}{{{escape(tab_label)}}}{{{bookmark(text)}}}"


def _entry(book: Book, section: Section, d, fmt: PdfFormat, tab: int, tab_label: str, first: bool) -> str:
    text = book.body(d, section)
    see_also = _see_also(book.cross_references(d)) if section.version == "developpee" else ""
    body = _body(text, d, fmt, book.mentions, see_also)
    figure = re.search(r"\\label\{fig:([^}]+)\}", body)
    return "\n".join([_head(d.slug, d.title, tab, tab_label, first),
                      _meta_line(book, d, figure.group(1) if figure else ""), body])


def _columns(fmt: PdfFormat, content: str) -> str:
    if fmt.columns == 1:
        return content
    return rf"\begin{{multicols}}{{{fmt.columns}}}" + "\n" + content + "\n" + r"\par\end{multicols}"


def _dictionary_section(book: Book, section: Section, fmt: PdfFormat) -> str:
    out, flow = [], []
    groups = reperes.groupes(section)
    for i, g in enumerate(groups):
        tab = _tab_number(section, i, g)
        entries = [_entry(book, section, d, fmt, tab, g.label, first=k == 0) for k, d in enumerate(g.items)]
        if section.letter_pages:
            out.append(_letter_opener(section, g, fmt, ord(g.label[0]) - 65 if g.label.isalpha() else i, 26))
            out.append(_columns(fmt, "\n".join(entries)))
        else:
            flow.append(rf"\intertitre{{{g.id}}}{{{escape(g.label)}}}\pdfbookmark[1]{{{bookmark(g.titre)}}}{{g-{g.id}}}")
            flow += entries
    if flow:
        out.append(_columns(fmt, "\n".join(flow)))
    return "\n".join(out)


def _chronology_section(book: Book, section: Section, fmt: PdfFormat) -> str:
    out = []
    for i, g in enumerate(reperes.groupes(section)):
        out.append(rf"\intertitre{{{g.id}}}{{{g.label}}}\pdfbookmark[1]{{{g.titre}}}{{g-{g.id}}}")
        for k, ev in enumerate(g.items):
            if k:
                out.append(r"\par\addpenalty{-150}\vspace{6pt plus 1pt}")
            day = ev.day().upper()  # l'année est déjà dans l'intertitre
            day = re.sub(r"^1ER\b", r"1\\textsuperscript{er}", title(day))
            date = rf"\vedette{{{day}}}\enspace " if day else ""
            out.append(rf"{{\raggedright\noindent {date}\textbf{{{inline(clean_content(ev.title))}}}\marque{{{i + 1}}}{{{g.label}}}{{{g.label}}}\par}}\nopagebreak")
            out.append(inline(clean_content(ev.text)))
            out.append(_see_also(book.related(ev.related), "voir"))
    return _columns(fmt, "\n".join(out))


def _specs_section(book: Book, section: Section, fmt: PdfFormat) -> str:
    out = []
    for i, g in enumerate(reperes.groupes(section)):
        if g.intertitre:
            out.append(rf"\intertitre{{{g.id}}}{{{escape(g.label)}}}\pdfbookmark[1]{{{bookmark(g.titre)}}}{{g-{g.id}}}")
        else:
            out.append((r"\par\addpenalty{-150}\entrygap" if i else r"\par") + rf"\ancre{{{g.id}}}\label{{nav:{g.id}}}\pdfbookmark[1]{{{bookmark(g.titre)}}}{{g-{g.id}}}\nopagebreak")
        for k, doc in enumerate(g.items):
            out.append(_head(book.spec_anchor(doc), doc.id, i + 1, g.label, first=k == 0))
            if doc.definition:
                out.append(rf"\ancre{{{doc.definition}}}\label{{def:{doc.definition}}}\nopagebreak")
            if doc.title:
                out.append(rf"{{\raggedright\noindent\textenglish{{\textbf{{{inline(guillemets(doc.title, anglais=True))}}}}}\par}}\nopagebreak")
            out.append(_meta([ordinaux(escape(x), r"\textsuperscript{{{}}}".format) for x in reperes.meta_spec(doc)]))
            see_also = _see_also(book.related(doc.related), "voir")
            linked = book.definition_for(doc) if section.detail else None
            summary = inline(clean_content(doc.summary)) + r"\par" if doc.summary else ""
            if linked:
                out += [summary, _body(linked.content, linked, fmt, book.mentions, see_also)]
            else:
                out += [summary, see_also]
    return _columns(fmt, "\n".join(x for x in out if x))


# --------------------------------------------------------------------------
# Assemblage et compilation
# --------------------------------------------------------------------------

def build_latex(book: Book, fmt: PdfFormat, legal: Optional[dict] = None) -> str:
    legal = legal or langue.legal()
    book.mentions = reperes.Mentions(book)
    wide = fmt.columns == 2
    s = [_preamble(fmt, legal, book), r"\begin{document}", r"\frontmatter", r"\pagestyle{frontmatter}",
         _cover_page(book, fmt), _title_page(book, legal, fmt), _copyright_page(book, legal, fmt),
         _summary(book, fmt),
         _front_text(t("contributeurs"), "contributeurs", "contributors.md", book, two_columns=wide, small=True),
         _front_text(t("note_auteur"), "note", "introduction.md", book, two_columns=wide),
         r"\cleardoublepage\mainmatter\pagestyle{dictionary}\setcounter{page}{1}"]
    render = {"dictionary": _dictionary_section, "chronology": _chronology_section, "specs": _specs_section}
    sections = book.edition.sections
    for i, section in enumerate(sections):
        s.append(_part_opener(book, section, fmt, i, len(sections)))
        s.append(render[section.kind](book, section, fmt))
    s += [_index_general(book, fmt), _index_categories(book, fmt), r"\clearpage\end{document}"]
    return "\n\n".join(x for x in s if x)


def _compile(tex_path: Path) -> subprocess.CompletedProcess:
    engine, binary = find_tex_engine()
    if engine is None:
        raise RuntimeError("Aucun moteur LaTeX : installez TeX Live (xelatex) ou Tectonic "
                           "(binaire dans .tools/bin/tectonic, voir scripts/README.md).")
    workdir = tex_path.parent
    if engine == "tectonic":
        # Une passe par processus, jusqu'à ce que le .aux ne bouge plus. Les recompilations
        # automatiques de Tectonic dans un même processus gonflent des lignes de plusieurs
        # dizaines de points (constaté avec Tectonic 0.17 : 936 pages au lieu de 744).
        cmd = [binary, "-X", "compile", "--reruns", "0", "--keep-intermediates", "--keep-logs",
               "--outdir", str(workdir), str(tex_path)]
    else:
        cmd = [binary, "-interaction=nonstopmode", "-halt-on-error", "-output-directory", str(workdir), str(tex_path)]
    # Les renvois portent une page : on recompose jusqu'à ce que plus aucun numéro ne bouge.
    aux = tex_path.with_suffix(".aux")
    aux.unlink(missing_ok=True)
    result, previous = None, None
    for _ in range(MAX_PASSES):
        result = subprocess.run(cmd, capture_output=True, text=True, errors="replace", cwd=workdir)
        if result.returncode != 0:
            break
        current = aux.read_text(errors="replace") if aux.exists() else ""
        if current == previous:
            break
        previous = current
    else:
        print(f"[ATTENTION] Les numéros de page ne se sont pas stabilisés en {MAX_PASSES} passes.")
    return result


def _page_count(pdf: Path) -> int:
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout if shutil.which("pdfinfo") else ""
    m = re.search(r"^Pages:\s+(\d+)", out, flags=re.MULTILINE)
    return int(m.group(1)) if m else 0


def _pour_imprimeur(pdf: Path) -> None:
    """Retire du livre à imprimer ce que KDP refuse dans un fichier : signets, liens, métadonnées.
    Les pages ne changent pas."""
    with pymupdf.open(pdf) as doc:
        for page in doc:
            doc.xref_set_key(page.xref, "Annots", "null")
        for key in ("Outlines", "Names", "Dests", "PageMode", "OpenAction"):
            doc.xref_set_key(doc.pdf_catalog(), key, "null")
        doc.set_metadata({})
        clean = pdf.with_suffix(".imprimeur.pdf")
        doc.save(clean, garbage=3, deflate=True, use_objstms=1)
    clean.replace(pdf)


def _log_problems(log: Path) -> List[str]:
    """Défauts que LaTeX tait : caractère absent d'une police, texte qui déborde de la colonne."""
    if not log.exists():
        return []
    text = log.read_text(errors="replace")
    out = [f"{n} × {what}" for what, n in _tally(re.findall(r"Missing character: (There is no \S+ \([^)]*\))", text)).items()]
    wide = [float(x) for x in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)", text) if float(x) > 3]
    if wide:
        out.append(f"{len(wide)} ligne(s) débordent de plus de 3 pt (jusqu'à {max(wide):.0f} pt)")
    undefined = len(re.findall(r"Reference `[^']+' on page \S+ undefined", text))
    if undefined:
        out.append(f"{undefined} renvoi(s) de page sans cible")
    return out


def _tally(items) -> dict:
    out: dict = {}
    for x in items:
        out[x] = out.get(x, 0) + 1
    return out


def generate(book: Book, output_dir: Optional[Path] = None, variant: str = "impression") -> Optional[Path]:
    """Génère un PDF de l'édition, au format qu'elle demande. Retourne le chemin, ou None en cas d'échec."""
    base = FORMATS.get(book.edition.format)
    if base is None:
        print(f"[ERREUR] format PDF inconnu : {book.edition.format} (formats : {', '.join(FORMATS)})")
        return None
    output_dir = output_dir or BUILD_DIR / book.edition.id
    screen = variant == "ecran"
    name = book.edition.file + ("-ecran" if screen else "")
    workdir = output_dir / ("tex-ecran" if screen else "tex")
    workdir.mkdir(parents=True, exist_ok=True)
    tex_path = workdir / f"{name}.tex"
    pdf = workdir / f"{name}.pdf"
    if base.color:
        ready = images.prepare(sorted((DEFINITIONS_ROOT / langue.code()).glob("*/*/assets/*.svg")))
        if not images.find_chrome():
            print("  [ATTENTION] Chrome introuvable : schémas en PNG couleur (CHROME_PATH=<chemin> pour le PDF vectoriel).")
        elif ready:
            print(f"  {ready} schéma(s) SVG convertis en PDF couleur ({images.CACHE_DIR})")

    # La marge intérieure dépend du nombre de pages, donc du livre imprimé : la variante écran la
    # reprend du dernier livre imprimé construit au même endroit, pour garder sa pagination.
    marker = output_dir / "marge-interieure.txt"
    if screen and marker.exists():
        base = replace(base, inner=float(marker.read_text().strip()))
    pages = 0
    for attempt in range(2):
        fmt = base.for_screen() if screen else base
        tex_path.write_text(build_latex(book, fmt), encoding="utf-8")
        rel = tex_path.relative_to(BASE_DIR) if tex_path.is_relative_to(BASE_DIR) else tex_path
        print(f"  Compilation de {rel} ({fmt.label}, marge intérieure {fmt.inner} mm)…", flush=True)
        result = _compile(tex_path)
        if result.returncode != 0 or not pdf.exists():
            log = workdir / f"{name}.log"
            tail = (result.stdout or "")[-1500:] + (result.stderr or "")[-1500:]
            print(f"[ERREUR] La compilation a échoué ({tex_path}).\n{tail}")
            if log.exists():
                for line in [l for l in log.read_text(errors="replace").splitlines() if l.startswith("!")][:10]:
                    print(f"  {line}")
            return None
        pages = _page_count(pdf)
        # Livre épais : si KDP exige une marge intérieure plus large, on recompose une fois.
        required = kdp_gutter(pages)
        if not screen and pages and base.inner < required and attempt == 0:
            base = replace(base, inner=round(required + 0.2, 1))
            continue
        break

    for problem in _log_problems(workdir / f"{name}.log"):
        print(f"[ATTENTION] {problem}")
    # Un contenu trop près de la coupe serait rogné à l'impression : le livre n'est pas livré.
    if not marges.rapport(pdf, None if screen else fmt.trim):
        print(f"[ERREUR] PDF non livré ; à examiner ici : {pdf}")
        return None
    if not screen:
        _pour_imprimeur(pdf)
    final = output_dir / f"{name}.pdf"
    shutil.move(str(pdf), final)
    print(f"[OK] PDF : {final} ({pages} pages, {fmt.label})")
    if screen:
        return final
    marker.write_text(f"{base.inner}\n")
    if pages and not KDP_MIN_PAGES <= pages <= KDP_MAX_PAGES:
        print(f"[ATTENTION] {pages} pages : KDP imprime de {KDP_MIN_PAGES} à {KDP_MAX_PAGES} pages "
              f"(broché, papier blanc{', couleur premium' if fmt.color else ''}).")
    elif fmt.color:
        print(f"  {pages} pages : " + ("couleur premium obligatoire chez KDP (la couleur standard s'arrête à 600 pages)."
                                       if pages > 600 else "couleur standard possible chez KDP (600 pages au plus)."))
    return final
