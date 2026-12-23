#!/usr/bin/env python3
"""
Conversion du markdown des définitions en LaTeX (XeLaTeX, polyglossia).

Le markdown du dictionnaire est volontairement restreint (docs/charte-editoriale.md) : paragraphes,
italique, gras dans les textes liminaires seulement, code inline et blocs de code,
formules `$…$` et `$$…$$`, listes, citations, tableaux, images `![alt](./assets/x.png)`
et liens. Chaque construction est protégée par un marqueur avant l'échappement des
caractères spéciaux, puis restaurée.

Les commandes LaTeX employées ici (\\code, \\schema, \\formule, \\debutlarge…) sont définies dans
templates/livre/preambule.tex.
"""

import re
from pathlib import Path
from typing import Optional

from ..core import langue
from . import images
from .typographie import FINE, FORMULE, INSECABLE, guillemets, lier_nombres, ordinaux, par_morceaux, titre

URL_TRAILING = ".,;:!?"
# Image d'une définition : texte alternatif, dossier relatif, fichier. Une traduction peut reprendre celle
# du français, quand il n'y a rien à y traduire (« ../../../fr/b/bch-bitcoin-cash/assets/image-1.png »).
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(((?:\./|(?:\.\./)+(?:[\w-]+/)+)assets/)([^)\s]+)\)")
# Un schéma, entre deux commentaires LaTeX : l'assemblage le retrouve pour placer les renvois.
SCHEMA_RE = re.compile(r"%SCHEMA\n(.*?)\n%FIN\n", re.DOTALL)

_SPECIAUX = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
    "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
}
# Caractères absents d'Archivo et d'Atkinson Hyperlegible Mono
_ABSENTS = {"₿": r"\btc{}", "‖": r"\ensuremath{\Vert}"}


def escape(text: str) -> str:
    """Échappe les caractères spéciaux LaTeX d'un texte brut."""
    return "".join(_SPECIAUX.get(ch) or _ABSENTS.get(ch) or ch for ch in text)


def _insecables(latex: str) -> str:
    """Espaces insécables et tirets des identifiants (« BIP-0032 » ne se coupe pas)."""
    latex = latex.replace(FINE, r"\,").replace(INSECABLE, "~")
    # Une adresse ou une empreinte citée dans le texte se coupe n'importe où, comme dans le code.
    latex = re.sub(r"(?<!\\)\b(?=\w*\d)[A-Za-z0-9]{24,}\b", lambda m: r"\cb{}".join(m.group(0)), latex)
    latex = re.sub(r"\b((?:BIP|BOLT|bLIP|BLIP|NIP|SLIP|RFC|CVE)-\d+)", r"\\mbox{\1}", latex)
    if langue.code() == "en":
        latex = re.sub(r"\bSP (800-\d+)", r"\\mbox{SP \1}", latex)   # publications du NIST
    # Sigles courts à trait d'union : SHA-512, ML-DSA-44.
    return re.sub(r"(?<![\w{\\-])([A-Z][A-Z0-9]{1,3}(?:-[A-Z0-9]{1,4}[a-z]?){1,2})(?![\w}-])", r"\\mbox{\1}", latex)


def _capitales(latex: str) -> str:
    """Un mot en capitales ne se coupe pas : « ECD-SA » se lirait comme un autre sigle."""
    return re.sub(r"(?<![\w\\{])([A-ZÀ-ÖØ-ÝŒ][A-Z0-9À-ÖØ-ÝŒ]{3,}s?)(?![\w}])", r"\\mbox{\1}", latex)


def title(text: str) -> str:
    """Titre d'entrée : échappé, apostrophe courbe, tiret demi-cadratin."""
    return _insecables(escape(titre(text)))


def bookmark(text: str) -> str:
    """Texte d'un signet PDF : ni commande de composition, ni espace fine."""
    return "".join(_SPECIAUX.get(ch, ch) for ch in titre(text).replace(FINE, " ").replace(INSECABLE, " "))


def escape_url(url: str) -> str:
    """Prépare une URL pour \\url dans un argument de commande."""
    return url.replace("\\", "/").replace("%", r"\%").replace("#", r"\#").replace("{", "").replace("}", "")


def lien(url: str) -> str:
    """Lien imprimé sans « https:// », que personne ne recopie, et sans barre finale."""
    url = url.replace(r"\_", "_")
    shown = re.sub(r"^https?://(www\.)?|/$", "", url)
    m = re.match(r"([^/]+/.*/)([\w-]{20,})$", shown) if langue.code() == "en" else None
    if m:   # l'adresse du dépôt se coupe avant le nom du projet, pas dedans
        return r"\coupurelien ".join(rf"\lien{{{escape_url(url)}}}{{{escape_url(x)}}}" for x in m.groups())
    return rf"\lien{{{escape_url(url)}}}{{{escape_url(shown)}}}"


def clean_content(content: str) -> str:
    """Normalise les espaces du texte ; ceux du code comptent et restent tels quels.

    polyglossia pose seul les espaces de la ponctuation française ; les autres espaces
    insécables (nombres, unités) sont posées par typographie.lier_nombres."""
    content = content.replace("&nbsp;", INSECABLE)
    content = content.replace("\u200b", "")  # espace sans chasse, absente d'Archivo
    content = re.sub(r"(https?)[\s]*:[\s]*//", r"\1://", content)

    def spaces(text: str) -> str:
        text = re.sub(r"[ \u00a0\u202f]+(?=[:;!?»])", " ", text)
        text = re.sub(r"(?<=«)[ \u00a0\u202f]+", " ", text)
        return re.sub(r"[ \t]+", " ", text)
    return lier_nombres(guillemets(par_morceaux(content, spaces)))


def fix_math(content: str) -> str:
    """Remplace les commandes mathématiques que la police ou les paquets ne gèrent pas."""
    content = re.sub(r"\\text\{([^}]+)\}", r"\\mathrm{\1}", content)
    content = re.sub(r"\\mod\b", r"\\bmod", content)
    return content


# --- code ---------------------------------------------------------------------

MONTANT_RE = re.compile(r"\d{1,3}(?:(?: \d{3})+|(?:,\d{3})+(?= ))(?: \w{1,5})?")


SEPARATEURS = "_/.:-=,"


def _morceau(word: str, i: int) -> str:
    """Suite de lettres et de chiffres qui contient le i-ième caractère de `word`."""
    return re.search(r"[^\W_]*$", word[:i]).group(0) + re.match(r"[^\W_]*", word[i:]).group(0)


def _empreinte(morceau: str) -> bool:
    """Adresse, clé ou empreinte : rien à y lire, elle se coupe n'importe où."""
    return len(morceau) > 19 and any(c.isdigit() for c in morceau)


def _coupure(word: str, i: int) -> str:
    """Coupure d'un long identifiant après son i-ième caractère, hors séparateur : libre entre deux mots
    collés (« TemplateVerify ») ou dans une empreinte, jamais au milieu d'un mot qui tient sur une ligne."""
    morceau = _morceau(word, i)
    if _empreinte(morceau) or (word[i].islower() and word[i + 1].isupper()):
        return r"\cb{}"
    return r"\penalty3000 " if len(morceau) > 26 else ""


def inline_code(code: str, entier: bool = False) -> str:
    """Code en ligne : un identifiant long se coupe après un séparateur, une empreinte n'importe où."""
    words = []
    for word in code.split(" "):
        out, n = [], len(word)
        if word.startswith("OP_") and n <= 26:   # un opcode se lit d'un bloc ; à défaut, coupé avant VERIFY
            words.append(re.sub(r"(?<=\w{12})(?=VERIFY$)", r"\\penalty700 ", word).replace("_", _SPECIAUX["_"]))
            continue
        for i, ch in enumerate(word):
            out.append(_SPECIAUX.get(ch) or _ABSENTS.get(ch) or ch)
            left = n - i - 1
            number = ch in ".,:" and word[i - 1:i].isdigit() and word[i + 1:i + 2].isdigit()
            separateur = n > 9 and ch in SEPARATEURS and not number
            if i >= 2 and left >= 3 and (separateur or n > 26):
                tient = 26 < n < 36 and entier   # il tient sur une ligne : mieux vaut couper avant lui
                out.append((r"\penalty500 " if tient else r"\cb{}") if separateur else _coupure(word, i))
        words.append("".join(out))
    montant = MONTANT_RE.fullmatch(code) or re.fullmatch(r"\d[\d.,]* [\w/]{1,6}", code)
    space = "~" if montant else " "   # « 15 000 sats » tient sur une ligne
    return rf"\code{{{space.join(words)}}}"


def _code_line(text: str) -> str:
    escaped = "".join(_SPECIAUX.get(ch) or _ABSENTS.get(ch) or ch for ch in text)
    # Les espaces multiples et les retraits comptent dans du code.
    escaped = re.sub(r" {2,}", lambda m: r"\ " * len(m.group(0)), escaped)
    return re.sub(r"^ ", r"\\ ", escaped)


def code_block(code: str, column_chars: int, wide_chars: int) -> str:
    """Bloc de code. Une ligne trop longue pour la colonne : bloc en pleine largeur si elle a une
    structure (des espaces), coupée à la largeur de la colonne si c'est une seule donnée
    (empreinte, clé, script), avec un retrait sur la suite."""
    source = code.split("\n")
    longest = max(len(l) for l in source)
    structured = any(" " in l.strip() for l in source if len(l) > column_chars)
    size = ""
    wide = False
    limit = column_chars
    if longest > column_chars and longest <= int(column_chars * 1.05):
        limit, size = longest, r"\fontsize{7.05}{9.4}\selectfont "  # à peine trop long : 7 pt, le minimum de KDP
    elif structured and wide_chars > column_chars:
        wide, limit = True, wide_chars
    lines = []
    for line in source:
        first = True
        while len(line) > (limit if first else limit - 2):
            cut = limit if first else limit - 2
            space = line.rfind(" ", int(cut * 0.6), cut + 1) if structured else -1
            if space > 0:
                cut = space
            elif line[cut - 1:cut + 1].isalnum() and not _empreinte(_morceau(line, cut)):   # « output_index » : après « _ »
                cut = next((i for i in range(cut, int(cut * 0.6), -1) if line[i - 1] in SEPARATEURS + "()‖"), cut)
            lines.append(("" if first else r"\ \ ") + _code_line(line[:cut]))
            line, first = line[cut:].lstrip(" "), False
        lines.append((("" if first else r"\ \ ") + _code_line(line)) if line else r"\mbox{}")
    block = "\\begin{codeblock}" + size + "\n\\noindent " + "\\\\\n".join(lines) + "\n\\end{codeblock}"
    return "\\debutlarge\n" + block + "\n\\finlarge" if wide else block


# --- tableaux -------------------------------------------------------------------

def _convert_table(table_text: str) -> Optional[str]:
    lines = table_text.strip().split("\n")
    if len(lines) < 3 or not re.match(r"^\|[\s\-:|]+\|$", lines[1].strip()):
        return None
    header = [c.strip() for c in lines[0].strip().strip("|").split("|")]
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines[2:]]
    n = len(header)
    col_spec = "@{}" + "".join([">{\\raggedright\\arraybackslash}X"] * n) + "@{}"
    out = [
        r"\par\vspace{3pt}",
        r"{\tablesize\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.25}\setlength{\arrayrulewidth}{0.3pt}",
        r"\noindent\begin{tabularx}{\linewidth}{" + col_spec + "}",
        r"\arrayrulecolor{foret}\hline",
        " & ".join(rf"\textbf{{{_cell(h)}}}" for h in header) + r" \\ \hline\arrayrulecolor{galet}",
    ]
    for i, row in enumerate(rows):
        cells = [_cell(c) for c in row[:n]] + [""] * max(0, n - len(row))
        out.append(" & ".join(cells) + r" \\ " + (r"\arrayrulecolor{foret}\hline\arrayrulecolor{black}"
                                                   if i == len(rows) - 1 else r"\hline"))
    out += [r"\end{tabularx}\par}", r"\vspace{3pt}"]
    return "\n".join(out)


def _emphasis(content: str) -> str:
    content = re.sub(r"\*\*([^*\n]+)\*\*", r"\\textbf{\1}", content)
    # « * » suivi d'une espace est une puce de liste, jamais une ouverture d'italique.
    italique = re.compile(r"(?<![\\*\w])\*(?=\S)([^*\n]+?)(?<=\S)\*(?!\w)")
    content = italique.sub(r"\\textit{\1}", content)
    # Une note tout en italique peut contenir un mot en italique : ce mot y passe en romain.
    content = italique.sub(lambda m: r"\textit{" + m.group(1).replace(r"\textit{", r"\textup{") + "}", content)
    content = re.sub(r"(?<![\\\w])\\_([^_\n]+?)\\_(?!\w)", r"\\textit{\1}", content)
    return content


def _cell(text: str) -> str:
    """Cellule de tableau : les marqueurs du texte englobant restent pour la restauration finale."""
    return _emphasis(escape(text))


def inline(text: str) -> str:
    """Convertit un fragment sur une ligne (cellule de tableau, titre court)."""
    return markdown_to_latex(text, inline_only=True)


def markdown_to_latex(content: str, folder: Optional[Path] = None, code_chars: tuple = (64, 64),
                      inline_only: bool = False, color: bool = True, credits: Optional[dict] = None,
                      figure_title: str = "", cmyk: bool = False, slug: str = "", mentions=None) -> str:
    """Convertit du markdown du dictionnaire en LaTeX.

    `folder` : dossier de l'entrée, d'où partent les chemins de ses images.
    `code_chars` : caractères par ligne de code dans la colonne, puis en pleine largeur.
    `color` : schémas en couleur, ou en noir et blanc (versions « -nb »). `cmyk` : schémas en
    couleur convertis dans les encres du livre imprimé.
    `credits` : crédit des images de tiers, par nom de fichier, imprimé sous la légende.
    `figure_title` : titre de l'entrée, rappelé dans la légende de ses schémas.
    `slug` : ancre de l'entrée, qui nomme aussi celles de ses schémas.
    `mentions` : renvois à lier dans le texte (reperes.Mentions).
    """
    store = []

    def keep(latex: str) -> str:
        store.append(latex)
        return f"\x00{len(store) - 1}\x00"

    # 1. Blocs de code
    if not inline_only:
        content = re.sub(r"```([\w+-]*)[ \t]*\n(.*?)```",
                         lambda m: keep(code_block(m.group(2).rstrip("\n"), *code_chars)), content, flags=re.DOTALL)

    # 2. Code inline. Avant un identifiant long, la ligne peut finir court plutôt que s'étirer.
    entier = langue.code() == "en"   # résumés de BIP compris
    if entier:
        content = re.sub(r"(?<=[\w:,;)])[ \u00a0](\(?)(?=`[^`\s]{27,}`)", lambda m: keep(r"\lignetrescourte ") + m.group(1), content)
    if not inline_only:
        # Une puce ou un numéro de liste suivi d'un code reste tel quel : c'est du balisage, pas du texte.
        content = re.sub(r"(?m)(^[ \t]*(?:[*+-]|\d+\.)[ \t]+)|(?<=[^\s|])[ \u00a0](\(?)(?=`[^`\n]{9,}`)",
                         lambda m: m.group(1) or keep(r"\lignecourte ") + m.group(2), content)
    content = re.sub(r"`([^`\n]+)`", lambda m: keep(inline_code(m.group(1), entier)), content)

    # 3. Formules (bloc puis inline)
    def formule(m):
        source = fix_math(m.group(1).strip())
        # Version sur deux lignes, coupée avant le signe égal, pour une formule bien plus large que la colonne.
        gauche, egal, droite = source.partition(" = ")
        coupee = rf"[{{\begin{{array}}{{@{{}}l@{{}}}}{gauche}\\\quad{{}}={droite}\end{{array}}}}]" if egal else ""
        return keep(rf"\formule{coupee}{{{source}}}")

    content = re.sub(r"\$\$(.+?)\$\$", formule, content, flags=re.DOTALL)
    content = re.sub(FORMULE, lambda m: keep("$" + fix_math(m.group(1)) + "$"), content)

    # 4. Images (avec ou sans texte alternatif)
    def image(m):
        if folder is None:
            return ""
        name = m.group(3)
        # Version couleur ou noir et blanc du schéma, vectorielle si possible (images.py).
        path = images.for_print((folder / m.group(2) / name).resolve(), color, cmyk).as_posix()
        caption = _insecables(_emphasis(ordinaux(escape(m.group(1).strip()), r"\textsuperscript{{{}}}".format)))
        credit = (credits or {}).get(name)
        if credit:
            # Un logo reste dans la colonne, sous le texte qu'il accompagne.
            credit = r"{\creditsize " + _insecables(_emphasis(escape(guillemets(credit)))) + r"\par}"
            return "\n\n" + keep(f"%SCHEMA\n\\logo{{{path}}}{{{caption}}}{{{credit}}}\n%FIN\n") + "\n\n"
        # La légende est étroite : un identifiant s'y coupe après « _ », un opcode seulement avant VERIFY.
        heading, caption = (re.sub(r"(?<!\bOP)(\\_)(?=\w{8})|(?<=\w{10})(?=VERIFY\b)", r"\1\\cb{}", x)
                            for x in (title(figure_title), caption))
        key = f"{slug}:{Path(name).stem}"
        return "\n\n" + keep(f"%SCHEMA\n\\schema{{{path}}}{{{heading}}}{{\\ancre{{fig:{key}}}{caption}\\label{{fig:{key}}}}}\n%FIN\n") + "\n\n"
    content = IMAGE_RE.sub(image, content)

    # 5. Liens markdown : le texte seul
    content = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r"\1", content)

    # 6. URL brutes
    def url(m):
        raw = m.group(0)
        trail = ""
        while raw and raw[-1] in URL_TRAILING:
            trail = raw[-1] + trail
            raw = raw[:-1]
        return keep(lien(raw)) + trail
    content = re.sub(r"https?://(?:\\_|[^\s<>()\[\]{}\\\"«»*\x00])+", url, content)

    # 7. Tableaux
    if not inline_only:
        def table(m):
            latex = _convert_table(m.group(0))
            return keep(latex) + "\n" if latex else m.group(0)
        content = re.sub(r"(?:^\|.+\|[ \t]*\n?)+", table, content, flags=re.MULTILINE)

    # 8. Titres (textes liminaires)
    if not inline_only:
        content = re.sub(r"^#{1,3} (.+)$", lambda m: keep(
            r"\par\addpenalty{-200}\vspace{0.7em}\noindent\vedette{" + title(m.group(1)) + r"}\par\nopagebreak"),
            content, flags=re.MULTILINE)

    # 9. Renvois écrits dans le texte, puis échappement du reste (marqueurs \x00n\x00 intacts)
    if mentions:
        content = mentions.lier(content, slug, lambda target, text, first: keep(
            rf"\mention{'' if first else 'suite'}{{{target}}}{{{_capitales(title(text))}}}"))
    content = ordinaux(_capitales(escape(content)), lambda e: keep(rf"\textsuperscript{{{e}}}"))

    # 10. Emphase
    content = _emphasis(content)

    if not inline_only:
        # 11. Citations
        content = re.sub(r"^> ?(.*)$", lambda m: r"\begin{quote}" + m.group(1) + r"\end{quote}", content, flags=re.MULTILINE)
        # 12. Listes
        content = _lists(content)
    content = _insecables(content)

    # 13. Restauration (en boucle : un marqueur peut en contenir un autre)
    for _ in range(4):
        content = re.sub(r"\x00(\d+)\x00", lambda m: store[int(m.group(1))].replace(FINE, r"\,").replace(INSECABLE, "~"), content)
    return content


def _lists(content: str) -> str:
    out, kind = [], None
    for line in content.split("\n"):
        s = line.strip()
        bullet = re.match(r"^[*\-] (.*)$", s)
        number = re.match(r"^\d+[.)] (.*)$", s)
        item_kind = "itemize" if bullet else "enumerate" if number else None
        if item_kind:
            if kind and kind != item_kind:
                out.append(rf"\end{{{kind}}}")
                kind = None
            if not kind:
                if out and out[-1].strip():
                    # La phrase qui annonce la liste ne reste pas seule au bas d'une colonne.
                    out += [r"\par\nopagebreak", ""]
                out.append(rf"\begin{{{item_kind}}}")
                kind = item_kind
            out.append(r"  \item " + (bullet or number).group(1))
        else:
            if kind and s:
                out.append(rf"\end{{{kind}}}")
                kind = None
            out.append(line)
    if kind:
        out.append(rf"\end{{{kind}}}")
    return "\n".join(out)
