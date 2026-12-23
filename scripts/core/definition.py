#!/usr/bin/env python3
"""
Classe représentant une définition du dictionnaire.
"""

import unicodedata
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, List, Optional

import yaml


@dataclass
class Definition:
    """Une entrée de definitions/<langue>/<lettre>/<slug>/."""

    uuid: str
    title: str
    slug: str
    category: str
    content: str            # definition.md : version développée
    path: Path

    short: Optional[str] = None   # courte.md : version courte (None si absente)
    english_term: Optional[str] = None
    french_term: Optional[str] = None
    cross_references: List[str] = field(default_factory=list)
    assets: List[dict] = field(default_factory=list)
    version: Optional[str] = None
    part: Optional[str] = None    # renseignée par Dictionary à partir de la taxonomie
    lang: str = "fr"
    source_slug: str = ""         # slug de l'entrée française, que citent la chronologie et les spécifications

    @classmethod
    def load(cls, directory: Path) -> "Definition":
        """Charge une définition depuis un dossier."""
        metadata_path = directory / "metadata.yaml"
        content_path = directory / "definition.md"
        short_path = directory / "courte.md"

        if not metadata_path.exists():
            raise FileNotFoundError(f"metadata.yaml manquant : {metadata_path}")
        if not content_path.exists():
            raise FileNotFoundError(f"definition.md manquant : {content_path}")

        with open(metadata_path, "r", encoding="utf-8") as f:
            metadata = yaml.safe_load(f) or {}

        content = content_path.read_text(encoding="utf-8")
        short = short_path.read_text(encoding="utf-8").strip() if short_path.exists() else None

        return cls(
            uuid=metadata.get("uuid", ""),
            title=metadata.get("title", ""),
            slug=metadata.get("slug", ""),
            category=metadata.get("category", ""),
            content=content,
            path=directory,
            short=short,
            english_term=metadata.get("english_term"),
            french_term=metadata.get("french_term"),
            cross_references=metadata.get("cross_references") or [],
            assets=metadata.get("assets") or [],
            version=metadata.get("version"),
            source_slug=metadata.get("slug", ""),
        )

    def translated(self, entry) -> "Definition":
        """La même entrée dans une autre langue (translations.Entry). Catégorie, renvois et images ne
        sont écrits que dans l'entrée d'origine ; son titre devient le terme français de la traduction."""
        title = entry.title or self.title
        return replace(self, title=title, slug=entry.slug, content=entry.definition, path=entry.path,
                       short=entry.short.strip() or None, lang=entry.lang, source_slug=self.slug, english_term=None,
                       french_term=self.title if title != self.title else self.french_term)

    @property
    def credits(self) -> Dict[str, str]:
        """Crédit de chaque image de tiers (champ `credit` de `assets:`, `credit_en` en anglais), par nom de fichier."""
        key = "credit" if self.lang == "fr" else f"credit_{self.lang}"
        return {a["filename"]: str(a[key]).strip() for a in self.assets
                if isinstance(a, dict) and a.get("filename") and str(a.get(key) or "").strip()}

    @property
    def sort_key(self) -> str:
        """Clé de tri alphabétique (sans accents, insensible à la casse, « œ » rangé comme « oe »).

        Dans une traduction, un titre qui commence par un nombre se range à ce nombre en toutes lettres,
        comme son slug : « 51% ATTACK » (fifty-one-percent-attack) est à F, pas seul avant A."""
        title = self.title
        if self.lang != "fr" and title[:1].isdigit() and not self.slug[:1].isdigit():
            title = self.slug.replace("-", " ")
        normalized = unicodedata.normalize("NFKD", title.replace("Œ", "OE").replace("œ", "oe"))
        return "".join(c for c in normalized if not unicodedata.combining(c)).upper()

    @property
    def first_letter(self) -> str:
        """Première lettre du titre, sans accent (pour le classement)."""
        return self.sort_key[:1]

    def __repr__(self) -> str:
        return f"Definition(title={self.title!r}, slug={self.slug!r})"
