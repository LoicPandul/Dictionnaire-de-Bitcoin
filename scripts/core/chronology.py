#!/usr/bin/env python3
"""
Chronologie de l'écosystème (chronologie/<langue>/*.yaml).

Un fichier par année à partir de 2009, plus `avant-2009.yaml`. Chaque événement a une
date ISO (jour, mois ou année seule quand le jour n'est pas connu), un titre, un texte,
des renvois vers le dictionnaire et au moins deux sources indépendantes. Une traduction ne porte
que le titre et le texte : le reste se lit dans le fichier français.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

import yaml

from ..config import CHRONOLOGY_DIR
from . import langue, yaml_sync

DATE_RE = re.compile(r"^(-?\d{1,4})(?:-(\d{2}))?(?:-(\d{2}))?$")


@dataclass
class Event:
    date: str
    title: str
    text: str
    related: List[str] = field(default_factory=list)
    sources: List[str] = field(default_factory=list)
    file: str = ""
    key: str = ""                 # date, et rang de l'événement si le jour en compte plusieurs (yaml_sync.py)

    @property
    def parts(self):
        m = DATE_RE.match(self.date)
        if not m:
            return None
        year, month, day = m.groups()
        return int(year), int(month) if month else None, int(day) if day else None

    @property
    def year(self) -> Optional[int]:
        p = self.parts
        return p[0] if p else None

    @property
    def sort_key(self):
        p = self.parts or (9999, None, None)
        # Une date sans jour (ou sans mois) passe avant les dates précises de la même période.
        return (p[0], p[1] or 0, p[2] or 0, self.title)

    def day(self) -> str:
        """Date sans son année, dans la langue du livre : « 3 janvier », « January 3 », ou rien."""
        p = self.parts
        return langue.jour_mois(p[1], p[2]) if p else self.date


def load(base: Optional[Path] = None, lang: str = langue.ORIGINE) -> List[Event]:
    """Tous les événements, triés par date. Liste vide si le dossier n'existe pas."""
    base = base or CHRONOLOGY_DIR
    events: List[Event] = []
    if not base.exists():
        return events
    for path in sorted(base.glob("*.yaml")):
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        for key, raw in yaml_sync.keyed(yaml_sync.CHRONOLOGY, data.get("events")).items():
            events.append(Event(
                date=str(raw.get("date", "")),
                title=str(raw.get("title", "")).strip(),
                text=str(raw.get("text", "")).strip(),
                related=[str(s) for s in (raw.get("related") or [])],
                sources=[str(s) for s in (raw.get("sources") or [])],
                file=path.name,
                key=key,
            ))
    events.sort(key=lambda e: e.sort_key)
    if lang != langue.ORIGINE:   # après le tri : l'ordre est celui du français
        texts = yaml_sync.translated_texts(yaml_sync.CHRONOLOGY, lang)
        for e in events:
            e.title, e.text = (str(texts[e.file, e.key][k]).strip() for k in ("title", "text"))
    return events
