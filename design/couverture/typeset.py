"""Composition de texte en contours (HarfBuzz) : la couverture ne dépend d'aucune
police installée, et le PDF ne contient que des tracés."""
import uharfbuzz as hb
from PIL import Image, ImageDraw


class _Pen:
    def __init__(self, s, ox, oy):
        self.s, self.ox, self.oy = s, ox, oy
        self.d, self.polys, self.cur = [], [], []
        self.last = (0, 0)

    def _p(self, x, y):
        return (self.ox + x * self.s, self.oy - y * self.s)

    def moveTo(self, p):
        if self.cur:
            self.polys.append(self.cur)
        x, y = self._p(*p)
        self.d.append(f"M{x:.2f} {y:.2f}")
        self.cur, self.last = [(x, y)], p

    def lineTo(self, p):
        x, y = self._p(*p)
        self.d.append(f"L{x:.2f} {y:.2f}")
        self.cur.append((x, y))
        self.last = p

    def qCurveTo(self, *pts):
        pts = list(pts)
        while len(pts) > 2:
            c = pts.pop(0)
            self._quad(c, ((c[0] + pts[0][0]) / 2, (c[1] + pts[0][1]) / 2))
        self._quad(pts[0], pts[1])

    def _quad(self, c, e):
        s = self.last
        X, Y = self._p(*c)
        EX, EY = self._p(*e)
        self.d.append(f"Q{X:.2f} {Y:.2f} {EX:.2f} {EY:.2f}")
        for i in range(1, 9):
            t = i / 8
            self.cur.append(self._p((1 - t) ** 2 * s[0] + 2 * (1 - t) * t * c[0] + t * t * e[0],
                                    (1 - t) ** 2 * s[1] + 2 * (1 - t) * t * c[1] + t * t * e[1]))
        self.last = e

    def curveTo(self, c1, c2, e):
        s = self.last
        A, B, E = self._p(*c1), self._p(*c2), self._p(*e)
        self.d.append(f"C{A[0]:.2f} {A[1]:.2f} {B[0]:.2f} {B[1]:.2f} {E[0]:.2f} {E[1]:.2f}")
        for i in range(1, 11):
            t = i / 10
            self.cur.append(self._p(
                (1 - t) ** 3 * s[0] + 3 * (1 - t) ** 2 * t * c1[0] + 3 * (1 - t) * t * t * c2[0] + t ** 3 * e[0],
                (1 - t) ** 3 * s[1] + 3 * (1 - t) ** 2 * t * c1[1] + 3 * (1 - t) * t * t * c2[1] + t ** 3 * e[1]))
        self.last = e

    def closePath(self):
        self.d.append("Z")
        if self.cur:
            self.polys.append(self.cur)
            self.cur = []

    endPath = closePath


class Face:
    def __init__(self, path, **variations):
        self.face = hb.Face(hb.Blob.from_file_path(str(path)))
        self.font = hb.Font(self.face)
        self.font.set_variations(variations)
        self.upem = self.face.upem

    def _shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {"kern": True, "liga": True})
        return buf

    def width(self, text, size, tracking=0.0):
        buf = self._shape(text)
        n = len(buf.glyph_infos)
        return sum(p.x_advance for p in buf.glyph_positions) * size / self.upem + tracking * size * max(n - 1, 0)

    def glyphs(self, text, size, x, y, tracking=0.0):
        """Liste de (caractère, x, avance, chemin svg, polygones), ligne de base en (x, y)."""
        buf = self._shape(text)
        s = size / self.upem
        out, cx = [], x
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            pen = _Pen(s, cx + pos.x_offset * s, y - pos.y_offset * s)
            self.font.draw_glyph_with_pen(info.codepoint, pen)
            if pen.cur:
                pen.polys.append(pen.cur)
            adv = pos.x_advance * s
            out.append((text[info.cluster], cx, adv, " ".join(pen.d), pen.polys))
            cx += adv + tracking * size
        return out

    def path(self, text, size, x, y, tracking=0.0):
        return " ".join(g[3] for g in self.glyphs(text, size, x, y, tracking))

    def cap_height(self, size):
        ext = self.font.get_glyph_extents(self.font.get_nominal_glyph(ord("H")))
        return ext.y_bearing * size / self.upem

    def x_height(self, size):
        ext = self.font.get_glyph_extents(self.font.get_nominal_glyph(ord("x")))
        return ext.y_bearing * size / self.upem


class Profile:
    """Haut de l'encre d'une ligne de texte, colonne par colonne (pas de 1/scale pt)."""

    def __init__(self, polys, scale=8):
        xs = [p[0] for poly in polys for p in poly]
        ys = [p[1] for poly in polys for p in poly]
        self.x0, self.scale = min(xs) - 1, scale
        y0 = min(ys) - 1
        W = int((max(xs) + 1 - self.x0) * scale) + 1
        H = int((max(ys) + 1 - y0) * scale) + 1
        im = Image.new("1", (W, H), 0)
        dr = ImageDraw.Draw(im)
        for poly in polys:
            if len(poly) > 2:
                dr.polygon([((px - self.x0) * scale, (py - y0) * scale) for px, py in poly], fill=1)
        px = im.load()
        self.top = []
        for i in range(W):
            t = None
            for j in range(H):
                if px[i, j]:
                    t = y0 + j / scale
                    break
            self.top.append(t)
        self.x1 = self.x0 + W / scale
        self.min = min(t for t in self.top if t is not None)

    def at(self, x):
        i = int((x - self.x0) * self.scale)
        if 0 <= i < len(self.top):
            return self.top[i]
        return None


def wrap_runs(words, width, measure, space):
    """Coupe une suite de mots en lignes de largeur max `width` (composition au fer
    à gauche).  measure(mot) -> largeur ; l'espace insécable reste dans le mot."""
    lines, cur, cur_w = [], [], 0.0
    for w in words:
        ww = measure(w)
        sp = space if cur else 0.0
        if cur and cur_w + sp + ww > width:
            lines.append(cur)
            cur, cur_w = [w], ww
        else:
            cur.append(w)
            cur_w += sp + ww
    if cur:
        lines.append(cur)
    return lines
