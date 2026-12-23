#!/usr/bin/env python3
"""
Repères de recherche communs au PDF et à l'EPUB : onglets, index, libellés des spécifications.

  - `groupes(section)` découpe une section en groupes, un par onglet : lettres d'un dictionnaire,
    années de la chronologie, centaines de BIP, séries BOLT et bLIP ;
  - `index_general(book)` : tous les titres, leurs équivalents anglais ou français, les noms
    développés des sigles et les titres d'origine des BIP, BOLT et bLIP, en une seule liste ;
  - `index_categories(book)` : les entrées de chaque catégorie.
"""

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from ..core.book import Book, Section
from ..core.chronology import MOIS_FR

STATUTS = {
    # BIP (BIP-0003 et anciens statuts de BIP-0002), bLIP
    "draft": "Brouillon", "complete": "Complet", "deployed": "Déployé", "closed": "Clos",
    "final": "Final", "active": "Actif", "proposed": "Proposé", "withdrawn": "Retiré",
    "replaced": "Remplacé", "rejected": "Rejeté", "obsolete": "Obsolète", "deferred": "Reporté",
}
TYPES = {"specification": "Spécification", "informational": "Information", "process": "Processus",
         "standards track": "Spécification"}


@dataclass
class Groupe:
    """Contenu d'un onglet : `items` porte des définitions, des événements ou des documents."""
    id: str                 # ancre, unique dans le livre
    label: str              # onglet et sommaire
    titre: str              # intertitre et signet
    items: list = field(default_factory=list)
    intertitre: bool = True  # faux : le groupe commence sans titre imprimé


@dataclass
class EntreeIndex:
    texte: str
    cible: str                      # ancre de l'entrée
    renvoi: Optional[str] = None    # titre de l'entrée ou son sigle, si `texte` est un autre nom
    anglais: bool = False           # titre d'origine d'une spécification : ponctuation anglaise


def cle_de_tri(text: str) -> str:
    """Ordre alphabétique sans accents ni casse, ponctuation de tête ignorée."""
    normalized = unicodedata.normalize("NFKD", text.replace("Œ", "OE").replace("œ", "oe"))
    plain = "".join(c for c in normalized if not unicodedata.combining(c)).upper()
    return re.sub(r"^[^A-Z0-9]+", "", plain) or plain


def groupes(section: Section) -> List[Groupe]:
    if section.kind == "dictionary":
        return [Groupe(f"{section.id}-{letter.lower()}", letter, letter, list(defs))
                for letter, defs in section.letters.items()]
    if section.kind == "chronology":
        years: dict = {}
        for ev in section.events:
            years.setdefault(ev.year, []).append(ev)
        return [Groupe(f"{section.id}-{y}", str(y), str(y), evs) for y, evs in years.items()]
    out = []
    for serie in section.series:
        if len(section.series) > 1:
            out.append(Groupe(f"{section.id}-{serie.series}", serie.label, serie.label, list(serie.entries)))
            continue
        hundreds: dict = {}
        for doc in serie.entries:
            hundreds.setdefault(doc.sort_key // 100, []).append(doc)
        for docs in hundreds.values():
            first, last = docs[0], docs[-1]
            title = first.id if first is last else f"{first.id} à {last.id}"
            label = f"{max(first.sort_key // 100 * 100, 1):04d}"
            out.append(Groupe(f"{section.id}-{first.sort_key}", label, title, docs, intertitre=False))
    return out


# --- spécifications ---------------------------------------------------------

def statut(doc) -> str:
    return ", ".join(STATUTS.get(s.lower(), s) for s in doc.status)


def type_doc(doc) -> str:
    return TYPES.get(doc.type.lower(), doc.type)


def date_fr(iso: str) -> str:
    """« 2012-02-11 » → « 11 février 2012 »."""
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", iso)
    if not m:
        return iso
    day = int(m.group(3))
    return f"{'1er' if day == 1 else day} {MOIS_FR[int(m.group(2))]} {m.group(1)}"


def meta_spec(doc) -> List[str]:
    """Statut, type et date de création d'un document, en français."""
    out = [statut(doc), type_doc(doc)]
    if doc.created:
        out.append(f"créé le {date_fr(doc.created)}")
    return [x for x in out if x]


# --- index -------------------------------------------------------------------

def _definitions(book: Book):
    for s in book.edition.sections:
        if s.kind == "dictionary":
            for defs in s.letters.values():
                yield from defs


def _developpe(short: str, long: str) -> bool:
    """Vrai si `long` développe le sigle `short` : ses lettres s'y suivent dans l'ordre (TX vaut TRANS).

    « HD - HIERARCHICAL-DETERMINISTIC » en est un ; « BRANCHE - GIT » précise seulement le sens."""
    if " " in short:   # NŒUD SPV - NŒUD LÉGER : deux noms de la même chose
        return short.split()[0] == long.split()[0]
    letters = iter(re.sub(r"[^A-Z]", "", cle_de_tri(long)).replace("TRANS", "TX"))
    return all(ch in letters for ch in re.sub(r"[^A-Z]", "", cle_de_tri(short)))


def _autres_noms(d) -> List[str]:
    """Noms sous lesquels on peut chercher l'entrée : traduction, nom développé d'un sigle."""
    names = []
    if " - " in d.title:
        short, _, long = d.title.partition(" - ")
        if len(short) <= 8 and _developpe(short, long):
            names.append(long)
    for term in (d.english_term, d.french_term):
        names += [t.strip() for t in re.split(r"\s+/\s+", term or "") if t.strip()]
    seen, out = {cle_de_tri(d.title)}, []
    for n in names:
        k = cle_de_tri(n)
        if k not in seen:
            seen.add(k)
            out.append(n)
    return out


def _titre_de_renvoi(name: str, title: str, starts: Counter) -> str:
    """« NDK » au lieu de « NDK - NOSTR DEVELOPMENT KIT » : après une flèche, le sigle suffit.

    Le titre reste entier si le sigle en désigne plusieurs, sauf depuis son nom développé, ou si `name`
    commence par ce sigle (P2P - PEER-TO-PEER)."""
    short, dash, long = title.partition(" - ")
    if not dash or len(short) > 8 or not _developpe(short, long) or name.startswith(short):
        return title
    return short if starts[short] == 1 or cle_de_tri(name) == cle_de_tri(long) else title


def index_general(book: Book) -> List[Tuple[str, List[EntreeIndex]]]:
    entries = []
    starts = Counter(d.title.partition(" - ")[0] for d in _definitions(book))
    for d in _definitions(book):
        entries.append(EntreeIndex(d.title, d.slug))
        entries += [EntreeIndex(n, d.slug, _titre_de_renvoi(n, d.title, starts)) for n in _autres_noms(d)]
    for s in book.edition.sections:
        if s.kind == "specs":
            for serie in s.series:
                for doc in serie.entries:
                    if doc.title:
                        entries.append(EntreeIndex(doc.title, book.spec_anchor(doc), doc.id, anglais=True))
    entries.sort(key=lambda e: (cle_de_tri(e.texte), e.renvoi or ""))
    letters: dict = {}
    for e in entries:
        k = cle_de_tri(e.texte)[:1]
        letters.setdefault(k if k.isalpha() else "0-9", []).append(e)
    return list(letters.items())


class Mentions:
    """Renvois écrits dans le texte d'une entrée : un titre après « voir » (« voir PACKAGE RELAY ») ou,
    partout, un titre de plusieurs mots en capitales (« un SIGNATAIRE NOSTR »)."""

    def __init__(self, book: Book):
        self.slugs = {d.title: d.slug for d in _definitions(book)}
        titles = sorted(self.slugs, key=len, reverse=True)
        composed = [t for t in titles if " " in t and len(t) >= 8 and len(re.findall(r"[^\W\d_]{3,}", t)) > 1]
        after, anywhere = ("|".join(map(re.escape, ts)) or r"(?!)" for ts in (titles, composed))
        self.pattern = re.compile(rf"(?:(?<=[Vv]oir )|(?<=[Vv]oir aussi ))(?:{after})(?![\w-])"
                                  rf"|(?<![\w`-])(?:{anywhere})(?![\w-])")

    def lier(self, content: str, own: str, link) -> str:
        """Remplace chaque mention par `link(ancre, titre, première fois)`, sauf celles de l'entrée elle-même."""
        seen = {own}

        def one(m) -> str:
            slug = self.slugs[m.group(0)]
            if slug == own:
                return m.group(0)
            first = slug not in seen
            seen.add(slug)
            return link(slug, m.group(0), first)
        return self.pattern.sub(one, content)


def index_categories(book: Book) -> List[Tuple[object, List[Tuple[str, list]]]]:
    """[(partie, [(catégorie, définitions triées)])], dans l'ordre de templates/parts.yaml."""
    by_cat: dict = {}
    for d in _definitions(book):
        by_cat.setdefault(d.category, []).append(d)
    out = []
    for part in book.taxonomy.parts:
        cats = [(c, sorted(by_cat[c], key=lambda d: d.sort_key)) for c in part.categories if c in by_cat]
        if cats:
            out.append((part, cats))
    return out
