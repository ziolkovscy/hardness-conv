
# Hardness Scale Converter

A web-based engineering tool for converting metal hardness scales (HV, HRC, HRB, HBW, HRA, HRD, HR15N, HR30N, HR45N, HSc, HLD, etc.) in accordance with **ASTM E140** and **ISO 18265**.

## Features

- **8 material profiles**:
  - Non-austenitic steels (HRC + HRB + Leeb D — merged)
  - Annealed austenitic stainless steel plate
  - Austenitic stainless steel sheet
  - Wrought aluminum products
  - Copper, Nos. 102 to 142 inclusive (with strip thickness variants)
  - Cartridge brass
  - Nickel and high-nickel alloys
  - Alloyed white iron

- **`core` / `approx` ranges** — validation per edge (`src → dst`):
  - `core` — exact range (formula validity)
  - `approx` — approximate range (outside core, with warning)
  - `out_of_range` — error (outside approx)

- **BFS multi-step conversion** (max 2 hops) with status:
  - `dokładne` — direct forward conversion in core
  - `przybliżone` — inversion, multi-step path, or approx range

- **Safe numerical inversion** — monotonic functions only; `inwersja_zabroniona` for 3rd/4th degree polynomials (HR15N, HR15W, HLD)

- **Interactive Altair chart** — segments per conversion path (no vertical lines between paths), red result point, 0-decimal axes, 2-decimal tooltip

- **Mobile-responsive layout** — desktop and mobile (iPhone SE 375px tested)

- **Industrial design** — Noto Sans / Mono, 0.5rem border-radius, gray borders, dark/light theme

## Tech stack

Python 3.13, Streamlit 1.69.0, Altair 6.4.0, Pandas 3.0.5

## Live demo

https://hardness-conv.streamlit.app

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Tests

```bash
python test_converter.py
```

## Project structure

```text
hardness-conv/
├── app.py              # Streamlit UI
├── profiles.py         # 8 profiles, formulas, core/approx ranges, safe_inversions
├── converter.py        # BFS, inversion, validation, status
├── display_names.py    # internal key → ASTM/ISO designation
├── theme.py            # appearance parameters
├── layout.py           # layout and labels
├── test_converter.py   # 25 unit tests
├── requirements.txt    # pinned dependencies
├── LICENSE             # MIT
└── README.md           # this file
```

## How It Works

### Intro
1. **Data model (`profiles.py`)** — Material profiles define `type_ranges` (`core` / `approx`), `edges` (`src → dst` formulas, source ranges, and flags such as `ok` / `inversion_forbidden`), and `safe_inversions` (`(src, dst)` with target bounds).
2. **Per-edge validation (`validate_edge`)** — Checks the edge-specific range rather than only the scale range (e.g., `HV 150 → HRB` is valid on `100–240`, whereas `HV 150 → HRC` fails on `238–940`).
3. **Bounded BFS (`convert`)** — Prefers a direct `src → dst` edge, falls back to a 2-step path (`src → X → dst`), and marks multi-step paths or `safe_inversions` as `approximate` with a warning.
4. **Numerical inversion (`_invert`)** — Uses bisection (`1e-6`) only on monotonic intervals; blocks `inversion_forbidden` cases (e.g., 3rd/4th-degree polynomials for `HR15N`, `HR15W`, `HLD`).
5. **Range status (`get_range_status`)** — Maps values to `exact` (`core`), `approximate` + warning (`approx`), or an error (`out_of_range`).
6. **Segmented plotting (`generate_curve`)** — Evaluates `convert()` across the source range, groups points by BFS `path` to avoid connecting unrelated branches, applies domain limits (e.g., `HV → HRB` on `100–240`, `HBS → HRA` split into two segments), and highlights the result in red on its segment.
7. **Defaults (`DEFAULT_TARGET`)** — Sets a profile-specific default target scale (e.g., `NON-AUSTENITIC STEELS` → `HRC`).

### 1. Data Model (`profiles.py`)

Each material profile contains:

- **`type_ranges`** — for each scale: `core` (exact formula range) and `approx` (extended, approximate range),
- **`edges`** — `src → dst` edges with the formula, source range, and status (e.g., `ok` / `inversion_forbidden`, depending on whether the status is treated as an inversion rule flag),
- **`safe_inversions`** — allowed inversions `(src, dst)` (abbreviated as `(from, to)` in the description) with the target range.

### 2. Per-Edge Validation (`validate_edge`)

Before conversion, the specific `src → dst` range is checked:

- `HV 150 → HRB` — the `HV → HRB` edge covers `100–240` → **OK**,
- `HV 150 → HRC` — the `HV → HRC` edge covers `238–940` → **error** (even though `HV 150` falls within the general `HV 100–940` range).

### 3. BFS with Max 2 Steps (`convert`)

- First, it looks for a direct `src → dst` edge,
- If none exists — a 2-step path (`src → X → dst`),
- A 2-step path (any intermediate path / longer than a direct one within the BFS limit) → status `approximate` + warning,
- Inversion (`dst → src` from `safe_inversions`) → status `approximate`.

### 4. Numerical Inversion (`_invert`)

- Only for monotonic functions within the given range,
- Bisection method with a tolerance of `1e-6`,
- `inversion_forbidden` — for 3rd/4th-degree polynomials (`HR15N`, `HR15W`, `HLD`) — due to the lack of guaranteed monotonicity and the risk of ambiguity or inversion error.

### 5. `core` / `approx` / `out_of_range` (`get_range_status`)

- `core` — value within the exact formula range → status `exact`,
- `approx` — value within the approximate range → status `approximate` + warning,
- `out_of_range` — outside the range → error.

### 6. Chart (`generate_curve`)

- For each `x` in the source range — `convert()`,
- Points grouped by the BFS path (`path`),
- Segments — each path plotted separately (without connecting different branches/segments with a continuous line, eliminating artificial vertical jumps between paths),
- For `HV → HRB` — only the `100–240` edge range (ascending segment — meaningful from an engineering standpoint),
- For `HBS → HRA` — 2 segments (`HBS → HRB → HRA` and `HBS → HRC → HRA`),
- Result point — marked in red, placed on its respective segment.

### 7. `DEFAULT_TARGET`

After selecting a profile — default target unit (e.g., `NON-AUSTENITIC STEELS` → `HRC`).

### 8. Example
- `HBS 300 → HRC` — `core` → `exact`
- `HBS 500 → HRC` — `approx` → `approximate` + warning
- `HV 150 → HRB` — `core` (edge 100–240) → `exact`
- `HV 150 → HRC` — outside edge (238–940) → error

## Screenshots

![Result](docs/screenshot-result_1.png)
![Result](docs/screenshot-result_2.png)
![Result](docs/screenshot-result_3.png)
## Important note on standards

The conversion calculations in this project are informed by public-facing references to **ASTM E140**, **SAE J417**, **GB/T 33362**, and **ISO 18265**. Official standard texts, normative methods, and full conversion tables are not reproduced in this repository and remain the intellectual property of their respective issuing organizations (including any applicable database or compilation rights).

The approximations in `profiles.py` are independent mathematical estimates intended solely for rough reference — they are not official conversions, not certified implementations, and not a substitute for the published standards. Full conversion table generation is not included.

This project is **not affiliated with, endorsed by, sponsored by, or certified** by ASTM, SAE, ISO, or SAMR/SAC. Reference to standard designations is made strictly for identification and educational context.

For official definitions, normative scope, applicable revisions, and legally defensible work, consult the issuing bodies directly:
- [ASTM E140-26](https://store.astm.org/standards/e140) — *Standard Hardness Conversion Tables for Metals Relationship Among Brinell Hardness, Vickers Hardness, Rockwell Hardness, Superficial Hardness, Knoop Hardness, Scleroscope Hardness, and Leeb Hardness*
- [SAE J417_201801](https://www.sae.org/standards/j417_201801-hardness-tests-hardness-number-conversions) — *Hardness Tests and Hardness Number Conversions*
- [ISO 18265:2013](https://www.iso.org/standard/51292.html) — *Metallic materials — Conversion of hardness values*
- [GB/T 33362-2026](https://chinastandards.org/standards/gb-t-33362-2026) — *Conversion of hardness and strength for ferrous metals*

This tool is provided for **educational and preliminary engineering reference only**. Do not use its output for inspection reports, material test certificates, compliance declarations, safety-critical decisions, or contractual acceptance without independent verification against the current official standard.

## License

The source code and documentation in this repository are licensed under the **MIT License** — see [LICENSE](LICENSE).

This license covers only the original contents of this repository. Referenced standards (**ASTM E140**, **SAE J417**, **GB/T 33362**, and **ISO 18265**), their names, and any official conversion tables remain the property of their respective issuing organizations and are excluded from this license (see [Important note on standards](#important-note-on-standards)).

## Author
Przemysław Ziółkowski — ziolkovscy