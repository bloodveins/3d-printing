# build123d Reference: Gotchas and FDM Patterns

[build123d](https://build123d.readthedocs.io/) is exact B-rep CAD on the OpenCascade kernel. This file holds the behaviours that produce wrong geometry if forgotten, plus print-aware helpers. Write in **algebra mode** (`a + b`, `a - b`, `a & b`, `Pos(...) * shape`), not builder mode: it reads like the math and every value is a plain Python object.

Install once: `python -m pip install build123d` (Python 3.10-3.13; a venv is best). It brings numpy and lib3mf, which the bundled tools use.

## 1. Mandatory Rules (wrong or broken geometry if violated)

### Primitives are centred by default

`Box`, `Cylinder`, `Cone`, `Sphere` are centred on the origin in all three axes. A part must rest on Z=0, so pass `align`:

```python
MIN  = (Align.MIN, Align.MIN, Align.MIN)        # like a corner-anchored box
BASE = (Align.CENTER, Align.CENTER, Align.MIN)  # centred in XY, standing on Z=0
Box(w, d, h, align=MIN)
Cylinder(radius, h, align=BASE)                 # RADIUS, not diameter
Cone(bottom_radius, top_radius, h, align=BASE)
```

2D: `Rectangle(w, h, align=(Align.MIN, Align.MIN))`, `Circle(r)`, `Polygon(*pts, align=None)` (keep your coordinates; the default re-centres the polygon), `RegularPolygon(r, n, major_radius=False)` (r is half the across-flats size).

### Cutters overshoot every face they cut

OCCT booleans are exact, so a flush cut usually works, but a cutter that ends exactly on a face can leave a zero-thickness skin or an invalid solid. Keep the `fudge = 0.01` overshoot habit:

```python
p = Box(w, d, h, align=MIN)
p -= Pos(wall, wall, wall) * Box(w - 2*wall, d - 2*wall, h, align=MIN)          # pocket, open top (overshoots)
p -= Pos(x, y, -fudge) * Cylinder(hole_d / 2, h + 2*fudge, align=BASE)        # through-hole, both faces
```

### Neighbouring solids must overlap, never touch on a bare edge

Two solids that meet only along an edge or a corner (diagonal cells in a grid) give a **non-manifold edge**, and slicers reject it. Give them shared volume (extend each by `fudge`), then clip back to the outline with `&`. The gate counts these edges and fails the part.

### Transforms compose right to left

`Pos(x, y, z) * Rot(0, 0, 45) * shape` rotates first, then moves. `Rot(x, y, z)` takes degrees about X, then Y, then Z. Rotate about the origin before you translate, or the part swings around the origin.

### Fillets and chamfers can fail

`fillet(edges, r)` and `chamfer(edges, length)` raise or return an invalid solid when the radius doesn't fit (a fillet bigger than an adjacent face, or chained edges that don't meet tangentially). Apply them before cutting small features, on edges selected precisely, and keep the radius under the smallest adjacent face. The gate fails an invalid B-rep.

## 2. Language Notes

- **It's Python.** Loops, functions, list comprehensions, `math`, dataclasses: all available. Parameters are plain module-level variables. Override them from the command line with `-D name=value`, which replaces the first top-level `name = ...` line, so keep each parameter on one line of its own.
- **Contracts are `assert`** at module level or inside part functions, and `print()` is the echo the gate shows. Compare floats with a tolerance (`abs(a - b) < 1e-6`).
- **Edge and face selection:** `part.edges().filter_by(Axis.Z)` (vertical edges), `part.edges().group_by(Axis.Z)[0]` (lowest group), `part.faces().sort_by(Axis.Z)[-1]` (top face), `edges().filter_by_position(Axis.Z, z0, z1)`. Selecting by position beats selecting by index, which changes when the model changes.
- **Circles are exact.** There's no `$fn`: the gate tessellates to a 0.01mm chord tolerance, so holes are not undersized by facets. Hole compensation (SKILL.md Rule 8) is still needed for the printer.
- **Sum many solids in one call:** `Part() + [list_of_solids]` fuses them in one boolean, much faster than a loop of `+=`.
- **Text:** `extrude(Text("LABEL", font_size=6), depth)`. Sink it into the face by `fudge`, or it floats as a separate body.
- **2D profiles join on a shared edge, without `fudge`:** 2D unions fuse exactly. A fudge overlap beside a tangent arc leaves a sliver face that tessellates with gaps (the gate reports non-manifold edges).
- **Twisted extrusion** (threads, spirals): `Solid.extrude_linear_with_rotation(face, (0,0,0), (0,0,h), angle_deg)`.
- **Revolve:** draw the profile on the XZ plane (`Plane.XZ * Polygon(...)`), with every point at x ≥ 0, then `revolve(profile, Axis.Z)`.
- **Loft** between two faces gives tapers and chamfered transitions: `loft([bottom_face, top_face])`.

## 3. FDM Patterns

Print-aware helpers, gate-tested. They assume the derived constants from the file template (`fudge`, `layer_height`, `ef_chamfer`) and the `MIN`/`BASE` aligns above. Screw holes, self-tap pilots, insert bosses and nut pockets are in [pattern-fasteners.md](pattern-fasteners.md).

```python
def teardrop_hole(d, length, axis="y"):
    """Horizontal hole whose top rises to a 45° point (apex r*sqrt(2) above the axis), so it
    prints without support. Centred on the origin, along Y (or X). Position it with Pos() and
    rotations about Z only: rotating it about X or Y turns the point sideways."""
    r = d / 2
    prof = Circle(r) + Rot(0, 0, 45) * Rectangle(r, r, align=(Align.MIN, Align.MIN))
    hole = Rot(90, 0, 0) * extrude(prof, length / 2, both=True)
    return Rot(0, 0, 90) * hole if axis == "x" else hole

def chamfered_shelf(width, depth, thick, ch):
    """A shelf whose underside is chamfered at 45° (support-free); one flat layer on top."""
    ch = min(ch, thick - layer_height)
    top = Pos(0, 0, thick - layer_height) * Box(width, depth, layer_height, align=MIN)
    bot = Pos(ch, ch, 0) * Box(width - 2*ch, depth - 2*ch, layer_height, align=MIN)
    return loft([bot.faces().sort_by(Axis.Z)[0], top.faces().sort_by(Axis.Z)[-1]])

def ef_bottom(part, ef=ef_chamfer):
    """Elephant-foot compensation: a 45° chamfer of size ef on every edge at the part's lowest Z
    (squish then spreads the first layer back out to the nominal outline). Apply it to the
    finished outline, before cutting holes that open onto the plate."""
    z0 = part.bounding_box().min.Z
    return chamfer(part.edges().filter_by_position(Axis.Z, z0 - 1e-6, z0 + 1e-6), ef)
```

## 4. Performance Rules

- Booleans on curved B-rep are the slow step. Fuse arrays of features in one `+ [list]` and cut them in one `- [list]`.
- A twisted extrusion or sweep with many turns is slow to cut. Keep threads short, or check them on a short `check_*` sample.
- `fillet` on hundreds of edges is slow and fragile: fillet the outline before patterning holes.
- Tessellation tolerance only affects the mesh, not the model. The gate's default 0.01mm is plenty for FDM.
