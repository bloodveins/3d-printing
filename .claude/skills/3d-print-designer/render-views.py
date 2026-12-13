#!/usr/bin/env python3
"""render-views.py: shaded orthographic PNG views of a Python (build123d) model's parts.

  python render-views.py model.py --part base [--views iso,front,top,right,section]
         [--section y=0] [-D name=value] [--size 768] [--out DIR]

Views: iso (from front-right-above), front (looking +Y), back, top (looking down), bottom
(looking up at the first layer), right (looking -X), left, section. A section cuts the part
at a plane (`--section y=0`, `x=12.5` or `z=3`), keeps the far half and looks straight at the
cut; cut faces are red. A part that returns several solids (an assembly view) gets one colour
per solid, so mating parts are told apart. Edges are drawn where the surface creases or
jumps in depth. The pixel scale is printed (px per mm), and every view of one run shares it,
so proportions compare across views. Images are a visual check: dimensions come from the gate.

Needs build123d (numpy comes with it). Writes <out>/<model>-<part>-<view>.png.
"""

import argparse
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fdm_model as fm  # noqa: E402

PALETTE = [(0.33, 0.55, 0.85), (0.95, 0.62, 0.20), (0.40, 0.75, 0.45), (0.75, 0.45, 0.80),
           (0.90, 0.85, 0.35), (0.35, 0.80, 0.80), (0.85, 0.50, 0.55), (0.60, 0.60, 0.60)]
CUT = (0.85, 0.15, 0.15)
# camera: (view direction, up). View direction points from the camera into the scene.
VIEWS = {"front": ((0, 1, 0), (0, 0, 1)), "back": ((0, -1, 0), (0, 0, 1)),
         "right": ((-1, 0, 0), (0, 0, 1)), "left": ((1, 0, 0), (0, 0, 1)),
         "top": ((0, 0, -1), (0, 1, 0)), "bottom": ((0, 0, 1), (0, 1, 0)),
         "iso": ((-1, 1, -0.8), (0, 0, 1))}


def write_png(path, rgb):
    h, w, _ = rgb.shape
    raw = b"".join(b"\x00" + rgb[y].tobytes() for y in range(h))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def basis(view):
    import numpy as np
    d, up = (np.array(v, float) for v in VIEWS[view])
    d /= np.linalg.norm(d)
    right = np.cross(d, up)
    right /= np.linalg.norm(right)
    return d, right, np.cross(right, d)


def mesh_of(shape, tol):
    """(points Nx3, triangles Mx3, per-triangle base colour Mx3) with one colour per solid."""
    import numpy as np
    pts, tris, cols = [], [], []
    for i, solid in enumerate(shape.solids()):
        v, t = fm.tessellate(solid, tol)
        if not t:
            continue
        off = sum(len(p) for p in pts)
        pts.append(np.array(v, float))
        tris.append(np.array(t, int) + off)
        cols.append(np.tile(PALETTE[i % len(PALETTE)], (len(t), 1)))
    if not pts:
        return None
    return np.vstack(pts), np.vstack(tris), np.vstack(cols)


def rasterize(P, T, C, view, size, scale, centre):
    """Z-buffer render; returns an RGB uint8 image."""
    import numpy as np
    d, right, up = basis(view)
    rel = P - centre
    sx = rel @ right * scale + size / 2
    sy = size / 2 - rel @ up * scale
    depth = rel @ d
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    facing = -(n @ d)
    light = -d + 0.6 * up - 0.3 * right
    light /= np.linalg.norm(light)
    shade = 0.35 + 0.65 * np.abs(n @ light)
    rgb_t = np.clip(C * shade[:, None], 0, 1)
    rgb_t[facing < 0] *= 0.55  # an inside-out or back face shows darker
    zbuf = np.full((size, size), np.inf)
    img = np.ones((size, size, 3))
    nbuf = np.zeros((size, size, 3))
    X, Y, Z = sx[T], sy[T], depth[T]
    for i in range(len(T)):
        x0, x1 = int(max(np.floor(X[i].min()), 0)), int(min(np.ceil(X[i].max()), size - 1))
        y0, y1 = int(max(np.floor(Y[i].min()), 0)), int(min(np.ceil(Y[i].max()), size - 1))
        if x1 < x0 or y1 < y0:
            continue
        (ax, bx, cx), (ay, by, cy) = X[i], Y[i]
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        z = w0 * Z[i, 0] + w1 * Z[i, 1] + w2 * Z[i, 2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        win = inside & (z < sub)
        sub[win] = z[win]
        img[y0:y1 + 1, x0:x1 + 1][win] = rgb_t[i]
        nbuf[y0:y1 + 1, x0:x1 + 1][win] = n[i]
    # edges: crease (normal turns > ~35 deg) or depth jump between neighbouring pixels
    hit = np.isfinite(zbuf)
    zf = np.where(hit, zbuf, 1e9)
    edge = np.zeros_like(hit)
    jump = max(2.0 / scale, 0.3)
    for dy, dx in ((0, 1), (1, 0)):
        za, zb = zf[:size - dy, :size - dx], zf[dy:, dx:]
        na, nb = nbuf[:size - dy, :size - dx], nbuf[dy:, dx:]
        e = (np.abs(za - zb) > jump) | ((na * nb).sum(-1) < 0.82)
        e &= hit[:size - dy, :size - dx] | hit[dy:, dx:]
        edge[:size - dy, :size - dx] |= e
    img[edge] = img[edge] * 0.25
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def section_cut(shape, spec):
    """Keep the half of the shape beyond the plane, as seen from the section camera."""
    import build123d as bd
    axis, at = spec.split("=")
    axis, at = axis.strip().lower(), float(at)
    bb = shape.bounding_box()
    big = 4 * max(bb.size.X, bb.size.Y, bb.size.Z) + 10
    c = bb.center()
    # keep +axis side; camera looks along +axis at the cut face
    loc = {"x": (at + big / 2, c.Y, c.Z), "y": (c.X, at + big / 2, c.Z), "z": (c.X, c.Y, at - big / 2)}[axis]
    keeper = bd.Pos(*loc) * bd.Box(big, big, big)
    kept = [s & keeper for s in shape.solids()]
    kept = [k for k in kept if k is not None and k.solids()]
    view = {"x": "left", "y": "front", "z": "top"}[axis]
    return (bd.Compound(children=kept) if kept else None), view, axis, at


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("model")
    ap.add_argument("--part", help="part name (default: the first PARTS entry)")
    ap.add_argument("--views", default="iso,front,top,right", help="comma list; add 'section' for a cut")
    ap.add_argument("--section", default="y=0", help="cut plane for the section view: x=, y= or z= (default y=0)")
    ap.add_argument("-D", dest="defines", action="append", default=[])
    ap.add_argument("--size", type=int, default=768)
    ap.add_argument("--tolerance", type=float, default=0.05)
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    fm.require_build123d()
    import numpy as np
    try:
        ns, _ = fm.load_model(a.model, a.defines)
        part = a.part or next(iter(ns["PARTS"]))
        shape, _ = fm.build_part(ns, part)
    except fm.ModelError as e:
        sys.exit("model failed: %s" % e)
    if shape is None:
        sys.exit("part %r is empty" % part)
    os.makedirs(a.out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(a.model))[0]
    m = mesh_of(shape, a.tolerance)
    P = m[0]
    centre = (P.min(0) + P.max(0)) / 2
    radius = np.linalg.norm(P.max(0) - P.min(0)) / 2
    scale = 0.92 * a.size / (2 * radius)
    print("scale: %.2f px/mm (all views)  bbox %.2f x %.2f x %.2f mm" % ((scale,) + tuple(P.max(0) - P.min(0))))
    for view in [v.strip() for v in a.views.split(",") if v.strip()]:
        if view == "section":
            cut, cam, axis, at = section_cut(shape, a.section)
            if cut is None:
                print("section %s: nothing beyond the plane" % a.section)
                continue
            Pc, Tc, Cc = mesh_of(cut, a.tolerance)
            k = "xyz".index(axis)
            on = np.all(np.abs(Pc[Tc][:, :, k] - at) < 1e-4, axis=1)
            Cc[on] = CUT
            img = rasterize(Pc, Tc, Cc, cam, a.size, scale, centre)
            name = "section-%s%g" % (axis, at)
        elif view in VIEWS:
            img = rasterize(*m, view, a.size, scale, centre)
            name = view
        else:
            sys.exit("unknown view %r (views: %s, section)" % (view, ", ".join(VIEWS)))
        path = os.path.join(a.out, "%s-%s-%s.png" % (stem, part, name))
        write_png(path, img)
        print("wrote " + path)


if __name__ == "__main__":
    main()
