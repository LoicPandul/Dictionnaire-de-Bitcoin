#!/usr/bin/env python3
"""
Images des définitions dans le livre imprimé en couleur.

Chaque schéma 2027 existe en quatre fichiers (charte, section 6) : `image-N.svg` (source),
`image-N.png` (couleur, 1 280 px), `image-N-nb.pdf` et `image-N-nb.png` (noir et blanc).
L'intérieur étant imprimé en couleur, le livre prend la version couleur, de préférence
vectorielle :
  1. `image-N.pdf`, s'il existe dans le dossier `assets/` ;
  2. `image-N.svg` converti en PDF vectoriel par Chrome sans interface, comme les `-nb.pdf`
     (mêmes polices, `assets/fonts/static/`), dans un cache sous `build/cache/schemas/` ;
  3. `image-N.png`, en couleur (1 280 px, environ 260 ppp à 125 mm) ;
  4. à défaut de couleur, la version noir et blanc (`-nb.pdf`, puis `-nb.png`).
Le livre de poche, imprimé en noir et blanc, prend d'abord les versions « -nb ». Les fichiers
des définitions ne sont jamais modifiés.

Pour l'imprimeur, chaque schéma vectoriel est ensuite récrit dans les encres de la charte
(`to_inks`, cache dans `build/cache/encres/`) : les PDF de Chrome sont en RVB, et un texte RVB
presque noir s'imprime en quatre encres superposées, flou aux petits corps.
"""

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Iterable, Optional

from PIL import Image

from ..config import BUILD_DIR, FONTS_DIR

CACHE_DIR = BUILD_DIR / "cache" / "schemas"
INKS_DIR = BUILD_DIR / "cache" / "encres"

# Palette des schémas (charte, sections 2 et 6) → recettes CMJN du livre. L'Encre des textes et
# des traits devient du noir pur. Olive, Forêt clair et Galet, réservés à l'écran dans la charte,
# prennent ici une recette dérivée de la Crête et de la Forêt.
INKS = {
    "0B231D": (0, 0, 0, 1), "000000": (0, 0, 0, 1), "FFFFFF": (0, 0, 0, 0),
    "4F5F58": (0.40, 0.15, 0.35, 0.65),   # Écorce
    "FD550A": (0, 0.75, 1, 0),            # Mandarine
    "E0F354": (0.15, 0, 0.80, 0),         # Crête
    "015D47": (0.90, 0, 0.70, 0.65),      # Forêt
    "656D26": (0.35, 0.20, 0.90, 0.45),   # Olive
    "CCDFDA": (0.18, 0, 0.14, 0.05),      # Forêt clair
    "D2D9C9": (0.12, 0.04, 0.18, 0.06),   # Galet
}
_RGB_OP = re.compile(rb"(?<![\d.])(\d*\.?\d+) (\d*\.?\d+) (\d*\.?\d+) (rg|RG)\b")

# Polices des schémas : celles que déclare la feuille de style de la charte (charte.css).
_FONT_FACES = [
    ("Archivo Schema", 400, "normal", "ArchivoSchema-Regular.ttf"),
    ("Archivo Schema", 600, "normal", "ArchivoSchema-Bold.ttf"),
    ("Archivo Schema", 400, "italic", "ArchivoSchema-Italic.ttf"),
    ("Atkinson Hyperlegible Mono", 400, "normal", "AtkinsonHyperlegibleMono-Regular.ttf"),
    ("Atkinson Hyperlegible Mono", 700, "normal", "AtkinsonHyperlegibleMono-Bold.ttf"),
]

# Chrome imprime un motif de remplissage (les hachures de la charte) en image à 232 ppp. La page le
# remplace avant l'impression par de vraies lignes, découpées à la forme.
_HACHURES = """
for (const [i, forme] of [...document.querySelectorAll('svg :is(rect, circle, ellipse, path, polygon)')].entries()) {
  const m = getComputedStyle(forme).fill.match(/url\\("?#([^")]+)"?\\)/);
  const motif = m && document.getElementById(m[1]);
  if (!motif || forme.closest('defs, pattern, clipPath')) continue;
  const cree = (nom, attributs) => {
    const e = document.createElementNS('http://www.w3.org/2000/svg', nom);
    for (const [k, v] of Object.entries(attributs)) e.setAttribute(k, v);
    return e;
  };
  const pas = motif.width.baseVal.value, trait = getComputedStyle(motif.querySelector('line'));
  const largeur = parseFloat(trait.strokeWidth) / 2;     // le bord du motif coupe chaque trait en deux
  const decoupe = cree('clipPath', { id: `hachures-${i}` });
  const contour = forme.cloneNode(), fond = forme.cloneNode();
  for (const e of [contour, fond]) e.removeAttribute('id');
  decoupe.append(forme.cloneNode());
  decoupe.firstChild.removeAttribute('id');
  const b = forme.getBBox(), r = Math.SQRT1_2;
  const [gauche, haut, droite, bas] = [b.x, b.y, b.x + b.width, b.y + b.height].map((v) => v / r);
  let d = '';
  for (let k = Math.floor((b.x + b.y) * r / pas); k * pas <= (b.x + b.width + b.y + b.height) * r; k++) {
    // Chaque trait s'arrête au bord de la forme : plus long, il compterait dans les marges du livre.
    const u = k * pas + largeur / 2, v0 = Math.max(u - droite, haut - u), v1 = Math.min(u - gauche, bas - u);
    if (v1 > v0) d += `M${u} ${v0 - largeur}V${v1 + largeur}`;
  }
  const lignes = cree('path', { d, transform: 'rotate(45)', style: `fill:none;stroke:${trait.stroke};stroke-width:${largeur}` });
  const groupe = cree('g', { 'clip-path': `url(#hachures-${i})` });
  groupe.append(lignes);
  if (forme.hasAttribute('transform')) {                  // la forme porte le repère du motif
    groupe.setAttribute('transform', forme.getAttribute('transform'));
    decoupe.firstChild.removeAttribute('transform');
  }
  fond.style.cssText += ';fill:#fff;stroke:none';
  contour.style.cssText += ';fill:none';
  forme.replaceWith(decoupe, fond, groupe, contour);
}
"""

_chrome: Optional[str] = None
_chrome_searched = False


def find_chrome() -> Optional[str]:
    """Chrome ou Chromium : CHROME_PATH, la commande système, puis le cache de Playwright."""
    global _chrome, _chrome_searched
    if _chrome_searched:
        return _chrome
    _chrome_searched = True
    candidates = [os.environ.get("CHROME_PATH")]
    candidates += [shutil.which(n) for n in ("google-chrome-stable", "google-chrome", "chromium", "chromium-browser")]
    pw = Path.home() / ".cache" / "ms-playwright"
    if pw.is_dir():
        builds = sorted((d for d in pw.iterdir() if re.fullmatch(r"chromium-\d+", d.name)),
                        key=lambda d: int(d.name.split("-")[1]), reverse=True)
        candidates += [str(d / sub / "chrome") for d in builds for sub in ("chrome-linux64", "chrome-linux")]
    _chrome = next((c for c in candidates if c and Path(c).exists()), None)
    return _chrome


def _cached_pdf(svg: Path) -> Path:
    digest = hashlib.sha256(svg.read_bytes() + _HACHURES.encode()).hexdigest()[:20]
    return CACHE_DIR / f"{digest}.pdf"


def _convert(svg: Path) -> Optional[Path]:
    """SVG → PDF vectoriel couleur, à la taille exacte du schéma. None si la conversion échoue."""
    target = _cached_pdf(svg)
    if target.exists() and target.stat().st_size:
        return target
    chrome = find_chrome()
    if not chrome:
        return None
    source = svg.read_text(encoding="utf-8")
    m = re.search(r'<svg\b[^>]*\bwidth="(\d+)"[^>]*\bheight="(\d+)"', source)
    width, height = (m.group(1), m.group(2)) if m else ("1280", "640")
    faces = "\n".join(
        f'@font-face {{ font-family: "{family}"; font-weight: {weight}; font-style: {style}; '
        f'src: url("{(FONTS_DIR / "static" / name).as_uri()}"); }}'
        for family, weight, style, name in _FONT_FACES)
    page = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>\n{faces}\n'
            f"@page {{ size: {width}px {height}px; margin: 0 }} html, body {{ margin: 0 }} svg {{ display: block }}\n"
            f"</style></head><body>{source}<script>{_HACHURES}</script></body></html>")
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE_DIR) as tmp:
        html = Path(tmp) / "schema.html"
        html.write_text(page, encoding="utf-8")
        out = Path(tmp) / "schema.pdf"
        cmd = [chrome, "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
               "--force-color-profile=srgb", "--no-pdf-header-footer", f"--user-data-dir={tmp}/profil",
               f"--print-to-pdf={out}", html.as_uri()]
        try:
            subprocess.run(cmd, capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if not out.exists() or not out.stat().st_size:
            return None
        shutil.move(str(out), target)
    return target


def prepare(svgs: Iterable[Path]) -> int:
    """Convertit d'avance, en parallèle, les SVG absents du cache. Retourne le nombre de PDF produits."""
    svgs = [s for s in svgs if not s.with_suffix(".pdf").exists() and not _cached_pdf(s).exists()]
    if not svgs or not find_chrome():
        return 0
    with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as pool:
        return sum(1 for r in pool.map(_convert, svgs) if r)


def _ink_operator(m) -> bytes:
    rgb = "".join(f"{round(float(v) * 255):02X}" for v in m.groups()[:3])
    recipe = INKS.get(rgb)
    if recipe is None:  # couleur hors palette : laissée telle quelle, l'imprimeur la convertit
        return m.group(0)
    return " ".join(f"{v:g}" for v in recipe).encode() + (b" k" if m.group(4) == b"rg" else b" K")


def to_inks(pdf: Path) -> Path:
    """Copie du schéma vectoriel dans les encres CMJN de la charte (en cache)."""
    signature = repr(sorted(INKS.items())).encode()
    target = INKS_DIR / f"{hashlib.sha256(pdf.read_bytes() + signature).hexdigest()[:20]}.pdf"
    if target.exists() and target.stat().st_size:
        return target
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import StreamObject
    writer = PdfWriter(clone_from=PdfReader(pdf))
    for obj in writer._objects:
        # Contenu des pages et formulaires ; ni polices, ni images
        if not isinstance(obj, StreamObject) or obj.get("/Subtype") == "/Image" or "/Length1" in obj:
            continue
        data = obj.get_data()
        if isinstance(data, bytes) and _RGB_OP.search(data):
            obj.set_data(_RGB_OP.sub(_ink_operator, data))
    INKS_DIR.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(f".{os.getpid()}.part")
    with open(tmp, "wb") as f:
        writer.write(f)
    tmp.replace(target)
    return target


def for_print(image_path: Path, color: bool = True, cmyk: bool = False) -> Path:
    """Fichier à inclure dans le PDF pour l'image `./assets/image-N.png` d'une définition.

    En noir et blanc (livre de poche), les versions « -nb » passent en premier. `cmyk` : schéma
    vectoriel converti dans les encres du livre imprimé en couleur."""
    found = _find(image_path, color)
    if not (color and cmyk):
        return found
    return to_inks(found) if found.suffix == ".pdf" else opaque(found)


def opaque(png: Path) -> Path:
    """Copie d'une image transparente (un logo) aplatie sur blanc, comme KDP le demande (en cache)."""
    with Image.open(png) as im:
        if "A" not in im.getbands() and "transparency" not in im.info:
            return png
        target = INKS_DIR / f"{hashlib.sha256(png.read_bytes()).hexdigest()[:20]}.png"
        if not target.exists():
            INKS_DIR.mkdir(parents=True, exist_ok=True)
            im = im.convert("RGBA")
            flat = Image.new("RGBA", im.size, "white")
            flat.alpha_composite(im)
            tmp = target.with_suffix(f".{os.getpid()}.part")
            flat.convert("RGB").save(tmp, "PNG", dpi=(300, 300))
            tmp.replace(target)
    return target


def _find(image_path: Path, color: bool) -> Path:
    stem = image_path.with_suffix("")
    if not color:
        for nb in (stem.with_name(stem.name + "-nb.pdf"), stem.with_name(stem.name + "-nb" + image_path.suffix)):
            if nb.exists():
                return nb
        return image_path
    vector = stem.with_suffix(".pdf")
    if vector.exists():
        return vector
    svg = stem.with_suffix(".svg")
    if svg.exists():
        converted = _convert(svg)
        if converted:
            return converted
    if image_path.exists():
        return image_path
    for fallback in (stem.with_name(stem.name + "-nb.pdf"), stem.with_name(stem.name + "-nb" + image_path.suffix)):
        if fallback.exists():
            return fallback
    return image_path
