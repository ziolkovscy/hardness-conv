# converter.py
import math
from collections import deque
from display_names import DISPLAY_NAMES
from profiles import PROFILES

def _eval_wzor(wzor, x):
    inv = wzor.startswith("INV:")
    expr = wzor[4:].strip() if inv else wzor.strip()
    val = eval(expr, {"__builtins__": {}}, {"x": x, "math": math})
    if inv:
        if val == 0:
            raise ZeroDivisionError("INV: division by zero")
        val = 1.0 / val
    return val

def _invert(fn, target, lo, hi, tol=1e-6, max_iter=200):
    f_lo = fn(lo) - target
    f_hi = fn(hi) - target
    if f_lo * f_hi > 0:
        raise ValueError(f"No solution in [{lo},{hi}] for target={target}")
    for _ in range(max_iter):
        mid = (lo + hi) / 2
        f_mid = fn(mid) - target
        if abs(f_mid) < tol:
            return mid
        if f_lo * f_mid < 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2

def _build_graph(profile):
    g = {}
    for (a, b, wzor, zakres, status) in profile["edges"]:
        fn = lambda x, w=wzor: _eval_wzor(w, x)
        g.setdefault(a, []).append((b, fn, False, status, zakres))
    for (a, b), zakres in profile["safe_inversions"].items():
        for (fa, fb, wzor, zr, status) in profile["edges"]:
            if fa == b and fb == a:
                fn = lambda x, w=wzor: _eval_wzor(w, x)
                g.setdefault(a, []).append((b, fn, True, status, zakres))
                break
    return g

def get_available_types(profile_name):
    return sorted(PROFILES[profile_name]["type_ranges"].keys())

def get_range(profile_name, typ):
    """Returns (lo, hi) — full range (approx if exists, otherwise core)."""
    tr = PROFILES[profile_name]["type_ranges"].get(typ)
    if not tr:
        return None
    return tr.get("approx", tr.get("core"))

def get_core_range(profile_name, typ):
    """Returns (lo, hi) — core range."""
    tr = PROFILES[profile_name]["type_ranges"].get(typ)
    if not tr:
        return None
    return tr.get("core")

def get_range_status(profile_name, typ, value):
    """
    Returns status:
      "core"          — in core (exact)
      "approx"        — in approx, outside core (approximate)
      "out_of_range"  — outside approx (error)
    """
    tr = PROFILES[profile_name]["type_ranges"].get(typ)
    if not tr:
        return "core"
    core = tr.get("core")
    approx = tr.get("approx", core)
    if core and core[0] <= value <= core[1]:
        return "core"
    if approx and approx[0] <= value <= approx[1]:
        return "approx"
    return "out_of_range"

def waliduj_krawedz(profile_name, src, dst, value):
    """
    Per-edge validation (src → dst) if the edge exists.
    Returns (lo, hi) or None (if no edge).
    Raises ValueError if value is outside edge range.
    """
    profile = PROFILES[profile_name]
    for (a, b, wzor, zakres, status) in profile["edges"]:
        if a == src and b == dst:
            lo, hi = zakres
            if not (lo <= value <= hi):
                raise ValueError(
                    f"Value {value} {src} is outside the range for "
                    f"{src} → {dst} (range: {lo}–{hi})"
                )
            return (lo, hi)
    for (a, b, wzor, zakres, status) in profile["edges"]:
        if a == dst and b == src:
            lo, hi = zakres
            if not (lo <= value <= hi):
                raise ValueError(
                    f"Value {value} {src} is outside the range for "
                    f"{src} → {dst} (range: {lo}–{hi})"
                )
            return (lo, hi)
    return None

def convert(profile_name, value, src, dst, max_hops=2):
    if src == dst:
        return {"wynik": value, "sciezka": [src], "status": "no_conversion", "ostrzezenia": []}

    profile = PROFILES[profile_name]

    zr = get_range(profile_name, src)
    if zr and not (zr[0] <= value <= zr[1]):
        raise ValueError(
            f"Value {value} is outside the range for {src} in profile '{profile_name}' "
            f"(range: {zr[0]}–{zr[1]})"
        )

    warnings = []
    status_zakres = get_range_status(profile_name, src, value)
    if status_zakres == "approx":
        warnings.append(
            f"Value {value} {src} is in the approximate range (outside core) — result may be inaccurate"
        )

    graph = _build_graph(profile)
    queue = deque([(src, value, [src], "forward")])
    visited = {src}

    while queue:
        node, val, path, tryb = queue.popleft()
        if len(path) - 1 >= max_hops:
            continue

        for (nxt, fn, backward, status, zakres) in graph.get(node, []):
            if nxt in visited:
                continue

            if backward and status == "inwersja_zabroniona":
                warnings.append(f"Skipped inversion {node}→{nxt} (non-monotonic)")
                continue

            try:
                if not backward:
                    new_val = fn(val)
                    new_tryb = "forward"
                else:
                    lo, hi = zakres
                    new_val = _invert(fn, val, lo, hi)
                    new_tryb = "inversion"
            except (ValueError, ZeroDivisionError):
                continue

            new_path = path + [nxt]
            if nxt == dst:
                if len(new_path) > 2:
                    path_labels = " → ".join(DISPLAY_NAMES.get(t, t) for t in new_path)
                    warnings.append(f"Multi-step path {path_labels} \n approximate result")
                status_out = "exact" if (not backward and len(new_path) == 2 and status_zakres == "core") else "approximate"
                return {
                    "wynik": new_val,
                    "sciezka": new_path,
                    "status": status_out,
                    "ostrzezenia": warnings,
                }

            visited.add(nxt)
            queue.append((nxt, new_val, new_path, new_tryb))

    graph_src = graph.get(src, [])
    if any(backward and status != "inwersja_zabroniona"
           for (_, _, backward, status, _) in graph_src):
        raise ValueError(
            f"Value {value} {src} has no counterpart in the inversion range "
            f"for '{profile_name}' (outside formula validity)"
        )
    dostepne = [n for (n, _, _, _, _) in graph_src]
    raise ValueError(
        f"No path found {src} → {dst} in profile '{profile_name}'. "
        f"Available from {src}: {dostepne}"
    )