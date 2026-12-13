# === DESCRIPTION ===
# Wavy bin and stand for the Eufy X10 Pro Omni: a small kitchen/utility garbage bin
# that sits on a table-like stand straddling the robot vacuum's Omni Station, so the
# dock's floor space is used twice. The stand and the bin are separate parts; the bin
# drops into a shallow pocket in the stand top (locating fit) and lifts out to empty.
#
# Physical context:
#   Eufy X10 Pro Omni station (Eufy support article "Dimensions of the X10 Pro Omni and
#   the All-in-One Omni Station"): 366 W x 480 D x 460 H mm; lid open = 662 mm; removing
#   the water tanks needs another 270 mm above the station (730 mm). Robot 327 x 353 x
#   113.5 mm. The stand clears a 366 mm wide service box up to 760 mm, so the lid opens
#   and the tanks lift out and slide forward without moving the bin.
#   Indoors, against a wall. Loads: a full bin (~5 kg) on the top; bumps from the front.
#   1.07 m tall on a 300 mm deep footprint, so the two wall brackets are part of the design
#   (anti-tip), not an option.
#
# Design decisions:
#   - Two side panels (fluted, stadium section) instead of four legs: each panel is a
#     shear wall, stiff front-to-back, and it leaves the front fully open for the robot.
#   - Split to fit a Bambu H2D (325 x 320 x 325 with one nozzle): each panel is a stack of
#     3 blocks, the top is two identical halves (one rotated 180 deg) joined at the
#     centre by two printed bow-tie keys dropped in from above (no bolts; the bin sits
#     on the keys' heads and holds them in).
#   - One M8 threaded rod per panel end runs from a nut trapped in the foot block up
#     through every block and the top, clamping the stack; spigots locate each joint.
#   - Vertical waves ("flutes") run round every outer surface: panels, top edge, bin.
#     One sinusoid round each outline with an even wave count, so every part is
#     symmetric front/back and left/right and the two top halves are the same part.
#   - Print orientation: every part prints standing as used (flutes vertical, so no
#     overhangs), except the wall bracket, which prints on its side so the anti-tip pull
#     bends its corner along the layers.
#   - Side-to-side (X) sway rests on the rod clamp across each 36 mm panel joint plus the
#     wall brackets; widen panel_t if a print feels loose.
#
# Terminology -> code:
#   "the stand"           -> stand parts below; clear_h (height under the top)
#   "side panels / legs"  -> panel_t, panel_d, panel_block(), foot_block(), n_blocks
#   "the top / shelf"     -> slab_t, top_half(), slab_overhang
#   "the bin"             -> bin_w0 (base), bin_w1 (rim), bin_h, bin_wall, bin()
#   "bin pocket / seat"   -> seat_depth, seat_clr
#   "waves / flutes"      -> wave_amp, wave_pitch
#   "gap beside the dock" -> side_gap
#   "wall bracket"        -> wall_bracket(), wall_gap, bracket_leg_h, bracket_screw_z
#   "bow-tie keys"        -> key(), key_len, key_wide, key_neck, key_clr
#   "grip rim on the bin" -> rim_out, rim_h, rim_rise
#
# Common modifications:
#   Lower the stand          -> clear_h (min 662 + margin if the tank tilts out; Eufy's
#                               own advice is 850 mm total clearance; keep a multiple of
#                               block_h = clear_h / n_blocks <= build_z - spigot_h)
#   Wider gap beside dock    -> side_gap (widens the top: top_half X must fit the bed)
#   Deeper / shallower waves -> wave_amp (<= panel_t/2 - rod clearance; asserts check)
#   Bigger bin               -> bin_w0, bin_w1, bin_h (<= build volume; bin_w0 + seat
#                               rim must fit inside slab_d, an assert checks)
#   Print on a 256 bed (P2S) -> -D build_x=256 -D build_y=256 -D build_z=256 -D n_blocks=4
#                               -D panel_d=244 -D slab_d=250 -D bin_w0=224 -D bin_w1=240
#                               -D bin_h=245 (gives ~12 L; the top halves then need the
#                               whole 256 bed)
#   Baseboard behind dock    -> wall_gap
#
# Overall dimensions (assembled): 474 W x 312.5 D (306 + wall brackets) x 1065 H mm.
#   Printer: Bambu Lab H2D (build volume 350 x 320 x 325; 325 x 320 with one nozzle).
#   Largest printed parts: bin 300 x 300 x 270 (incl. rim), top_half 237 x 306 x 40 mm.
# Coordinate system (assembly): X = side to side (dock width), Y = front(-) to back(+,
#   wall), Z = up from the floor. Dock centred at X = 0.
# NOTE: Every printed part is modelled in print orientation on Z = 0.
# Final review: 2026-12-13, claude-fable-5-2 (findings fixed, gate re-run green)

# === PRINT SETTINGS ===
# Material: PETG (tougher than PLA against knocks, no creep under a full bin, no
#   enclosure needed). PLA also works indoors.
# Layer Height: 0.2mm (0.28 draft is fine for the panel blocks)
# Walls/Perimeters: 4 (1.8mm) on the stand parts, 6 (2.7mm) on the bin (= bin_wall)
# Infill: 10% gyroid (panel blocks), 15% (top halves), 40% (brackets and keys); the bin's walls are solid perimeters
# Supports: None required. No sloped overhangs; the only ceilings are the socket/nut
#   pockets (45 deg cone roofs, no bridges) and teardrop roofs on the bracket's holes.
# Orientation: As modelled. Blocks and bin stand upright, top halves lie flat, wall
#   brackets lie on their side (L shape flat on the bed). Keys print head-down.
# Notes: blocks, top halves and bin need the H2D; print them on one nozzle (the left).
#   The brackets and keys fit any printer (the P2S is fine): plate_small_parts.
#   Print the blocks with the seam set to 'back' or 'aligned' so it hides in a trough.
#   Hardware: 4 x M8 threaded rod (length echoed below), 4 x M8 nut in the feet, 4 x M8
#   nut + washer on top, 2 wall screws (4 mm) + plugs.
#   Assembly: lay each foot block on its side, push an M8 nut into each hex pocket (a
#   strip of tape holds it) and thread the rod in from the top, using two nuts locked
#   together on the rod's top end as a handle. Stand it up, stack the blocks, lay the top
#   halves on, tap the keys in from above, put the wall brackets over the back rods, then
#   washer + nut on all four rods (they sit on the top surface, outside the bin) and
#   tighten firmly. Screw the brackets to the wall. Re-tighten after a week: PETG creeps.
#   Before printing the brackets, measure the gap from the wall to the dock's back and set
#   wall_gap (the panels stand wall_gap + bracket_t + 3 mm off the wall; baseboards!).
#   Liquid spilt in the bin seat can drip through the centre seam onto the dock.

from build123d import *
import math

# === PARAMETERS ===
# Printer settings
nozzle_diameter = 0.4
layer_height = 0.2
build_x = 325                # H2D, one nozzle (350 x 320 x 325 total)
build_y = 320
build_z = 325

# Eufy X10 Pro Omni station (from Eufy's support article)
dock_w = 366                 # station width, side to side
dock_d = 480                 # station depth incl. the mop tray
dock_h = 460                 # station height, lid closed
dock_lid_open_h = 662        # top of the lid when open
dock_tank_lift_h = 730       # 460 + 270: height needed to lift the water tanks out
robot_w = 353                # robot width (drives in between the panels)
service_margin = 30          # headroom above the tank-lift height

# Stand
clear_h = 760                # clear height under the top (floor to underside)
side_gap = 15                # gap between the dock's side and a panel
panel_t = 36                 # panel thickness (X), crest to crest
panel_d = 300                # panel depth (Y), crest to crest
n_blocks = 3                 # blocks per panel stack
slab_t = 40                  # thickness of the top
slab_d = 306                 # depth of the top (Y)
slab_overhang = 3            # how far the top overhangs the panels' outer faces

# Waves (vertical flutes)
wave_amp = 2.5               # flute depth = 2 x wave_amp, crest to trough
wave_pitch = 24              # target crest spacing round each outline
pts_per_wave = 12            # outline resolution

# Fasteners
rod_d = 8                    # M8 threaded rod
nut8_af = 13                 # M8 nut across flats
nut8_h = 6.5                 # M8 nut height
washer8_d = 16               # M8 washer OD
rod_inset = 37               # rod centre from the panel's front/back crest
key_len = 70                 # bow-tie key joining the two top halves: length across the seam
key_wide = 40                # width at its ends
key_neck = 22                # width at the seam
key_y = 75                   # keys at +/- Y
key_head = 3                 # head that stops the key dropping through
key_head_lip = 2.5           # head overhang past the bow-tie, per side
key_clr = 0.15               # per side: a snug tap-in fit
spigot_d = 16                # locating spigot on top of each block
spigot_h = 4
screw_d = 4.5                # wall screw

# Bin
bin_w0 = 272                 # base, crest to crest
bin_r0 = 40                  # base corner radius
bin_w1 = 290                 # rim, crest to crest
bin_r1 = 46                  # rim corner radius
bin_h = 270                  # bin height
bin_wall = 2.7               # 6 perimeters (true wall ~2.3 mm at the steepest flute flank)
bin_floor = 2.4
rim_out = 5                  # grip rim: how far it stands out past the flutes
rim_h = 6                    # grip rim: height of its vertical band
rim_rise = 1.6               # rim underside height per mm it stands out
seat_depth = 5               # depth of the pocket the bin sits in
seat_clr = 0.6               # per side, bin base to pocket wall

# Wall bracket
wall_gap = 0.5               # top's back crest to the bracket leg (raise for a baseboard)
bracket_w = 30
bracket_t = 6
bracket_leg_h = 50           # leg height above the top's upper face
bracket_gusset = 12          # 45 deg gusset in the strip/leg corner
bracket_screw_z = 36         # wall screw height above the top's upper face
driver_r = 6                 # screwdriver + hand clearance radius along the screw axis

# === DERIVED CONSTANTS ===
extrusion_width = nozzle_diameter * 1.125
wall_thickness = extrusion_width * 4
fudge = 0.01
tolerance = 0.3                                  # PETG sliding fit
ef_chamfer = 0.4
hole_comp = 0.30                                 # SKILL Rule 8 default
free_fit = 0.30
MIN = (Align.MIN, Align.MIN, Align.MIN)
BASE = (Align.CENTER, Align.CENTER, Align.MIN)

rod_hole = rod_d + hole_comp + free_fit          # 8.6
screw_hole = screw_d + hole_comp + free_fit
nut8_pocket_af = nut8_af + hole_comp + 0.15
nut8_pocket_h = nut8_h + 1.0
washer8_t = 1.6
rod_proud = 2                                    # rod end past the top nut
socket_d = spigot_d + 2 * tolerance
socket_h = spigot_h + 1.0                        # 1 mm spare depth so no droop holds a joint open
mouth_ch = 0.5                                   # lead-in chamfer on sockets/pockets that open on the bed

block_h = clear_h / n_blocks
panel_cx = dock_w / 2 + side_gap + panel_t / 2   # panel centre line X
panel_inner_x = panel_cx - panel_t / 2
slab_half_x = panel_cx + panel_t / 2 + slab_overhang
rod_y = panel_d / 2 - rod_inset
service_h = dock_tank_lift_h + service_margin
seat_z = clear_h + slab_t - seat_depth           # bin underside in the assembly
total_h = seat_z + bin_h
wall_y = slab_d / 2 + wall_gap + bracket_t       # wall plane (bracket leg's back face)
rod_bottom_z = nut8_pocket_h - nut8_h           # rod end flush with the foot nut's underside
rod_len_front = clear_h + slab_t + washer8_t + nut8_h + rod_proud - rod_bottom_z
rod_len_back = rod_len_front + bracket_t         # passes through the wall bracket too

# === CONTRACTS ===
assert wall_thickness >= 2 * extrusion_width
assert panel_inner_x - dock_w / 2 >= side_gap - 1e-6
assert 2 * panel_inner_x > robot_w + 2 * 10, "robot needs >= 10 mm each side between the panels"
assert clear_h >= service_h, "top must clear the tank-lift height plus margin"
assert clear_h > dock_lid_open_h
assert block_h <= build_z - spigot_h, "panel block too tall for the bed"
assert panel_d <= build_y - 6 and panel_t <= build_x
assert slab_d <= build_x - 6 and slab_half_x <= build_y - 6, "top half (printed turned 90 deg) must fit the bed"
assert bin_w1 + 2 * rim_out <= min(build_x, build_y) - 6 and bin_h <= build_z
assert rod_y + washer8_d / 2 < panel_d / 2 - panel_t / 2, "rod and washer inside the straight part of the panel"
assert rod_bottom_z + rod_len_front >= clear_h + slab_t + washer8_t + nut8_h, "front rod must reach through the top nut"
assert rod_bottom_z + rod_len_back >= clear_h + slab_t + bracket_t + washer8_t + nut8_h, "back rod must reach through the top nut"
assert panel_t / 2 - wave_amp * 2 - rod_hole / 2 >= 3 * extrusion_width * 2, "rod wall too thin"
assert spigot_d / 2 < panel_t / 2 - 2 * wave_amp, "spigot pokes out of a flute"
key_sink = 0.3                                   # key head sits this far below the seat floor
key_h = slab_t - seat_depth - key_sink
assert key_neck < key_wide and key_len / 2 < bin_w0 / 2, "key must sit under the bin"
assert key_y + key_wide / 2 + key_head_lip + key_clr < bin_w0 / 2 - 10, "key head must be covered by the bin"
assert bracket_screw_z - screw_d > bracket_t + bracket_gusset and bracket_screw_z + screw_d < bracket_leg_h
assert bin_wall >= 6 * extrusion_width - 1e-6
# the bin flares outward; the pocket wall must clear its flare over seat_depth
bin_flare = (bin_w1 - bin_w0) / 2 * seat_depth / bin_h
assert bin_flare < seat_clr, "bin flare would jam in the seat"
assert (slab_d / 2 - 2 * wave_amp) - (bin_w0 / 2 + seat_clr) >= 4, "seat rim too thin"
bin_taper_deg = math.degrees(math.atan((bin_w1 - bin_w0) / 2 / bin_h))
assert bin_taper_deg <= 45

print(f"panel centre X = +/-{panel_cx:.1f}, clear between panels = {2*panel_inner_x:.1f} mm at the crests")
print(f"block_h = {block_h:.1f} mm x {n_blocks} per panel; top at {clear_h + slab_t:.0f} mm; bin rim at {total_h:.0f} mm")
print(f"M8 rod lengths: front {rod_len_front:.0f} mm (x2), back {rod_len_back:.0f} mm (x2, through the wall brackets)")
print(f"bin flare {bin_taper_deg:.1f} deg; volume ~{(bin_w0 - 2*bin_wall) * (bin_w1 - 2*bin_wall) * (bin_h - bin_floor) / 1e6 * 0.93:.1f} L")


# === OUTLINES ===
def _rr_point(w, d, r, s):
    """Point and outward normal at arclength s round a rounded rectangle (centred),
    starting at the front-centre (0, -d/2) and running counter-clockwise."""
    hw, hd = w / 2 - r, d / 2 - r
    q = math.pi * r / 2
    segs = [("L", (0, -d / 2), (1, 0), (0, -1), hw),
            ("A", (hw, -hd), -90, q),
            ("L", (w / 2, -hd), (0, 1), (1, 0), 2 * hd),
            ("A", (hw, hd), 0, q),
            ("L", (hw, d / 2), (-1, 0), (0, 1), 2 * hw),
            ("A", (-hw, hd), 90, q),
            ("L", (-w / 2, hd), (0, -1), (-1, 0), 2 * hd),
            ("A", (-hw, -hd), 180, q),
            ("L", (-hw, -d / 2), (1, 0), (0, -1), hw)]
    for seg in segs:
        ln = seg[-1]
        if s <= ln + 1e-9 or seg is segs[-1]:
            if seg[0] == "L":
                (x0, y0), (dx, dy), n = seg[1], seg[2], seg[3]
                return (x0 + dx * s, y0 + dy * s), n
            (cx, cy), a0 = seg[1], seg[2]
            a = math.radians(a0) + (s / r if r > 0 else 0)
            return (cx + r * math.cos(a), cy + r * math.sin(a)), (math.cos(a), math.sin(a))
        s -= ln
    raise AssertionError


def _rr_perimeter(w, d, r):
    return 2 * (w - 2 * r) + 2 * (d - 2 * r) + 2 * math.pi * r


def wave_count(W, D, r):
    """Even number of waves round an outline of crest size W x D (so the outline is
    symmetric about both axes)."""
    w, d = W - 2 * wave_amp, D - 2 * wave_amp
    n = round(_rr_perimeter(w, d, r) / wave_pitch / 2) * 2
    return max(n, 4)


def wavy_face(W, D, r, offset=0.0, n_waves=None, z=0.0):
    """Fluted rounded-rectangle outline whose crests reach W x D. offset moves the whole
    wavy line outward (+) or inward (-) along the base normals."""
    w, d = W - 2 * wave_amp, D - 2 * wave_amp
    r = min(r, w / 2, d / 2)
    n = n_waves or wave_count(W, D, r)
    P = _rr_perimeter(w, d, r)
    m = n * pts_per_wave
    pts = []
    for i in range(m):
        s = P * i / m
        (x, y), (nx, ny) = _rr_point(w, d, r, s)
        k = wave_amp * math.cos(2 * math.pi * n * s / P) + offset
        pts.append((x + nx * k, y + ny * k))
    return Pos(0, 0, z) * Polygon(*pts, align=None).face()


def wavy_prism(W, D, r, h, ef=ef_chamfer, n_waves=None):
    """Fluted prism standing on Z=0 with a 45 deg elephant-foot chamfer of size ef."""
    n = n_waves or wave_count(W, D, min(r, (W - 2 * wave_amp) / 2))
    foot = loft([wavy_face(W, D, r, -ef, n, 0), wavy_face(W, D, r, 0, n, ef)], ruled=True)
    body = Pos(0, 0, ef) * extrude(wavy_face(W, D, r, 0, n), h - ef)
    return foot + body


# === STAND PARTS ===
def _panel_body(h):
    return wavy_prism(panel_t, panel_d, panel_t / 2, h)


def _rod_xy():
    return [(0, -rod_y), (0, rod_y)]


def _socket(r, h, pocket=None):
    """Socket/pocket opening on the bed (Z=0): a 45 deg lead-in at the mouth, a straight
    part h deep, then a 45 deg cone roof closing down to the rod hole, so no ceiling
    bridges in mid-air. pocket: an optional 2D outline replacing the round straight part
    (the hex nut trap); r is then its corner radius."""
    straight = (extrude(pocket, h + fudge) if pocket is not None
                else Cylinder(r, h + fudge, align=BASE))
    mouth = Cone(r + mouth_ch + fudge, r, mouth_ch + fudge, align=BASE)
    rr = rod_hole / 2
    roof = Pos(0, 0, h) * Cone(r, rr, r - rr, align=BASE)
    return Pos(0, 0, -fudge) * (straight + mouth) + roof


def _block(bottom):
    p = _panel_body(block_h)
    p += [Pos(x, y, block_h - fudge) * Cylinder(spigot_d / 2, spigot_h + fudge, align=BASE)
          for x, y in _rod_xy()]
    cut = [Pos(x, y, -fudge) * Cylinder(rod_hole / 2, block_h + spigot_h + 2 * fudge, align=BASE)
           for x, y in _rod_xy()]
    if bottom == "socket":
        cut += [Pos(x, y, 0) * _socket(socket_d / 2, socket_h) for x, y in _rod_xy()]
    else:  # foot: trapped M8 nut
        hexp = RegularPolygon(nut8_pocket_af / 2, 6, major_radius=False)
        rc = nut8_pocket_af / math.sqrt(3)            # hex corner radius
        cut += [Pos(x, y, 0) * _socket(rc, nut8_pocket_h, hexp) for x, y in _rod_xy()]
    return p - cut


def panel_block():
    return _block("socket")


def foot_block():
    return _block("nut")


def _bowtie(grow=0.0):
    """Bow-tie (butterfly key) outline centred on the seam, grown outward by grow."""
    hl, hw, hn = key_len / 2, key_wide / 2, key_neck / 2
    f = Polygon((-hl, -hw), (0, -hn), (hl, -hw), (hl, hw), (0, hn), (-hl, hw), align=None)
    return offset(f, grow, kind=Kind.INTERSECTION) if grow else f


def _slab_full():
    """Both halves of the top, as one solid (print orientation: underside on Z=0)."""
    W = 2 * slab_half_x
    r = panel_t / 2 + slab_overhang
    s = wavy_prism(W, slab_d, r, slab_t)
    cut = []
    for sx in (-1, 1):
        for x, y in _rod_xy():
            px = sx * panel_cx
            cut.append(Pos(px, y, -fudge) * Cylinder(rod_hole / 2, slab_t + 2 * fudge, align=BASE))
            cut.append(Pos(px, y, 0) * _socket(socket_d / 2, socket_h))
    for ky in (-key_y, key_y):
        cut.append(Pos(0, ky, -fudge) * extrude(_bowtie(key_clr), key_h + 2 * fudge))
        cut.append(Pos(0, ky, -fudge) * extrude(_bowtie(key_clr + mouth_ch + fudge), mouth_ch + fudge, taper=45))
        cut.append(Pos(0, ky, key_h - key_head) * extrude(_bowtie(key_clr + key_head_lip), key_head + key_sink + fudge))
    # bin seat
    seat = extrude(bin_outline(0, seat_clr, z=slab_t - seat_depth), seat_depth + fudge)
    cut.append(seat)
    return s - cut


def _top_half_geom():
    return _slab_full() & Box(slab_half_x + 5, slab_d + 10, slab_t + 2, align=(Align.MIN, Align.CENTER, Align.MIN))


def top_half():
    """Print pose: turned 90 deg so its 306 mm depth runs along the H2D's 325 mm X."""
    return Rot(0, 0, 90) * _top_half_geom()


def _roof(r, length):
    """45 deg teardrop roof for a hole of radius r along Z at the origin, pointing +X."""
    return Rot(0, 0, -45) * Box(r, r, length, align=(Align.MIN, Align.MIN, Align.CENTER))


def _bracket_use():
    """Wall bracket in its use pose, rod centre at the origin, strip on the top's upper
    face (z = 0); the leg stands UP against the wall at +Y, so its screw is driven from
    the front in open air. Hole roofs point +X, which is up when printed."""
    tail = washer8_d / 2 + 6
    L = wall_y - rod_y                     # rod centre to the wall
    t, g = bracket_t, bracket_gusset
    prof = Polygon((-tail, 0), (L, 0), (L, bracket_leg_h), (L - t, bracket_leg_h),
                   (L - t, t + g), (L - t - g, t), (-tail, t), align=None)
    b = extrude(Plane.YZ * prof, bracket_w / 2, both=True)
    r, sr = rod_hole / 2, screw_hole / 2
    rod = Pos(0, 0, t / 2) * (Cylinder(r, 3 * t) + _roof(r, 3 * t))
    screw = Pos(0, L - t / 2, bracket_screw_z) * Rot(90, 0, 0) * (Cylinder(sr, 3 * t) + _roof(sr, 3 * t))
    return b - [rod, screw], L


def _screw_access():
    """Screwdriver path: from each bracket's screw straight forward, 200 mm."""
    out = []
    for sx in (-1, 1):
        y0 = wall_y - bracket_t - 200
        out.append(Pos(sx * panel_cx, y0, clear_h + slab_t + bracket_screw_z)
                   * Rot(-90, 0, 0) * Cylinder(driver_r, 200 - fudge, align=BASE))
    return out


def wall_bracket():
    """Print pose: on its side, so the L profile lies in the layer plane and the anti-tip
    pull bends the corner along the layers, not across them."""
    b, L = _bracket_use()
    p = Rot(0, -90, 0) * b                 # use +X -> print +Z
    bb = p.bounding_box()
    return Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * p


def bracket_assembled():
    b, L = _bracket_use()
    return [Pos(panel_cx * sx, rod_y, clear_h + slab_t) * b for sx in (-1, 1)]


def key():
    """Bow-tie key, printed head-down: elephant-foot chamfer on the head, a lead-in
    chamfer on the tip that enters the pocket."""
    h = extrude(_bowtie(key_head_lip), key_head)
    h = chamfer(h.edges().group_by(Axis.Z)[0], ef_chamfer)
    body = Pos(0, 0, key_head - fudge) * extrude(_bowtie(), key_h - key_head + fudge)
    body = chamfer(body.edges().group_by(Axis.Z)[-1], mouth_ch)
    return h + body


# === BIN ===
def _bin_size(z):
    t = z / bin_h
    return bin_w0 + (bin_w1 - bin_w0) * t, bin_r0 + (bin_r1 - bin_r0) * t


BIN_N = None


def _bin_n():
    global BIN_N
    if BIN_N is None:
        BIN_N = wave_count(bin_w0, bin_w0, bin_r0)
    return BIN_N


def bin_outline(zb, offset, z=None):
    """Bin outline at height zb (bin coordinates), offset outward, placed at z."""
    W, r = _bin_size(zb)
    return wavy_face(W, W, r, offset, _bin_n(), zb if z is None else z)


def bin():
    # rim underside: rises 1.6x what it stands out (32 deg off vertical) so even the
    # flute flanks, which flare more steeply than the base normal, stay under 45 deg
    z0 = bin_h - rim_h - rim_rise * rim_out
    outer = loft([bin_outline(0, -ef_chamfer), bin_outline(ef_chamfer, 0), bin_outline(z0, 0),
                  bin_outline(bin_h - rim_h, rim_out), bin_outline(bin_h, rim_out)], ruled=True)
    inner = loft([bin_outline(bin_floor, -bin_wall), bin_outline(bin_h + fudge, -bin_wall)], ruled=True)
    return outer - inner


# === ASSEMBLY ===
def _stack(sx, sy=0):
    parts = []
    for k in range(n_blocks):
        b = foot_block() if k == 0 else panel_block()
        parts.append(Pos(sx * panel_cx, 0, k * block_h) * b)
    return parts


def top_assembled():
    h = Pos(0, 0, clear_h) * _top_half_geom()
    return [h, Rot(0, 0, 180) * h]


def bin_assembled():
    return Pos(0, 0, seat_z) * bin()


def dock_keepout():
    return Box(dock_w, dock_d + 400, service_h, align=BASE)


def keys_assembled():
    return [Pos(0, ky, clear_h + key_h) * Rot(180, 0, 0) * key() for ky in (-key_y, key_y)]


def stand_assembled():
    return (_stack(-1) + _stack(1) + top_assembled() + bracket_assembled()
            + keys_assembled())


def assembly():
    return stand_assembled() + [bin_assembled()]


def view_with_dock():
    dock = Pos(0, wall_y - dock_d / 2, 0) * Box(dock_w, dock_d, dock_h, align=BASE)
    return assembly() + [dock]


def _clash(a_list, b):
    out = None
    for a in a_list:
        i = a & b
        if i.volume > 1e-6:
            out = i if out is None else out + i
    return out


def _clash_stack():
    """Each block against the next one up (spigot in socket), and the top block
    against the top half."""
    st = _stack(1) + [top_assembled()[0]]
    out = None
    for lo, hi in zip(st, st[1:]):
        c = _clash([lo], hi)
        if c is not None:
            out = c if out is None else out + c
    return out


def plate_small_parts():
    """Everything small on one plate (fits the P2S): 2 wall brackets, 2 keys."""
    b, k = wall_bracket(), key()
    bx = b.bounding_box().size.X + 10
    return [b, Pos(bx, 0, 0) * b, Pos(40, 110, 0) * k, Pos(40, 170, 0) * k]


# === PARTS ===
PARTS = {
    "all": assembly,
    "view_with_dock": view_with_dock,
    "panel_block": panel_block,      # print 6
    "foot_block": foot_block,        # print 2
    "top_half": top_half,            # print 2
    "bin": bin,                      # print 1
    "wall_bracket": wall_bracket,    # print 2
    "key": key,                      # print 2
    "plate_small_parts": plate_small_parts,
    "clash_dock": lambda: _clash(stand_assembled() + [bin_assembled()], dock_keepout()),
    "clash_bin_seat": lambda: _clash(top_assembled(), bin_assembled()),
    "clash_top_halves": lambda: (lambda t: t[0] & t[1])(top_assembled()),
    "clash_stack": lambda: _clash_stack(),
    "clash_brackets": lambda: _clash(bracket_assembled(), top_assembled()[0] + top_assembled()[1]),
    "clash_screw_access": lambda: _clash(_screw_access(), Part() + top_assembled() + [bin_assembled()] + bracket_assembled()),
    "clash_keys": lambda: _clash(keys_assembled(), top_assembled()[0] + top_assembled()[1] + bin_assembled()),
}
