"""Baobab de Grandidier (Adansonia grandidieri), dessiné d'après des photos de l'Allée
des baobabs : fût cerclé d'anneaux, charpentières noueuses presque horizontales, rameaux
qui se redressent, feuillage en étages plats et ajourés.

Un arbre est décrit une seule fois, en unités de sa hauteur (pied en (0, 0), y vers le
haut), puis posé à n'importe quelle échelle.  Les formes sont réunies avec shapely : les
fourches sont pleines et arrondies, sans joint visible.  Même graine, même arbre.
"""
import math
import random
from dataclasses import dataclass, field

from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union


def wobble(rng, n=5, fmin=1.0, fmax=6.0):
    """Bruit lisse sur [0, 1], valeurs dans [-1, 1]."""
    comps = [(rng.uniform(fmin, fmax), rng.uniform(0, 6.283), rng.uniform(0.4, 1.0)) for _ in range(n)]
    tot = sum(a for _, _, a in comps)
    return lambda t: sum(a * math.sin(f * 6.283 * t + p) for f, p, a in comps) / tot


def ribbon(points, widths):
    """Bande le long d'une polyligne, de largeur variable, bouts arrondis."""
    left, right = [], []
    n = len(points)
    for i, (x, y) in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        w = widths[i] / 2
        left.append((x - dy / ln * w, y + dx / ln * w))
        right.append((x + dy / ln * w, y - dx / ln * w))
    body = Polygon(left + right[::-1]).buffer(0)
    caps = [Point(points[0]).buffer(widths[0] / 2, 6), Point(points[-1]).buffer(widths[-1] / 2, 4)]
    return unary_union([body, *caps])


@dataclass
class Tree:
    trunk: Polygon                 # fût seul
    left: list                     # contour gauche et droit du fût, du pied au col
    right: list
    limbs: list                    # [(points, largeurs, niveau)]
    tips: list                     # [(x, y, angle, taille)] : bouts des rameaux
    wood: object = None            # fût et branches, réunis
    leaves: list = field(default_factory=list)   # bouquets : [(centre, polygone)]
    foliage: object = None         # tous les bouquets, réunis


def trunk(rng, height, width, lean=0.0, neck=0.62, bulge=0.42, flare=0.22, n=70):
    """Contours du fût : pied évasé, ventre léger, col plus étroit."""
    nl, nr = wobble(rng, 4, 0.6, 3.0), wobble(rng, 4, 0.6, 3.0)
    left, right = [], []
    for j in range(n + 1):
        t = j / n
        if t < bulge:
            w = 0.94 + 0.06 * math.sin(t / bulge * math.pi / 2)
        else:
            f = (t - bulge) / (1 - bulge)
            w = 1 - (1 - neck) * f ** 1.7
        w += flare * math.exp(-t / 0.035)
        w *= width / 2
        x = lean * t ** 1.3
        left.append((x - w + nl(t) * width * 0.018, height * t))
        right.append((x + w + nr(t) * width * 0.018, height * t))
    return left, right


def limb(rng, x, y, angle, length, w0, level, out, dome, spec):
    """Une branche : elle serpente, s'écarte, puis se redresse au bout ; elle porte des
    rameaux de plus en plus courts.  `dome(x)` borne la couronne par le haut."""
    steps = max(7, int(length / 0.012))
    ds = length / steps
    pts, ws = [(x, y)], [w0]
    a = angle
    bend = wobble(rng, 3, 0.5, 2.4)
    side = rng.choice((-1, 1))
    end_w = w0 * spec["taper"][min(level, len(spec["taper"]) - 1)]
    kids = []
    n_kids = spec["kids"][level] if level < len(spec["kids"]) else 0
    at = sorted(rng.uniform(0.3 + 0.62 * i / max(n_kids, 1), 0.3 + 0.62 * (i + 0.8) / max(n_kids, 1)) for i in range(n_kids))
    for i in range(1, steps + 1):
        s = i / steps
        a += bend(s) * spec["gnarl"] * ds / 0.012 * 0.1
        # redressement vers la lumière au bout de la branche
        up = math.pi / 2
        a += (up - a) * spec["lift"] * ds * s ** 2 * (3.0 if level < 2 else 6.0)
        x += math.cos(a) * ds
        y += math.sin(a) * ds
        lim = dome(x)
        if y > lim:                         # sous le plafond : la branche file à plat
            y = lim - rng.uniform(0, 0.004)
            a = a * 0.4 + (0.12 if math.cos(a) > 0 else math.pi - 0.12) * 0.6
        pts.append((x, y))
        ws.append(w0 + (end_w - w0) * s ** 0.8)
        while at and s >= at[0]:
            at.pop(0)
            kids.append((x, y, a, ws[-1], s, side))
            side = -side
    out["limbs"].append((pts, ws, level))
    if level >= len(spec["kids"]):
        out["tips"].append((x, y, a, length))
        return
    for kx, ky, ka, kw, s, sd in kids:
        da = sd * rng.uniform(*spec["fork"])
        limb(rng, kx, ky, ka + da, length * rng.uniform(*spec["ratio"]) * (1.12 - 0.35 * s), kw * rng.uniform(0.62, 0.78),
             level + 1, out, dome, spec)
    # le bout de la branche se divise lui aussi
    for sd in (-1, 1):
        limb(rng, x, y, a + sd * rng.uniform(0.25, 0.5), length * rng.uniform(*spec["ratio"]) * 0.8, end_w * 0.92,
             level + 1, out, dome, spec)


def tuft(rng, x, y, angle, size, n=11, spread=1.25, flat=0.72):
    """Bouquet de feuilles au bout d'un rameau : des folioles en éventail, aplaties."""
    parts = []
    for i in range(n):
        f = (i / (n - 1) - 0.5) * 2
        a = math.pi / 2 + (angle - math.pi / 2) * 0.35 + f * spread + rng.uniform(-0.15, 0.15)
        ln = size * rng.uniform(0.7, 1.1) * (1 - 0.18 * abs(f))
        wd = ln * rng.uniform(0.24, 0.32)
        px, py = x + rng.uniform(-0.3, 0.3) * size, y + rng.uniform(-0.12, 0.18) * size
        pts = []
        for k in range(13):                 # foliole en amande
            t = k / 12
            pts.append((ln * t, wd * math.sin(math.pi * t ** 0.8)))
        for k in range(11, 0, -1):
            t = k / 12
            pts.append((ln * t, -wd * math.sin(math.pi * t ** 0.8)))
        p = Polygon(pts).buffer(0)
        p = affinity.rotate(p, a, origin=(0, 0), use_radians=True)
        p = affinity.scale(p, 1.0, flat, origin=(0, 0))
        parts.append(affinity.translate(p, px, py))
    return unary_union(parts)


SPEC = {
    "gnarl": 0.62,          # sinuosité des branches
    "lift": 7.0,            # redressement des bouts
    "fork": (0.45, 0.95),   # angle des rameaux
    "ratio": (0.42, 0.6),   # longueur d'un rameau rapportée à sa branche
    "taper": (0.42, 0.4, 0.42, 0.5),
    "kids": (3, 2, 1),      # rameaux par branche, à chaque niveau
}


def grow(seed, trunk_h=0.66, trunk_w=0.15, lean=0.0, spread=0.36, limbs=None, neck=0.62, leaf=0.03, leaf_n=11, spec=None,
         dome_h=1.0, dome_drop=0.16, bulge=0.42, flare=0.22, limb_w=0.5, tiers=None):
    """Un arbre de hauteur 1.  `limbs` : charpentières [(angle en degrés, longueur, hauteur
    de départ rapportée au fût, largeur)] ; par défaut un éventail régulier."""
    rng = random.Random(seed)
    spec = {**SPEC, **(spec or {})}
    left, right = trunk(rng, trunk_h, trunk_w, lean, neck, bulge, flare)
    body = Polygon(left + right[::-1]).buffer(0)
    top_w = right[-1][0] - left[-1][0]
    cx = (right[-1][0] + left[-1][0]) / 2

    def dome(x):                            # couronne plate, un peu bombée, plus basse aux bouts
        u = min(1.0, abs(x - cx) / (spread * 1.12))
        return dome_h - dome_drop * u ** 2.4 - 0.012 * math.sin(x * 40 + seed)

    if limbs is None:
        limbs = [(168, 0.27, 0.93, 0.8), (140, 0.25, 0.99, 0.9), (112, 0.2, 1.0, 0.85), (82, 0.19, 1.0, 0.9),
                 (55, 0.21, 1.0, 0.85), (34, 0.25, 0.98, 0.9), (10, 0.27, 0.92, 0.8)]
    out = {"limbs": [], "tips": []}
    for deg, ln, frac, wk in limbs:
        a = math.radians(deg)
        x0 = cx + math.cos(a) * top_w * 0.22
        limb(rng, x0, trunk_h * frac, a, ln * spread / 0.36, top_w * limb_w * wk, 0, out, dome, spec)
    # le col : un raccord plein entre le fût et les charpentières
    collar = Point(cx, trunk_h * 0.985).buffer(top_w * 0.5, 16)
    collar = affinity.scale(collar, 1.0, 0.62, origin=(cx, trunk_h * 0.985))
    shapes = [body, collar] + [ribbon(p, w) for p, w, _ in out["limbs"]]
    wood = unary_union(shapes)
    r = top_w * 0.07                        # aisselles arrondies, comme sur l'arbre
    wood = wood.buffer(r, 5).buffer(-r, 5)
    tree = Tree(body, left, right, out["limbs"], out["tips"], wood)
    for x, y, a, ln in out["tips"]:
        s = leaf * rng.uniform(0.8, 1.25)
        tree.leaves.append(((x, y), tuft(rng, x, y, a, s, leaf_n)))
    tree.foliage = unary_union([p for _, p in tree.leaves])
    return tree


# ------------------------------------------------------------------ pose et export

def place(geom, x, y, H, flip=False):
    """De l'unité « hauteur de l'arbre » aux points de la page (pied en (x, y), y vers le bas)."""
    return affinity.affine_transform(geom, [-H if flip else H, 0, 0, -H, x, y])


def polys(geom):
    if geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    if isinstance(geom, MultiPolygon):
        return list(geom.geoms)
    return [g for g in getattr(geom, "geoms", []) if isinstance(g, Polygon)]


def path(geom, tol=0.03, holes=True, min_area=0.0):
    """Tracé SVG d'une géométrie ; les trous tournent en sens inverse du contour (règle non nulle)."""
    from shapely.geometry.polygon import orient
    out = []
    for p in polys(geom.simplify(tol) if tol else geom):
        if p.area <= min_area:
            continue
        p = orient(p)
        for ring in [p.exterior, *(p.interiors if holes else [])]:
            c = list(ring.coords)[:-1]
            if len(c) > 2:
                out.append("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in c) + "Z")
    return " ".join(out)


def stroke(points, w, taper=True):
    """Trait de gravure : une ligne qui s'affine aux deux bouts."""
    n = len(points)
    if n < 2 or LineString(points).length == 0:
        return Polygon()
    ws = [w * (max(0.12, math.sin(math.pi * i / (n - 1)) ** 0.6) if taper else 1.0) for i in range(n)]
    return ribbon(points, ws)
