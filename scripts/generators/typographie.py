#!/usr/bin/env python3
"""
Typographie française commune au PDF et à l'EPUB.

Les définitions écrivent presque toujours une espace simple là où le français veut une espace
insécable (« 16 384 octets », « 32 octets »). Sans correction, le nombre se coupe en fin de
ligne. Ces règles s'appliquent au texte seul : le code, les formules et les URL restent tels quels.
"""

import re

FINE = "\u202f"        # espace fine insécable : séparateur de milliers
INSECABLE = "\u00a0"
_ESPACES = " \u00a0\u202f"

# Ce qui ne se touche pas : blocs de code, code en ligne, formules, URL, chemins d'images.
_PROTEGE = re.compile(r"(```.*?```|`[^`\n]+`|\$\$.+?\$\$|(?<!\\)\$[^$\n]+?\$|\]\([^)\s]+\)|https?://[^\s<>()\[\]]+)",
                      flags=re.DOTALL)

_MILLIERS = re.compile(rf"(?<![\d.,])(\d{{1,3}})((?:[{_ESPACES}]\d{{3}})+)(?!\d)")
_UNITES = ("%|€|\\$|₿|(?:bits?|octets?|BTC|sats?|vB|WU|kWU|MWU|[kKMGT]o|h|min|s|ms|[kMGT]?W|[kMGT]Wh|"
           "[kMGTPEZ]?H/s|[kMGT]?Hz|nm|euros?|dollars?|USD|blocs?|millions?|milliards?)(?![\\w-])")
_NOMBRE_UNITE = re.compile(rf"(\d)[{_ESPACES}](?={_UNITES})")


def _lier(text: str) -> str:
    text = _MILLIERS.sub(lambda m: m.group(1) + re.sub(rf"[{_ESPACES}]", FINE, m.group(2)), text)
    return _NOMBRE_UNITE.sub(rf"\1{INSECABLE}", text)


def par_morceaux(content: str, fonction) -> str:
    """Applique `fonction` au texte seul ; code, formules et URL ne bougent pas."""
    parts = _PROTEGE.split(content)
    return "".join(p if i % 2 else fonction(p) for i, p in enumerate(parts))


def lier_nombres(content: str) -> str:
    """Rend insécables les séparateurs de milliers et l'espace entre un nombre et son unité."""
    return par_morceaux(content, _lier)


# Même règle que le site : « 1er », « 1re », « 445e bloc », « XVIIIe siècle ».
_ORDINAL = re.compile(rf"(?<![\w./‑-])(?:(1)(ers?|res?)|(\d{{1,3}}(?:[{_ESPACES}]\d{{3}})*)(es?))(?!\w)"
                      rf"|(?<!\w)([IVXL]{{2,}}|[IVX])(es?)(?=[{_ESPACES}]siècles?\b)")


def ordinaux(text: str, exposant) -> str:
    """Met la terminaison des ordinaux en exposant ; `exposant` rend son balisage."""
    def one(m) -> str:
        number, ending = (g for g in m.groups() if g)
        return number + exposant(ending)
    return _ORDINAL.sub(one, text)


def titre(text: str) -> str:
    """Titre d'entrée imprimé : apostrophe et guillemets courbes, tiret demi-cadratin entre un sigle
    et son nom, « 0xCB » plutôt que « 0XCB »."""
    text = re.sub(r"\b0X(?=[0-9A-F]+\b)", "0x", text)
    text = re.sub(r'"([^"]*)"', "“\\1”", text)
    text = re.sub(r"(^|[\s(])'(?=\w)", "\\1‘", text)
    return _lier(text.replace("'", "’").replace(" - ", " – "))
