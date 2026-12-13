# Mechanical Parts Patterns (build123d)

Screws, inserts, nuts, threads and bosses are in [pattern-fasteners.md](pattern-fasteners.md). The functions here use `fudge`, `tolerance`, `wall_thickness` and the `MIN`/`BASE` aligns from the file template.

## Gears

### Libraries
- **bd_warehouse** (preferred, `pip install bd_warehouse`): `from bd_warehouse.gear import SpurGear, HelicalGear, RackGear, WormGear`: true involute profiles. Gate a sample gear and its clash pair before building on it.
- Hand-rolled (below) for looks and light hand-turned drives.

### Gear Parameters
```python
teeth = 20           # Number of teeth
mod = 1.5            # Module (tooth size) — larger = bigger teeth
pressure_angle = 20  # Standard: 20 degrees
backlash = 0.2       # Play between meshing gears at the pitch circle (print tolerance)
```

### Spur Gear Without Libraries

A trapezoid approximation, fine for looks and light-duty hand-turned drives. It isn't an involute, so the contact ratio and backlash vary as it turns. For gears that must mesh under load or run continuously, use bd_warehouse `SpurGear`, or generate the involute and check undercut (about 17 teeth minimum at 20°, fewer with profile shift) and a contact ratio above 1.2.
```python
def spur_gear(teeth, mod, thickness, backlash=0):
    pitch_r = teeth * mod / 2
    outer_r, inner_r = pitch_r + mod, pitch_r - 1.25 * mod
    ta = 360 / teeth
    b = math.degrees(backlash / pitch_r) / 2          # backlash as an angle, split per flank
    def pol(r, a):
        return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    tooth = Polygon(pol(inner_r * 0.98, -ta / 4 + b), pol(outer_r, -ta / 8 + b),
                    pol(outer_r, ta / 8 - b), pol(inner_r * 0.98, ta / 4 - b), align=None)
    return extrude(Circle(inner_r) + [Rot(0, 0, i * ta) * tooth for i in range(teeth)], thickness)
```

### Meshing Two Gears
```python
teeth1, teeth2, mod = 20, 40, 1.5
center_distance = (teeth1 + teeth2) * mod / 2
gear1 = spur_gear(teeth1, mod, 5, backlash)
gear2 = Pos(center_distance, 0, 0) * Rot(0, 0, 180 / teeth2) * spur_gear(teeth2, mod, 5, backlash)  # offset half a tooth
PARTS["clash_gears"] = lambda: gear1 & gear2    # must be empty; check a few rotations too
```

## Snap Fits

### Cantilever Snap Fit
```python
def snap_hook(length, width, thickness, overhang):
    """Beam standing on z=0 along +Z, with a hook at the top facing +X: a 45° entry ramp
    below the catch face. Bends in X, which must lie in the layer plane when printed."""
    beam = Box(thickness, width, length, align=MIN)
    hook = Polygon((0, length), (thickness, length), (thickness + overhang, length - overhang),
                   (thickness, length - 2 * overhang), (0, length - 2 * overhang), align=None)
    return beam + Rot(90, 0, 0) * Pos(0, 0, -width) * extrude(hook, width)

def snap_catch(width, depth, overhang):   # the pocket the hook snaps into: cut it with `-`
    return Box(overhang + tolerance, width + 2 * tolerance, depth, align=MIN)
```

### Snap Fit Design Rules
- Beam length: 5-10x thickness for flexibility
- Overhang: 0.5-1.5mm typical
- Add 45-degree entry ramp for easy insertion
- Wall behind catch must be thick enough to resist force

## Living Hinges

```python
def living_hinge(width, segments=5, gap=0.5, bridge=0.8):
    seg_w = (width - (segments - 1) * gap) / segments
    return Part() + [Pos(i * (seg_w + gap), 0, 0) * Box(seg_w, bridge, wall_thickness, align=MIN)
                     for i in range(segments)]
```

- Print with PETG or TPU for flexibility
- PLA living hinges break after few cycles
- Minimum bridge width: 0.8mm

## Pin Joints / Hinges

```python
def hinge_knuckle(od, id_, height):
    return (Cylinder(od / 2, height, align=BASE)
            - Pos(0, 0, -fudge) * Cylinder((id_ + tolerance) / 2, height + 2 * fudge, align=BASE))

def hinge_pin(d, length):
    return Cylinder((d - tolerance) / 2, length, align=BASE)
```

Interleave knuckles from two parts, insert pin through all.

## Dovetail Joints

```python
def dovetail_male(width, height, length, angle=15):
    t = height * math.tan(math.radians(angle))
    return extrude(Polygon((-width / 2 + t, 0), (width / 2 - t, 0), (width / 2, height),
                           (-width / 2, height), align=None), length)

def dovetail_female(width, height, length, angle=15):   # the cutter: subtract it with `-`
    t, g = height * math.tan(math.radians(angle)), tolerance
    prof = Polygon((-width / 2 + t - g, -fudge), (width / 2 - t + g, -fudge),
                   (width / 2 + g, height + g), (-width / 2 - g, height + g), align=None)
    return Pos(0, 0, -fudge) * extrude(prof, length + 2 * fudge)
```

## Bearing Seats

```python
# Common bearing dimensions: 608 (skateboard bearing)
bearing_id = 8    # Inner diameter
bearing_od = 22   # Outer diameter
bearing_h = 7     # Height

def bearing_seat(od, h, press_fit=True):   # the cutter for the bore
    tol = -0.1 if press_fit else tolerance
    return Cylinder((od + tol) / 2, h, align=BASE)
```
