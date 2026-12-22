"""Le banian de la première, d'après photos (variante d) : un seul tronc fait de fûts
soudés et cannelés, qui s'évasent au pied en racines étalées ; de grandes branches
presque horizontales ; des racines aériennes fines qui en descendent, seules ou en
rideau ; une couronne large et irrégulière, faite de touffes sur deux plans.

Le dessin est décrit dans un repère normalisé : u de 0 à 1 sur la largeur de
l'arbre, v de 0 (haut de la couronne) à 1 (le sol).  draw() le pose dans la page
et renvoie des calques (rôle, tracés) : « fond » pour les touffes du second plan,
« arbre » pour tout le reste, « sillon » pour les cannelures du tronc.
"""
import math

from arbres import bezier
from banyan import taper_poly

# touffes : (u, v, rayon), le rayon en part de la largeur de l'arbre.  Trois strates
# plus larges que hautes, des trouées entre elles où l'on voit les branches.
FRONT = [(0.36, 0.2, 0.11), (0.55, 0.17, 0.12), (0.73, 0.22, 0.1),
         (0.13, 0.33, 0.1), (0.3, 0.345, 0.075), (0.5, 0.32, 0.07), (0.68, 0.36, 0.08), (0.88, 0.33, 0.1),
         (0.02, 0.5, 0.075), (0.16, 0.5, 0.07), (0.84, 0.52, 0.075), (0.98, 0.49, 0.07),
         (0.07, 0.585, 0.045), (0.93, 0.59, 0.045), (0.1, 0.42, 0.06), (0.78, 0.47, 0.06)]
BACK = [(0.45, 0.13, 0.11), (0.64, 0.14, 0.1), (0.25, 0.25, 0.11), (0.8, 0.26, 0.1), (0.05, 0.4, 0.085),
        (0.95, 0.41, 0.085), (0.4, 0.27, 0.09), (0.6, 0.27, 0.09), (0.28, 0.45, 0.06), (0.72, 0.47, 0.06)]


def disc(x, y, r):
    return f"M{x - r:.2f} {y:.2f} A{r:.2f} {r:.2f} 0 1 0 {x + r:.2f} {y:.2f} A{r:.2f} {r:.2f} 0 1 0 {x - r:.2f} {y:.2f}Z"


def blob(x, y, rx, ry):
    return (f"M{x - rx:.2f} {y:.2f} A{rx:.2f} {ry:.2f} 0 1 0 {x + rx:.2f} {y:.2f} "
            f"A{rx:.2f} {ry:.2f} 0 1 0 {x - rx:.2f} {y:.2f}Z")


def clump(P, S, u, v, r, rng):
    """Une touffe : un cœur un peu aplati et une couronne de bosses de tailles
    inégales, plus grosses au-dessus, plus petites et plus serrées en dessous."""
    cx, cy = P(u, v)
    R = r * S
    out = [blob(cx, cy, R * 0.95, R * 0.6)]
    n = rng.randint(8, 11)
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.35, 0.35)) / n
        below = math.sin(a) > 0.3                    # y vers le bas : sin > 0, sous la touffe
        rb = R * (rng.uniform(0.22, 0.32) if below else rng.uniform(0.3, 0.48))
        d = R * (0.66 if below else 0.6)
        out.append(blob(cx + math.cos(a) * d * 1.3, cy + math.sin(a) * d * 0.7, rb * 1.15, rb * 0.85))
    return out


def draw(x0, y_ground, S, H, rng, k=1.0):
    """Arbre de largeur S et de hauteur H (points), posé sur y_ground à partir de x0."""
    def P(u, v):
        return (x0 + u * S, y_ground - (1 - v) * H)

    def stroke(pts_uv, w0, w1, n=28, tip=False, wmod=None):
        pts = bezier(*[P(*p) for p in pts_uv], n)
        return taper_poly(pts, w0 * S, w1 * S, round_tip=tip, wmod=wmod)

    tree, grooves, hang = [], [], []
    prev_ub = prev_um = None
    # ---- tronc : neuf fûts soudés, écartés au pied, serrés au milieu, ouverts à la fourche
    n = 9
    base_l, base_r = 0.35, 0.65
    for i in range(n):
        t = i / (n - 1)
        ub = base_l + (base_r - base_l) * t + rng.uniform(-0.01, 0.01)
        um = 0.435 + 0.13 * t + rng.uniform(-0.004, 0.004)
        ut = 0.45 + 0.1 * t
        w = rng.uniform(0.038, 0.052)
        tree.append(stroke([(ub, 0.975), (um + (ub - um) * 0.55, 0.945), (um, 0.86), (ut, 0.6)], w * 1.15, w * 0.45, tip=True))
        if prev_ub is not None:                    # cannelure entre deux fûts
            uc = (ub + prev_ub) / 2
            umc = (um + prev_um) / 2
            grooves.append(stroke([(uc, 0.975), (uc + (umc - uc) * 0.25, 0.91), (umc, 0.8), (umc + (ut - umc) * 0.4, 0.69)],
                                  0.008, 0.002, n=20))
        prev_ub, prev_um = ub, um
    # masse pleine du tronc, sous les fûts (pas de jour entre eux)
    tree.append(stroke([(0.46, 0.95), (0.462, 0.85), (0.47, 0.74), (0.482, 0.66)], 0.09, 0.055))
    tree.append(stroke([(0.54, 0.95), (0.538, 0.85), (0.53, 0.74), (0.518, 0.66)], 0.09, 0.055))
    # pied évasé : les fûts s'écartent en contreforts, bord inférieur net sur le sol
    def pt(u, v):
        x, y = P(u, v)
        return f"{x:.2f} {y:.2f}"
    tree.append(f"M{pt(0.25, 1.0)} C{pt(0.36, 0.995)} {pt(0.42, 0.965)} {pt(0.425, 0.86)} L{pt(0.575, 0.86)} "
                f"C{pt(0.58, 0.965)} {pt(0.64, 0.995)} {pt(0.75, 1.0)} Z")
    # ---- racines étalées au pied, couchées sur le sol
    for up, ue, w, hump in ((0.41, 0.12, 0.04, 0.022), (0.42, 0.22, 0.045, 0.03), (0.43, 0.29, 0.03, 0.012),
                            (0.4, 0.04, 0.026, 0.01), (0.59, 0.88, 0.04, 0.022), (0.58, 0.78, 0.045, 0.028),
                            (0.57, 0.71, 0.03, 0.012), (0.6, 0.96, 0.026, 0.01)):
        tree.append(stroke([(up, 0.965), (up + (ue - up) * 0.3, 0.985 - hump), (ue - (ue - up) * 0.3, 0.998 - hump * 0.3),
                            (ue, 1.0)], w, 0.003, tip=True))
    # ---- grandes branches
    limbs = {
        "bas-g": ([(0.46, 0.6), (0.34, 0.585), (0.2, 0.63), (0.03, 0.55)], 0.085, 0.022),
        "haut-g": ([(0.45, 0.56), (0.38, 0.47), (0.24, 0.5), (0.1, 0.42)], 0.042, 0.011),
        "g": ([(0.46, 0.62), (0.4, 0.46), (0.28, 0.38), (0.15, 0.32)], 0.07, 0.016),
        "c": ([(0.5, 0.64), (0.51, 0.45), (0.48, 0.3), (0.52, 0.17)], 0.085, 0.02),
        "d": ([(0.54, 0.62), (0.62, 0.47), (0.74, 0.38), (0.86, 0.33)], 0.07, 0.016),
        "bas-d": ([(0.53, 0.66), (0.66, 0.615), (0.8, 0.67), (0.97, 0.56)], 0.08, 0.02),
    }
    limb_pts = {}
    for name, (cp, w0, w1) in limbs.items():
        tree.append(stroke(cp, w0, w1, n=36, tip=True))
        limb_pts[name] = bezier(*[P(*p) for p in cp], 60)
    # rameaux qui montent des grandes branches vers les touffes
    for name, f, du, dv in (("g", 0.45, -0.12, -0.12), ("g", 0.7, 0.04, -0.12), ("d", 0.45, 0.12, -0.12),
                            ("d", 0.7, -0.03, -0.13), ("c", 0.55, -0.12, -0.14), ("c", 0.6, 0.13, -0.15),
                            ("bas-g", 0.62, -0.03, -0.13), ("bas-d", 0.62, 0.03, -0.13)):
        pts = limb_pts[name]
        x, y = pts[int(f * (len(pts) - 1))]
        u, v = (x - x0) / S, 1 - (y_ground - y) / H
        tree.append(stroke([(u, v), (u + du * 0.3, v + dv * 0.5), (u + du * 0.8, v + dv * 0.9), (u + du, v + dv)],
                           0.02, 0.006, n=18, tip=True))
    # ---- racines aériennes : fines, en rideau sous les branches basses, certaines jusqu'au sol
    thin = max(0.8, 0.0028 * S)                      # 0,8 pt au moins à l'impression

    def root(x, y, length, w, ground=False):
        m = 24
        drift = rng.uniform(-1.0, 1.0) * k
        pts = [(x + drift * (j / m) ** 2, y + length * j / m) for j in range(m + 1)]
        return taper_poly(pts, w, w * (1.25 if ground else 0.55), round_tip=not ground)

    groups = (("bas-g", 0.11, 3), ("bas-g", 0.17, 4), ("bas-g", 0.21, 2), ("bas-g", 0.31, 3), ("bas-g", 0.36, 2),
              ("bas-d", 0.63, 2), ("bas-d", 0.69, 3), ("bas-d", 0.81, 4), ("bas-d", 0.86, 2), ("bas-d", 0.91, 3),
              ("g", 0.34, 2), ("d", 0.67, 2))
    for name, u0, count in groups:
        pts = limb_pts[name]
        for j in range(count):
            u = u0 + (j - (count - 1) / 2) * rng.uniform(0.006, 0.011)
            x = x0 + u * S
            i = min(range(len(pts)), key=lambda q: abs(pts[q][0] - x))
            y = pts[i][1]
            to_ground = rng.random() < 0.4
            L = (y_ground - y) if to_ground else (y_ground - y) * rng.choice((0.3, 0.5, 0.65, 0.8)) * rng.uniform(0.9, 1.1)
            hang.append(root(x, y - 1, L, thin * rng.uniform(1.3, 2.0), to_ground))
    for u, v, count in ((0.08, 0.5, 3), (0.15, 0.58, 2), (0.88, 0.61, 3), (0.93, 0.52, 2)):   # sous les touffes basses
        for j in range(count):
            x, y = P(u + (j - (count - 1) / 2) * 0.009, v)
            L = (y_ground - y) * rng.choice((0.45, 0.6, 0.75, 1.0))
            hang.append(root(x, y, L, thin * rng.uniform(1.0, 1.4), L >= (y_ground - y) - 0.5))
    # racines plus anciennes, devenues piliers : de largeurs inégales, un peu tordues,
    # les plus proches du tronc s'y soudent presque
    for name, u, wf in (("bas-g", 0.13, 4.5), ("bas-g", 0.24, 7.5), ("bas-g", 0.335, 6.0),
                        ("bas-d", 0.665, 6.5), ("bas-d", 0.77, 8.0), ("bas-d", 0.885, 5.0)):
        pts = limb_pts[name]
        x = x0 + u * S
        i = min(range(len(pts)), key=lambda q: abs(pts[q][0] - x))
        y = pts[i][1]
        m = 30
        sway = rng.uniform(1.5, 3) * k * rng.choice((-1, 1))
        col = [(x + sway * math.sin(math.pi * j / m) + 0.8 * k * math.sin(9 * j / m + u * 20), y - 1 + (y_ground - y + 1) * j / m)
               for j in range(m + 1)]
        tree.append(taper_poly(col, thin * wf * 0.8, thin * wf,
                               wmod=lambda q, m=m: 1 + 0.9 * max(0.0, (q / m - 0.88) / 0.12) ** 2 + 0.5 * max(0.0, 1 - q / (0.1 * m)) ** 2))
    # ---- couronne
    back, front = [], []
    for u, v, r in BACK:
        back += clump(P, S, u, v, r * rng.uniform(0.88, 1.12), rng)
    for u, v, r in FRONT:
        front += clump(P, S, u - (0.025 if v < 0.2 else 0), v, r * rng.uniform(0.82, 1.14), rng)
    return [("fond", back), ("arbre", hang + tree + front), ("sillon", grooves)]
