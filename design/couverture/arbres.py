"""Les trois arbres proposés pour la première de couverture 2027.  Tous gardent la
couronne en aplat bordée de feuilles (crown.py) ; seul change ce qui se voit sous
la couronne, dessiné dans la couleur de la couronne.

  a  banian : un tronc central, deux grandes branches presque horizontales, et des
     racines aériennes qui en descendent ; celles qui touchent le sol sont devenues
     des piliers (posés sur les trois I du titre).
  b  arbre à tronc unique : un fût, des branches naturelles qui s'ouvrent sous la
     couronne, pas de racines aériennes.
  c  banian qui avance : le tronc d'origine à gauche, une longue branche vers la
     droite, et sous elle des racines à tous les âges, de la plus ancienne (un pilier
     épais) à la plus jeune (une racine qui pend encore).

Mesures en points, y vers le bas ; le hasard vient de la graine de la couronne.
"""
import math

from banyan import taper_poly


def bezier(p0, p1, p2, p3, n=24):
    out = []
    for j in range(n + 1):
        t = j / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def flare(n, base, top=1.0, at_base=0.12, at_top=0.0, top_gain=0.0):
    """Multiplicateur de largeur d'un fût dessiné du sol (i = 0) vers le haut :
    empattement au pied (base ×), raccord élargi au sommet (1 + top_gain)."""
    def w(i):
        t = i / n
        m = 1.0
        if t < at_base:
            m *= 1 + (base - 1) * (1 - t / at_base) ** 2
        if at_top and t > 1 - at_top:
            m *= 1 + top_gain * ((t - (1 - at_top)) / at_top) ** 2
        return m
    return w


def column(x, y_ground, y_top, w, rng, k, base=1.7, sway=2.0, top_gain=0.5):
    """Pilier : une racine aérienne qui a touché le sol et s'est épaissie."""
    n = 40
    dx = rng.uniform(-1, 1) * sway * k
    pts = []
    for j in range(n + 1):
        t = j / n
        pts.append((x + dx * math.sin(math.pi * t) + 0.6 * k * math.sin(7 * t + x), y_ground - (y_ground - y_top) * t))
    return taper_poly(pts, w, w * 0.78, wmod=flare(n, base, at_base=0.1, at_top=0.18, top_gain=top_gain))


def hanging(x, y_top, length, w, rng, k):
    """Racine aérienne qui pend encore : fine, effilée, un peu ondulée."""
    n = 30
    drift = rng.uniform(-1, 1) * 3.0 * k
    pts = [(x + drift * (j / n) ** 1.5 + 0.8 * k * math.sin(5 * j / n + x), y_top + length * j / n) for j in range(n + 1)]
    return taper_poly(pts, w, w * 0.4, round_tip=True,
                      wmod=lambda i: 1 + 0.8 * max(0.0, 1 - i / (0.15 * n)) ** 2)


def limb_path(x0, y0, x1, y1, lift, droop=0.0):
    """Branche qui part de (x0, y0) vers le haut et l'extérieur, file presque à
    l'horizontale, puis remonte dans la couronne en (x1, y1)."""
    dx = x1 - x0
    return bezier((x0, y0), (x0 + dx * 0.18, y0 - lift), (x0 + dx * 0.62, y0 - lift * 0.85 + droop), (x1, y1), 40)


def at_x(pts, x):
    """Point de la polyligne le plus proche de l'abscisse x, et son rang."""
    i = min(range(len(pts)), key=lambda j: abs(pts[j][0] - x))
    return i, pts[i]


def variant_a(c, g, rng):
    """Banian : tronc central, deux grandes branches, racines aériennes et piliers."""
    S, k = g["xr"] - g["xl"], g["k"]
    cx, gy, yb = g["cx"], g["gy"], g["yb"]
    D = gy - yb
    Wt = 0.072 * S
    polys = []
    fy = yb + 0.42 * D                                       # la fourche, bien sous la couronne
    n = 40
    trunk = [(cx + 1.5 * k * math.sin(3 * j / n), gy - (gy - fy - 2) * j / n) for j in range(n + 1)]
    polys.append(taper_poly(trunk, Wt, Wt * 0.8, wmod=flare(n, 1.9, at_base=0.16)))
    # couronne : un fût qui monte, deux branches obliques, deux grandes branches basses
    inside = lambda x: c.bottom(x) - 0.35 * (c.bottom(x) - c.top(x))    # noqa: E731
    polys.append(taper_poly(bezier((cx, fy + 2), (cx, fy - 0.3 * D), (cx + 3 * k, yb - 0.1 * D), (cx + 4 * k, inside(cx)), 20),
                            Wt * 0.62, Wt * 0.3))
    for s in (-1, 1):
        xe = cx + s * 0.22 * S
        polys.append(taper_poly(bezier((cx + s * Wt * 0.2, fy), (cx + s * 0.05 * S, fy - 0.25 * D),
                                       (xe - s * 0.06 * S, c.bottom(xe) + 0.1 * D), (xe, inside(xe)), 24),
                                Wt * 0.45, Wt * 0.2))
    limbs = {}
    for s in (-1, 1):
        xe = cx + s * 0.47 * S
        ye = c.bottom(xe) - 0.3 * (c.bottom(xe) - c.top(xe))
        pts = limb_path(cx + s * Wt * 0.3, fy + 0.05 * D, xe, ye, 0.36 * D, droop=0.1 * D)
        limbs[s] = pts
        polys.append(taper_poly(pts, Wt * 0.5, Wt * 0.14, wmod=lambda i: 1 + 0.25 * max(0, 1 - i / 6)))
    # piliers sur les trois I : la racine qui a touché le sol
    for x in g["pillars"]:
        s = -1 if x < cx else 1
        i, (px, py) = at_x(limbs[s], x)
        if abs(px - cx) < Wt * 1.5:
            continue
        polys.append(column(px, gy, py, Wt * 0.5, rng, k, sway=4.0))
    # racines qui pendent encore, par petites grappes, sous les branches
    for s in (-1, 1):
        pts = limbs[s]
        for f in (0.30, 0.55, 0.8):
            i = int(f * (len(pts) - 1))
            x0, y0 = pts[i]
            if any(abs(x0 - x) < 0.05 * S for x in g["pillars"]):
                continue
            room = gy - y0
            for m in range(2):
                x = x0 + (m - 0.5) * rng.uniform(7, 10) * k
                L = room * (rng.uniform(0.5, 0.75) if m == 0 else rng.uniform(0.25, 0.4))
                polys.append(hanging(x, y0 - 2, L, Wt * rng.uniform(0.21, 0.25), rng, k))
    return polys


def variant_b(c, g, rng):
    """Arbre à tronc unique : un fût, puis des branches naturelles qui s'ouvrent."""
    S, k = g["xr"] - g["xl"], g["k"]
    cx, gy, yb = g["cx"], g["gy"], g["yb"]
    D = gy - yb
    Wt = 0.095 * S
    n = 40
    fy = yb + 0.45 * D
    top = c.bottom(cx) - 6 * k                              # le fût monte jusque dans la couronne
    trunk = [(cx + 2 * k * math.sin(2.5 * j / n), gy - (gy - top) * j / n) for j in range(n + 1)]
    polys = [taper_poly(trunk, Wt, Wt * 0.6, wmod=flare(n, 1.7, at_base=0.12))]

    def inside(x, d=0.4):
        return c.bottom(x) - d * (c.bottom(x) - c.top(x))

    # cinq branches maîtresses, d'angles et de longueurs inégaux ; chacune porte un ou
    # deux rameaux, jamais symétriques
    spec = [(-0.40, 0.42, 0.40), (-0.18, 0.30, 0.5), (0.03, 0.55, 0.55), (0.22, 0.36, 0.45), (0.44, 0.40, 0.36)]
    for fx, w, dd in spec:
        xe = cx + fx * S
        x0 = cx + fx / abs(fx or 1) * Wt * 0.22 * min(1, abs(fx) * 4)
        y0 = fy + 2 - abs(fx) * 0.5 * D * (1 if fx < 0 else 0.6)    # départs étagés le long du fût
        lift = (0.5 - abs(fx)) * 0.9 * D + 0.15 * D
        pts = bezier((x0, y0), (x0 + (xe - x0) * 0.15, y0 - lift * 0.6),
                     (xe - (xe - x0) * 0.25, c.bottom(xe) + 0.05 * D), (xe, inside(xe, dd)), 30)
        polys.append(taper_poly(pts, Wt * w, Wt * w * 0.3))
        # un rameau qui part vers l'extérieur aux deux tiers de la branche
        i = int(0.55 * len(pts))
        bx, by = pts[i]
        side = 1 if fx >= 0 else -1
        x2 = bx + side * rng.uniform(0.06, 0.1) * S
        polys.append(taper_poly(bezier((bx, by), (bx + side * 0.02 * S, by - 0.05 * D),
                                       (x2, c.bottom(x2) + 0.04 * D), (x2, inside(x2, 0.3)), 16),
                                Wt * w * 0.45, Wt * w * 0.15))
    return polys


def variant_c(c, g, rng):
    """Banian qui avance : tronc d'origine à gauche, une branche vers la droite, et
    sous elle des racines de plus en plus jeunes."""
    S, k = g["xr"] - g["xl"], g["k"]
    gy, yb, xl = g["gy"], g["yb"], g["xl"]
    D = gy - yb
    Wt = 0.075 * S
    n = 40
    tx = xl + 0.17 * S                                     # le tronc d'origine
    fy = yb + 0.32 * D
    trunk = [(tx + 1.5 * k * math.sin(3 * j / n), gy - (gy - fy - 2) * j / n) for j in range(n + 1)]
    polys = [taper_poly(trunk, Wt, Wt * 0.8, wmod=flare(n, 1.9, at_base=0.16))]

    def inside(x, d=0.35):
        return c.bottom(x) - d * (c.bottom(x) - c.top(x))

    # vers la gauche, une branche courte ; dans la couronne, deux branches obliques
    xe = xl + 0.02 * S
    polys.append(taper_poly(limb_path(tx - Wt * 0.3, fy + 0.04 * D, xe, inside(xe), 0.3 * D), Wt * 0.45, Wt * 0.14))
    for xe, w in ((tx + 0.03 * S, 0.6), (tx + 0.16 * S, 0.42)):
        polys.append(taper_poly(bezier((tx, fy + 2), (tx, fy - 0.3 * D), (xe, c.bottom(xe) + 0.1 * D), (xe, inside(xe)), 20),
                                Wt * w, Wt * w * 0.4))
    # la grande branche vers la droite, longue et presque horizontale
    xe = g["xr"] - 0.02 * S
    limb = limb_path(tx + Wt * 0.3, fy + 0.06 * D, xe, inside(xe, 0.3), 0.3 * D, droop=0.16 * D)
    polys.append(taper_poly(limb, Wt * 0.58, Wt * 0.14, wmod=lambda i: 1 + 0.25 * max(0, 1 - i / 6)))
    # des racines de plus en plus jeunes vers la droite : piliers épais, pilier fin,
    # racine qui vient de toucher le sol, racines qui pendent
    ages = [(0.36, "pilier", 0.7), (0.5, "pilier", 0.52), (0.63, "pilier", 0.36), (0.75, "pilier", 0.22),
            (0.85, "pend", 0.75), (0.94, "pend", 0.45)]
    for f, kind, a in ages:
        x = xl + f * S
        i, (px, py) = at_x(limb, x)
        if kind == "pilier":
            polys.append(column(px, gy, py, Wt * a, rng, k, base=1.4 + a, top_gain=0.6))
        else:
            polys.append(hanging(px, py - 2, (gy - py) * a, Wt * 0.2, rng, k))
            if a > 0.6:
                polys.append(hanging(px + 8 * k, py - 2, (gy - py) * a * 0.5, Wt * 0.15, rng, k))
    # quelques fines racines pendantes du côté du tronc, pour dire « banian »
    for f, a in ((0.27, 0.45),):
        x = xl + f * S
        y0 = c.bottom(x) - 1 if f < 0.1 else at_x(limb, x)[1][1]
        polys.append(hanging(x, y0 - 2, (gy - y0) * a, Wt * 0.16, rng, k))
    return polys


VARIANTS = {"a": variant_a, "b": variant_b, "c": variant_c}
