#!/usr/bin/env python3
"""
Contrôle des marges d'un PDF du livre, page par page et sur les quatre côtés.

Aucun texte, aucune image et aucun trait ne doit se trouver à moins de 0,375 po (27 pt) de la ligne
de coupe : plus près, l'imprimeur peut le rogner ou refuser le fichier. La construction lance ce
contrôle sur chaque PDF et échoue s'il trouve un débord. Sur un fichier déjà construit :

    python3 -m scripts.generators.marges build/complete/dictionnaire-de-bitcoin.pdf

La ligne de coupe est lue dans le fichier (TrimBox). Le PDF à lire à l'écran n'en a pas : c'est le
bord de la page. Deux exceptions, volontaires :
  - les fonds à fond perdu (bandeaux, onglets, ouvertures de partie) : un aplat qui atteint le bord
    gauche ou droit du papier, ou une image qui couvre toute la page (la couverture) ;
  - dans le PDF à lire à l'écran, l'alphabet et les liens « Sommaire » et « Index » de la marge.
"""

import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pymupdf

MARGE = 27.0        # 0,375 po, en points PDF
NAVIGATION = 48.0   # bande de droite du PDF à lire à l'écran, hors du bloc de texte (pt)
TOLERANCE = 0.05    # arrondi des coordonnées (pt)

COTES = {"haut": "en haut", "bas": "en bas", "gauche": "à gauche", "droite": "à droite"}


def _distances(box, coupe) -> Dict[str, float]:
    x0, y0, x1, y1 = box
    return {"haut": y0 - coupe.y0, "bas": coupe.y1 - y1, "gauche": x0 - coupe.x0, "droite": coupe.x1 - x1}


def _elements(page) -> List[Tuple[tuple, str]]:
    """Boîte et nom de chaque mot, image et trait de la page, fonds à fond perdu exceptés."""
    papier = page.rect
    out = [(w[:4], f"« {w[4]} »") for w in page.get_text("words")]
    for kind, box in page.get_bboxlog():
        x0, y0, x1, y1 = box
        if x1 <= x0 and y1 <= y0:
            continue
        a_gauche, a_droite = x0 <= papier.x0 + 1, x1 >= papier.x1 - 1
        if kind.endswith("-path") or kind == "fill-shade":
            if not (a_gauche or a_droite):
                out.append((box, "un trait ou un aplat"))
        elif "image" in kind or "imgmask" in kind:
            if not (a_gauche and a_droite and y0 <= papier.y0 + 1 and y1 >= papier.y1 - 1):
                out.append((box, "une image"))
    return out


def _navigation(page) -> List[tuple]:
    """Liens posés dans la marge de droite, hors du bloc de texte."""
    bord = page.rect.x1 - NAVIGATION
    return [tuple(link["from"]) for link in page.get_links() if link["from"].x0 >= bord]


def _dans(box, zones) -> bool:
    x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return any(z[0] <= x <= z[2] and z[1] <= y <= z[3] for z in zones)


def _mesure(d: float) -> str:
    return (f"à {d:.1f} pt de la coupe" if d >= 0 else f"{-d:.1f} pt au-delà de la coupe").replace(".", ",")


def controler(pdf: Path, coupe_mm: Optional[tuple] = None) -> List[str]:
    """Débords du PDF, un par page et par côté, du plus grave au moins grave. `coupe_mm` : format fini
    attendu (largeur, hauteur) d'un fichier à imprimer ; une page qui ne le déclare pas est une erreur."""
    pires: Dict[tuple, tuple] = {}
    erreurs = []
    with pymupdf.open(pdf) as doc:
        for numero, page in enumerate(doc, 1):
            a_imprimer = doc.xref_get_key(page.xref, "TrimBox")[0] == "array"
            coupe = page.trimbox if a_imprimer else page.rect
            if coupe_mm:
                attendu = [v * 72 / 25.4 for v in coupe_mm]
                if not a_imprimer or max(abs(coupe.width - attendu[0]), abs(coupe.height - attendu[1])) > 0.5:
                    erreurs.append(f"p. {numero} : ligne de coupe absente ou au mauvais format")
                    continue
            proches = [(box, nom, d) for box, nom in _elements(page)
                       if min((d := _distances(box, coupe)).values()) < MARGE - TOLERANCE]
            navigation = _navigation(page) if proches and not a_imprimer else []
            for box, nom, distances in proches:
                if box[0] >= coupe.x1 - NAVIGATION and _dans(box, navigation):
                    continue
                for cote, d in distances.items():
                    if d < min(MARGE - TOLERANCE, pires.get((numero, cote), (MARGE,))[0]):
                        pires[numero, cote] = (d, nom)
    for (numero, cote), (d, nom) in sorted(pires.items(), key=lambda x: x[1][0]):
        erreurs.append(f"p. {numero} : {nom} {_mesure(d)}, {COTES[cote]}")
    return erreurs


def rapport(pdf: Path, coupe_mm: Optional[tuple] = None, limite: int = 20) -> bool:
    """Affiche le résultat du contrôle ; faux s'il y a un débord."""
    erreurs = controler(pdf, coupe_mm)
    seuil = f"{MARGE:.0f} pt (0,375 po) de la coupe"
    if not erreurs:
        print(f"[OK] Marges : rien à moins de {seuil}")
        return True
    print(f"[ERREUR] Marges : {len(erreurs)} débord(s) à moins de {seuil}")
    for e in erreurs[:limite]:
        print(f"  ✗ {e}")
    if len(erreurs) > limite:
        print(f"  … et {len(erreurs) - limite} autre(s)")
    return False


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage : python3 -m scripts.generators.marges <fichier.pdf> [...]")
        return 2
    ok = True
    for name in sys.argv[1:]:
        print(name)
        ok &= rapport(Path(name))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
