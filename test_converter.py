# test_converter.py
# Testy jednostkowe dla converter.py i profiles.py
# Uruchomienie: python test_converter.py

from converter import (
    convert, get_available_types, get_range, get_core_range,
    get_range_status, _build_graph, _eval_wzor, _invert,
)
from profiles import PROFILES, DEFAULT_TARGET


# ============================================================
# TESTY PODSTAWOWE — konwersja
# ============================================================

def test_forward():
    """HV → HRC — forward, w core."""
    r = convert("NON-AUSTENITIC STEELS", 250, "HV", "HRC")
    assert abs(r["wynik"] - 22.27) < 0.1, r
    assert r["status"] == "dokładne", r


def test_forward_monotoniczny():
    """HV → HRC — większe HV → większe HRC."""
    r1 = convert("NON-AUSTENITIC STEELS", 200, "HV", "HRC")
    r2 = convert("NON-AUSTENITIC STEELS", 400, "HV", "HRC")
    assert r2["wynik"] > r1["wynik"], (r1, r2)


def test_backward():
    """HRC → HV — inwersja."""
    r = convert("NON-AUSTENITIC STEELS", 22.27, "HRC", "HV")
    assert abs(r["wynik"] - 250) < 5.0, r
    assert r["status"] == "przybliżone", r


# ============================================================
# TESTY — walidacja zakresu (per krawędź)
# ============================================================

def test_poza_zakresem_zrodla():
    """HV = 50 — poza type_ranges (100–940)."""
    try:
        convert("NON-AUSTENITIC STEELS", 50, "HV", "HRC")
        assert False, "powinien rzucić ValueError"
    except ValueError as e:
        assert "poza zakresem" in str(e), str(e)


def test_poza_zakresem_krawedzi():
    """HV = 150 → HRC — HV w type_ranges (100–940), ale poza krawędzią HV → HRC (238–940)."""
    try:
        convert("NON-AUSTENITIC STEELS", 150, "HV", "HRC")
        assert False, "powinien rzucić ValueError"
    except ValueError as e:
        assert "poza zakresem" in str(e) or "nie ma odpowiednika" in str(e), str(e)


def test_w_zakresie_krawedzi():
    """HV = 150 → HRB — w krawędzi HV → HRB (100–240)."""
    r = convert("NON-AUSTENITIC STEELS", 150, "HV", "HRB")
    assert r["wynik"] > 100, r
    assert r["status"] == "dokładne", r


def test_inwersja_zabroniona():
    """HRC → HR15N — inwersja zabroniona (wielomian 3. st.)."""
    try:
        convert("NON-AUSTENITIC STEELS", 30, "HRC", "HR15N")
        assert False, "powinien rzucić ValueError"
    except ValueError as e:
        assert "Nie znaleziono" in str(e) or "poza zakresem" in str(e), str(e)


# ============================================================
# TESTY — core / approx
# ============================================================

def test_core_range():
    """get_core_range — zwraca core."""
    r = get_core_range("NON-AUSTENITIC STEELS", "HV")
    assert r == (100, 940), r


def test_range_status_core():
    """HV = 300 — w core."""
    s = get_range_status("NON-AUSTENITIC STEELS", "HV", 300)
    assert s == "core", s


def test_range_status_approx():
    """HBS = 500 — w approx (poza core 226–451, ale w approx 226–500)."""
    s = get_range_status("NON-AUSTENITIC STEELS", "HBS", 500)
    assert s == "approx", s


def test_range_status_out():
    """HBS = 700 — poza approx."""
    s = get_range_status("NON-AUSTENITIC STEELS", "HBS", 700)
    assert s == "out_of_range", s


def test_approx_warning():
    """HBS = 500 → HRC — ostrzeżenie o approx."""
    r = convert("NON-AUSTENITIC STEELS", 500, "HBS", "HRC")
    assert any("przybliżonym" in w for w in r["ostrzezenia"]), r


# ============================================================
# TESTY — profile i typy
# ============================================================

def test_wszystkie_profile():
    """Każdy profil ma co najmniej 2 typy."""
    for p in PROFILES:
        typy = get_available_types(p)
        assert len(typy) >= 2, f"Profil {p} ma za mało typów"


def test_type_ranges_spojne():
    """Każdy typ w edges/safe_inversions musi być w type_ranges."""
    for pname, p in PROFILES.items():
        tr = p["type_ranges"]
        for (a, b, _, _, _) in p["edges"]:
            assert a in tr, f"{pname}: brak {a} w type_ranges"
            assert b in tr, f"{pname}: brak {b} w type_ranges"
        for (a, b) in p["safe_inversions"]:
            assert a in tr, f"{pname}: brak {a} w type_ranges (safe_inv)"
            assert b in tr, f"{pname}: brak {b} w type_ranges (safe_inv)"


def test_core_approx_spojne():
    """core ⊆ approx dla każdego typu."""
    for pname, p in PROFILES.items():
        for typ, tr in p["type_ranges"].items():
            core = tr.get("core")
            approx = tr.get("approx", core)
            if core and approx:
                assert approx[0] <= core[0] and core[1] <= approx[1], (
                    f"{pname} {typ}: core {core} nie jest ⊆ approx {approx}"
                )


def test_default_target():
    """DEFAULT_TARGET — każdy profil ma domyślny cel, który jest osiągalny."""
    for pname, target in DEFAULT_TARGET.items():
        assert pname in PROFILES, f"Brak profilu {pname}"
        assert target in PROFILES[pname]["type_ranges"], (
            f"{pname}: DEFAULT_TARGET {target} nie jest w type_ranges"
        )


# ============================================================
# TESTY — warianty grubości (COPPER)
# ============================================================

def test_copper_warianty():
    """COPPER — warianty grubości (E1)."""
    typy = get_available_types("COPPER, NOS. 102 TO 142 INCLUSIVE")
    for t in ["HR15T_0.25", "HR15T_0.51", "HR15T_1.02",
              "HR30T_1.02", "HR45T_1.02", "HRB_1.02", "HRF_1.02",
              "HBS_10_500_15_2.03", "HBS_2_20_15_1.02"]:
        assert t in typy, f"Brak {t} w COPPER"


def test_copper_konwersja():
    """COPPER — HR15T_0.25 → HV_1."""
    r = convert("COPPER, NOS. 102 TO 142 INCLUSIVE", 60, "HR15T_0.25", "HV_1")
    assert r["wynik"] > 0, r


# ============================================================
# TESTY — NICKEL (approx z ujemnymi)
# ============================================================

def test_nickel_approx_ujemne():
    """NICKEL — HR45N approx z ujemną wartością."""
    r = convert("NICKEL AND HIGH-NICKEL ALLOYS", -0.5, "HR45N", "HV_1.5_10_30")
    assert r["wynik"] > 0, r


# ============================================================
# TESTY — WROUGHT ALUMINUM (bez approx)
# ============================================================

def test_aluminum_bez_approx():
    """WROUGHT ALUMINUM — brak approx."""
    for typ, tr in PROFILES["WROUGHT ALUMINUM PRODUCTS"]["type_ranges"].items():
        assert tr["core"] == tr["approx"], f"{typ}: approx != core"


# ============================================================
# TESTY — ALLOYED WHITE IRON
# ============================================================

def test_white_iron_approx():
    """ALLOYED WHITE IRON — HBW approx 357–903."""
    s = get_range_status("ALLOYED WHITE IRON", "HBW", 700)
    assert s == "approx", s


# ============================================================
# TESTY — funkcje pomocnicze
# ============================================================

def test_eval_wzor():
    """_eval_wzor — prosty wzór."""
    assert abs(_eval_wzor("2*x + 1", 3) - 7) < 1e-6


def test_eval_wzor_inv():
    """_eval_wzor — INV:."""
    assert abs(_eval_wzor("INV: 2*x + 1", 3) - 1/7) < 1e-6


def test_invert():
    """_invert — bisekcja."""
    r = _invert(lambda x: x * 2, 10, 0, 20)
    assert abs(r - 5) < 1e-6, r


def test_build_graph():
    """_build_graph — graf ma krawędzie."""
    g = _build_graph(PROFILES["NON-AUSTENITIC STEELS"])
    assert "HV" in g
    assert "HRC" in g


# ============================================================
# URUCHOMIENIE
# ============================================================

if __name__ == "__main__":
    tests = [
        test_forward,
        test_forward_monotoniczny,
        test_backward,
        test_poza_zakresem_zrodla,
        test_poza_zakresem_krawedzi,
        test_w_zakresie_krawedzi,
        test_inwersja_zabroniona,
        test_core_range,
        test_range_status_core,
        test_range_status_approx,
        test_range_status_out,
        test_approx_warning,
        test_wszystkie_profile,
        test_type_ranges_spojne,
        test_core_approx_spojne,
        test_default_target,
        test_copper_warianty,
        test_copper_konwersja,
        test_nickel_approx_ujemne,
        test_aluminum_bez_approx,
        test_white_iron_approx,
        test_eval_wzor,
        test_eval_wzor_inv,
        test_invert,
        test_build_graph,
    ]
    for t in tests:
        try:
            t()
            print(f"✅ {t.__name__}")
        except AssertionError as e:
            print(f"❌ {t.__name__}: {e}")
        except Exception as e:
            print(f"❌ {t.__name__}: {type(e).__name__}: {e}")
    print(f"\n{len(tests)} testów — gotowe.")