# Verification: the deterministic build gate

The gate answers "does every part build into a valid, printable solid that meets the *measurable* spec?". It's binary and reproducible. Whether it's the right shape and a good FDM design is the [Design Review](design-review.md)'s job.

## Run the gate

```sh
python "<skill-dir>/verify-model.py" model.py --build-volume 256x256x256 --export .
```

Run it with the Python that has build123d (`python -m pip install build123d` if the import fails). It runs the model file once (every module-level `assert` must pass), builds every `PARTS` entry as exact B-rep geometry, tessellates it at a 0.01mm chord tolerance, prints any `print()` output once as ECHO, then one PASS/FAIL line per part and a final `GATE: PASS` or `GATE: FAIL`. Exit status 0 means every part passed. **Run it; don't read it** (nor `fdm_model.py`, the loader it shares with the renderer and the 3MF tool). Its `--help` covers the flags: `--parts a,b`, `-D name=value` (replaces the model's top-level `name = ...` line), `--tolerance`.

What it checks, by part name (the naming convention in SKILL.md):

| Part | Passes when |
|---|---|
| printable (plain name) | Builds clean, is a **valid B-rep**, **one solid and one connected body**, **manifold** (every mesh edge shared by exactly two faces), **rests on Z=0**, fits the build volume |
| `plate_*`, `*_parts`, `*_coupons` | As printable, but several bodies are allowed |
| `clash_*`, `*interference*`, `fit` | Is **empty**: no solid over 0.001 mm³. Any overlap is a collision, reported with its volume and where it is |
| `check_*`, `verify_*`, `debug_*` | Builds; may be empty |
| `all`, `assembly*`, `explode*`, `section*`, `view*` | Builds |

"Builds clean" means the model file and the part function run without an exception; a failed `assert` reports its line and message. For printable parts it also reports sloped overhang past 45° and flat ceiling area. These don't fail the gate, since short ceilings bridge and some designs accept supports, but a non-zero overhang on a "support-free" part needs a reason. It also reports the first layer's separate regions at Z=0.1 and their areas, with a `WARN` line (never a FAIL) when small islands could lift. `--export DIR` writes each passing printable or layout part as a binary STL deliverable, named `<model>-<part>.stl`.

Fix failures in the model, not in a slicer:

- **Several bodies:** a feature floats free, e.g. teeth not overlapping their hub, or text not sunk into the face. Overlap it by `fudge`. A `Box`/`Cylinder` left at its default centred alignment is the usual cause.
- **Non-manifold edges:** solids meet only along an edge or corner. Overlap them, then clip to the outline (build123d-reference.md, "Neighbouring solids must overlap").
- **Invalid B-rep:** a fillet or chamfer that didn't fit, or a flush cut. Shrink the radius, fillet earlier, or overshoot the cutter.
- **Not on the plate:** the part isn't modelled in print orientation at Z=0 (often a centred primitive: use `align`).
- **Collision:** mating parts overlap in that pose.

## Contracts: assert what you claim

Encode every measurable acceptance criterion, and every functional claim a comment or README makes ("snaps in after 0.8mm", "clears the cam by 1mm"), as an `assert` on derived values. A violated contract then fails the gate. Compare floats with a tolerance (`abs(a - b) < 1e-6`, not `a == b`). Geometry can be measured too: `base().bounding_box().size.Z`, `part.volume`, or `(a & b).volume` for an overlap.

```python
assert insert_len <= tube_depth_max, "too deep for tube"
print("env_d", relaxed_crest_d, "env_h", insert_len)   # shown in the gate's ECHO block
```

For a mechanism, sample the motion in functions: positions and clearances at rest, mid-travel and end of travel. Assert the timing and the minimum clearances, and add `clash_*` parts that intersect each moving pair in those poses.

## Render views

```sh
python "<skill-dir>/render-views.py" model.py --part base --views iso,front,top,right,section --section y=0 --out <tmpdir>
```

Shaded orthographic PNGs (768px), one colour per solid so mating parts in an assembly view are told apart, crease and silhouette edges drawn, and cut faces red in a section. All views in one run share a pixel scale, printed as px/mm. Images are a visual check; dimensions come from the gate. Render to a temp directory and keep only images you intend to ship.

## Traceability and reporting

Trace each acceptance criterion to a gate result: a bbox, an assert or a clash part. Carry the eyeball criteria to the Design Review. Report the print-only ones ("a real M8 mates") as residuals, never silently passed. Then state what you confirmed, e.g.:

> "Verified with build123d 0.14 (gate PASS): both parts build clean, one body each, manifold, on the plate; 17.5×17.5×20.2mm and 16×16×9.6mm (within the 21mm depth limit); all asserts pass; clash_lid empty. Residual: an actual M8 mating needs a test print."

**Lightweight re-check** after a minor tweak: `--parts` with just the changed parts.

## If build123d can't be installed

It needs Python 3.10-3.13 and a pip that can reach PyPI. In a sandbox you control, install it before designing (`python -m pip install build123d`, in a venv if the system Python is managed). On the user's own machine, ask first. If it truly can't be installed, say so plainly: there is then no gate and no STL. Write the model anyway, review it statically with extra care, and give the user the one-line install plus the gate command to run themselves. Don't present the `.py` as the printable file.

Write scratch renders and logs to a temp directory, not the model folder. Quote paths that contain spaces.
