#!/usr/bin/env python3
"""
Langue du livre en cours de génération : ses textes, ses dates et ses nombres.

Le français est la langue d'origine et la valeur par défaut ; `choisir("en")` passe à une langue
traduite de templates/languages.yaml. Tout ce que les générateurs impriment eux-mêmes (« Voir aussi »,
« Sommaire », statuts des BIP, mois…) est dans templates/<langue>/textes.yaml. Une traduction a en
plus templates/<langue>/book.yaml : titres et introductions des parties, noms des catégories, titres
des éditions, que le français lit dans templates/parts.yaml et templates/editions.yaml.

Une génération ne parle qu'une langue à la fois : la langue courante vaut pour tout le processus.
"""

from functools import lru_cache
from pathlib import Path
from typing import List, Optional

import yaml

from ..config import TEMPLATES_DIR

ORIGINE = "fr"
_courante = ORIGINE


def choisir(lang: str = ORIGINE) -> None:
    """Change la langue du livre ; une langue sans textes.yaml est une erreur."""
    global _courante
    if not (TEMPLATES_DIR / lang / "textes.yaml").exists():
        raise ValueError(f"langue sans templates/{lang}/textes.yaml : {lang}")
    _courante = lang


def code() -> str:
    return _courante


def dossier(lang: Optional[str] = None) -> Path:
    """Textes du livre : introduction.md, contributors.md, legal.yaml, textes.yaml."""
    return TEMPLATES_DIR / (lang or _courante)


@lru_cache(maxsize=None)
def _yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def textes(lang: Optional[str] = None) -> dict:
    return _yaml(dossier(lang) / "textes.yaml")


def livre(lang: Optional[str] = None) -> dict:
    """Parties, catégories et éditions traduites ; vide en français, qui les lit à la source."""
    return _yaml(dossier(lang) / "book.yaml")


def t(cle: str, **valeurs) -> str:
    """Texte `cle` dans la langue du livre. Une clé absente est une erreur, jamais un repli en français."""
    texte = textes()[cle]
    return texte.format(**valeurs) if valeurs else texte


def compte(n: int, cle: str) -> str:
    """« 1 entrée », « 12 entrées » : `cle` porte le singulier et le pluriel."""
    return f"{n} {accorde(n, cle)}"


def accorde(n: int, cle: str) -> str:
    singulier, pluriel = textes()[cle]
    return pluriel if n > 1 else singulier


def milliers(n: int, separateur: str) -> str:
    """Nombre et son séparateur de milliers : `separateur` en français, une virgule en anglais."""
    return f"{n:,}" if _courante != ORIGINE else f"{n:,}".replace(",", separateur)


def legal(lang: Optional[str] = None) -> dict:
    """Mentions légales. Une traduction reprend l'auteur, la licence et les liens du français, jamais
    ses ISBN : chaque livre imprimé a le sien."""
    lang = lang or _courante
    origine = _yaml(dossier(ORIGINE) / "legal.yaml")
    if lang == ORIGINE:
        return dict(origine)
    return {**{k: v for k, v in origine.items() if not k.startswith("isbn")}, **_yaml(dossier(lang) / "legal.yaml")}


# --- dates -------------------------------------------------------------------

def date(annee: int, mois: Optional[int] = None, jour: Optional[int] = None) -> str:
    """« 3 janvier 2009 » ou « January 3, 2009 » ; le mois ou l'année seule si le jour manque."""
    if not mois:
        return str(annee)
    if _courante != ORIGINE and jour:
        return f"{jour_mois(mois, jour)}, {annee}"
    return f"{jour_mois(mois, jour)} {annee}"


def jour_mois(mois: Optional[int], jour: Optional[int] = None) -> str:
    """La même date sans son année : « 3 janvier », « January 3 », « janvier », ou rien."""
    if not mois:
        return ""
    nom = noms_des_mois()[mois - 1]
    if not jour:
        return nom
    if _courante != ORIGINE:
        return f"{nom} {jour}"
    return f"{'1er' if jour == 1 else jour} {nom}"


def noms_des_mois() -> List[str]:
    return textes()["mois"]


def problemes(langues) -> List[str]:
    """Clés qui manquent ou en trop dans les textes d'une traduction, comparés au français."""
    erreurs = []
    reference = textes(ORIGINE)
    for lang in langues:
        traduits = textes(lang)
        if not traduits:
            continue
        for cle in sorted(set(reference) ^ set(traduits)):
            erreurs.append(f"templates/{lang}/textes.yaml : clé « {cle} » {'manquante' if cle in reference else 'inconnue'}")
        for cle in sorted(set(reference) & set(traduits)):
            if type(reference[cle]) is not type(traduits[cle]):
                erreurs.append(f"templates/{lang}/textes.yaml : « {cle} » n'a pas la même forme qu'en français")
            elif isinstance(reference[cle], str) and _champs(reference[cle]) != _champs(traduits[cle]):
                erreurs.append(f"templates/{lang}/textes.yaml : « {cle} » n'a pas les mêmes champs entre accolades qu'en français")
        traduit = livre(lang)
        source = _yaml(TEMPLATES_DIR / "parts.yaml").get("parts", [])
        for part in source:
            if part["id"] not in traduit.get("parts", {}):
                erreurs.append(f"templates/{lang}/book.yaml : partie « {part['id']} » manquante")
            for cat in part.get("categories", []):
                if cat["name"] not in traduit.get("categories", {}):
                    erreurs.append(f"templates/{lang}/book.yaml : catégorie « {cat['name']} » manquante")
        for ident, edition in _yaml(TEMPLATES_DIR / "editions.yaml").get("editions", {}).items():
            autre = traduit.get("editions", {}).get(ident, {})
            erreurs += [f"templates/{lang}/book.yaml : édition « {ident} », « {k} » manquant"
                        for k in ("title", "subtitle", "file", "cover") if edition.get(k) and not autre.get(k)]
            for s in edition.get("sections", []):
                cle = s.get("id", "chronologie" if s["type"] == "chronology" else None)
                if s["type"] != "dictionary" and cle not in autre.get("sections", {}):
                    erreurs.append(f"templates/{lang}/book.yaml : édition « {ident} », section « {cle} » manquante")
    return erreurs


def _champs(texte: str) -> set:
    from string import Formatter
    return {nom for _, nom, _, _ in Formatter().parse(texte) if nom}
