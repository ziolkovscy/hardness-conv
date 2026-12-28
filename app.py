# app.py
import streamlit as st
import pandas as pd
import altair as alt
from profiles import PROFILES, DEFAULT_TARGET
from converter import (
    convert, get_available_types, get_range, get_core_range,
    get_range_status, _build_graph
)
from display_names import DISPLAY_NAMES
from theme import THEME
from layout import LAYOUT
from collections import deque

st.set_page_config(page_title=THEME["title"], layout="wide")

# --- FONTY ---
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;500;600&family=Noto+Serif:wght@400;500&family=Noto+Sans+Mono:wght@400;500&family=Noto+Sans+Symbols:wght@400&display=swap" rel="stylesheet">
""", unsafe_allow_html=True)

# --- CSS ---
st.markdown("""
<style>
:root {
    --ind-bg: #f5f5f5;
    --ind-bg-focus: #ffffff;
    --ind-border: #c0c0c0;
    --ind-border-focus: #c0c0c0;
    --ind-text: #1a1a1a;
    --ind-icon: #1a1a1a;
    --ind-btn-bg: #1a1a1a;
    --ind-btn-text: #ffffff;
    --ind-focus-ring: rgba(0,0,0,0);
}
@media (prefers-color-scheme: dark) {
    :root {
        --ind-bg: #2a2a2a;
        --ind-bg-focus: #333333;
        --ind-border: #555555;
        --ind-border-focus: #555555;
        --ind-text: #e8e8e8;
        --ind-icon: #e8e8e8;
        --ind-btn-bg: #e8e8e8;
        --ind-btn-text: #1a1a1a;
        --ind-focus-ring: rgba(0,0,0,0);
    }
}
html[data-theme="dark"] {
    --ind-bg: #2a2a2a;
    --ind-bg-focus: #333333;
    --ind-border: #555555;
    --ind-border-focus: #555555;
    --ind-text: #e8e8e8;
    --ind-icon: #e8e8e8;
    --ind-btn-bg: #e8e8e8;
    --ind-btn-text: #1a1a1a;
    --ind-focus-ring: rgba(0,0,0,0);
}
html, body, [class*="css"] {
    font-family: 'Noto Sans', sans-serif !important;
}
code, pre, .stCode, div[data-testid="stNumberInput"] input {
    font-family: 'Noto Sans Mono', monospace !important;
}

/* --- STRONA --- */
.block-container {
    max-width: 1040px !important;
    margin-left: auto !important;
    margin-right: auto !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
}

/* --- GŁÓWNY UKŁAD: Data | Result (480 + 480) --- */
div[data-testid="stHorizontalBlock"]:first-of-type {
    gap: 1.5rem !important;
    justify-content: center !important;
    margin-left: auto !important;
    margin-right: auto !important;
    flex-wrap: nowrap !important;
}
div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(1) {
    max-width: 480px !important;
    min-width: 480px !important;
    flex: 0 0 480px !important;
    overflow: visible !important;
}
div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(2) {
    max-width: 480px !important;
    min-width: 480px !important;
    flex: 0 0 480px !important;
}

/* --- ZAGNIEŻDŻONE KOLUMNY w Data: 50/50 --- */
div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(1) div[data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-wrap: nowrap !important;
    width: 100% !important;
    max-width: 480px !important;
    gap: 12px !important;
    margin: 0 !important;
}
div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(1) div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
    flex: 0 0 calc(50% - 6px) !important;
    max-width: calc(50% - 6px) !important;
    min-width: 0 !important;
    width: calc(50% - 6px) !important;
    padding: 0 !important;
}

/* --- SELECTBOX --- */
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background-color: var(--ind-bg) !important;
    border: 1px solid var(--ind-border) !important;
    border-radius: 0.5rem !important;
    color: var(--ind-text) !important;
    box-shadow: none !important;
    outline: none !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] span,
div[data-testid="stSelectbox"] div[data-baseweb="select"] div,
div[data-testid="stSelectbox"] div[data-baseweb="select"] input {
    color: var(--ind-text) !important;
    background-color: transparent !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus,
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-within,
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-visible {
    border: 1px solid var(--ind-border-focus) !important;
    background-color: var(--ind-bg-focus) !important;
    box-shadow: 0 0 0 2px var(--ind-focus-ring) !important;
    outline: none !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] svg {
    fill: var(--ind-icon) !important;
    color: var(--ind-icon) !important;
}

/* --- NUMBER INPUT --- */
div[data-testid="stNumberInput"] > div,
div[data-testid="stNumberInput"] div[data-baseweb="input"],
div[data-testid="stNumberInput"] div[data-baseweb="base-input"] {
    border-radius: 0.5rem !important;
    background-color: var(--ind-bg) !important;
    border-color: var(--ind-border) !important;
    box-shadow: none !important;
}
div[data-testid="stNumberInput"] div[data-baseweb="input"]:focus,
div[data-testid="stNumberInput"] div[data-baseweb="input"]:focus-within,
div[data-testid="stNumberInput"] div[data-baseweb="base-input"]:focus,
div[data-testid="stNumberInput"] div[data-baseweb="base-input"]:focus-within {
    border: 1px solid var(--ind-border-focus) !important;
    background-color: var(--ind-bg-focus) !important;
    box-shadow: 0 0 0 2px var(--ind-focus-ring) !important;
    outline: none !important;
}
div[data-testid="stNumberInput"] input {
    border: 1px solid var(--ind-border) !important;
    border-radius: 0.5rem !important;
    background-color: var(--ind-bg) !important;
    color: var(--ind-text) !important;
    font-family: 'Noto Sans Mono', monospace !important;
    font-size: 15px !important;
    padding: 8px 12px !important;
    box-shadow: none !important;
    outline: none !important;
}
div[data-testid="stNumberInput"] input:focus,
div[data-testid="stNumberInput"] input:focus-visible {
    border: 1px solid var(--ind-border-focus) !important;
    background-color: var(--ind-bg-focus) !important;
    box-shadow: 0 0 0 2px var(--ind-focus-ring) !important;
    outline: none !important;
}
div[data-testid="stNumberInput"] button {
    border-radius: 0.5rem !important;
    border: 1px solid var(--ind-border) !important;
    background-color: var(--ind-bg) !important;
    color: var(--ind-text) !important;
    font-weight: 400 !important;
    font-size: 16px !important;
    line-height: 1 !important;
    padding: 2px 8px !important;
}
div[data-testid="stNumberInput"] button svg {
    fill: var(--ind-icon) !important;
    color: var(--ind-icon) !important;
    stroke: var(--ind-icon) !important;
    width: 14px !important;
    height: 14px !important;
    stroke-width: 0.0 !important;
}
div[data-testid="stNumberInput"] button:hover {
    background-color: var(--ind-bg-focus) !important;
    border-color: var(--ind-border-focus) !important;
}

/* --- BUTTON --- */
div[data-testid="stButton"] button {
    border-radius: 0.5rem !important;
    border: 1px solid #ffffff !important;
    background-color: var(--ind-btn-bg) !important;
    color: var(--ind-btn-text) !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em !important;
    text-transform: uppercase !important;
    font-size: 13px !important;
    padding: 8px 20px !important;
}
div[data-testid="stButton"] button:hover {
    opacity: 0.85 !important;
}
div[data-testid="stButton"] button:focus,
div[data-testid="stButton"] button:focus-visible {
    border: 1px solid var(--ind-border-focus) !important;
    box-shadow: 0 0 0 2px var(--ind-focus-ring) !important;
    outline: none !important;
}

/* --- ALERTY: 480 px --- */
div[data-testid="stAlert"],
div[data-testid="stAlertContainer"],
div[data-testid="stNotification"] {
    max-width: 480px !important;
    width: 480px !important;
    margin-left: 0 !important;
    margin-right: auto !important;
    box-sizing: border-box !important;
    border-radius: 0.5rem !important;
}

/* --- RESPONSYWNOŚĆ: mobile < 600px --- */
@media (max-width: 600px) {
    .block-container {
        padding-left: 0.5rem !important;
        padding-right: 0.5rem !important;
        max-width: 100% !important;
    }
    div[data-testid="stHorizontalBlock"],
    div[data-testid="stHorizontalBlock"]:first-of-type {
        flex-wrap: wrap !important;
        gap: 0.5rem !important;
        width: 100% !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(1),
    div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(2) {
        max-width: 100% !important;
        min-width: 100% !important;
        flex: 1 1 100% !important;
        width: 100% !important;
    }
    div[data-testid="stSelectbox"],
    div[data-testid="stNumberInput"],
    div[data-testid="stAlert"],
    div[data-testid="stAlertContainer"],
    div[data-testid="stNotification"] {
        max-width: 100% !important;
        width: 100% !important;
    }
    div[data-testid="stArrowVegaLiteChart"] {
        max-width: 100% !important;
        width: 100% !important;
    }
}
</style>
""", unsafe_allow_html=True)

# --- FUNKCJE ---
def fmt(t):
    return DISPLAY_NAMES.get(t, t)

def pl_num(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")

def waliduj_krawedz(profil, src, dst, wartosc):
    """
    Walidacja per krawędź src → dst (jeśli istnieje).
    Zwraca (lo, hi) albo None (jeśli brak krawędzi).
    Rzuca ValueError, jeśli wartość poza zakresem krawędzi.
    """
    for (a, b, wzor, zakres, status) in PROFILES[profil]["edges"]:
        if a == src and b == dst:
            lo, hi = zakres
            if not (lo <= wartosc <= hi):
                raise ValueError(
                    f"Value {wartosc} {fmt(src)} is outside the range for "
                    f"{fmt(src)} → {fmt(dst)} (range: {lo}–{hi})"
                )
            return (lo, hi)
    for (a, b, wzor, zakres, status) in PROFILES[profil]["edges"]:
        if a == dst and b == src:
            lo, hi = zakres
            if not (lo <= wartosc <= hi):
                raise ValueError(
                    f"Value {wartosc} {fmt(src)} is outside the range for "
                    f"{fmt(src)} → {fmt(dst)} (range: {lo}–{hi})"
                )
            return (lo, hi)
    return None

def osiagalne(profil, src):
    graph = _build_graph(PROFILES[profil])
    visited = {src}
    queue = deque([(src, 0)])
    while queue:
        node, depth = queue.popleft()
        if depth >= 2:
            continue
        for (nxt, fn, backward, status, zakres) in graph.get(node, []):
            if nxt in visited:
                continue
            if backward and status == "inwersja_zabroniona":
                continue
            visited.add(nxt)
            queue.append((nxt, depth + 1))
    return visited

@st.cache_data
def generuj_krzywa(profil, src, dst, n):
    zr = get_range(profil, src)
    if not zr:
        return None
    lo, hi = zr
    punkty = []
    for i in range(n):
        x = lo + (hi - lo) * i / (n - 1)
        try:
            r = convert(profil, x, src, dst)
            punkty.append({"x": round(x, 2), "y": round(r["wynik"], 2)})
        except ValueError:
            pass
    if not punkty:
        return None
    return pd.DataFrame(punkty)

def rysuj_wykres(df, src_label, dst_label, height=420, width=480,
                 punkt_x=None, punkt_y=None):
    base = (
        alt.Chart(df)
        .mark_line(point=False)
        .encode(
            x=alt.X("x:Q", title=f"{src_label} (source)", axis=alt.Axis(format=".0f")),
            y=alt.Y("y:Q", title=f"{dst_label} (target)", axis=alt.Axis(format=".0f")),
            tooltip=[
                alt.Tooltip("x:Q", title=src_label, format=".2f"),
                alt.Tooltip("y:Q", title=dst_label, format=".2f"),
            ],
        )
        .properties(width=width, height=height)
    )

    if punkt_x is not None and punkt_y is not None:
        df_pt = pd.DataFrame([{"x": punkt_x, "y": punkt_y}])
        pt = (
            alt.Chart(df_pt)
            .mark_circle(size=120, color="#e53935")
            .encode(
                x=alt.X("x:Q"),
                y=alt.Y("y:Q"),
                tooltip=[
                    alt.Tooltip("x:Q", title=src_label, format=".2f"),
                    alt.Tooltip("y:Q", title=dst_label, format=".2f"),
                ],
            )
        )
        chart = base + pt
    else:
        chart = base

    chart = chart.configure_axis(
        labelFont="Noto Sans",
        titleFont="Noto Sans",
        labelFontSize=11,
        titleFontSize=12,
    )

    st.altair_chart(chart, use_container_width=True)

# --- INTERFEJS ---
L = LAYOUT["labels"]
st.title(THEME["title"])

kol_lewa, kol_prawa = st.columns([1, 1], gap="large")

with kol_lewa:
    st.subheader(L["left_header"])

    profil = st.selectbox(L["material"], list(PROFILES.keys()))
    typy = get_available_types(profil)

    # --- Wiersz 1: Value source | Source scale ---
    c_val_src, c_src = st.columns([1, 1], gap="small")

    with c_src:
        src = st.selectbox(L["source"], typy, index=0, format_func=fmt)

    with c_val_src:
        zr_core = get_core_range(profil, src)
        zr_full = get_range(profil, src)
        if zr_full:
            wartosc = st.number_input(
                f"{L['value']} {fmt(src)}",
                min_value=float(zr_full[0]), max_value=float(zr_full[1]),
                value=float((zr_full[0] + zr_full[1]) / 2), step=1.0
            )
            status_zakres = get_range_status(profil, src, wartosc)
            if status_zakres == "approx":
                st.caption("⚠️ Value in approximate range (outside core) — result may be inaccurate")
            elif zr_core:
                st.caption(L["range_caption"].format(src=fmt(src), lo=zr_core[0], hi=zr_core[1]))
        else:
            wartosc = st.number_input(
                f"{L['value']} {fmt(src)}", value=250.0, step=1.0
            )

    # --- Wiersz 2: Value target | Target scale ---
    cele = sorted(t for t in osiagalne(profil, src) if t != src)

    c_val_dst, c_dst = st.columns([1, 1], gap="small")

    with c_dst:
        if not cele:
            st.warning(L["no_conversion"].format(src=fmt(src)))
            dst = None
        else:
            default_dst = DEFAULT_TARGET.get(profil)
            idx_dst = cele.index(default_dst) if default_dst in cele else 0
            dst = st.selectbox(L["target"], cele, index=idx_dst, format_func=fmt)

    with c_val_dst:
        _val_txt = ""
        if dst:
            try:
                waliduj_krawedz(profil, src, dst, wartosc)
                _res = convert(profil, wartosc, src, dst)
                _val_txt = pl_num(_res["wynik"])
            except ValueError:
                _val_txt = ""

        st.markdown(
            f"""
<div style="font-family: 'Noto Sans', sans-serif;
            font-size: 12px; font-weight: 400;
            color: var(--ind-text);
            line-height: 1.4;
            padding-top: 6px;
            margin-bottom: 4px;">
    {L['value']} {fmt(dst) if dst else ''}
</div>
""",
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
<div style="font-family: 'Noto Sans Mono', monospace;
            font-size: 15px; font-weight: 400;
            color: var(--ind-text);
            border: 1px solid var(--ind-border);
            background-color: var(--ind-bg);
            border-radius: 0.5rem;
            padding: 8px 12px;
            line-height: 1.4;
            min-height: 40px;
            display: flex; align-items: center;
            box-sizing: border-box;
            margin-top: 1px;">
    {_val_txt}
</div>
""",
            unsafe_allow_html=True
        )

    przelicz_btn = st.button(L["button"], use_container_width=True)

with kol_prawa:
    st.subheader(L["right_header"])

    if przelicz_btn and dst:
        try:
            waliduj_krawedz(profil, src, dst, wartosc)
            res = convert(profil, wartosc, src, dst)
            st.markdown(
                f"""
<div style="display: flex; align-items: baseline; gap: 20px;
            font-family: 'Noto Sans Mono', monospace; font-weight: 400;
            padding: 6px 0 12px 0;">
    <div style="font-size: 20px;">
        {pl_num(wartosc)}
        <span style="font-size: 13px; opacity: 0.7;">{fmt(src)}</span>
    </div>
    <div style="font-size: 20px;">→</div>
    <div style="font-size: 20px;">
        {pl_num(res['wynik'])}
        <span style="font-size: 13px; opacity: 0.7;">{fmt(dst)}</span>
    </div>
</div>
""",
                unsafe_allow_html=True
            )
            if LAYOUT.get("show_path"):
                sciezka = " → ".join(fmt(t) for t in res["sciezka"])
                st.write(f"**Path:** {sciezka}")
            if LAYOUT.get("show_status"):
                st.write(f"**Status:** `{res['status']}`")
            for w in res["ostrzezenia"]:
                st.warning(w)
            if LAYOUT.get("show_chart"):
                df = generuj_krzywa(profil, src, dst, THEME["chart_points"])
                if df is not None and len(df) > 1:
                    rysuj_wykres(
                        df, fmt(src), fmt(dst),
                        punkt_x=wartosc,
                        punkt_y=res["wynik"],
                    )
        except ValueError as e:
            st.error(str(e))
    else:
        st.info(L["info"])
        if LAYOUT.get("show_chart") and dst:
            df = generuj_krzywa(profil, src, dst, THEME["chart_points"])
            if df is not None and len(df) > 1:
                rysuj_wykres(df, fmt(src), fmt(dst))# app.py
import streamlit as st
import pandas as pd
import altair as alt
from profiles import PROFILES, DEFAULT_TARGET
from converter import convert, get_available_types, get_range, _build_graph
from display_names import DISPLAY_NAMES
from theme import THEME
from layout import LAYOUT
from collections import deque

st.set_page_config(page_title=THEME["title"], layout="wide")

# --- FONTY ---
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;500;600&family=Noto+Serif:wght@400;500&family=Noto+Sans+Mono:wght@400;500&family=Noto+Sans+Symbols:wght@400&display=swap" rel="stylesheet">
""", unsafe_allow_html=True)

# --- CSS ---
st.markdown("""
<style>
:root {
    --ind-bg: #f5f5f5;
    --ind-bg-focus: #ffffff;
    --ind-border: #c0c0c0;
    --ind-border-focus: #c0c0c0;
    --ind-text: #1a1a1a;
    --ind-icon: #1a1a1a;
    --ind-btn-bg: #1a1a1a;
    --ind-btn-text: #ffffff;
    --ind-focus-ring: rgba(0,0,0,0);
}
@media (prefers-color-scheme: dark) {
    :root {
        --ind-bg: #2a2a2a;
        --ind-bg-focus: #333333;
        --ind-border: #555555;
        --ind-border-focus: #555555;
        --ind-text: #e8e8e8;
        --ind-icon: #e8e8e8;
        --ind-btn-bg: #e8e8e8;
        --ind-btn-text: #1a1a1a;
        --ind-focus-ring: rgba(0,0,0,0);
    }
}
html[data-theme="dark"] {
    --ind-bg: #2a2a2a;
    --ind-bg-focus: #333333;
    --ind-border: #555555;
    --ind-border-focus: #555555;
    --ind-text: #e8e8e8;
    --ind-icon: #e8e8e8;
    --ind-btn-bg: #e8e8e8;
    --ind-btn-text: #1a1a1a;
    --ind-focus-ring: rgba(0,0,0,0);
}
html, body, [class*="css"] {
    font-family: 'Noto Sans', sans-serif !important;
}
code, pre, .stCode, div[data-testid="stNumberInput"] input {
    font-family: 'Noto Sans Mono', monospace !important;
}

/* --- STRONA --- */
.block-container {
    max-width: 1040px !important;
    margin-left: auto !important;
    margin-right: auto !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
}

/* --- GŁÓWNY UKŁAD: Data | Result (480 + 480) --- */
div[data-testid="stHorizontalBlock"]:first-of-type {
    gap: 1.5rem !important;
    justify-content: center !important;
    margin-left: auto !important;
    margin-right: auto !important;
    flex-wrap: nowrap !important;
}
div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(1) {
    max-width: 480px !important;
    min-width: 480px !important;
    flex: 0 0 480px !important;
    overflow: visible !important;
}
div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(2) {
    max-width: 480px !important;
    min-width: 480px !important;
    flex: 0 0 480px !important;
}

/* --- ZAGNIEŻDŻONE KOLUMNY w Data: 50/50 --- */
div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(1) div[data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-wrap: nowrap !important;
    width: 100% !important;
    max-width: 480px !important;
    gap: 12px !important;
    margin: 0 !important;
}
div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(1) div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
    flex: 0 0 calc(50% - 6px) !important;
    max-width: calc(50% - 6px) !important;
    min-width: 0 !important;
    width: calc(50% - 6px) !important;
    padding: 0 !important;
}

/* --- SELECTBOX --- */
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background-color: var(--ind-bg) !important;
    border: 1px solid var(--ind-border) !important;
    border-radius: 0.5rem !important;
    color: var(--ind-text) !important;
    box-shadow: none !important;
    outline: none !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] span,
div[data-testid="stSelectbox"] div[data-baseweb="select"] div,
div[data-testid="stSelectbox"] div[data-baseweb="select"] input {
    color: var(--ind-text) !important;
    background-color: transparent !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus,
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-within,
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-visible {
    border: 1px solid var(--ind-border-focus) !important;
    background-color: var(--ind-bg-focus) !important;
    box-shadow: 0 0 0 2px var(--ind-focus-ring) !important;
    outline: none !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] svg {
    fill: var(--ind-icon) !important;
    color: var(--ind-icon) !important;
}

/* --- NUMBER INPUT --- */
div[data-testid="stNumberInput"] > div,
div[data-testid="stNumberInput"] div[data-baseweb="input"],
div[data-testid="stNumberInput"] div[data-baseweb="base-input"] {
    border-radius: 0.5rem !important;
    background-color: var(--ind-bg) !important;
    border-color: var(--ind-border) !important;
    box-shadow: none !important;
}
div[data-testid="stNumberInput"] div[data-baseweb="input"]:focus,
div[data-testid="stNumberInput"] div[data-baseweb="input"]:focus-within,
div[data-testid="stNumberInput"] div[data-baseweb="base-input"]:focus,
div[data-testid="stNumberInput"] div[data-baseweb="base-input"]:focus-within {
    border: 1px solid var(--ind-border-focus) !important;
    background-color: var(--ind-bg-focus) !important;
    box-shadow: 0 0 0 2px var(--ind-focus-ring) !important;
    outline: none !important;
}
div[data-testid="stNumberInput"] input {
    border: 1px solid var(--ind-border) !important;
    border-radius: 0.5rem !important;
    background-color: var(--ind-bg) !important;
    color: var(--ind-text) !important;
    font-family: 'Noto Sans Mono', monospace !important;
    font-size: 15px !important;
    padding: 8px 12px !important;
    box-shadow: none !important;
    outline: none !important;
}
div[data-testid="stNumberInput"] input:focus,
div[data-testid="stNumberInput"] input:focus-visible {
    border: 1px solid var(--ind-border-focus) !important;
    background-color: var(--ind-bg-focus) !important;
    box-shadow: 0 0 0 2px var(--ind-focus-ring) !important;
    outline: none !important;
}
div[data-testid="stNumberInput"] button {
    border-radius: 0.5rem !important;
    border: 1px solid var(--ind-border) !important;
    background-color: var(--ind-bg) !important;
    color: var(--ind-text) !important;
    font-weight: 400 !important;
    font-size: 16px !important;
    line-height: 1 !important;
    padding: 2px 8px !important;
}
div[data-testid="stNumberInput"] button svg {
    fill: var(--ind-icon) !important;
    color: var(--ind-icon) !important;
    stroke: var(--ind-icon) !important;
    width: 14px !important;
    height: 14px !important;
    stroke-width: 0.0 !important;
}
div[data-testid="stNumberInput"] button:hover {
    background-color: var(--ind-bg-focus) !important;
    border-color: var(--ind-border-focus) !important;
}

/* --- BUTTON --- */
div[data-testid="stButton"] button {
    border-radius: 0.5rem !important;
    border: 1px solid #ffffff !important;
    background-color: var(--ind-btn-bg) !important;
    color: var(--ind-btn-text) !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em !important;
    text-transform: uppercase !important;
    font-size: 13px !important;
    padding: 8px 20px !important;
}
div[data-testid="stButton"] button:hover {
    opacity: 0.85 !important;
}
div[data-testid="stButton"] button:focus,
div[data-testid="stButton"] button:focus-visible {
    border: 1px solid var(--ind-border-focus) !important;
    box-shadow: 0 0 0 2px var(--ind-focus-ring) !important;
    outline: none !important;
}

/* --- ALERTY: 480 px --- */
div[data-testid="stAlert"],
div[data-testid="stAlertContainer"],
div[data-testid="stNotification"] {
    max-width: 480px !important;
    width: 480px !important;
    margin-left: 0 !important;
    margin-right: auto !important;
    box-sizing: border-box !important;
    border-radius: 0.5rem !important;
}

/* --- RESPONSYWNOŚĆ: mobile < 600px --- */
@media (max-width: 600px) {
    .block-container {
        padding-left: 0.5rem !important;
        padding-right: 0.5rem !important;
        max-width: 100% !important;
    }
    div[data-testid="stHorizontalBlock"],
    div[data-testid="stHorizontalBlock"]:first-of-type {
        flex-wrap: wrap !important;
        gap: 0.5rem !important;
        width: 100% !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(1),
    div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="stColumn"]:nth-child(2) {
        max-width: 100% !important;
        min-width: 100% !important;
        flex: 1 1 100% !important;
        width: 100% !important;
    }
    div[data-testid="stSelectbox"],
    div[data-testid="stNumberInput"],
    div[data-testid="stAlert"],
    div[data-testid="stAlertContainer"],
    div[data-testid="stNotification"] {
        max-width: 100% !important;
        width: 100% !important;
    }
    div[data-testid="stArrowVegaLiteChart"] {
        max-width: 100% !important;
        width: 100% !important;
    }
}

</style>
""", unsafe_allow_html=True)

# --- FUNKCJE ---
def fmt(t):
    return DISPLAY_NAMES.get(t, t)

def pl_num(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")

def osiagalne(profil, src):
    graph = _build_graph(PROFILES[profil])
    visited = {src}
    queue = deque([(src, 0)])
    while queue:
        node, depth = queue.popleft()
        if depth >= 2:
            continue
        for (nxt, fn, backward, status, zakres) in graph.get(node, []):
            if nxt in visited:
                continue
            if backward and status == "inwersja_zabroniona":
                continue
            visited.add(nxt)
            queue.append((nxt, depth + 1))
    return visited

@st.cache_data
def generuj_krzywa(profil, src, dst, n):
    zr = get_range(profil, src)
    if not zr:
        return None
    lo, hi = zr
    punkty = []
    for i in range(n):
        x = lo + (hi - lo) * i / (n - 1)
        try:
            r = convert(profil, x, src, dst)
            punkty.append({"x": round(x, 2), "y": round(r["wynik"], 2)})
        except ValueError:
            pass
    if not punkty:
        return None
    return pd.DataFrame(punkty)

def rysuj_wykres(df, src_label, dst_label, height=420, width=480,
                 punkt_x=None, punkt_y=None):
    base = (
        alt.Chart(df)
        .mark_line(point=False)
        .encode(
            x=alt.X("x:Q", title=f"{src_label} (source)", axis=alt.Axis(format=".0f")),
            y=alt.Y("y:Q", title=f"{dst_label} (target)", axis=alt.Axis(format=".0f")),
            tooltip=[
                alt.Tooltip("x:Q", title=src_label, format=".2f"),
                alt.Tooltip("y:Q", title=dst_label, format=".2f"),
            ],
        )
        .properties(width=width, height=height)
    )

    if punkt_x is not None and punkt_y is not None:
        df_pt = pd.DataFrame([{"x": punkt_x, "y": punkt_y}])
        pt = (
            alt.Chart(df_pt)
            .mark_circle(size=120, color="#e53935")
            .encode(
                x=alt.X("x:Q"),
                y=alt.Y("y:Q"),
                tooltip=[
                    alt.Tooltip("x:Q", title=src_label, format=".2f"),
                    alt.Tooltip("y:Q", title=dst_label, format=".2f"),
                ],
            )
        )
        chart = base + pt
    else:
        chart = base

    chart = chart.configure_axis(
        labelFont="Noto Sans",
        titleFont="Noto Sans",
        labelFontSize=11,
        titleFontSize=12,
    )

    st.altair_chart(chart, use_container_width=True)

# --- INTERFEJS ---
L = LAYOUT["labels"]
st.title(THEME["title"])
std = THEME["standard"]
st.caption(f"Standard: [{std['label']}]({std['url']})")

kol_lewa, kol_prawa = st.columns([1, 1], gap="large")

with kol_lewa:
    st.subheader(L["left_header"])

    profil = st.selectbox(L["material"], list(PROFILES.keys()))
    typy = get_available_types(profil)

    # --- Wiersz 1: Value source | Source scale ---
    c_val_src, c_src = st.columns([1, 1], gap="small")

    with c_src:
        src = st.selectbox(L["source"], typy, index=0, format_func=fmt)

    with c_val_src:
        zr = get_range(profil, src)
        if zr:
            wartosc = st.number_input(
                f"{L['value']} {fmt(src)}",
                min_value=float(zr[0]), max_value=float(zr[1]),
                value=float((zr[0] + zr[1]) / 2), step=1.0
            )
        else:
            wartosc = st.number_input(
                f"{L['value']} {fmt(src)}", value=250.0, step=1.0
            )

    if zr:
        st.caption(L["range_caption"].format(src=fmt(src), lo=zr[0], hi=zr[1]))

    # --- Wiersz 2: Value target | Target scale ---
    cele = sorted(t for t in osiagalne(profil, src) if t != src)

    c_val_dst, c_dst = st.columns([1, 1], gap="small")

    with c_dst:
        if not cele:
            st.warning(L["no_conversion"].format(src=fmt(src)))
            dst = None
        else:
            default_dst = DEFAULT_TARGET.get(profil)
            idx_dst = cele.index(default_dst) if default_dst in cele else 0
            dst = st.selectbox(L["target"], cele, index=idx_dst, format_func=fmt)

    with c_val_dst:
        if dst:
            try:
                _res = convert(profil, wartosc, src, dst)
                _val_txt = pl_num(_res["wynik"])
            except ValueError:
                _val_txt = ""
        else:
            _val_txt = ""

        st.markdown(
            f"""
<div style="font-family: 'Noto Sans', sans-serif;
            font-size: 12px; font-weight: 400;
            color: var(--ind-text);
            line-height: 1.4;
            padding-top: 6px;
            margin-bottom: 4px;">
    {L['value']} {fmt(dst) if dst else ''}
</div>
""",
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
<div style="font-family: 'Noto Sans Mono', monospace;
            font-size: 15px; font-weight: 400;
            color: var(--ind-text);
            border: 1px solid var(--ind-border);
            background-color: var(--ind-bg);
            border-radius: 0.5rem;
            padding: 8px 12px;
            line-height: 1.4;
            min-height: 38px;
            display: flex; align-items: center;
            box-sizing: border-box;
            margin-top: 2px;">
    {_val_txt}
</div>
""",
            unsafe_allow_html=True
        )

    przelicz_btn = st.button(L["button"], use_container_width=True)

with kol_prawa:
    st.subheader(L["right_header"])

    if przelicz_btn and dst:
        try:
            res = convert(profil, wartosc, src, dst)
            st.markdown(
                f"""
<div style="display: flex; align-items: baseline; gap: 20px;
            font-family: 'Noto Sans Mono', monospace; font-weight: 400;
            padding: 6px 0 12px 0;">
    <div style="font-size: 20px;">
        {pl_num(wartosc)}
        <span style="font-size: 13px; opacity: 0.7;">{fmt(src)}</span>
    </div>
    <div style="font-size: 20px;">→</div>
    <div style="font-size: 20px;">
        {pl_num(res['wynik'])}
        <span style="font-size: 13px; opacity: 0.7;">{fmt(dst)}</span>
    </div>
</div>
""",
                unsafe_allow_html=True
            )
            if LAYOUT.get("show_path"):
                sciezka = " → ".join(fmt(t) for t in res["sciezka"])
                st.write(f"**Path:** {sciezka}")
            if LAYOUT.get("show_status"):
                st.write(f"**Status:** `{res['status']}`")
            for w in res["ostrzezenia"]:
                st.warning(w)
            if LAYOUT.get("show_chart"):
                df = generuj_krzywa(profil, src, dst, THEME["chart_points"])
                if df is not None and len(df) > 1:
                    rysuj_wykres(
                        df, fmt(src), fmt(dst),
                        punkt_x=wartosc,
                        punkt_y=res["wynik"],
                    )
        except ValueError as e:
            st.error(str(e))
    else:
        st.info(L["info"])
        if LAYOUT.get("show_chart") and dst:
            df = generuj_krzywa(profil, src, dst, THEME["chart_points"])
            if df is not None and len(df) > 1:
                rysuj_wykres(df, fmt(src), fmt(dst))
