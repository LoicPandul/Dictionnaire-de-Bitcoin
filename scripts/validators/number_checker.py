#!/usr/bin/env python3
"""
Écriture des nombres dans les textes français (charte éditoriale, section 1) : une espace avant
« % », et une espace entre les milliers dès quatre chiffres (« 2 016 blocs »).

Un nombre collé peut être une année, un numéro de BIP, un port ou une version : seul celui que
suit une unité qui se compte est signalé. Le code, les formules et les liens sont ignorés.
"""

import html
import re
from typing import Iterator, List, Tuple

from ..core import chronology, specs
from ..core.dictionary import Dictionary
from ..generators.typographie import par_morceaux

_POURCENT = re.compile(r"\d%")
_MOIS = ("janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre|"
         "en|dès|depuis|fin|début|vers|avant|après")
_COLLE = re.compile(
    r"(?<![\w.,/#:‑-])\d{4,}[ \u00a0\u202f](?:(?:premi|derni)(?:er|ère)s )?"
    r"(?:blocs?|intervalles|transactions|satoshis?|sats?|BTC|bitcoins?|octets?|bits?|vB|WU|[kKMGT]o|dollars?|euros?)\b")
_DATE = re.compile(rf"\b(?:{_MOIS})[ \u00a0]$", re.IGNORECASE)
_TEXTE_SVG = re.compile(r"<text\b[^>]*>(.*?)</text>", re.DOTALL)


def _textes(dictionary: Dictionary) -> Iterator[Tuple[str, str]]:
    for d in dictionary:
        yield d.slug, "\n".join([d.title, d.french_term or "", d.content, d.short or ""])
        for svg in sorted((d.path / "assets").glob("*.svg")):
            for m in _TEXTE_SVG.finditer(svg.read_text(encoding="utf-8")):
                yield f"{d.slug}/{svg.name}", html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))
    for name, serie in specs.load_all().items():
        for e in serie.entries:
            yield f"specifications/{name}.yaml {e.id}", e.summary or ""
    for ev in chronology.load():
        yield f"chronologie {ev.date}", f"{ev.title}\n{ev.text}"


def check(dictionary: Dictionary) -> List[str]:
    """Retourne les nombres mal écrits, sans rien modifier."""
    errors = []
    for where, text in _textes(dictionary):
        def one(part: str) -> str:
            errors.extend(f"[{where}] espace manquante avant « % » : « {m.group(0)} »" for m in _POURCENT.finditer(part))
            errors.extend(f"[{where}] espace des milliers manquante : « {m.group(0)} »" for m in _COLLE.finditer(part)
                          if not _DATE.search(part[:m.start()]))
            return part
        par_morceaux(text, one)
    return errors
