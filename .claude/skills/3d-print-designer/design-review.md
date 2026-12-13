# Design Review — fresh-eyes peer review of a generated model

**Loading**: the reviewer sub-agent's complete brief. The author spawns the Design Review as a sub-agent and points it here. This file stands alone: to do the job you need only this file, the model `.py` path, the numbered acceptance criteria, the printer and material, and the Python that has build123d. Don't invoke the 3d-print-designer skill or read its other files, except a pattern file this checklist names.

**Budget:** one pass, about 6-8 renders and 25 tool calls, then return. Incomplete findings returned on time beat a complete list that never arrives, so stop and report if you're running long. The author has already run the build gate: every part builds, is a valid one-body manifold solid, sits on the plate and fits the printer, and every `clash_*` part is empty. Don't repeat that.

The Design Review covers what a deterministic gate cannot: **visual inspection** of the geometry (does it actually look right?), whether the mechanism/approach makes sense, the qualitative acceptance criteria, and compliance with the skill's FDM rules. It is peer critique, not the author marking its own homework: you render your own views and judge them. The gate's measurements (see [verification.md](verification.md)) are settled, and your job is everything they can't see.

You are multimodal: render the images and actually look at them. Static review of the code is necessary but not sufficient.

## How to perform a Full Review

1. **Read the model `.py` file.** Review the actual code, not a memory of it. For a long file, read the header, parameters and functions that matter, not every line.
2. **Render the views you need and look at them** (commands in [Rendering the views](#rendering-the-views) below). At minimum:
   - **An ortho/iso set** — proportion, overall shape, feature presence and counts.
   - **A section/cutaway** — internal features: do bores go all the way through? wall thickness? thread engagement? fit/interference between mating parts?
3. **Confirm the qualitative acceptance criteria** — the ones needing an eyeball rather than a measurement (correct shape, sensible mechanism, looks like what the user asked for).
4. **Walk every checklist item below**, recording PASS/FAIL with a one-line reason.
5. **Return findings** — each: severity · what · where · suggested fix.

## Rendering the views

You render these yourself, then judge them. Image pixels are not a measurement: dimensions come from the gate. Use the Python from your brief as `$PY`, quoted. The renderer sits next to this file (`<skill-dir>/render-views.py`). 768px images are enough to judge geometry.

```sh
R="<skill-dir>/render-views.py"
# Orthographic iso / front / top / right, one shared px-per-mm scale (printed)
"$PY" "$R" model.py --part base --views iso,front,top,right --out "$TMP"
# Section: cut at a plane, keep the far half, look at the cut. Cut faces are red.
"$PY" "$R" model.py --part base --views section --section y=0 --out "$TMP"
# The first layer, from below
"$PY" "$R" model.py --part base --views bottom --out "$TMP"
```

Section/cutaway is the only way to *see* internal features (bores, wall thickness, thread engagement, mating clearance): use `x=`, `y=` or `z=` through the feature. For assemblies, render the `all`/`assembly` view: each solid gets its own colour, so fit and interference are visible, and a section of it shows mating clearances. An exploded view needs an `explode*` part in the model; if there isn't one and you need it, say so in the findings. Darker faces in a render are back faces: inside-out geometry. Write all png artifacts to a scratch/temp dir, not the model folder, and clean them up.

## Full Review Checklist

**File Structure & Headers:**
- [ ] `DESCRIPTION` block with all 6 sections (what it is, physical context, design decisions, terminology map, common modifications, overall dimensions)
- [ ] `PRINT SETTINGS` block with all 7 fields (material, layer height, walls/perimeters, infill, supports, orientation, notes)
- [ ] `PARAMETERS` section at top with printer settings (nozzle_diameter, layer_height), one parameter per line
- [ ] `DERIVED CONSTANTS` section (extrusion_width, wall_thickness, fudge, tolerance, ef_chamfer)
- [ ] One function per logical part/feature
- [ ] `PARTS` dict at the bottom naming every printed part, view and clash check

**Critical Rules:**
- [ ] Material-aware: wall thickness, tolerances, and features match the selected material reference
- [ ] Print orientation: Z=0 is build plate; every printed part is modelled as printed
- [ ] Primary loads in XY plane (along layers, not across layer boundaries)
- [ ] Parameters at top: every user-adjustable dimension is a named variable with a comment — no magic numbers
- [ ] Nozzle-aware walls: all wall thicknesses are integer multiples of extrusion_width (nozzle × 1.125)
- [ ] Fudge factor, **checked cutter by cutter**: for each `-` cut, compare every cutter's start and end coordinates with the faces it passes through. A cutter that ends exactly on a face (starts at `0`, or has a length equal to the wall) is a coincident face, even if the file defines `fudge`. Unused `fudge` is a tell.
- [ ] Bottom chamfers (45°), top fillets; no sharp internal corners (min 1mm fillet for stress)
- [ ] Elephant foot compensation, **checked in the code**: find where `ef_chamfer` (or equivalent) is applied to the plate-contact outline. A parameter that is defined but never used is a FAIL.
- [ ] Holes oversized 0.2–0.3mm above nominal
- [ ] If the design uses fasteners (screws, inserts, nuts, threads), check them against [pattern-fasteners.md](pattern-fasteners.md)
- [ ] Ribs over thick walls where applicable

**Support-Free Compliance:**
- [ ] All overhangs ≤ 45° from vertical (or supports documented and justified in PRINT SETTINGS)
- [ ] Horizontal holes use teardrop profiles
- [ ] No flat unsupported undersides — chamfered or angled
- [ ] Arches use pointed (gothic) profile, not round (if applicable)
- [ ] Short spans use bridging (< material bridge limit), not overhangs
- [ ] If supports ARE needed: documented where and why in PRINT SETTINGS, contact area minimised

**build123d Correctness:**
- [ ] Boolean cuts extend beyond surfaces on all exit faces
- [ ] No coincident faces between boolean operands
- [ ] Primitives use `align` deliberately (the default centres them in Z too)
- [ ] Edges for fillets and chamfers are selected by position or axis, not by list index
- [ ] Through-holes extend with `-fudge` on entry and `+fudge` on exit

**Assembly (if multi-part):**
- [ ] Each part is a separate function
- [ ] Material-appropriate tolerance parameter defined
- [ ] `assembly()` shows parts in assembled positions
- [ ] `PARTS` lists each printed part on its own
- [ ] Print orientation documented for EACH part separately

**Mechanisms (if anything moves, flexes or latches):**
- [ ] Every moving part is held in all six directions; nothing can tip, lift or slide out of its guide
- [ ] Each part has a way into place: an assembly order, with nothing that has to pass through a solid
- [ ] End stops exist, and the travel described in comments matches the geometry (clash parts or asserts at each end of travel)
- [ ] Springs and flexures are free along their whole bending length (not fused to a neighbour), and their force beats friction and ramp angles. A ramp self-locks when steeper than about 90° − 2·atan(μ)
- [ ] No moving part sweeps through another part's volume anywhere along its travel
- [ ] Functional claims in comments are backed by an `assert`, or are flagged as unverified

**Visual / shape correctness (render and inspect — this is the review's core job):**
- [ ] No darker (back-facing) patches in the renders
- [ ] Geometry matches intent — correct overall shape, proportions, and feature counts (holes, ribs, slots, teeth)
- [ ] Section/cutaway confirms internal features: bores go all the way through, walls aren't paper-thin, threads/mechanisms engage
- [ ] Multi-part: assembled view shows correct fit — no interference, no excessive gap at mating interfaces
- [ ] Qualitative acceptance criteria met (the eyeball ones); any unmet or print-only criteria reported to the user

## Return format

Start with the exact model ID you run as (from your system prompt), or `unknown`. Then return a findings list, each: **severity · what · where · suggested fix**. State findings as critique, not commands — the author triages, fixing real issues and pushing back on findings that are wrong or out of scope. Flag any acceptance criterion that only a real print can confirm as a residual rather than passing or failing it.
