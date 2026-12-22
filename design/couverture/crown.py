"""Le banian de la couverture 2027 : une couronne en aplat, bordée de feuilles, posée
sur trois troncs alignés sur les trois I du titre.  Dans la couronne, chaque tronc
se divise deux par deux (1, 2, 4, 8 branches), comme un arbre de Merkle ; à chaque
fourche, la largeur est partagée entre les deux branches (règle de Léonard de Vinci).
Mesures en points, y vers le bas ; hasard initialisé avec le bloc de genèse.
"""
import math
import random

from banyan import GENESIS, leaf_path, taper_poly


class Crown:
    """top(x) et bottom(x) : contours haut et bas de la couronne (points)."""

    def __init__(self, W, H, top, bottom, seed=GENESIS, scale=1.0):
        self.W, self.H, self.top, self.bottom = W, H, top, bottom
        self.rng = random.Random(int(seed, 16))
        self.s = scale

    def silhouette(self):
        # seulement là où la couronne a une épaisseur (pas de filet de largeur nulle autour)
        xs = [x for x in range(-14, int(self.W) + 16, 3) if self.bottom(x) - self.top(x) > 0.05]
        # près des deux bouts, le contour est presque vertical : on l'échantillonne plus finement
        a, b = xs[0], xs[-1]
        xs = ([a - 3 + 0.25 * i for i in range(12) if self.bottom(a - 3 + 0.25 * i) - self.top(a - 3 + 0.25 * i) > 0.05]
              + xs + [b + 0.25 * i for i in range(1, 12) if self.bottom(b + 0.25 * i) - self.top(b + 0.25 * i) > 0.05])
        up = " L".join(f"{x:.2f} {self.top(x):.2f}" for x in xs)
        down = " L".join(f"{x:.2f} {self.bottom(x):.2f}" for x in reversed(xs))
        return f"M{xs[0]:.2f} {self.top(xs[0]):.2f} L{up} L{down}Z"

    def edge_leaves(self, step=9.0, size=15.0, vein=0.8, skip=lambda x, y: False):
        """Feuilles posées à cheval sur les deux contours : le bord se lit comme
        du feuillage, l'intérieur reste un aplat calme."""
        rng = self.rng
        out = []
        for contour, outward in ((self.top, -1), (self.bottom, 1)):
            x = -10.0
            while x < self.W + 10:
                y = contour(x)
                thick = self.bottom(x) - self.top(x) > 1.0         # hors de la couronne : rien
                if thick and y > -size and not skip(x, y):    # ni au-dessus du papier, ni sur les textes
                    sl = (contour(x + 1) - contour(x - 1)) / 2
                    normal = math.atan2(outward, -sl * outward)       # normale sortante du contour
                    ang = normal + rng.uniform(-1.25, 1.25)
                    length = size * self.s * rng.uniform(0.75, 1.15)
                    cx = x + math.cos(ang) * length * 0.18
                    cy = y + math.sin(ang) * length * 0.18
                    out.append(("leaf", leaf_path(cx, cy, length, ang, aspect=0.62)))
                    a = length / 2
                    mid = [(cx + u * math.cos(ang), cy + u * math.sin(ang)) for u in [(-0.85 + 1.6 * k / 8) * a for k in range(9)]]
                    out.append(("vein", taper_poly(mid, vein * self.s, vein * self.s * 0.75)))
                slope = (contour(x + 1) - contour(x - 1)) / 2     # pas mesuré le long du contour
                x += step * self.s * rng.uniform(0.7, 1.3) / math.sqrt(1 + slope * slope)
        return out

    def trees(self, trunks, territories, tip_depth, trunk_part=0.42, slim=0.8, nodes=False, wscale=1.0, root=1.0, trunk=True, levels=3):
        """trunks : (x, largeur, sol) ; territories : (gauche, droite) de chaque arbre.
        Le tronc part du I à sa pleine largeur, s'affine vite jusqu'à slim × largeur
        (comme l'empattement au pied d'un arbre, ce qui garde le I lisible), monte
        d'un seul fût sur trunk_part de la hauteur, puis se divise sur trois niveaux
        également espacés (1 → 2 → 4 → 8), comme un arbre de Merkle.  Les branches
        partent et arrivent à la verticale (courbe en S) ; au dernier niveau, les
        rameaux s'écartent en éventail.  root > 1 : au lieu de s'affiner, le pied du
        tronc s'élargit en empattement (root × largeur) posé sur la ligne des capitales.
        trunk=False : sans le fût, avec un nœud à la première fourche (la racine de Merkle).  nodes : un disque à chaque fourche des
        branches (les nœuds de l'arbre de Merkle).
        Renvoie les tracés, les disques et les segments (pour éviter les croisements)."""
        polys, dots, segs = [], [], []

        def disc(x, y, r):
            return f"M{x - r:.2f} {y:.2f} A{r:.2f} {r:.2f} 0 1 0 {x + r:.2f} {y:.2f} A{r:.2f} {r:.2f} 0 1 0 {x - r:.2f} {y:.2f}Z"

        for (tx, tw, gy), (a, b) in zip(trunks, territories):
            tw *= wscale                          # wscale < 1 : mêmes branches, plus fines (fentes)
            reach = 0.42 * (gy - self.top(tx) - tip_depth)   # pas de branche presque horizontale
            a, b = max(a, tx - reach), min(b, tx + reach)
            n = 2 ** levels
            tips = [a + (i + 0.5) * (b - a) / n for i in range(n)]
            tips_y = [self.top(x) + tip_depth for x in tips]   # les pointes suivent le haut du dôme
            tip_y = min(tips_y)
            span = gy - tip_y
            f0 = gy - trunk_part * span
            step = (f0 - tip_y) / levels
            lvls = [tips]
            while len(lvls[-1]) > 1:
                prev = lvls[-1]
                lvls.append([(prev[2 * i] + prev[2 * i + 1]) / 2 for i in range(len(prev) // 2)])
            lvls[-1] = [tx]                       # la racine de Merkle est le I lui-même
            lvls = lvls[::-1]                     # [racine], [2], [4]…
            base = tw * slim
            flare = min((0.13 if root > 1 else 0.1) * span, gy - f0)
            N = 60
            pts = [(tx, gy - (gy - f0 + 1.5) * j / N) for j in range(N + 1)]

            def wmod(j, pts=pts, gy=gy, flare=flare, tw=tw, base=base):
                d = gy - pts[j][1]
                if d >= flare:
                    return base / tw
                t = d / flare
                if root > 1:                                       # racines posées sur le titre
                    return base / tw * (1 + (root - 1) * (1 - t) ** 3)
                return (base + (tw - base) * (1 - t) ** 2) / tw   # empattement concave
            if trunk:
                polys.append(taper_poly(pts, tw, tw, wmod=wmod))
            elif nodes:
                dots.append(disc(tx, f0, base * 0.42))
            segs.append((tx, gy, tx, f0))
            for lv in range(1, levels + 1):
                w0, w1 = base / 2 ** lv, base / 2 ** lv * 0.92
                y0, y1 = f0 - (lv - 1) * step, f0 - lv * step
                for i, x1 in enumerate(lvls[lv]):
                    if lv == levels:
                        y1 = min(tips_y[i], y0 - 0.45 * step)
                    px = lvls[lv - 1][i // 2]
                    pw = base / 2 ** (lv - 1)
                    x0 = px + (pw - w0) / 2 * (1 if i % 2 else -1)   # les deux branches se partagent le fût
                    c2x = x1 if lv < levels else x0 + (x1 - x0) * 0.55
                    pts = []
                    for j in range(17):
                        t = j / 16
                        u = 1 - t
                        c1y, c2y = y0 + (y1 - y0) * 0.5, y1 - (y1 - y0) * (0.5 if lv < levels else 0.35)
                        X = u ** 3 * x0 + 3 * u * u * t * x0 + 3 * u * t * t * c2x + t ** 3 * x1
                        Y = u ** 3 * (y0 + 1.5) + 3 * u * u * t * c1y + 3 * u * t * t * c2y + t ** 3 * y1
                        pts.append((X, Y))
                    end = w1 * (0.6 if lv == levels else 1.0)
                    polys.append(taper_poly(pts, w0, end, round_tip=(lv == levels)))
                    segs += [(pts[j][0], pts[j][1], pts[j + 1][0], pts[j + 1][1]) for j in range(16)]
                    if nodes and lv < levels:                    # nœud à chaque fourche
                        dots.append(disc(x1, y1, w0 * 0.9))
        return polys, dots, segs
