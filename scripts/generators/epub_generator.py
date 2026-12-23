#!/usr/bin/env python3
"""
Génération de l'EPUB 3 d'une édition (livre numérique, Amazon Kindle compris).

  - Navigation à trois niveaux : partie, lettre (année, centaine de BIP), entrée. Un sommaire et
    un alphabet cliquable en tête de chaque lettre, un index général et un index par catégorie.
  - Renvois dans les deux sens : « Voir aussi » mène à une entrée, « Cité par » en revient. Un terme
    cité dans le texte (« voir PACKAGE RELAY ») est un lien.
  - Aucune couleur de texte ni de fond imposée : le livre suit le mode clair, sépia ou sombre et la
    taille de police de la liseuse. Seuls les filets portent la mandarine de la charte.
  - Formules en MathML (latex2mathml) avec leur source en texte de remplacement, images en
    256 couleurs dans OEBPS/images/, fichiers XHTML limités à quelques dizaines de Ko.

Le fichier produit doit passer epubcheck sans erreur (`python3 scripts/main.py build --format epub`).
"""

import html
import io
import re
import shutil
import uuid
import zipfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from math import pi, sin
from pathlib import Path
from typing import Dict, List, Optional

import markdown as md
from PIL import Image, ImageChops, ImageStat
from latex2mathml.converter import convert as latex_to_mathml

from ..config import BUILD_DIR, FONTS_DIR, PICTOGRAMS_DIR, TEMPLATES_DIR
from ..core import langue
from ..core.book import Book, Section
from ..core.langue import t
from . import reperes
from .latex import IMAGE_RE, MONTANT_RE
from .pdf_generator import cover_file, for_edition, titre_edition
from .typographie import FINE, FORMULE, INSECABLE, guillemets, lier_nombres, ordinaux, titre

FILE_CHARS = 60_000      # source au plus par fichier : une liseuse à encre ouvre vite un petit fichier
PICTO_GRAY = "#7C8A83"    # contraste de 3,6 sur blanc et de 5,8 sur noir
URL_RE = re.compile(r"https?://(?:\\_|[^\s<>()\[\]{}\\\"«»*\u0007])+")
FONTS = {"ArchivoVedette-Regular.ttf": "font/ttf", "AtkinsonHyperlegibleMono-Regular.ttf": "font/ttf"}
MIME = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif",
        "svg": "image/svg+xml", "webp": "image/webp"}
E = html.escape          # texte et attributs XHTML


def _image_legere(path: Path):
    """PNG ramené à 256 couleurs, trois fois plus léger pour un schéma en aplats : Amazon déduit des frais de
    livraison au Mo. L'image d'origine reste si elle est transparente, déjà légère, ou si l'écart se verrait."""
    if path.suffix.lower() != ".png":
        return path
    with Image.open(path) as im:
        if im.mode != "RGB":
            return path
        light = im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        if max(ImageStat.Stat(ImageChops.difference(im, light.convert("RGB"))).rms) > 2:
            return path
        out = io.BytesIO()
        light.save(out, "PNG", optimize=True)
    return out.getvalue() if out.tell() < path.stat().st_size else path


def _text(text: str) -> str:
    """Texte brut composé : apostrophes, espaces insécables. L'espace fine manque à des polices de
    liseuse : l'insécable ordinaire la remplace."""
    if langue.code() != "fr":
        return lier_nombres(guillemets(text))
    text = re.sub(r"(?<=\w)'(?=[\w«(*`\u0007])", "’", guillemets(text))
    text = re.sub(r"[ \u00a0\u202f]+([:;!?»])", INSECABLE + r"\1", text)
    text = re.sub(r"«[ \u00a0\u202f]+", "«" + INSECABLE, text)
    return lier_nombres(text).replace(FINE, INSECABLE)


def _title(text: str) -> str:
    return titre(text).replace(FINE, INSECABLE)


def _index_title(text: str) -> str:
    """Titre dans un index : un tiret commence la ligne au lieu de la finir."""
    return re.sub(r" ([–|]) ", rf" \1{INSECABLE}", _title(text))


class _Converter:
    """Markdown du dictionnaire → XHTML (code, formules, liens et images protégés)."""

    def __init__(self, images: Dict[str, str], mentions: reperes.Mentions, href):
        self.images = images          # chemin source → nom dans OEBPS/images
        self.mentions = mentions
        self.href = href              # ancre → lien, ou "" si l'édition ne contient pas l'entrée

    def __call__(self, content: str, folder: Optional[Path] = None, slug: str = "", name: str = "",
                 credits: Optional[Dict[str, str]] = None, own: Optional[str] = None) -> str:
        """`folder` : dossier de l'entrée, d'où partent les chemins de ses images.
        `own` : ancre de l'entrée convertie, "" si elle n'en a pas, None hors du dictionnaire
        (aucun renvoi cherché dans le texte)."""
        store: List[str] = []

        def keep(xhtml: str) -> str:
            store.append(xhtml)
            return f"\u0007{len(store) - 1}\u0007"

        def restore(xhtml: str) -> str:
            for _ in range(3):
                xhtml = re.sub(r"\u0007(\d+)\u0007", lambda m: store[int(m.group(1))], xhtml)
            return xhtml

        content = re.sub(r"```([\w+-]*)[ \t]*\n(.*?)```", lambda m: "\n\n" + keep(
            "<pre><code>" + E(m.group(2).rstrip("\n")) + "</code></pre>") + "\n\n", content, flags=re.DOTALL)

        def code(m):
            text = m.group(1).replace(" ", INSECABLE) if MONTANT_RE.fullmatch(m.group(1)) else m.group(1)
            return keep("<code>" + E(text) + "</code>")
        content = re.sub(r"`([^`\n]+)`", code, content)

        def math(m, display):
            source = m.group(1).strip()
            try:
                mathml = latex_to_mathml(source, display="block" if display else "inline")
            except Exception:  # formule que latex2mathml ne sait pas lire : texte brut
                return keep("<code>" + E(source) + "</code>")
            mathml = re.sub(r"&#x0*([0-9A-Fa-f]+);", lambda e: chr(int(e.group(1), 16)), mathml)
            mathml = mathml.replace("<math ", f'<math alttext="{E(source)}" ', 1)
            # <math> est un contenu de phrase : même en bloc, il reste valide dans un <p>.
            return keep(f'<span class="math-bloc">{mathml}</span>' if display else mathml)
        content = re.sub(r"\$\$(.+?)\$\$", lambda m: math(m, True), content, flags=re.DOTALL)
        content = re.sub(FORMULE, lambda m: math(m, False), content)

        def image(m):
            src = (folder / m.group(2) / m.group(3)).resolve() if folder else None
            if not src or not src.exists():
                return ""
            file = self.images.setdefault(str(src), f"{slug}-{m.group(3)}".replace("/", "-"))
            legend = ordinaux(_text(E(m.group(1).strip(), quote=False)), "<sup>{}</sup>".format)
            credit = (credits or {}).get(m.group(3))
            caption = (f"<p>{legend}</p>" if legend else "") + (
                f'<p class="credit">{_text(E(guillemets(credit)))}</p>' if credit else "")
            # La légende décrit le schéma : le texte de remplacement le nomme sans la répéter.
            alt = t("schema_alt", nom=name) if legend else name
            return "\n\n" + keep(f'<figure><img src="../images/{E(file)}" alt="{E(_text(alt))}"/>'
                                 + (f"<figcaption>{caption}</figcaption>" if caption else "") + "</figure>") + "\n\n"
        content = IMAGE_RE.sub(image, content)

        def url(m):
            raw = m.group(0).replace("\\_", "_")
            clean = raw.rstrip(".,;:!?")
            shown = re.sub(r"^https?://(www\.)?|/$", "", clean)
            return keep(f'<a href="{E(clean)}">{E(shown)}</a>') + raw[len(clean):]
        content = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
                         lambda m: keep(f'<a href="{E(m.group(2))}">{E(m.group(1))}</a>'), content)
        content = URL_RE.sub(url, content)

        def mention(target, text, first):
            href = self.href(target) if first else ""
            return keep(f'<a href="{href}">{E(_title(text))}</a>') if href else text
        if own is not None:
            content = self.mentions.lier(content, own, mention)

        content = ordinaux(_text(content), lambda e: keep(f"<sup>{e}</sup>"))
        # Python-Markdown exige une ligne vide avant une liste ; le dictionnaire ne la met pas toujours.
        content = re.sub(r"(?m)^(?![ \t]*(?:[*\-]|\d+\.)[ \t])(\S.*)\n(?=[ \t]*(?:[*\-]|\d+\.)[ \t])", r"\1\n\n", content)
        out = restore(md.markdown(content, extensions=["tables"], output_format="xhtml"))
        # La ponctuation reste sur la ligne de la formule qu'elle suit.
        out = re.sub(r"(\(?<math [^>]*display=\"inline\"[^>]*>(?:(?!</math>).)*</math>[.,;)]+)", r'<span class="lie">\1</span>', out, flags=re.DOTALL)
        # Un bloc protégé seul dans son paragraphe ne doit pas rester dans un <p>.
        return re.sub(r"<p>\s*(<(figure|pre)\b.*?</\2>)\s*</p>", r"\1", out, flags=re.DOTALL)


@dataclass
class _Doc:
    """Fichier XHTML du livre. `body` est un corps complet, `toc` ses lignes de table des matières :
    (niveau, titre, ancre ou "")."""
    file: str
    title: str
    body: str
    toc: List[tuple] = field(default_factory=list)


def _page(title: str, body: str) -> str:
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" '
            f'xml:lang="{langue.code()}" lang="{langue.code()}">\n<head>\n<meta charset="UTF-8"/>\n'
            f'<title>{E(title)}</title>\n<link rel="stylesheet" type="text/css" href="../styles.css"/>\n'
            f'</head>\n<body>\n{body}\n</body>\n</html>\n')


def _part_image(order: int, total: int) -> str:
    """Bandeau d'ouverture d'une partie : le ciel et le soleil de la couverture, comme à l'imprimé."""
    t = order / max(total - 1, 1)
    x, y = 170 + 460 * t, 215 - 105 * sin(pi * (0.12 + 0.76 * t))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 300" width="800" height="300">'
            f'<rect width="800" height="300" fill="#FD550A"/><circle cx="{x:.0f}" cy="{y:.0f}" r="82" fill="#E0F354"/>'
            '<rect y="236" width="800" height="64" fill="#FD550A"/><rect y="230" width="800" height="8" fill="#0B2E25"/></svg>')


class EpubBuilder:
    def __init__(self, book: Book):
        self.book = book
        self.images: Dict[str, str] = {}
        self.drawings: Dict[str, str] = {}      # nom dans OEBPS/images → SVG écrit par ce module
        self.anchor_file: Dict[str, str] = {}   # ancre → fichier XHTML
        self.convert = _Converter(self.images, reperes.Mentions(book),
                                  lambda a: self._href(a) if a in self.anchor_file else "")
        self.cited_by: Dict[str, List[tuple]] = {}   # ancre → [(ancre, libellé)] des textes qui y renvoient
        self.docs: List[_Doc] = []

    # --- plan des fichiers, des ancres et des retours ----------------------

    def _plan(self) -> List[tuple]:
        """[(section, fichier, [(groupe, éléments, premier fichier du groupe)])]. Un dictionnaire ouvre
        un fichier par lettre ; un groupe trop long continue dans le fichier suivant."""
        plan = []
        for s in self.book.edition.sections:
            files, size = [], FILE_CHARS + 1
            for g in reperes.groupes(s):
                started = False
                for item in g.items:
                    weight = self._weight(s, item)
                    if size + weight > FILE_CHARS or (not started and s.kind == "dictionary"):
                        files.append([])
                        size = 0
                    if not files[-1] or files[-1][-1][0] is not g:
                        files[-1].append((g, [], not started))
                    files[-1][-1][1].append(item)
                    size += weight
                    started = True
            for n, content in enumerate(files, 1):
                file = f"{s.id}-{n:02d}.xhtml"
                plan.append((s, file, content))
                for g, items, first in content:
                    if first:
                        self.anchor_file[g.id] = file
                    for k, item in enumerate(items):
                        self._register(s, item, file)
        return plan

    def _weight(self, s: Section, item) -> int:
        if s.kind == "dictionary":
            return len(self.book.body(item, s)) + 300
        if s.kind == "chronology":
            return len(item.text) + 200
        linked = self.book.definition_for(item) if s.detail else None
        return len(item.summary) + (len(linked.content) if linked else 0) + 300

    def _register(self, s: Section, item, file: str):
        if s.kind == "dictionary":
            anchor, label = item.slug, _title(item.title)
            targets = self.book.cross_references(item) if s.version == "developpee" else []
        elif s.kind == "chronology":
            anchor, label = self._event_anchor(item), t("citation_evenement", annee=item.year)
            targets = self.book.related(item.related)
        else:
            anchor, label = self.book.spec_anchor(item), item.id
            targets = self.book.related(item.related)
            if item.definition:
                self.anchor_file.setdefault(item.definition, file)
        self.anchor_file[anchor] = file
        for target in targets:
            self.cited_by.setdefault(target.slug, []).append((anchor, label))

    def _event_anchor(self, ev) -> str:
        if not hasattr(self, "_events"):
            events = [e for s in self.book.edition.sections if s.kind == "chronology" for e in s.events]
            self._events = {id(e): f"evenement-{i}" for i, e in enumerate(events, 1)}
        return self._events[id(ev)]

    def _href(self, anchor: str) -> str:
        return f"{self.anchor_file[anchor]}#{anchor}"

    def _links(self, label: str, links: List[tuple], css: str = "renvois") -> str:
        if not links:
            return ""
        items = " ".join(f'<a href="{self._href(a)}">{E(text)}</a>' for a, text in links)
        return f'<p class="{css}"><span class="titre-renvois">{t(label)}</span> {items}</p>'

    def _see(self, targets, label: str) -> str:
        return self._links(label, [(d.slug, _title(d.title)) for d in targets if d.slug in self.anchor_file])

    def _back(self, slug: str, already) -> str:
        """Textes qui renvoient à l'entrée sans qu'elle renvoie à eux : le chemin du retour."""
        known = {d.slug for d in already}
        return self._links("cite_par", [(a, text) for a, text in self.cited_by.get(slug, []) if a not in known], "renvois retour")

    # --- entrées -------------------------------------------------------------

    def _picto(self, category: str) -> str:
        """Pictogramme de la catégorie, dans un gris qui se lit sur fond clair comme sur fond sombre :
        une image ne suit pas la couleur du texte de la liseuse."""
        name = self.book.taxonomy.pictogram(category)
        source = PICTOGRAMS_DIR / f"{name}.svg"
        if not name or not source.exists():
            return ""
        file = f"picto-{name}.svg"
        if file not in self.drawings:
            self.drawings[file] = source.read_text(encoding="utf-8").replace("currentColor", PICTO_GRAY)
        return f'<img class="picto" src="../images/{file}" alt="" role="presentation"/>{INSECABLE}'

    def _entry(self, s: Section, d) -> str:
        parts = [f'<section class="entree" id="{d.slug}">', f'<h3 class="vedette">{E(_title(d.title))}</h3>']
        meta = [self._picto(d.category) + E(self.book.taxonomy.display(d.category))] if d.category else []
        if d.english_term:
            meta.append(f'{t("terme_anglais")} <b xml:lang="en" lang="en">{E(_title(d.english_term))}</b>')
        elif d.french_term:
            foreign = ' xml:lang="fr" lang="fr"' if langue.code() != "fr" else ""
            meta.append(f"{t('terme_francais')} <b{foreign}>{E(_title(d.french_term))}</b>")
        if meta:
            parts.append(f'<p class="meta">{" · ".join(meta)}</p>')
        parts.append(self.convert(self.book.body(d, s), d.path, d.slug, _title(d.title), d.credits, d.slug))
        see_also = self.book.cross_references(d) if s.version == "developpee" else []
        parts += [self._see(see_also, "voir_aussi"), self._back(d.slug, see_also), "</section>"]
        return "\n".join(p for p in parts if p)

    def _spec(self, s: Section, doc) -> str:
        anchor = self.book.spec_anchor(doc)
        parts = [f'<section class="entree" id="{anchor}">']
        own = doc.definition and self.anchor_file.get(doc.definition) == self.anchor_file[anchor]
        parts.append(f'<h3 class="vedette"{f" id={chr(34)}{doc.definition}{chr(34)}" if own else ""}>{E(doc.id)}</h3>')
        if doc.title:
            parts.append(f'<p class="titre-doc" xml:lang="en" lang="en">{E(guillemets(doc.title, anglais=True))}</p>')
        parts.append(f'<p class="meta">{" · ".join(ordinaux(E(x), "<sup>{}</sup>".format) for x in reperes.meta_spec(doc))}</p>')
        if doc.summary:
            parts.append(self.convert(doc.summary, own=doc.definition or ""))
        linked = self.book.definition_for(doc)
        if s.detail and linked:
            parts.append(self.convert(linked.content, linked.path, linked.slug, doc.id, linked.credits, linked.slug))
        related = self.book.related(doc.related)
        parts += [self._see(related, "voir"), self._back(doc.definition, related) if own else "", "</section>"]
        return "\n".join(p for p in parts if p)

    def _event(self, ev) -> str:
        day = ev.day()   # l'année est déjà dans l'intertitre
        date = f'<span class="jour">{ordinaux(E(day[:1].upper() + day[1:]), "<sup>{}</sup>".format)}</span> ' if day else ""
        heading = re.sub(r"^<p>|</p>$", "", self.convert(ev.title))
        return "\n".join(p for p in (f'<section class="evenement" id="{self._event_anchor(ev)}">',
                                     f"<h3>{date}{heading}</h3>", self.convert(ev.text, own=""),
                                     self._see(self.book.related(ev.related), "voir"), "</section>") if p)

    # --- barres et listes de navigation -----------------------------------------

    def _bar(self, groups, current: str = "", label: str = "", tail: bool = True) -> str:
        cells = []
        for g in groups:
            name = E(g.label)
            cells.append(f"<li><strong>{name}</strong></li>" if g.id == current
                         else f'<li><a href="{self._href(g.id)}">{name}</a></li>')
        if tail:
            cells += [f'<li><a href="sommaire.xhtml">{t("sommaire")}</a></li>', f'<li><a href="{self._href("index")}">{t("index")}</a></li>']
        return f'<nav class="barre" aria-label="{label or t("lettres")}"><ul>{"".join(cells)}</ul></nav>'

    def _summary(self) -> str:
        out = [f'<h1>{t("sommaire")}</h1>']
        labels = {"dictionary": t("lettres"), "chronology": t("annees"), "specs": t("barre_documents")}
        for s in self.book.edition.sections:
            groups = reperes.groupes(s)
            out.append(f'<h2 class="ligne"><a href="partie-{s.id}.xhtml">{E(_text(s.title))}</a></h2>')
            if len(groups) > 1:
                out.append(self._bar(groups, label=f"{labels[s.kind]}{t('deux_points')}{E(_text(s.title))}", tail=False))
        out.append(f'<h2 class="ligne"><a href="{self._href("index")}">{t("index_general_langues")}</a></h2>')
        out.append(f'<h2 class="ligne"><a href="{self._href("categories")}">{t("index_categories")}</a></h2>')
        return "\n".join(out)

    def _index_docs(self) -> List[_Doc]:
        """Index général (découpé par lettres) et index par catégorie."""
        letters = [reperes.Groupe(f"index-{k.lower()}", k, k, entries) for k, entries in reperes.index_general(self.book)]
        files, size = [], FILE_CHARS + 1
        for g in letters:
            if size > FILE_CHARS // 3:
                files.append([])
                size = 0
            files[-1].append(g)
            size += 60 * len(g.items)
            self.anchor_file[g.id] = f"index-{len(files):02d}.xhtml"
        self.anchor_file["index"] = "index-01.xhtml"
        docs = []
        for n, groups in enumerate(files, 1):
            body, toc = [], []
            if n == 1:
                intro = t("intro_index_epub_specs" if self.book.edition.has_specs else "intro_index_epub")
                body.append(f'<h1 id="index">{t("index_general")}</h1>\n<p>{intro}</p>')
                toc.append((1, t("index_general"), ""))
            for g in groups:
                if g is groups[0]:   # une barre par fichier : un groupe court serait noyé entre deux barres
                    body.append(self._bar(letters, label=t("lettres_index"), tail=False))
                body.append(f'<h2 class="lettre" id="{g.id}">{E(g.label)}</h2>')
                rows = []
                for e in g.items:
                    target = E(_index_title(e.renvoi)) if e.renvoi else ""
                    if e.anglais:   # « BIP-0323 » ne se coupe pas
                        target = f'<span class="lie">{target}</span>'
                    arrow = f' <span class="cible">→{INSECABLE}{target}</span>' if e.renvoi else ""
                    rows.append(f'<li><a href="{self._href(e.cible)}">{E(_index_title(e.texte))}{arrow}</a></li>')
                body.append('<ul class="index">' + "\n".join(rows) + "</ul>")
                toc.append((2, g.label, g.id))
            docs.append(_Doc(f"index-{n:02d}.xhtml", t("index_general"),
                             f'<section epub:type="index" role="doc-index" aria-label="{t("index_general")}">{chr(10).join(body)}</section>', toc))
        self.anchor_file["categories"] = "categories.xhtml"
        body = [f'<h1 id="categories">{t("index_categories")}</h1>\n<p>{t("intro_categories_epub")}</p>']
        toc, n = [(1, t("index_categories"), "")], 0
        for part, cats in reperes.index_categories(self.book):
            body.append(f'<h2>{E(_text(part.title))}</h2>')
            for cat, defs in cats:
                n += 1
                name = self._picto(cat) + E(self.book.taxonomy.display(cat))
                links = "\n".join(f'<li><a href="{self._href(d.slug)}">{E(_index_title(d.title))}</a></li>' for d in defs)
                body.append(f'<h3 class="categorie" id="categorie-{n}">{name}</h3>\n<ul class="index">{links}</ul>')
                toc.append((2, self.book.taxonomy.display(cat), f"categorie-{n}"))
        docs.append(_Doc("categories.xhtml", t("index_categories"),
                         f'<section epub:type="index" role="doc-index" aria-label="{t("index_categories")}">{chr(10).join(body)}</section>', toc))
        return docs

    # --- assemblage -------------------------------------------------------------

    def _front(self, legal: dict) -> List[_Doc]:
        e = self.book.edition
        now = datetime.now()
        year = t("edition", annee=e.year) if e.year else ""
        colon = t("deux_points")
        docs = [_Doc("titre.xhtml", e.title,
                     f'<section class="page-titre" epub:type="titlepage"><h1>{E(e.title)}</h1><p>{E(_text(e.subtitle))}</p>'
                     f'<p>{E(legal.get("author", ""))}</p><p>{year}</p></section>', [(1, t("page_de_titre"), "")])]
        lines = [f"© {e.year or now.year} {legal.get('author', '')}",
                 f"{titre_edition(e)}{colon}{e.subtitle}",
                 t("version_du", date=langue.date(now.year, now.month, now.day)),
                 t("licence", licence=legal.get("license", ""), url=legal.get("license_url", "")),
                 *([t("credits_images")] if self.book.edition.illustrated else []),
                 legal.get("github_url", ""), f"Lightning{colon}{legal.get('lightning_address', '')}",
                 f"{t('site_web')}{colon}{legal.get('website', '')}"]
        body = "\n".join(self.convert(l) for l in lines if l)
        docs.append(_Doc("mentions.xhtml", t("mentions_legales"),
                         f'<section class="mentions" epub:type="copyright-page"><h1>{t("mentions_legales")}</h1>{body}</section>', [(1, t("mentions_legales"), "")]))
        docs.append(_Doc("sommaire.xhtml", t("sommaire"), "", [(1, t("sommaire"), "")]))   # rempli une fois les ancres connues
        for file, title, template in [("contributeurs.xhtml", t("contributeurs"), "contributors.md"),
                                      ("note.xhtml", t("note_auteur"), "introduction.md")]:
            path = langue.dossier() / template
            text = for_edition(path.read_text(encoding="utf-8"), e.id, "epub") if path.exists() else ""
            text = re.sub(r"^# (.+)$", lambda m: "## " + m.group(1)[:1] + m.group(1)[1:].lower(), text, flags=re.MULTILINE)
            text = re.sub(r"^\* (.+?) \((https?://[^)\s]+)\)", r"* [\1](\2)", text, flags=re.MULTILINE).replace(r"\_", "_")
            docs.append(_Doc(file, title, f"<h1>{title}</h1>\n{self.convert(text)}", [(1, title, "")]))
        return docs

    def _part_doc(self, s: Section, order: int, total: int) -> _Doc:
        self.drawings[f"partie-{order + 1}.svg"] = _part_image(order, total)
        groups = reperes.groupes(s)
        intro = self.convert(" ".join(s.intro.split())) if s.intro else ""
        body = (f'<section class="partie" epub:type="part"><img class="ciel" src="../images/partie-{order + 1}.svg" alt="" role="presentation"/>'
                f"<h1>{E(_text(s.title))}</h1>\n{intro}\n"
                f'{self._bar(groups, label=t("acces_direct")) if len(groups) > 1 else ""}</section>')
        return _Doc(f"partie-{s.id}.xhtml", s.title, body, [(1, s.title, "")])

    def build(self) -> List[_Doc]:
        plan = self._plan()
        index = self._index_docs()          # avant les parties, qui portent des liens vers l'index
        self.docs = self._front(langue.legal())
        next(d for d in self.docs if d.file == "sommaire.xhtml").body = self._summary()
        sections = self.book.edition.sections
        opened = set()
        for s, file, content in plan:
            if s.id not in opened:
                opened.add(s.id)
                self.docs.append(self._part_doc(s, sections.index(s), len(sections)))
            body, toc = [], []
            for g, items, first in content:
                if first:
                    label = E(g.label if s.kind == "dictionary" else g.titre)
                    body.append(f'<h2 class="lettre" id="{g.id}">{label}</h2>')
                    if s.kind == "dictionary":
                        body.append(self._bar(reperes.groupes(s), g.id))
                    toc.append((2, g.label if s.kind == "dictionary" else g.titre, g.id))
                for item in items:
                    if s.kind == "dictionary":
                        body.append(self._entry(s, item))
                        toc.append((3, _title(item.title), item.slug))
                    elif s.kind == "chronology":
                        body.append(self._event(item))
                    else:
                        body.append(self._spec(s, item))
                        toc.append((3, f"{item.id}{t('deux_points')}{item.title}" if item.title else item.id, self.book.spec_anchor(item)))
            names = [g.label for g, _, _ in content]
            span = t("intervalle", premier=names[0], dernier=names[-1]) if len(names) > 1 else names[0]
            title = f"{s.title}{t('deux_points')}{span}"
            self.docs.append(_Doc(file, title, "\n".join(body), toc))
        self.docs += index
        return self.docs

    # --- paquet ----------------------------------------------------------------

    def _nav(self) -> tuple:
        """Table des matières de la liseuse (nav.xhtml) et sa copie pour les liseuses EPUB 2 (toc.ncx)."""
        rows = [(level, title, f"text/{d.file}" + (f"#{anchor}" if anchor else ""))
                for d in self.docs for level, title, anchor in d.toc]
        items, points, depth = [], [], 0
        for order, (level, title, href) in enumerate(rows, 1):
            if level > depth:
                items.append("<ol>")
            else:
                items.append("</li>" + "</ol></li>" * (depth - level))
                points.append("</navPoint>" * (depth - level + 1))
            items.append(f'<li><a href="{href}">{E(title)}</a>')
            points.append(f'<navPoint id="np{order}" playOrder="{order}"><navLabel><text>{E(title)}</text></navLabel><content src="{href}"/>')
            depth = level
        items.append("</li></ol>" * depth)
        points.append("</navPoint>" * depth)
        first = next(d.file for d in self.docs if d.file.startswith("partie-"))
        nav = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html>\n'
               '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" '
               f'xml:lang="{langue.code()}" lang="{langue.code()}">\n'
               f'<head><meta charset="UTF-8"/><title>{t("table_des_matieres")}</title>'
               '<link rel="stylesheet" type="text/css" href="styles.css"/></head>\n<body>\n'
               f'<nav epub:type="toc" role="doc-toc" id="toc"><h1>{t("table_des_matieres")}</h1>\n{"".join(items)}\n</nav>\n'
               f'<nav epub:type="landmarks" hidden="hidden"><h2>{t("reperes")}</h2><ol>'
               f'<li><a epub:type="toc" href="text/sommaire.xhtml">{t("sommaire")}</a></li>'
               f'<li><a epub:type="bodymatter" href="text/{first}">{t("debut")}</a></li>'
               f'<li><a epub:type="index" href="text/{self._href("index")}">{t("index")}</a></li>'
               '</ol></nav>\n</body>\n</html>\n')
        return nav, "\n".join(points), max(level for level, _, _ in rows)

    def _metadata(self, legal: dict, identifier: str, cover: Optional[Path]) -> str:
        e = self.book.edition
        features = ["alternativeText", "MathML", "readingOrder", "structuralNavigation", "tableOfContents", "index",
                    "displayTransformability"]
        return "\n".join([
            f'<dc:identifier id="bookid">{identifier}</dc:identifier>',
            f"<dc:title>{E(titre_edition(e))}</dc:title>", f"<dc:creator>{E(legal.get('author', ''))}</dc:creator>",
            f"<dc:language>{langue.code()}</dc:language>",
            f"<dc:publisher>{E(legal.get('publisher', legal.get('author', '')))}</dc:publisher>",
            f"<dc:rights>{E(legal.get('license', ''))}</dc:rights>",
            f"<dc:description>{E(_text(e.subtitle))}</dc:description>",
            "<dc:subject>Bitcoin</dc:subject>", f"<dc:subject>{t('sujet')}</dc:subject>",
            f'<meta property="dcterms:modified">{datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}</meta>',
            '<meta property="schema:accessMode">textual</meta>', '<meta property="schema:accessMode">visual</meta>',
            '<meta property="schema:accessModeSufficient">textual,visual</meta>',
            '<meta property="schema:accessModeSufficient">textual</meta>',
            *(f'<meta property="schema:accessibilityFeature">{f}</meta>' for f in features),
            '<meta property="schema:accessibilityHazard">none</meta>',
            f'<meta property="schema:accessibilitySummary">{t("accessibilite")}</meta>',
            *(['<meta name="cover" content="couverture"/>'] if cover else []),
        ])

    def write(self, path: Path) -> Path:
        self.build()
        e, legal, cover = self.book.edition, langue.legal(), cover_file(self.book.edition)
        # Chaque édition annuelle est un livre distinct pour la liseuse, pas une mise à jour du précédent.
        lang = "" if langue.code() == langue.ORIGINE else f"/{langue.code()}"   # une traduction est un autre livre
        identifier = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, f'dictionnaire-de-bitcoin/{e.id}/{e.year or 0}{lang}')}"
        nav, points, depth = self._nav()

        files: Dict[str, object] = {f"text/{d.file}": _page(d.title, d.body) for d in self.docs}
        files["nav.xhtml"], files["styles.css"] = nav, (TEMPLATES_DIR / "livre" / "epub.css").read_text(encoding="utf-8")
        for font in FONTS:
            files[f"fonts/{font}"] = FONTS_DIR / "static" / font
        files.update({f"images/{name}": svg for name, svg in self.drawings.items()})
        with ThreadPoolExecutor() as pool:
            light = pool.map(_image_legere, map(Path, self.images))
            files.update({f"images/{name}": data for name, data in zip(self.images.values(), light)})
        if cover:
            files[f"images/couverture{cover.suffix}"] = cover

        manifest = ['<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
                    '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
                    '<item id="css" href="styles.css" media-type="text/css"/>']
        for i, d in enumerate(self.docs):
            props = ' properties="mathml"' if "<math" in d.body else ""
            manifest.append(f'<item id="x{i}" href="text/{d.file}" media-type="application/xhtml+xml"{props}/>')
        manifest += [f'<item id="police{i}" href="fonts/{name}" media-type="{mime}"/>' for i, (name, mime) in enumerate(FONTS.items())]
        for i, name in enumerate(sorted(n for n in files if n.startswith("images/"))):
            is_cover = cover and name == f"images/couverture{cover.suffix}"
            manifest.append(f'<item id="{"couverture" if is_cover else f"img{i}"}" href="{E(name)}" '
                            f'media-type="{MIME[name.rsplit(".", 1)[-1].lower()]}"{" properties=" + chr(34) + "cover-image" + chr(34) if is_cover else ""}/>')
        spine = [f'<itemref idref="x{i}"/>' for i in range(len(self.docs))]

        files["content.opf"] = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" ' f'xml:lang="{langue.code()}">\n'
            f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n{self._metadata(legal, identifier, cover)}\n</metadata>\n'
            f'<manifest>\n{chr(10).join(manifest)}\n</manifest>\n<spine toc="ncx">\n{chr(10).join(spine)}\n</spine>\n</package>\n')
        files["toc.ncx"] = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1" xml:lang="{langue.code()}">\n'
            f'<head><meta name="dtb:uid" content="{identifier}"/><meta name="dtb:depth" content="{depth}"/>'
            '<meta name="dtb:totalPageCount" content="0"/><meta name="dtb:maxPageNumber" content="0"/></head>\n'
            f'<docTitle><text>{E(e.title)}</text></docTitle>\n<navMap>\n{points}\n</navMap>\n</ncx>\n')
        container = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                     '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                     '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>'
                     '</rootfiles></container>\n')

        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
            z.writestr("META-INF/container.xml", container)
            for name, content in files.items():
                if isinstance(content, Path):
                    z.write(content, f"OEBPS/{name}")
                else:
                    z.writestr(f"OEBPS/{name}", content)
        shutil.move(str(tmp), path)
        return path


def generate(book: Book, output_dir: Optional[Path] = None) -> Optional[Path]:
    output_dir = output_dir or BUILD_DIR / book.edition.id
    path = output_dir / f"{book.edition.file}.epub"
    try:
        EpubBuilder(book).write(path)
    except Exception as exc:
        import traceback
        traceback.print_exc()
        print(f"[ERREUR] EPUB : {exc}")
        return None
    if not cover_file(book.edition):
        print(f"  [ATTENTION] EPUB sans couverture : {book.edition.cover + ' absent' if book.edition.cover else 'clé cover vide dans templates/editions.yaml'}")
    print(f"[OK] EPUB : {path} ({path.stat().st_size / 1e6:.1f} Mo)")
    return path
