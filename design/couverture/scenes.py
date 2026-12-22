"""Les trois exécutions de la première de l'édition 2027 : une même Allée des baobabs.

  couchant : contre-jour, le soleil bas au bout du chemin, le titre dans le sol ;
  geant    : un seul baobab monumental, fût Mandarine sur un ciel Forêt, le titre au ciel ;
  gravure  : l'Allée en taille-douce, dans un cadre carré sur fond Mandarine.

Chaque scène renvoie une liste d'opérations de dessin (voir pdfwriter.py) dans une boîte
donnée, fond perdu compris.  Les arbres viennent de grandidier.py ; ils sont mis en cache
dans build/cache/couverture/ (ignoré par git).
"""
import hashlib
import math
import pickle
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from shapely import affinity, transform
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import grandidier as g

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent.parent / "build" / "cache" / "couverture"

# Palette de l'édition 2027 : voir README.md, « Couleurs »
MANDARINE, FORET, FORET_SOMBRE, CANOPEE = "#FD550A", "#015D47", "#013D2F", "#0B2E25"
CRETE, BRUME, ENCRE = "#E0F354", "#F6F9E4", "#0B231D"
BRAISE, ABRICOT, HALO = "#D83C06", "#FF7C38", "#FF6A20"

LARGE = dict(trunk_h=0.7, trunk_w=0.15, flare=0.34, leaf=0.017, leaf_n=7, spread=0.33, dome_drop=0.1,
             spec=dict(kids=(3, 3, 1), gnarl=1.5, lift=3.0))
OPEN = dict(trunk_h=0.68, trunk_w=0.14, leaf=0.02, leaf_n=8, spread=0.34, dome_drop=0.08, limb_w=0.45,
            limbs=[(172, 0.3, 0.9, 0.85), (150, 0.26, 0.97, 0.8), (118, 0.17, 1.0, 0.8), (70, 0.17, 1.0, 0.85),
                   (36, 0.26, 0.98, 0.85), (6, 0.3, 0.88, 0.8)],
            spec=dict(kids=(4, 2, 1), gnarl=2.0, lift=3.5, ratio=(0.36, 0.55)))
SMALL = dict(trunk_h=0.7, trunk_w=0.14, leaf=0.03, leaf_n=7, spread=0.32, dome_drop=0.1,
             spec=dict(kids=(3, 2), gnarl=1.5, lift=3.0))
GIANT = dict(trunk_h=0.66, trunk_w=0.23, neck=0.58, leaf=0.016, leaf_n=8, spread=0.46, dome_drop=0.12, limb_w=0.33, flare=0.3,
             limbs=[(172, 0.32, 0.93, 0.85), (150, 0.29, 0.98, 0.8), (124, 0.22, 1.0, 0.75), (96, 0.19, 1.0, 0.7),
                    (66, 0.2, 1.0, 0.75), (34, 0.28, 0.98, 0.8), (8, 0.32, 0.93, 0.85)],
             spec=dict(kids=(4, 3, 2), gnarl=1.4, lift=2.6, ratio=(0.4, 0.55), taper=(0.28, 0.32, 0.4, 0.5)))


def _grow(job):
    seed, kw = job
    return g.grow(seed, **kw)


def forest(jobs):
    """Fait pousser les arbres demandés [(graine, réglages)], en parallèle, avec un cache."""
    src = (HERE / "grandidier.py").read_bytes()
    keys = [hashlib.sha256(src + repr((s, sorted(k.items(), key=str))).encode()).hexdigest()[:20] for s, k in jobs]
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = {key: job for key, job in zip(keys, jobs) if not (CACHE / f"{key}.pkl").exists()}
    if todo:
        with ProcessPoolExecutor(max_workers=min(4, len(todo))) as ex:
            for key, tree in zip(todo, ex.map(_grow, todo.values())):
                (CACHE / f"{key}.pkl").write_bytes(pickle.dumps(tree))
    return [pickle.loads((CACHE / f"{key}.pkl").read_bytes()) for key in keys]


def fill(color, *geoms, tol=0.04, min_area=0.02):
    return {"fill": color, "paths": [p for p in (g.path(x, tol, min_area=min_area) for x in geoms) if p]}


def rect(x0, y0, x1, y1):
    return box(x0, y0, x1, y1)


# ------------------------------------------------------------------ matière et lumière

class Posed:
    """Un arbre posé dans la page : pied en (x, y), hauteur H, éventuellement retourné."""

    def __init__(self, tree, x, y, H, flip=False, limits=None):
        """limits : (gauche, droite) entre lesquelles la couronne se referme ; un côté trop
        large se resserre vers le fût, sans qu'aucune branche soit coupée."""
        self.x, self.y, self.H = x, y, H
        fit = self._fit(g.place(tree.wood.union(tree.foliage), x, y, H, flip).bounds, tree, x, H, limits)
        put = lambda geom: fit(g.place(geom, x, y, H, flip))
        self.wood, self.foliage = put(tree.wood), put(tree.foliage)
        self.tufts = [put(p) for _, p in tree.leaves]
        self.shape = unary_union([self.wood, self.foliage])
        s = -1 if flip else 1
        L = [(x + s * a * H, y - b * H) for a, b in tree.left]
        R = [(x + s * a * H, y - b * H) for a, b in tree.right]
        self.left, self.right = (R, L) if flip else (L, R)
        self.trunk = Polygon(self.left + self.right[::-1]).buffer(0)
        self.limbs = self.wood.difference(self.trunk)

    @staticmethod
    def _fit(bounds, tree, x, H, limits):
        if not limits:
            return lambda geom: geom
        half = max(abs(a) for a, _ in tree.left + tree.right) * H
        a, b = x - half, x + half                      # le fût garde ses proportions
        left = min(1.0, (a - limits[0]) / max(1e-6, a - bounds[0]))
        right = min(1.0, (limits[1] - b) / max(1e-6, bounds[2] - b))

        def move(c):
            c = c.copy()
            u = c[:, 0]
            c[:, 0] = u + (left - 1) * (u - a).clip(max=0) + (right - 1) * (u - b).clip(min=0)
            return c

        return lambda geom: transform(geom, move)

    def masses(self, rng, dx, dy, groups=7, share=0.4):
        """Le feuillage en grandes touffes : dans chacune, les bouquets tournés vers la
        lumière (dx, dy).  Renvoie leur union ; le reste demeure dans l'ombre."""
        pts = [(p.centroid.x, p.centroid.y, p) for p in self.tufts if not p.is_empty]
        if not pts:
            return Polygon()
        pts.sort(key=lambda q: q[0])
        seeds = [pts[int((i + 0.5) * len(pts) / groups)][:2] for i in range(groups)]
        for _ in range(12):                            # k-moyennes, départs réguliers : résultat stable
            sets = [[] for _ in seeds]
            for q in pts:
                sets[min(range(len(seeds)), key=lambda i: (q[0] - seeds[i][0]) ** 2 + 1.6 * (q[1] - seeds[i][1]) ** 2)].append(q)
            sets = [c for c in sets if c]
            seeds = [(sum(q[0] for q in c) / len(c), sum(q[1] for q in c) / len(c)) for c in sets]
        lit = []
        for c in sets:
            c.sort(key=lambda q: q[0] * dx + q[1] * dy + rng.gauss(0, 0.012) * self.H, reverse=True)
            lit += [q[2] for q in c[:int(len(c) * share)]]
        return unary_union(lit)

    def edge(self, t):
        """Bords gauche et droit du fût à la hauteur relative t (0 au pied, 1 au col)."""
        i = min(len(self.left) - 1, max(0, t * (len(self.left) - 1)))
        k, f = int(i), i - int(i)
        k2 = min(k + 1, len(self.left) - 1)
        mix = lambda P: (P[k][0] + (P[k2][0] - P[k][0]) * f, P[k][1] + (P[k2][1] - P[k][1]) * f)
        return mix(self.left), mix(self.right)

    def rim(self, geom, dx, dy):
        """Liseré de lumière : ce qui dépasse, du côté (dx, dy), quand on décale la forme."""
        return geom.difference(affinity.translate(geom, -dx, -dy))

    def limb_rim(self, dx, dy):
        """Le liseré des seules branches : pris sur le bois entier, il ne souligne pas le col."""
        return self.rim(self.wood, dx, dy).difference(self.trunk.buffer(0.3))

    def sliver(self, side, width, t0=0.0, t1=1.0):
        """Arête du fût, nette, effilée aux deux bouts ; width en part de la largeur."""
        outer, inner = [], []
        for i in range(61):
            t = t0 + (t1 - t0) * i / 60
            (xl, y), (xr, _) = self.edge(t)
            d = (xr - xl) * width * math.sin(math.pi * min(1, 0.04 + 0.96 * i / 60)) ** 0.5
            outer.append((xr + 1, y) if side > 0 else (xl - 1, y))
            inner.append((xr - d, y) if side > 0 else (xl + d, y))
        return Polygon(outer + inner[::-1]).buffer(0).intersection(self.trunk)

    def hatch(self, rng, side, depth, pitch, sag=0.05, body=1.04, jitter=0.45, t0=0.0, t1=1.0, power=1.6, top=0.1):
        """Face du fût dessinée en tailles horizontales : pleines au bord, elles s'effilent
        vers le milieu et suivent la rondeur du fût.  `power` : plus il est grand, plus la
        taille reste pleine avant sa pointe ; `top` : part du fût où la lumière s'éteint."""
        height = self.left[0][1] - self.left[-1][1]
        n = max(6, int(height * (t1 - t0) / pitch))
        noise = g.wobble(rng, 5, 1.0, 7.0)
        cuts = []
        for i in range(n):
            t = t0 + (t1 - t0) * (i + 0.5) / n
            (xl, y), (xr, _) = self.edge(t)
            w = xr - xl
            fade = min(1.0, (1 - t) / top) ** 0.6
            ln = w * depth * (1 + 0.3 * noise(t) + rng.uniform(-jitter, jitter)) * fade
            ln = min(w * 0.96, ln)
            if ln < w * 0.03:
                continue
            th = height * (t1 - t0) / n * body
            m = 9
            up, dn = [], []
            for k in range(m + 1):
                f = k / m
                d = f * ln
                xx = (xr + 1 - d) if side > 0 else (xl - 1 + d)
                yy = y - sag * w * math.sin(math.pi * min(1, d / w))
                h = th / 2 * (1 - f ** power)
                up.append((xx, yy - h))
                dn.append((xx, yy + h))
            cuts.append(Polygon(up + dn[::-1]).buffer(0))
        return unary_union(cuts).intersection(self.trunk)

    def rings(self, rng, count, weight, sag=0.05, t0=0.03, t1=0.97, cover=(0.25, 0.8)):
        """Anneaux de l'écorce : quelques traits fins, interrompus, qui suivent la rondeur."""
        out = []
        for i in range(count):
            t = t0 + (t1 - t0) * (i + rng.uniform(0.1, 0.9)) / count
            (xl, y), (xr, _) = self.edge(t)
            w = xr - xl
            a = rng.uniform(0.0, 1 - cover[0])
            b = min(1.0, a + rng.uniform(*cover))
            pts = [(xl + w * (a + (b - a) * k / 12), y - sag * w * math.sin(math.pi * (a + (b - a) * k / 12))) for k in range(13)]
            out.append(g.stroke(pts, weight * rng.uniform(0.6, 1.25)))
        return unary_union(out).intersection(self.trunk) if out else Polygon()

    def foot(self, rng, h, k, spot=True):
        """Le pied du fût, ancré : une ombre de contact et quelques herbes."""
        (xl, _), (xr, _) = self.edge(0)
        w, c = xr - xl, (xl + xr) / 2
        mark = affinity.scale(Point(c, self.y).buffer(1, 24), w * 0.54, 1.3 * k)
        blades = grass(rng, c - w * 0.5, c + w * 0.5, self.y, h, 1.5 * k, base=0.4 * k)
        return unary_union([mark, blades]) if spot else blades

    def shadow(self, vx, length, grow=0.5):
        """Ombre portée vers le lecteur, à l'opposé du soleil posé en vx."""
        (xl, _), (xr, _) = self.edge(0.05)
        d = (self.x - vx) * length
        w = (xr - xl) * grow
        dy = length * 90
        return Polygon([(xl, self.y - 1), (xr, self.y - 1), (xr + d + w, self.y + dy), (xl + d - w, self.y + dy)])

    def cast(self, vx, y1, slant, grow=0.12):
        """Même ombre, menée jusqu'à la hauteur y1 ; slant : écart latéral par point de descente,
        en part de la distance à l'axe du soleil."""
        (xl, _), (xr, _) = self.edge(0.02)
        dy = y1 - self.y
        d, w = (self.x - vx) * slant * dy, (xr - xl) * grow
        return Polygon([(xl, self.y - 0.6), (xr, self.y - 0.6), (xr + d + w, y1), (xl + d - w, y1)])


def grass(rng, x0, x1, y, h, step, lean=0.0, curve=None, base=6.0):
    """Lisière d'herbes hautes : des brins effilés, par touffes, sur une ligne de sol."""
    out, x = [], x0
    clump = g.wobble(rng, 5, 3, 14)
    while x < x1:
        u = (x - x0) / (x1 - x0)
        yy = y + (curve(u) if curve else 0)
        k = 0.45 + 0.55 * max(0.0, clump(u))
        ln = h * k * rng.uniform(0.5, 1.15)
        a = math.pi / 2 + lean + rng.gauss(0, 0.22)
        bend = rng.uniform(-0.5, 0.5)
        pts = [(x + math.cos(a + bend * f) * ln * f, yy + base - math.sin(a + bend * f) * (ln + base) * f) for f in (0, 0.25, 0.5, 0.75, 1)]
        w = max(0.5, h * 0.05) * rng.uniform(0.7, 1.3)
        out.append(g.ribbon(pts, [w, w * 0.9, w * 0.7, w * 0.42, w * 0.12]))
        x += step * rng.uniform(0.5, 1.5)
    return unary_union(out)


def bushes(rng, x0, x1, y, h, step, gap=None):
    """Broussailles au ras de l'horizon : des bouquets serrés, de tailles inégales."""
    stock = [g.tuft(rng, 0, 0, math.pi / 2, 1.0, 9, 1.5, 0.8) for _ in range(16)]
    out, x = [], x0
    while x < x1:
        s = h * rng.uniform(0.45, 1.0)
        if not (gap and gap[0] < x < gap[1]):
            for _ in range(5):
                q = s * rng.uniform(0.5, 0.8)
                out.append(affinity.affine_transform(rng.choice(stock), [q, 0, 0, -q, x + rng.uniform(-0.5, 0.5) * s,
                                                                         y - rng.uniform(0, 0.35) * s]))
            out.append(box(x - s * 0.6, y - s * 0.25, x + s * 0.6, y + 1))
        x += step * rng.uniform(0.6, 1.4)
    return unary_union(out)


def soil(rng, page, y, k, phase=0.0):
    """Le premier plan : une levée de terre ondulée et sa lisière d'herbes."""
    bank = lambda u: (-5 * math.sin(u * 9 + phase) - 3 * math.sin(u * 23 + 1 + phase)) * k
    pts = [(page.x0 + (page.x1 - page.x0) * i / 200, y + bank(i / 200)) for i in range(201)]
    return [Polygon(pts + [(page.x1, page.y1), (page.x0, page.y1)]),
            grass(rng, page.x0, page.x1, y, 21 * k, 1.7 * k, curve=bank)]


def track(rng, vx, y0, y1, k, left=175.0, right=150.0):
    """Chemin de terre qui part du point de fuite : bords mangés par l'herbe, deux ornières
    irrégulières, quelques mottes.  Renvoie (chemin, ornières, mottes)."""
    n = 90
    nl, nr = g.wobble(rng, 6, 2, 9), g.wobble(rng, 6, 2, 9)
    f = lambda j: (j / n) ** 1.5                       # plus de points près de l'horizon
    y = lambda p: y0 + (y1 - y0) * p
    L = [(vx - (4 + left * p * (1 + 0.05 * nl(p))) * k, y(p)) for p in map(f, range(n + 1))]
    R = [(vx + (4 + right * p * (1 + 0.05 * nr(p))) * k, y(p)) for p in map(f, range(n + 1))]
    road = Polygon(L + R[::-1]).buffer(0)
    ruts = []
    for c, w in ((-82, 17), (58, 15)):
        a, b, m = g.wobble(rng, 5, 2, 7), g.wobble(rng, 5, 3, 11), g.wobble(rng, 5, 3, 11)
        mid = lambda p: vx + (c + 7 * a(p)) * p * k
        A = [(mid(p) - w * p * k * (0.8 + 0.45 * b(p)), y(p)) for p in map(f, range(n + 1))]
        B = [(mid(p) + w * p * k * (0.8 + 0.45 * m(p)), y(p)) for p in map(f, range(n + 1))]
        ruts.append(Polygon(A + B[::-1]).buffer(0))
    clods = []
    for j in range(46):
        p = rng.uniform(0.12, 1.0)
        x, ln = vx + rng.uniform(-left, right) * 0.9 * p * k, rng.uniform(5, 17) * p * k
        clods.append(g.stroke([(x - ln, y(p)), (x, y(p) + 0.3 * p * k), (x + ln, y(p))], rng.uniform(1.0, 2.2) * p * k))
    return road, unary_union(ruts).intersection(road), unary_union(clods).intersection(road)


# ------------------------------------------------------------------ 1. le couchant

def couchant(F, page, k, ground, fold="left", back=None, low=None, rng_seed=2027):
    """Contre-jour.  F : première (coupe) ; page : boîte à remplir, fond perdu, tranche et
    quatrième compris ; k : échelle (1 pour 7 × 10 po) ; ground : haut du bloc de titre ;
    fold : côté du pli (à droite quand la scène sera retournée) ;
    low : bas du texte posé dans le ciel de la quatrième, que les lointains n'atteignent pas."""
    rng = random.Random(rng_seed)
    W = F.w
    hz = ground - 34 * k                          # horizon
    vx = F.x0 + W * 0.61                           # point de fuite
    H0 = ground - F.y0
    trees = forest([(2, {**LARGE, "lean": 0.012}), (4, LARGE), (6, OPEN), (3, LARGE), (1, LARGE), (9, LARGE),
                    *((s, SMALL) for s in (11, 12, 13, 14, 15, 16))])
    sun = (vx + 4 * k, hz - 92 * k)
    ops = [fill(MANDARINE, rect(page.x0, page.y0, page.x1, page.y1)),
           fill(HALO, Point(sun).buffer(184 * k, 64), tol=0.01),
           fill(CRETE, Point(sun).buffer(116 * k, 64), tol=0.01)]
    # lointains : broussailles et baobabs du bout du chemin
    far = [Posed(trees[6 + i], vx + dx * k, hz + 2 * k, h * k, i % 2 == 0)
           for i, (dx, h) in enumerate([(-47, 84), (-20, 50), (31, 56), (64, 92), (-279, 60), (170, 62)])]
    if back:                                       # l'Allée continue au loin sur la quatrième
        q = min(1.0, (hz - 12 * k - low) / (104 * k)) if low else 1.0
        far += [Posed(trees[6 + i % 6], back.x0 + back.w * u, hz + 2 * k, h * k * q, i % 2 == 1)
                for i, (u, h) in enumerate([(0.07, 78), (0.2, 58), (0.3, 96), (0.52, 54), (0.645, 74), (0.79, 104), (0.93, 62)])]
    ops.append(fill(BRAISE, bushes(rng, page.x0 - 10, page.x1 + 10, hz + 3 * k, 13 * k, 9 * k, (vx - 9 * k, vx + 9 * k)),
                    *[p.shape for p in far]))
    # sol et chemin, avec ses deux ornières
    end = ground + 40 * k
    ops.append(fill(FORET, rect(page.x0, hz + 2 * k, page.x1, page.y1)))
    road, ruts, clods = track(rng, vx, hz + 2 * k, end, k)
    # les deux rangées, du fond vers l'avant : (arbre, écart au point de fuite, distance, retourné)
    if fold == "left":                             # toute couronne se referme à 9 points du pli
        limits, right = (F.x0 + 9 * k, 1e6), [(4, 114, 2.45, False), (1, 144, 1.62, False)]
    else:
        limits, right = (-1e6, F.x1 - 9 * k), [(4, 78, 2.7, False), (1, 101, 1.86, True)]
    row = []
    for i, dx, z, flip in [(3, -78, 3.0, True), *right, (5, -109, 1.85, True), (0, -167, 1.0, False)]:
        h = H0 * 0.955 if z < 1.2 else H0 * 1.02 / z
        row.append((z, h, Posed(trees[i], vx + dx * k, hz + (ground + 16 * k - hz) / z ** 1.5, h, flip, limits)))
    ops.append(fill(CANOPEE, unary_union([P.cast(vx, ground + 14 * k, 0.016 / k) for z, _, P in row if z > 1.2])))
    ops += [fill(ABRICOT, road), fill(MANDARINE, ruts), fill(BRAISE, clods)]
    for z, h, P in row:
        near, s = z < 1.2, 1 if P.x < vx else -1   # s : côté du soleil
        dark = CANOPEE if z < 2.2 else FORET
        ops.append(fill(dark, P.shape))
        if not near:                               # le géant plonge dans la lisière du premier plan
            ops.append(fill(CANOPEE, P.foot(rng, (9 if z < 2.2 else 6) * k, k, spot=False)))
        if z < 2.2:
            p = (2.7 if near else 2.1) * k
            ops.append(fill(FORET, P.hatch(rng, s, 0.56, p, jitter=0.3, power=1.8), P.limb_rim(s * h * 0.006, h * 0.003),
                            P.masses(rng, s * 0.75, 0.66)))
            ops.append(fill(MANDARINE, P.hatch(rng, s, 0.2, p, jitter=0.22, power=3.5, top=0.2)))
            ops.append(fill(CANOPEE, P.rings(rng, 26 if near else 18, 0.9 * k * (1 if near else 0.7))))
            ops.append(fill(CRETE, P.sliver(s, 0.045, 0.0, 0.99)))
    ops.append(fill(CANOPEE, *soil(rng, page, ground + 6 * k, k)))
    return ops


# ------------------------------------------------------------------ 2. le géant

def geant(F, page, k, crown, ground, back=None, rng_seed=27):
    """Un baobab monumental au milieu de l'Allée.  crown : haut de la couronne, sous le
    titre ; ground : ligne de sol, au-dessus de l'auteur."""
    rng = random.Random(rng_seed)
    trees = forest([(32, GIANT), (4, LARGE), (6, OPEN), (3, LARGE), (1, LARGE), (11, SMALL), (12, SMALL), (13, SMALL), (14, SMALL)])
    W = F.w
    hz = ground - 26 * k
    cx = F.x0 + W * 0.5
    sun = (F.x0 + W * 0.27, hz - 128 * k)
    ops = [fill(FORET, rect(page.x0, page.y0, page.x1, page.y1)), fill(CRETE, Point(sun).buffer(92 * k, 64), tol=0.01)]
    far = [Posed(trees[5 + i], F.x0 + W * u, hz + 2 * k, h * k, i % 2 == 0)
           for i, (u, h) in enumerate([(0.3, 74), (0.71, 82), (0.6, 58), (0.215, 54)])]
    if back:
        far += [Posed(trees[5 + i % 4], back.x0 + back.w * u, hz + 2 * k, h * k, i % 2 == 1)
                for i, (u, h) in enumerate([(0.07, 84), (0.2, 60), (0.31, 104), (0.52, 58), (0.65, 80), (0.8, 112), (0.93, 66)])]
    limits = (F.x0 + 9 * k, 1e6)                   # les couronnes se referment avant le pli
    ops.append(fill(FORET_SOMBRE, bushes(rng, page.x0 - 10, page.x1 + 10, hz + 3 * k, 15 * k, 9 * k), *[p.shape for p in far],
                    rect(page.x0, hz + 2 * k, page.x1, page.y1)))
    row = [(4, 0.155, 0.36, True), (3, 0.845, 0.4, False), (1, 0.955, 0.62, True), (2, 0.1, 0.5, False)]
    span = ground + 10 * k - crown
    row = [(Posed(trees[i], F.x0 + W * u, hz + (0.25 + h) * 24 * k, span * h, flip, limits), span * h) for i, u, h, flip in row]
    row.append((Posed(trees[0], cx, ground + 12 * k, span, False, limits), span))
    for P, h in row:
        near, s = h == span, -1 if P.x > sun[0] else 1
        p = (3.0 if near else 2.0) * k
        ops.append(fill(MANDARINE, P.wood))
        ops.append(fill(BRAISE, P.hatch(rng, -s, 0.62, p, jitter=0.3), P.limb_rim(-s * h * 0.005, h * 0.006)))
        ops.append(fill(CANOPEE, P.hatch(rng, -s, 0.3, p, jitter=0.35), P.foot(rng, (16 if near else 9) * k, k)))
        ops.append(fill(ABRICOT, P.hatch(rng, s, 0.2, p, jitter=0.3, power=3.0)))
        ops.append(fill(BRAISE, P.rings(rng, 30 if near else 16, (1.1 if near else 0.6) * k)))
        ops.append(fill(CRETE, P.sliver(s, 0.03, 0.0, 0.99)))
        ops.append(fill(CANOPEE, P.foliage))
        ops.append(fill(CRETE, P.rim(P.foliage, s * h * 0.0032, -h * 0.0036)))
    ops.append(fill(CANOPEE, *soil(rng, page, ground + 6 * k, k, 2.0)))
    return ops


# ------------------------------------------------------------------ 3. la gravure

def gravure(F, frame, k, rng_seed=9):
    """L'Allée en taille-douce dans un cadre carré : tout le modelé vient de l'épaisseur
    des tailles ; un seul aplat, le soleil."""
    rng = random.Random(rng_seed)
    trees = forest([(4, LARGE), (6, OPEN), (2, LARGE), (3, LARGE), (1, LARGE), (11, SMALL), (12, SMALL), (13, SMALL), (14, SMALL)])
    x0, y0, x1, y1 = frame.x0, frame.y0, frame.x1, frame.y1
    S = x1 - x0
    clip = box(x0, y0, x1, y1)
    hz = y0 + (y1 - y0) * 0.86
    vx = x0 + S * 0.57
    sc = (vx, hz - S * 0.24)
    sr = S * 0.185
    disc = Point(sc).buffer(sr, 64)
    ops = [fill(CRETE, disc, tol=0.01)]
    # ciel : tailles horizontales, plus grasses loin du soleil
    pitch, sky = S / 105, []
    y = y0 + pitch / 2
    while y < hz:
        n = 90
        up, dn = [], []
        for i in range(n + 1):
            x = x0 + S * i / n
            d = max(0.0, math.hypot(x - sc[0], y - sc[1]) - sr) / S
            w = pitch * min(0.66, 0.06 + 0.7 * d ** 0.9)
            up.append((x, y - w / 2))
            dn.append((x, y + w / 2))
        sky.append(Polygon(up + dn[::-1]))
        y += pitch
    far = [Posed(trees[5 + i], vx + dx * S, hz + 1 * k, h * S, i % 2 == 0)
           for i, (dx, h) in enumerate([(-0.105, 0.18), (0.08, 0.14), (0.355, 0.17), (-0.05, 0.1)])]
    # sol : tailles qui s'épaississent vers le lecteur, coupées net au bord du chemin
    verge = []
    y = hz + 1.4 * k
    while y < y1 + 4:
        dy = y - hz
        w = (1.0 + dy * 0.035) * k
        pts = [(x0 - 5 + (S + 10) * j / 40, y + rng.uniform(-0.2, 0.2) * k) for j in range(41)]
        verge.append(g.stroke(pts, w * 1.35, taper=False))
        y += (1.75 + dy * 0.05) * k
    d1 = y1 + 4 - hz
    road = Polygon([(vx - 4 * k, hz), (vx + 4 * k, hz), (vx + 4 * k + d1 * 1.75, y1 + 4), (vx - 4 * k - d1 * 1.75, y1 + 4)])
    ruts = []
    for u in (-0.52, -0.1, 0.44):
        for j in range(26):
            f = (j / 26) ** 1.6
            yy = hz + d1 * f + 1
            half = 4 * k + d1 * 1.75 * f
            c, ln = vx + half * (u + rng.uniform(-0.12, 0.12)), half * rng.uniform(0.1, 0.26)
            ruts.append(g.stroke([(c - ln, yy), (c, yy), (c + ln, yy)], (0.4 + 1.6 * f) * k))
    ground = [unary_union(verge).difference(road), unary_union(ruts).intersection(road),
              bushes(rng, x0 - 8, x1 + 8, hz + 2 * k, 11 * k, 8 * k, (vx - 7 * k, vx + 7 * k))]
    row = [(3, 0.17, 0.36, True), (4, -0.17, 0.42, False), (2, 0.29, 0.62, True), (1, -0.285, 1.02, False)]
    row = [(Posed(trees[i], vx + dx * S, hz + (y1 - hz) * (0.72 if h > 0.9 else h * 0.62), h * S * (0.885 if h > 0.9 else 1), flip, (x0 + 5 * k, x1 - 5 * k)), h)
           for i, dx, h, flip in row]
    clear = unary_union([disc.buffer(pitch * 0.5), *(P.shape.buffer(4 * k).buffer(-1.5 * k) for P, _ in row)])
    ops.insert(0, fill(BRAISE, unary_union(sky).difference(clear).intersection(clip), tol=0.02))   # le ciel s'écarte des arbres
    ground += [P.shadow(vx, 0.7, 0.1).intersection(box(x0, hz, x1, y1)).difference(road) for P, _ in row]
    ops.append(fill(CANOPEE, unary_union([*(p.shape for p in far), *ground]).intersection(clip)))
    for P, h in row:
        near = h > 0.9
        s = 1 if P.x < vx else -1
        ops.append(fill(MANDARINE, P.wood.buffer(0.8 * k).intersection(clip)))         # réserve autour du bois
        p = (2.7 if near else 2.2) * k
        shade = P.hatch(rng, -s, 0.86, p, body=0.94, jitter=0.16, sag=0.07, top=0.001)
        fine = P.hatch(rng, s, 0.14, p, body=0.34, jitter=0.35, sag=0.07, top=0.001)
        outline = P.trunk.difference(P.trunk.buffer(-0.6 * k))
        ops.append(fill(CANOPEE, unary_union([shade, fine, outline, P.limbs, P.foliage]).intersection(clip)))
        ops.append(fill(MANDARINE, unary_union([P.limb_rim(s * h * S * 0.007, h * S * 0.004),
                                                P.masses(rng, s * 0.8, 0.6, 7, 0.34).buffer(-0.35 * k)]).intersection(clip)))
        ops.append(fill(CANOPEE, P.foot(rng, 12 * k * max(h, 0.5), k).intersection(clip)))
    ops.append(fill(CANOPEE, grass(rng, x0, x1, y1, 15 * k, 2.0 * k).intersection(clip)))
    ops.append(fill(CANOPEE, clip.difference(clip.buffer(-1.6 * k, join_style="mitre"))))      # filet du cadre
    return ops


def frise(back, y, k, rng_seed=4):
    """La quatrième de la gravure : l'Allée au loin, dans le même trait."""
    rng = random.Random(rng_seed)
    trees = forest([(11, SMALL), (12, SMALL), (13, SMALL), (14, SMALL), (4, LARGE), (1, LARGE)])
    x0, x1 = back.x0 + 36 * k, back.x1 - 36 * k
    ops = [fill(CANOPEE, rect(x0, y - 0.8 * k, x1, y + 0.8 * k))]
    for i, (u, h) in enumerate([(0.06, 74), (0.19, 104), (0.33, 60), (0.5, 116), (0.66, 70), (0.8, 98), (0.94, 64)]):
        P = Posed(trees[(i + 4) % 6], x0 + (x1 - x0) * u, y, h * k, i % 2 == 0)
        ops += [fill(CANOPEE, P.shape, P.foot(rng, 6 * k, k)),
                fill(MANDARINE, P.hatch(rng, 1 if i % 2 else -1, 0.5, max(1.2 * k, h * k * 0.0125), body=0.55, jitter=0.25))]
    return ops


# ------------------------------------------------------------------ l'arbre de la tranche

def spine_tree(scene, cx, y, H, k, rng_seed=5):
    """Un baobab entier, seul, au pied du titre de la tranche, dans la manière de la scène."""
    rng = random.Random(rng_seed)
    P = Posed(forest([(1, LARGE)])[0], cx, y, H)
    p = max(1.2 * k, H * 0.0125)
    if scene == "geant":
        return [fill(MANDARINE, P.wood), fill(BRAISE, P.hatch(rng, 1, 0.6, p, jitter=0.3), P.limb_rim(H * 0.006, H * 0.006)),
                fill(CANOPEE, P.hatch(rng, 1, 0.28, p, jitter=0.35), P.foliage, P.foot(rng, H * 0.05, k)),
                fill(CRETE, P.rim(P.foliage, -H * 0.004, -H * 0.004))]
    ops = [fill(CANOPEE, P.shape, P.foot(rng, H * 0.05, k))]
    if scene == "gravure":
        w = P.right[0][0] - P.left[0][0]
        ops.append(fill(CANOPEE, rect(cx - w * 1.6, y - 0.8 * k, cx + w * 1.6, y + 0.8 * k)))
        ops.append(fill(MANDARINE, P.hatch(rng, 1, 0.5, p, body=0.55, jitter=0.25)))
        return ops
    ops.append(fill(FORET, P.hatch(rng, 1, 0.56, p, jitter=0.3, power=1.8), P.limb_rim(H * 0.006, H * 0.003), P.masses(rng, 0.75, 0.66)))
    ops.append(fill(MANDARINE, P.hatch(rng, 1, 0.2, p, jitter=0.22, power=3.5, top=0.2)))
    ops.append(fill(CRETE, P.sliver(1, 0.05, 0.0, 0.99)))
    return ops


SCENES = {"couchant": couchant, "geant": geant, "gravure": gravure}
