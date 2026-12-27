"""Build assets/russ.woff2: the RussReader title font, drawn from the R in the app icon.
R is the icon's own outline; the other letters are round strokes joined the same way.
Needs shapely, svgpathtools, fonttools, brotli. Run from the repo root."""
import re
import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from svgpathtools import parse_path

SVG = "RussReader/Sources/Resources/AppIcon.icon/Assets/russ-r.svg"


def spline(pts, n=40):
    """Centripetal Catmull-Rom through (x, y, radius) points."""
    p = np.array(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    p[0, 2], p[-1, 2] = p[1, 2], p[-2, 2]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t = [0]
        for u, v in ((a, b), (b, c), (c, d)):
            t.append(t[-1] + max(np.hypot(*(v - u)[:2]), 1e-6) ** 0.5)
        for s in np.linspace(t[1], t[2], n):
            L = lambda u, v, i, j: ((t[j] - s) * u + (s - t[i]) * v) / (t[j] - t[i])
            A, B, C = L(a, b, 0, 1), L(b, c, 1, 2), L(c, d, 2, 3)
            out.append(L(L(A, B, 0, 2), L(B, C, 1, 3), 1, 2))
    return np.array(out)


def blob(*strokes, goo=26):
    parts = []
    for s in strokes:
        q = spline(s)
        for a, b in zip(q, q[1:]):
            parts.append(unary_union([Point(*a[:2]).buffer(a[2], 24), Point(*b[:2]).buffer(b[2], 24)]).convex_hull)
    shape = unary_union(parts)
    return shape.buffer(goo, 24).buffer(-goo, 24).buffer(-12, 24).buffer(12, 24)


def logo_r():
    d = re.search(r' d="([^"]+)"', open(SVG).read())[1].split("Z")[0] + "Z"
    path = parse_path(d)
    pts = [seg.point(t) for seg in path for t in np.linspace(0, 1, 12, endpoint=False)]
    shape = Polygon([(p.real - 97, 737 - p.imag) for p in pts]).buffer(0)
    return shape.buffer(14, 24).buffer(-28, 24).buffer(14, 24)  # smooths the nick on the hook


W, T = 66, 50  # half the stroke: upright, and across where a letter stacks three strokes
GLYPHS = {
    "R": logo_r(),
    "u": blob([(72, 404, 72), (68, 260, W), (92, 130, W), (178, 66, W), (268, 116, W), (318, 230, W)],
              [(324, 404, 72), (322, 270, W), (330, 150, W), (398, 68, 68)], goo=30),
    "s": blob([(318, 372, 60), (262, 420, T), (180, 426, T), (92, 398, 56), (72, 330, 58), (118, 268, 56),
               (200, 238, 54), (286, 204, 56), (322, 140, 58), (288, 74, 56), (196, 48, T), (110, 56, T), (58, 106, 60)], goo=6),
    "e": blob([(110, 222, 40), (220, 222, 40), (330, 232, 46), (338, 312, 60), (286, 392, 56), (204, 420, T + 4), (116, 384, 60),
               (66, 300, 64), (66, 190, 64), (116, 94, 60), (210, 52, 52), (296, 64, 54), (346, 104, 60)], goo=5),
    "a": blob([(76, 372, 62), (130, 418, 52), (206, 424, T), (290, 390, 58), (326, 310, 64), (324, 180, 64), (394, 68, 68)],
              [(320, 262, 42), (210, 256, 42), (108, 222, 52), (64, 148, 60), (106, 70, 56), (190, 56, 54), (268, 98, 50), (320, 180, 50)], goo=10),
    "d": blob([(328, 548, 70), (326, 400, W), (324, 240, W), (332, 150, W), (400, 68, 68)],
              [(322, 330, W), (264, 394, W), (178, 402, W), (96, 346, W), (66, 236, W), (92, 126, W), (170, 66, W), (256, 98, W), (322, 200, W)], goo=22),
    "r": blob([(72, 404, 72), (72, 240, W), (72, 72, 72)],
              [(74, 230, W), (110, 336, W), (184, 398, W), (268, 380, 68)], goo=30),
}
BEARING = {"R": (18, 2), "u": (22, 0), "s": (14, 16), "e": (16, 14), "a": (14, 0), "d": (16, 0), "r": (24, 4)}


def draw(shape, dx, pen):
    polys = [shape] if shape.geom_type == "Polygon" else list(shape.geoms)
    for poly in polys:
        for ring, ccw in [(poly.exterior, True)] + [(r, False) for r in poly.interiors]:
            line = LineString(ring.coords if ring.is_ccw == ccw else list(ring.coords)[::-1])
            n = max(12, round(line.length / 24))
            fine = np.array([line.interpolate(i / (n * 6), normalized=True).coords[0] for i in range(n * 6)])
            k = np.exp(-0.5 * (np.arange(-12, 13) / 3.5) ** 2)  # round off the joins
            fine = sum(w * np.roll(fine, i, 0) for w, i in zip(k / k.sum(), range(-12, 13)))
            p = [q + (dx, 0) for q in fine[::6]]
            pen.moveTo(tuple(p[0]))
            for i in range(n):
                a, b, c, d = (p[(i + k) % n] for k in (-1, 0, 1, 2))
                pen.curveTo(tuple(b + (c - a) / 6), tuple(c - (d - b) / 6), tuple(c))
            pen.closePath()


names = [".notdef", "space"] + list(GLYPHS)
metrics, chars = {".notdef": (300, 0), "space": (200, 0)}, {}
for g in names[:2]:
    chars[g] = T2CharStringPen(metrics[g][0], None).getCharString()
for g, shape in GLYPHS.items():
    x0, _, x1, _ = shape.bounds
    left, right = BEARING[g]
    adv = round(x1 - x0 + left + right)
    pen = T2CharStringPen(adv, None)
    draw(shape, left - x0, pen)
    metrics[g], chars[g] = (adv, left), pen.getCharString()

fb = FontBuilder(1000, isTTF=False)
fb.setupGlyphOrder(names)
fb.setupCharacterMap({32: "space", **{ord(g): g for g in GLYPHS}})
fb.setupCFF("Russ-Regular", {"FullName": "Russ"}, chars, {})
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=750, descent=-150)
fb.setupNameTable({"familyName": "Russ", "styleName": "Regular"})
fb.setupOS2(sTypoAscender=750, sTypoDescender=-150, usWinAscent=750, usWinDescent=150, sxHeight=476, sCapHeight=618)
fb.setupPost()
fb.font.flavor = "woff2"
fb.save("website/assets/russ.woff2")
