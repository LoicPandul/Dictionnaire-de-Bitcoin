"""Écrit un PDF vectoriel d'une page à partir de tracés SVG simples (M, L, Q, C, A, Z),
en RVB pour l'écran ou en CMJN pour l'impression, avec la taille de page exacte.
Sans titre ni auteur, le fichier ne porte aucune métadonnée.

Les opérations sont des dictionnaires : {"fill": "#RRGGBB", "paths": [d, ...],
"transform": (a, b, c, d, e, f) ou None, "clip": d facultatif}, dans le repère SVG
(points, y vers le bas).  Une image : {"image": {"size": (px, px), "rgb": octets,
"cmyk": octets}, "rect": (x, y, largeur, hauteur), "clip": d facultatif}.
"""
import math
import re
import zlib

_TOKEN = re.compile(r"[MLQCAZmlqcaz]|-?\d*\.?\d+(?:e-?\d+)?")


def _arc_to_beziers(x1, y1, rx, ry, phi, large, sweep, x2, y2):
    """Conversion d'un arc SVG en courbes de Bézier cubiques (SVG 1.1, annexe F.6)."""
    if rx == 0 or ry == 0:
        return [(x1, y1, x2, y2, x2, y2)]
    cp, sp = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    rx, ry = abs(rx), abs(ry)
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0.0, num / den)) if den else 0.0
    if large == sweep:
        co = -co
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (x1 + x2) / 2
    cy = sp * cxp + cp * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a

    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    elif sweep and dt < 0:
        dt += 2 * math.pi
    n = max(1, int(math.ceil(abs(dt) / (math.pi / 2) - 1e-9)))
    step = dt / n
    k = 4 / 3 * math.tan(step / 4)
    out = []
    for i in range(n):
        a1, a2 = t1 + i * step, t1 + (i + 1) * step
        e1x, e1y = math.cos(a1), math.sin(a1)
        e2x, e2y = math.cos(a2), math.sin(a2)
        pts = [(e1x - k * e1y, e1y + k * e1x), (e2x + k * e2y, e2y - k * e2x), (e2x, e2y)]
        seg = []
        for (ux, uy) in pts:
            X, Y = rx * ux, ry * uy
            seg += [cp * X - sp * Y + cx, sp * X + cp * Y + cy]
        out.append(tuple(seg))
    return out


def path_to_pdf(d):
    toks = _TOKEN.findall(d)
    out = []
    i, cmd = 0, None
    cx = cy = sx = sy = 0.0

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    def f(v):
        return f"{v:.2f}".rstrip("0").rstrip(".")

    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                out.append("h")
                cx, cy = sx, sy
                continue
        rel = cmd.islower()
        C = cmd.upper()
        ox, oy = (cx, cy) if rel else (0.0, 0.0)
        if C == "M":
            cx, cy = num() + ox, num() + oy
            sx, sy = cx, cy
            out.append(f"{f(cx)} {f(cy)} m")
            cmd = "l" if rel else "L"
        elif C == "L":
            cx, cy = num() + ox, num() + oy
            out.append(f"{f(cx)} {f(cy)} l")
        elif C == "Q":
            qx, qy, ex, ey = num() + ox, num() + oy, num() + ox, num() + oy
            c1x, c1y = cx + 2 / 3 * (qx - cx), cy + 2 / 3 * (qy - cy)
            c2x, c2y = ex + 2 / 3 * (qx - ex), ey + 2 / 3 * (qy - ey)
            out.append(f"{f(c1x)} {f(c1y)} {f(c2x)} {f(c2y)} {f(ex)} {f(ey)} c")
            cx, cy = ex, ey
        elif C == "C":
            a, b, c, dd, ex, ey = (num() + ox, num() + oy, num() + ox, num() + oy, num() + ox, num() + oy)
            out.append(f"{f(a)} {f(b)} {f(c)} {f(dd)} {f(ex)} {f(ey)} c")
            cx, cy = ex, ey
        elif C == "A":
            rx, ry, phi, large, sweep = num(), num(), num(), int(num()), int(num())
            ex, ey = num() + ox, num() + oy
            for seg in _arc_to_beziers(cx, cy, rx, ry, phi, large, sweep, ex, ey):
                out.append(" ".join(f(v) for v in seg) + " c")
            cx, cy = ex, ey
        else:
            raise ValueError(f"commande de tracé non gérée : {cmd}")
    return "\n".join(out)


def _color(hexv, cmyk_map):
    if cmyk_map is not None:
        c, m, y, k = cmyk_map[hexv.upper()]
        return f"{c:g} {m:g} {y:g} {k:g} k"
    r, g, b = (int(hexv[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return f"{r:.4f} {g:.4f} {b:.4f} rg"


def write_pdf(path, W, H, ops, cmyk_map=None, title="", author=""):
    """W, H en points.  cmyk_map : {"#RRGGBB": (c, m, y, k)} pour un PDF CMJN, sinon RVB."""
    body = [f"1 0 0 -1 0 {H:.4f} cm"]
    images = []
    for op in ops:
        body.append("q")
        if op.get("transform"):
            a, b, c, d, e, f = op["transform"]
            body.append(f"{a:.6f} {b:.6f} {c:.6f} {d:.6f} {e:.4f} {f:.4f} cm")
        if op.get("clip"):                                 # tracé de détourage (règle non nulle)
            body.append(path_to_pdf(op["clip"]))
            body.append("W n")
        if op.get("image"):                                # image posée dans rect, ligne 0 en haut
            x, y, w, h = op["rect"]
            images.append(op["image"])
            body.append(f"{w:.4f} 0 0 {-h:.4f} {x:.4f} {y + h:.4f} cm /Im{len(images)} Do")
        elif op.get("stroke"):
            col = _color(op["stroke"], cmyk_map)
            body.append(col[:-2] + (col[-2:].upper()))      # rg -> RG, k -> K
            body.append(f"{op.get('width', 1):.3f} w {op.get('cap', 0)} J 0 j 4 M")
            if op.get("dash"):
                body.append("[" + " ".join(f"{v:.2f}" for v in op["dash"]) + "] 0 d")
            for d in op["paths"]:
                body.append(path_to_pdf(d))
                body.append("S")
        else:
            body.append(_color(op["fill"], cmyk_map))
            for d in op["paths"]:
                body.append(path_to_pdf(d))
                body.append("f")
        body.append("Q")
    stream = zlib.compress("\n".join(body).encode("ascii"), 9)

    def pdfstr(s):
        u = s.encode("utf-16-be")
        return "<FEFF" + u.hex().upper() + ">"

    xobj = " ".join(f"/Im{i + 1} {6 + i} 0 R" for i in range(len(images)))
    objs = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W:.4f} {H:.4f}] /CropBox [0 0 {W:.4f} {H:.4f}] "
        f"/Resources << /XObject << {xobj} >> >> /Contents 4 0 R >>",
        None,
        f"<< /Title {pdfstr(title)} /Author {pdfstr(author)} >>" if title or author else "<< >>",
    ]
    streams = {4: stream}
    for i, im in enumerate(images):
        cmyk = cmyk_map is not None
        data = zlib.compress(im["cmyk"] if cmyk else im["rgb"], 9)
        n = 6 + i
        streams[n] = data
        objs.append(f"<< /Type /XObject /Subtype /Image /Width {im['size'][0]} /Height {im['size'][1]} "
                    f"/ColorSpace /{'DeviceCMYK' if cmyk else 'DeviceRGB'} /BitsPerComponent 8 "
                    f"/Filter /FlateDecode /Length {len(data)} >>")
    out = bytearray(b"%PDF-1.6\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for n, o in enumerate(objs, 1):
        offsets.append(len(out))
        if o is None:
            out += f"{n} 0 obj\n<< /Length {len(stream)} /Filter /FlateDecode >>\nstream\n".encode()
            out += stream + b"\nendstream\nendobj\n"
        elif n in streams:
            out += f"{n} 0 obj\n{o}\nstream\n".encode() + streams[n] + b"\nendstream\nendobj\n"
        else:
            out += f"{n} 0 obj\n{o}\nendobj\n".encode()
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R{' /Info 5 0 R' if title or author else ''} >>\nstartxref\n{xref}\n%%EOF\n".encode()
    with open(path, "wb") as fh:
        fh.write(out)
