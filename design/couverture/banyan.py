"""Outils de dessin du banian de la couverture 2027 : bruit lisse, branche effilée,
feuille.  Mesures en points, y vers le bas.  Le hasard est initialisé avec
l'empreinte du bloc de genèse : même entrée, même arbre.
"""
import math

GENESIS = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"


def smooth_noise(rng, n=6, fmin=0.004, fmax=0.03):
    """Somme de quelques sinus : un bruit 1D lisse et déterministe, dans [-1, 1]."""
    comps = [(rng.uniform(fmin, fmax), rng.uniform(0, 6.283), rng.uniform(0.3, 1.0)) for _ in range(n)]
    tot = sum(a for _, _, a in comps)
    return lambda x: sum(a * math.sin(f * x + p) for f, p, a in comps) / tot


def taper_poly(points, w0, w1, round_tip=False, wmod=None):
    """Contour autour d'une polyligne, de largeur w0 au début à w1 à la fin.
    wmod(i) multiplie la largeur au point i (nœuds d'une branche)."""
    n = len(points)
    L, R = [], []
    for i, (x, y) in enumerate(points):
        if i == 0:
            dx, dy = points[1][0] - x, points[1][1] - y
        elif i == n - 1:
            dx, dy = x - points[i - 1][0], y - points[i - 1][1]
        else:
            dx, dy = points[i + 1][0] - points[i - 1][0], points[i + 1][1] - points[i - 1][1]
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2 * (wmod(i) if wmod else 1.0)
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
    d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in L)
    if round_tip:
        r = max(w1 / 2, 0.15)
        d += f" A{r:.2f} {r:.2f} 0 0 1 {R[-1][0]:.2f} {R[-1][1]:.2f}"
    d += " L" + " L".join(f"{x:.2f} {y:.2f}" for x, y in R[::-1]) + "Z"
    return d


def leaf_path(x, y, length, angle, aspect=0.56):
    """Feuille de banian : ovale large, base arrondie, pointe courte."""
    a = length / 2
    b = a * aspect
    ca, sa = math.cos(angle), math.sin(angle)

    def T(u, v):
        return (x + u * ca - v * sa, y + u * sa + v * ca)

    tip, base = T(a, 0), T(-a, 0)
    c1, c2 = T(-a * 0.95, -b * 1.25), T(a * 0.35, -b * 1.15)
    c3, c4 = T(a * 0.35, b * 1.15), T(-a * 0.95, b * 1.25)

    def f(p):
        return f"{p[0]:.2f} {p[1]:.2f}"

    return f"M{f(base)}C{f(c1)} {f(c2)} {f(tip)}C{f(c3)} {f(c4)} {f(base)}Z"
