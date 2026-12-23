#!/usr/bin/env python3
"""
Typographie commune au PDF et à l'EPUB, dans la langue du livre (core/langue.py).

Les définitions écrivent presque toujours une espace simple là où il faut une espace insécable
(« 16 384 octets », « 32 bytes »). Sans correction, le nombre se coupe en fin de ligne. Le texte
anglais garde des guillemets et des apostrophes droits dans les sources : le livre les imprime
courbes. Ces règles s'appliquent au texte seul : le code, les formules et les URL restent tels quels.
"""

import re

from ..core import langue

FINE = "\u202f"        # espace fine insécable : séparateur de milliers
INSECABLE = "\u00a0"
_ESPACES = " \u00a0\u202f"

# Formule en ligne `$…$`. Le « $ » d'un montant n'en ouvre ni n'en ferme une : dans « from $17.50 to
# $0.01 », le second suit une espace et précède un chiffre.
FORMULE = r"(?<!\\)\$(?!\s)([^$\n]+?)(?<!\s)\$(?!\d)"
_FORMULE_ENTIERE = FORMULE.replace("([^", "[^").replace("+?)", "+?")

# Ce qui ne se touche pas : blocs de code, code en ligne, formules, URL, chemins d'images.
_PROTEGE = re.compile(r"(```.*?```|`[^`\n]+`|\$\$.+?\$\$|" + _FORMULE_ENTIERE + r"|\]\([^)\s]+\)|https?://[^\s<>()\[\]]+)",
                      flags=re.DOTALL)

_MILLIERS = re.compile(rf"(?<![\d.,])(\d{{1,3}})((?:[{_ESPACES}]\d{{3}})+)(?!\d)")
_UNITES = ("%|€|\\$|₿|(?:bits?|octets?|BTC|sats?|vB|WU|kWU|MWU|[kKMGT]o|h|min|s|ms|[kMGT]?W|[kMGT]Wh|"
           "[kMGTPEZ]?H/s|[kMGT]?Hz|nm|euros?|dollars?|USD|blocs?|millions?|milliards?)(?![\\w-])")
_NOMBRE_UNITE = re.compile(rf"(\d)[{_ESPACES}](?={_UNITES})")
# En anglais, la virgule des milliers ne laisse rien à couper ; une date garde son mois et son jour ensemble.
_UNITES_EN = ("(?:bits?|bytes?|sats?|satoshis?|BTC|vB|vbytes?|virtual bytes|WU|kWU|MWU|weight units?|[kKMGT]i?B|h|min|s|ms|"
              "[kMGT]?W|[kMGT]Wh|[kMGTPEZ]?H/s|[kMGT]?Hz|nm|euros?|dollars?|USD|blocks?|million|billion|trillion)(?![\\w-])")
_NOMBRE_UNITE_EN = re.compile(rf"(\d)[{_ESPACES}](?={_UNITES_EN})")
_MOIS_JOUR_EN = re.compile(r"\b(January|February|March|April|May|June|July|August|September|October|November|December) (?=\d{1,2}\b)")


def _lier(text: str) -> str:
    if langue.code() == "en":
        return _MOIS_JOUR_EN.sub(rf"\1{INSECABLE}", _NOMBRE_UNITE_EN.sub(rf"\1{INSECABLE}", text))
    text = _MILLIERS.sub(lambda m: m.group(1) + re.sub(rf"[{_ESPACES}]", FINE, m.group(2)), text)
    return _NOMBRE_UNITE.sub(rf"\1{INSECABLE}", text)


def par_morceaux(content: str, fonction) -> str:
    """Applique `fonction` au texte seul ; code, formules et URL ne bougent pas."""
    parts = _PROTEGE.split(content)
    return "".join(p if i % 2 else fonction(p) for i, p in enumerate(parts))


def lier_nombres(content: str) -> str:
    """Rend insécables les séparateurs de milliers et l'espace entre un nombre et son unité."""
    return par_morceaux(content, _lier)


def guillemets(content: str, anglais: bool = False) -> str:
    """Guillemets et apostrophes droits du texte anglais → courbes ; `anglais` pour un titre de BIP, qui
    l'est dans tous les livres. Le texte français écrit déjà ses guillemets et chaque générateur pose ses
    apostrophes : n'y restent que ceux d'une citation anglaise (« the notion of "spam" »).

    Un guillemet ouvre au début du texte, après une espace, un tiret, une barre ou une parenthèse, sans
    compter les astérisques de l'italique ; il ferme partout ailleurs. Une apostrophe devant un chiffre
    (« '82 ») remplace le siècle : elle ne s'ouvre pas."""
    if not ('"' in content or "'" in content):
        return content
    if langue.code() == "fr" and not anglais:
        return par_morceaux(content, lambda text: re.sub(r'"([^"\n]+)"', "“\\1”", text))
    protege = [m.span() for m in _PROTEGE.finditer(content)]
    out, suivant = [], 0
    for i, ch in enumerate(content):
        while suivant < len(protege) and protege[suivant][1] <= i:
            suivant += 1
        if ch not in "\"'" or (suivant < len(protege) and protege[suivant][0] <= i):
            out.append(ch)
            continue
        avant = content[:i].rstrip("*_")[-1:] if content[i - 1:i] in ("*", "_") else content[i - 1:i]
        ouvre = not avant or avant.isspace() or avant in "([{–—-/“‘"
        if ch == '"':
            out.append("“" if ouvre else "”")
        else:
            out.append("‘" if ouvre and not content[i + 1:i + 2].isdigit() else "’")
    return "".join(out)


# Même règle que le site : « 1er », « 1re », « 445e bloc », « XVIIIe siècle ».
_ORDINAL = re.compile(rf"(?<![\w./‑-])(?:(1)(ers?|res?)|(\d{{1,3}}(?:[{_ESPACES}]\d{{3}})*)(es?))(?!\w)"
                      rf"|(?<!\w)([IVXL]{{2,}}|[IVX])(es?)(?=[{_ESPACES}]siècles?\b)")


def ordinaux(text: str, exposant) -> str:
    """Met la terminaison des ordinaux français en exposant ; `exposant` rend son balisage. L'anglais
    (« 21st ») l'écrit sur la ligne."""
    if langue.code() != "fr":
        return text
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
