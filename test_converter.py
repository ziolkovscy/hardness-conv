# test_converter.py
# Unit tests for converter.py and profiles.py
# Run: python test_converter.py

from converter import (
    convert, get_available_types, get_range, get_core_range,
    get_range_status, waliduj_krawedz, _build_graph, _eval_wzor, _invert,
)
from profiles import PROFILES, DEFAULT_TARGET


def test_forward():
    r = convert("NON-AUSTENITIC STEELS", 250, "HV", "HRC")
    assert abs(r["wynik"] - 22.27) < 0.1, r
    assert r["status"] == "exact", r


def test_forward_monotoniczny():
    r1 = convert("NON-AUSTENITIC STEELS", 200, "HV", "HRC")
    r2 = convert("NON-AUSTENITIC STEELS", 400, "HV", "HRC")
    assert r2["wynik"] > r1["wynik"], (r1, r2)


def test_backward():
    r = convert("NON-AUSTENITIC STEELS", 22.27, "HRC", "HV")
    assert abs(r["wynik"] - 250) < 5.0, r
    assert r["status"] == "approximate", r


def test_poza_zakresem_zrodla():
    try:
        convert("NON-AUSTENITIC STEELS", 50, "HV", "HRC")
        assert False
    except ValueError as e:
        assert "outside the range" in str(e), str(e)


def test_poza_zakresem_krawedzi():
    try:
        convert("NON-AUSTENITIC STEELS", 150, "HV", "HRC")
        assert False
    except ValueError as e:
        assert "outside the range" in str(e) or "no counterpart" in str(e), str(e)


def test_w_zakresie_krawedzi():
    r = convert("NON-AUSTENITIC STEELS", 150, "HV", "HRB")
    assert r["wynik"] > 100, r
    assert r["status"] == "exact", r


def test_inwersja_zabroniona():
    try:
        convert("NON-AUSTENITIC STEELS", 30, "HRC", "HR15N")
        assert False
    except ValueError as e:
        assert "No path" in str(e) or "outside" in str(e), str(e)


def test_core_range():
    r = get_core_range("NON-AUSTENITIC STEELS", "HV")
    assert r == (100, 940), r


def test_range_status_core():
    assert get_range_status("NON-AUSTENITIC STEELS", "HV", 300) == "core"


def test_range_status_approx():
    assert get_range_status("NON-AUSTENITIC STEELS", "HBS", 500) == "approx"


def test_range_status_out():
    assert get_range_status("NON-AUSTENITIC STEELS", "HBS", 700) == "out_of_range"


def test_approx_warning():
    r = convert("NON-AUSTENITIC STEELS", 500, "HBS", "HRC")
    assert any("approximate" in w for w in r["ostrzezenia"]), r


def test_wszystkie_profile():
    for p in PROFILES:
        assert len(get_available_types(p)) >= 2, f"Profile {p} too few types"


def test_type_ranges_spojne():
    for pname, p in PROFILES.items():
        tr = p["type_ranges"]
        for (a, b, _, _, _) in p["edges"]:
            assert a in tr, f"{pname}: missing {a}"
            assert b in tr, f"{pname}: missing {b}"
        for (a, b) in p["safe_inversions"]:
            assert a in tr, f"{pname}: missing {a} (safe_inv)"
            assert b in tr, f"{pname}: missing {b} (safe_inv)"


def test_core_approx_spojne():
    for pname, p in PROFILES.items():
        for typ, tr in p["type_ranges"].items():
            core = tr.get("core")
            approx = tr.get("approx", core)
            if core and approx:
                assert approx[0] <= core[0] and core[1] <= approx[1], (
                    f"{pname} {typ}: core {core} not within approx {approx}"
                )


def test_default_target():
    for pname, target in DEFAULT_TARGET.items():
        assert pname in PROFILES
        assert target in PROFILES[pname]["type_ranges"]


def test_copper_warianty():
    typy = get_available_types("COPPER, NOS. 102 TO 142 INCLUSIVE")
    for t in ["HR15T_0.25", "HR15T_0.51", "HR15T_1.02",
              "HR30T_1.02", "HR45T_1.02", "HRB_1.02", "HRF_1.02",
              "HBS_10_500_15_2.03", "HBS_2_20_15_1.02"]:
        assert t in typy, f"Missing {t} in COPPER"


def test_copper_konwersja():
    r = convert("COPPER, NOS. 102 TO 142 INCLUSIVE", 60, "HR15T_0.25", "HV_1")
    assert r["wynik"] > 0, r


def test_nickel_approx_ujemne():
    r = convert("NICKEL AND HIGH-NICKEL ALLOYS", -0.5, "HR45N", "HV_1.5_10_30")
    assert r["wynik"] > 0, r


def test_aluminum_bez_approx():
    for typ, tr in PROFILES["WROUGHT ALUMINUM PRODUCTS"]["type_ranges"].items():
        assert tr["core"] == tr["approx"], f"{typ}: approx != core"


def test_white_iron_approx():
    assert get_range_status("ALLOYED WHITE IRON", "HBW", 700) == "approx"


def test_eval_wzor():
    assert abs(_eval_wzor("2*x + 1", 3) - 7) < 1e-6


def test_eval_wzor_inv():
    assert abs(_eval_wzor("INV: 2*x + 1", 3) - 1/7) < 1e-6


def test_invert():
    r = _invert(lambda x: x * 2, 10, 0, 20)
    assert abs(r - 5) < 1e-6, r


def test_build_graph():
    g = _build_graph(PROFILES["NON-AUSTENITIC STEELS"])
    assert "HV" in g and "HRC" in g


# --- NOWE: waliduj_krawedz (w converter.py) ---

def test_waliduj_krawedz_ok():
    r = waliduj_krawedz("NON-AUSTENITIC STEELS", "HV", "HRB", 150)
    assert r == (100, 240), r


def test_waliduj_krawedz_out():
    try:
        waliduj_krawedz("NON-AUSTENITIC STEELS", "HV", "HRC", 150)
        assert False
    except ValueError as e:
        assert "outside the range" in str(e), str(e)


def test_waliduj_krawedz_inwersja():
    # HRC → HV — edge HV → HRC (238–940), więc walidacja zakresu HV
    r = waliduj_krawedz("NON-AUSTENITIC STEELS", "HRC", "HV", 500)
    assert r == (238, 940), r


def test_waliduj_krawedz_brak():
    r = waliduj_krawedz("NON-AUSTENITIC STEELS", "HRB", "HR15N", 50)
    assert r is None, r


# --- NOWE: segmenty wykresu (app.py logika — test bez streamlit) ---

def test_segmenty_hbs_hra():
    """
    HBS → HRA — powinny być 2 segmenty (HBS → HRB → HRA i HBS → HRC → HRA).
    Test logiki bez streamlit — używamy convert() i grupujemy po path.
    """
    profil = "NON-AUSTENITIC STEELS"
    src, dst = "HBS", "HRA"
    n = 100
    zr = get_range(profil, src)
    punkty = []
    for i in range(n):
        x = zr[0] + (zr[1] - zr[0]) * i / (n - 1)
        try:
            r = convert(profil, x, src, dst)
            punkty.append((x, r["wynik"], tuple(r["sciezka"])))
        except ValueError:
            pass
    paths = set(p[2] for p in punkty)
    assert len(paths) >= 2, f"Expected >=2 paths, got {paths}"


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
        test_waliduj_krawedz_ok,
        test_waliduj_krawedz_out,
        test_waliduj_krawedz_inwersja,
        test_waliduj_krawedz_brak,
        test_segmenty_hbs_hra,
    ]
    for t in tests:
        try:
            t()
            print(f"✅ {t.__name__}")
        except AssertionError as e:
            print(f"❌ {t.__name__}: {e}")
        except Exception as e:
            print(f"❌ {t.__name__}: {type(e).__name__}: {e}")
    print(f"\n{len(tests)} tests — done.")