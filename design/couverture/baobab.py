"""Le baobab de la première (édition 2027), en aplats, d'après des photos de
l'Allée des baobabs de Morondava (Adansonia grandidieri) et de baobabs africains
(Adansonia digitata).

Trois dessins, qui renvoient tous des calques (rôle, tracés) :
  « astre »  : le soleil de l'allée (Crête), tout au fond ;
  « fond »   : les touffes du second plan (Forêt) ;
  « arbre »  : tronc, branches, touffes (Canopée) ;
  « clair »  : la face éclairée du tronc (Forêt), par-dessus.

Mesures en points, y vers le bas.  Le hasard vient d'une graine fixe : même entrée,
même arbre.
"""
import math

from arbres import bezier
from banyan import taper_poly


def ellipse(x, y, rx, ry):
    return (f"M{x - rx:.2f} {y:.2f} A{rx:.2f} {ry:.2f} 0 1 0 {x + rx:.2f} {y:.2f} "
            f"A{rx:.2f} {ry:.2f} 0 1 0 {x - rx:.2f} {y:.2f}Z")


def column(cx, y_ground, y_top, w_base, w_mid, w_top, bulge=0.3, lean=0.0, n=40):
    """Fût de baobab : contour gauche et droit, renflé vers bulge (0 au sol, 1 en haut)."""
    left, right = [], []
    for j in range(n + 1):
        t = j / n
        y = y_ground - (y_ground - y_top) * t
        if t < bulge:
            w = w_base + (w_mid - w_base) * math.sin(t / bulge * math.pi / 2)
        else:
            f = (t - bulge) / (1 - bulge)
            w = w_mid + (w_top - w_mid) * f ** 1.4
        if t < 0.06:                                   # empattement au sol
            w *= 1 + 0.35 * (1 - t / 0.06) ** 2
        x = cx + lean * t
        left.append((x - w / 2, y))
        right.append((x + w / 2, y))
    return left, right


def poly(left, right):
    pts = left + right[::-1]
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z"


def light_band(left, right, part):
    """Face éclairée du fût (la lumière vient de la gauche) : une bande le long du bord
    gauche, effilée aux deux bouts."""
    n = len(left) - 1
    outer, inner = [], []
    for j, ((lx, y), (rx, _)) in enumerate(zip(left, right)):
        t = j / n
        f = math.sin(math.pi * min(1.0, t / 0.98)) ** 0.35
        w = rx - lx
        outer.append((lx + w * 0.05, y))
        inner.append((lx + w * (0.05 + (part - 0.05) * f), y))
    return poly(outer, inner)


def grandidieri(cx, y_ground, H, rng, scale_w=1.0, lean=0.0, light=True):
    """Baobab de Grandidier : long fût lisse un peu renflé, couronne plate de branches
    qui montent en candélabre, quelques touffes plates au bout des branches."""
    clair, arbre = [], []
    trunk_h = H * 0.7
    y_top = y_ground - trunk_h
    wb, wm, wt = H * 0.17 * scale_w, H * 0.168 * scale_w, H * 0.135 * scale_w
    left, right = column(cx, y_ground, y_top, wb, wm, wt, bulge=0.35, lean=lean)
    arbre.append(poly(left, right))
    if light:
        clair.append(light_band(left, right, 0.3))
    tx = cx + lean
    crown_top = y_ground - H
    spread = H * 0.3 * scale_w
    # cinq branches maîtresses, épaisses, qui montent en candélabre ; chacune se
    # divise une fois, et chaque bout porte une touffe plate
    tips = []
    for f in (-1.0, -0.5, 0.0, 0.5, 1.0):
        f2 = f + rng.uniform(-0.08, 0.08)
        x0 = tx + f2 * wt * 0.3
        xm = tx + f2 * spread * 0.55
        ym = y_top - H * (0.1 - 0.03 * abs(f2))
        pts = bezier((x0, y_top + 4), (x0 + (xm - x0) * 0.2, y_top - H * 0.03), (xm - (xm - x0) * 0.3, ym + H * 0.03), (xm, ym), 20)
        w0 = wt * (0.42 if abs(f2) < 0.3 else 0.36)
        arbre.append(taper_poly(pts, w0, w0 * 0.55))
        for side in (-1, 1):
            x1 = xm + (side * 0.45 + f2 * 0.55) * spread * rng.uniform(0.5, 0.75)
            y1 = crown_top + H * (0.06 + 0.03 * abs(f2) + rng.uniform(-0.01, 0.01))
            sp = bezier((xm, ym + 1), (xm + (x1 - xm) * 0.2, ym - (ym - y1) * 0.5), (x1, y1 + (ym - y1) * 0.35), (x1, y1), 16)
            arbre.append(taper_poly(sp, w0 * 0.55, w0 * 0.22, round_tip=True))
            tips.append((x1, y1))
    # touffes : des plaques larges, plates dessus, qui se touchent presque
    back, front = [], []
    for x, y in tips:
        for _ in range(3):
            rx = H * rng.uniform(0.045, 0.07) * scale_w
            ry = rx * rng.uniform(0.3, 0.38)
            front.append(ellipse(x + rng.uniform(-1, 1) * rx * 0.6, y - ry * 0.3 + rng.uniform(-1, 1) * ry * 0.4, rx, ry))
        back.append(ellipse(x + rng.uniform(-1, 1) * H * 0.02, y - H * 0.022, H * 0.08 * scale_w, H * 0.026))
    return {"fond": back if light else [], "arbre": arbre + front, "clair": clair}


def allee(x0, y_ground, S, H, rng):
    """L'Allée des baobabs : un grand baobab devant, d'autres plus petits derrière lui,
    et un soleil bas."""
    layers = {"astre": [], "fond": [], "arbre": [], "clair": []}
    sun_r = min(S * 0.2, H * 0.22)                 # au-dessus du sol, même en format large
    layers["astre"].append(ellipse(x0 + S * 0.69, y_ground - H * 0.4, sun_r, sun_r))
    # derrière : un baobab de chaque côté, et un petit qui se découpe sur le soleil
    # (une couronne s'étend à environ 0,5 × hauteur × scale_w de part et d'autre du tronc)
    for u, h in ((0.17, 0.46), (0.82, 0.5), (0.69, 0.3)):
        d = grandidieri(x0 + u * S, y_ground, H * h, rng, scale_w=0.75, light=False)
        layers["arbre"] += d["arbre"]
        left, right = column(x0 + u * S, y_ground, y_ground - H * h * 0.7, *(H * h * 0.75 * f for f in (0.17, 0.168, 0.135)), bulge=0.35)
        layers["clair"].append(light_band(left, right, 0.24))
    d = grandidieri(x0 + S * 0.47, y_ground, H, rng)
    for k in d:
        layers[k] += d[k]
    # le sol : une bande basse, dans la largeur du titre
    a, b = x0, x0 + S
    layers["arbre"].append(f"M{a:.2f} {y_ground + 0.5:.2f} L{b:.2f} {y_ground + 0.5:.2f} "
                           f"L{b:.2f} {y_ground - H * 0.012:.2f} Q{x0 + S * 0.5:.2f} {y_ground - H * 0.03:.2f} "
                           f"{a:.2f} {y_ground - H * 0.012:.2f}Z")
    return layers


def single(x0, y_ground, S, H, rng):
    """Un baobab de Grandidier seul, sur une butte basse."""
    d = grandidieri(x0 + S / 2, y_ground, H, rng)
    mound = (f"M{x0 + S * 0.1:.2f} {y_ground + 0.5:.2f} Q{x0 + S * 0.5:.2f} {y_ground - H * 0.035:.2f} "
             f"{x0 + S * 0.9:.2f} {y_ground + 0.5:.2f}Z")
    return {"astre": [], "fond": d["fond"], "arbre": d["arbre"] + [mound], "clair": d["clair"]}


def digitata(x0, y_ground, S, H, rng):
    """Baobab africain : fût massif en bouteille, branches nues et tordues qui se
    divisent comme des racines retournées."""
    clair, arbre = [], []
    cx = x0 + S / 2
    trunk_h = H * 0.5
    y_top = y_ground - trunk_h
    wb, wm, wt = S * 0.3, S * 0.33, S * 0.2
    left, right = column(cx, y_ground, y_top, wb, wm, wt, bulge=0.4)
    arbre.append(poly(left, right))
    clair.append(light_band(left, right, 0.28))

    def grow(x, y, ang, length, w, depth):
        """ang en radians depuis la verticale (négatif à gauche)."""
        bend = rng.uniform(-0.35, 0.35)
        x1 = x + math.sin(ang) * length
        y1 = y - math.cos(ang) * length
        mx = x + math.sin(ang + bend) * length * 0.5
        my = y - math.cos(ang + bend) * length * 0.5
        pts = bezier((x, y), (mx, my), (mx + (x1 - mx) * 0.5, my + (y1 - my) * 0.5), (x1, y1), 14)
        arbre.append(taper_poly(pts, w, w * 0.62, round_tip=depth == 0))
        if depth == 0 or y1 < y_ground - H * 1.0:
            return
        k = 2 if depth > 2 else rng.choice((2, 3))
        for i in range(k):
            da = (i - (k - 1) / 2) * rng.uniform(0.45, 0.7) + rng.uniform(-0.12, 0.12)
            grow(x1, y1, ang * 0.75 + da, length * rng.uniform(0.62, 0.75), w * 0.6, depth - 1)

    for f in (-1.0, -0.5, 0.0, 0.5, 1.0):
        x = cx + f * wt * 0.38
        grow(x, y_top + 3, f * 0.8, H * 0.22, wt * 0.38, 3)
    mound = (f"M{x0:.2f} {y_ground + 0.5:.2f} Q{cx:.2f} {y_ground - H * 0.04:.2f} {x0 + S:.2f} {y_ground + 0.5:.2f}Z")
    arbre.append(mound)
    return {"astre": [], "fond": [], "arbre": arbre, "clair": clair}


VARIANTS = {"grandidieri": single, "allee": allee, "digitata": digitata}
