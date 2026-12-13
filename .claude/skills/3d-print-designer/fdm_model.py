"""fdm_model.py: load a Python (build123d) model file and turn its parts into meshes.

Shared by verify-model.py, render-views.py and make-bambu-3mf.py. Not a design library:
models don't import it. A model file is plain Python that defines, at top level:

    PARTS = {"all": assembly, "base": base, "clash_lid": clash_lid}

mapping each part name to a zero-argument function that returns a build123d shape
(Part, Solid, Compound, a BuildPart builder, a list of shapes) or None for "empty".
Module-level `assert` statements are the model's contracts; `print()` output is its echo.

`-D name=value` overrides replace the first top-level `name = ...` line before the file
runs, like OpenSCAD's -D, so derived values follow the override.
"""

import contextlib
import io
import os
import re
import sys
import traceback

KINDS = [("view", r"^(all$|assembl|explod|section|cutaway|preview|view)"),
         ("clash", r"^(fit|clash.*|.*interfer.*|.*collision.*)$"),
         ("diag", r"^(check|verify|debug|probe)|_check$"),
         ("layout", r"^(plate|layout|print|bed|build)|parts$|coupons$")]


class ModelError(Exception):
    pass


def kind_of(part):
    for kind, pat in KINDS:
        if part is not None and re.search(pat, part, re.I):
            return kind
    return "printable"


def apply_defines(src, defines):
    for d in defines or []:
        if "=" not in d:
            raise ModelError("-D needs name=value, got %r" % d)
        name, value = (s.strip() for s in d.split("=", 1))
        pat = re.compile(r"^%s[ \t]*(:[^=\n]*)?=(?!=)[^\n]*$" % re.escape(name), re.M)
        if not pat.search(src):
            raise ModelError("-D %s: no top-level `%s = ...` line in the model" % (name, name))
        src = pat.sub(lambda m: "%s = %s" % (name, value), src, count=1)
    return src


def _short_tb(path):
    """The model's own frames of the current exception, as 'line N: message'."""
    et, ev, tb = sys.exc_info()
    lines = [f"line {fr.lineno}" for fr in traceback.extract_tb(tb)
             if os.path.abspath(fr.filename) == os.path.abspath(path)]
    msg = "%s: %s" % (et.__name__, ev) if str(ev) else et.__name__
    return (lines[-1] + ": " if lines else "") + msg


def load_model(path, defines=None):
    """Run the model file; return (namespace, echo lines). Raises ModelError on failure,
    with the echo so far and the failing line (a failed assert is a contract failure)."""
    path = os.path.abspath(path)
    with open(path, encoding="utf-8") as f:
        src = apply_defines(f.read(), defines)
    ns = {"__name__": "__fdm_model__", "__file__": path}
    out = io.StringIO()
    sys.path.insert(0, os.path.dirname(path))
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(src, path, "exec"), ns)
    except BaseException:  # noqa: BLE001 - report any model failure, incl. SystemExit
        raise ModelError(_short_tb(path) + _echo_suffix(out))
    finally:
        sys.path.remove(os.path.dirname(path))
    parts = ns.get("PARTS")
    if not isinstance(parts, dict) or not parts:
        raise ModelError("the model defines no PARTS dict ({'name': function, ...})")
    return ns, out.getvalue().splitlines()


def _echo_suffix(out):
    tail = out.getvalue().strip().splitlines()[-5:]
    return ("\n  echo before the failure:\n    " + "\n    ".join(tail)) if tail else ""


def build_part(ns, name):
    """Call PARTS[name](); return (shape or None, echo lines). Raises ModelError."""
    fn = ns["PARTS"].get(name)
    if fn is None:
        raise ModelError("no part %r; PARTS has: %s" % (name, ", ".join(ns["PARTS"])))
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            res = fn() if callable(fn) else fn
    except BaseException:  # noqa: BLE001
        raise ModelError(_short_tb(ns["__file__"]) + _echo_suffix(out))
    return normalize(res), out.getvalue().splitlines()


def normalize(res):
    import build123d as bd
    if res is None:
        return None
    if hasattr(res, "part") and not isinstance(res, bd.Shape):  # a BuildPart builder
        res = res.part
    if isinstance(res, (list, tuple)):
        items = [normalize(r) for r in res]
        items = [r for r in items if r is not None]
        return bd.Compound(children=items) if items else None
    if not isinstance(res, bd.Shape):
        raise ModelError("part returned %s, not a build123d shape" % type(res).__name__)
    if res.wrapped is None or not res.solids():
        return None
    return res


def solids_volume(shape):
    return sum(s.volume for s in shape.solids()) if shape is not None else 0.0


def tessellate(shape, tol=0.01, ang=0.2):
    """Shape -> (verts, tris): vertices merged across faces (OCCT shares each edge's
    discretisation, so equal points are equal to 1e-6 mm), degenerate triangles dropped."""
    v, t = shape.tessellate(tol, ang)
    index, verts, remap = {}, [], []
    for p in v:
        key = (round(p.X, 6), round(p.Y, 6), round(p.Z, 6))
        if key not in index:
            index[key] = len(verts)
            verts.append(key)
        remap.append(index[key])
    tris = []
    for a, b, c in t:
        a, b, c = remap[a], remap[b], remap[c]
        if a != b and b != c and a != c:
            tris.append((a, b, c))
    return verts, tris


def tris_as_text(verts, tris):
    """Triangles as 9-tuples of fixed-precision strings: equal points compare equal."""
    txt = ["%.6f" % x for v in verts for x in v]
    return [tuple(txt[3 * i + k] for i in tri for k in range(3)) for tri in tris]


def versions():
    import build123d as bd
    try:
        from OCP import __version__ as ocp
    except Exception:  # noqa: BLE001
        ocp = "?"
    return "build123d %s, OCP %s, Python %s" % (getattr(bd, "__version__", "?"), ocp,
                                                 sys.version.split()[0])


def require_build123d():
    try:
        import build123d  # noqa: F401
    except ImportError:
        sys.exit("build123d is not installed for %s. Install it: %s -m pip install build123d "
                 "(Python 3.10-3.13; a venv is best)" % (sys.executable, os.path.basename(sys.executable)))
