# GATE 09: Facade-photograph measurement (storey bands)

Goal: replace the D-grade floor-to-floor assumptions with a measurement from a public photograph.

Files:
- `01_RESEARCH/Photos/R023_night_facade.jpg`, `R024_aerial_south.jpg`, `R025_day_corner.jpg` (Wikimedia Commons, CC BY-SA 4.0 - see the licence line at the bottom)
- `04_CAD_MODELS/scripts/build_gate09.py`: the measurement, reproducible (`python build_gate09.py`)
- `08_PRESENTATION/Renderings/SARA_150_FIG_gate09_aerial.png`: the measured bands on the photograph
- `08_PRESENTATION/Renderings/SARA_150_FIG_gate09_method.png`: luminance profile and autocorrelation
- `08_PRESENTATION/Renderings/SARA_150_FIG_gate09_night.png`: the colour bands at night, as a cross-check
- updated: `Dimension_Schedule.csv` (L06, L19, L20, L21, CHK), `Reference_Database.csv` (R020 closed, R023-R026 added), `sara_geom.py` (`F2F_REAL`, `ROOF_ZONE`)

## 1 Why a photograph at all

No official section is published. The only hard number is the total height, 72.8 m to the architectural top (CTBUH, grade B). Everything between the ground and that top was a guess that happened to add up. A photograph contains the missing information: the facades show one horizontal band per storey, and the band pitch is the constant, measurable quantity.

## 2 Which photograph

| Photo | Date | View | Use |
|---|---|---|---|
| R024 `Sara Kulturhus juli 2023` | 2023-07-09 | aerial, from the south, near-frontal | **primary**: the band pitch and the count |
| R023 `Sara Kulturhus` | 2022-02-18 | night, SE corner, 3/4 | cross-check: the colour lighting makes every storey band visible |
| R025 `Sara Kulturhus juli 2021` | 2021-07-22 | day, SE corner, wide angle | secondary count only; too much perspective for measuring |

R024 was chosen because the camera looks almost perpendicularly at the south face: the band lines stay horizontal in the image, so a single vertical profile is enough. In the 3/4 views the same lines are slanted by 5-10 deg and a one-dimensional profile smears them - that attempt was tried first and abandoned (see section 6).

## 3 Method

1. Convert to luminance (8 bit), window `x 960-1320 px` of the south facade, `y 240-1520 px` (roof terrace down to the podium roof).
2. Take the **median** luminance of each row over 360 px. The median kills the window openings and keeps the horizontal structure.
3. Smooth with a 5 px Gaussian, then **high-pass**: subtract a 121 px box filter. This removes the lighting gradient across the tower (brighter at the bottom in R024) and leaves the thin dark slab lines.
4. Detect the slab lines as minima, minimum spacing 45 px, prominence 0.006.
5. Fit a lattice to the detected lines by brute force over the pitch (58-72 px): the fit that puts the most lines within 6 px wins, then least squares refines anchor and pitch.
6. Count the bands between the podium roof line and the top line, and check the period independently with the autocorrelation of the same profile.

## 4 Result

| Quantity | Value |
|---|---|
| Storey-band pitch | **65 px** (autocorrelation 65 px, grid fit 65.0-65.2 px on re-runs; scatter 1.6 %) |
| Lines detected on the lattice | 16 |
| Bands between them | **15 identical storeys: F6-F20** |
| Tower above the podium roof | 15 bands, no taller band anywhere |
| Roof zone above the top band | 1.8 m (slab + parapet, balance of 72.8 m) |
| Adopted floor-to-floor | **3.2 m = 21.3 mm** for F6-F20 (grade C, +/-0.1 m) |

The podium (F1-F5, 23.0 m) is unchanged. 23.0 + 15 x 3.2 + 1.8 = **72.8 m**. The stack closes exactly.

## 5 What the measurement changed

| Row | Was | Now |
|---|---|---|
| L06 hotel floors F6-F18 | 13 x 3.1 m (D) | 13 x 3.2 m (C) |
| L19 F19 | 3.5 m (C) | 3.2 m (C) - no anomaly visible |
| L20 F20 spa / roof terrace | 4.5 m (D) | 3.2 m (C) - same band as every other storey |
| L21 roof slab + parapet | 1.5 m (D) | 1.8 m (C) - the balance |

Model effects: F20 slab stays at +452.0 mm, the roof slab moves from +475.3 to +473.3 mm, the top stays at +485.3 mm. Internally every hotel slab moves by up to 6.7 mm (one storey of the old 3.1 m pitch); the outer envelope is unchanged, so the drawings, the base and the electronics do not change. All downstream files were regenerated (`build_gate03` ... `build_gate08`, then `audit_gate08.py`: 10 checks pass, 79 files, 0 failures).

## 6 What did not work (kept as a lesson)

The first attempt used the night photo and a horizontal-line shear to straighten the facade. Two traps:
- The shear scan had a large maximum at s = 0.13, but that was **aliasing**: with a 85 px pitch and a 750 px window, an aliased alignment repeats every ~0.11 in shear. The "best" shear was an artefact, not the real slope.
- Direct per-column edge tracking produced slopes with 5-23 px residuals, because the same line is bright in one column and dark in the next.

The lesson: do not correct a 3/4 view numerically. Choose a photograph in which the problem does not exist.

## 7 Accuracy and limits

- The method assumes a pinhole camera and a planar facade. In R024 the residual tilt is under 2 %, which is inside the 1.6 % pitch scatter.
- The pitch is measured to about +/-1 px on 65 px, i.e. +/-1.5 %. But the *absolute* storey height depends on the total height (72.8 m, grade B) and on the podium height (23.0 m, still grade D). The measurement fixes the **relative** proportions exactly; it cannot fix the podium.
- Grade C is honest: +/-(0.1 m) per storey, not "A". An official section would make it A, and the generator would only need `F2F_REAL` changed again.
- The count (15) is the robust part of the result: whether the camera is perfectly frontal changes the pitch little, but it cannot change how many bands exist.

## Gate result

**Passes.** The floor-to-floor heights of the tower are no longer assumptions; they are measured, cross-checked on a second photograph, and the stack still closes to 485.3 mm. Remaining D-grade items: the tower plan size (adopted by decision, 2026-12-10), the podium plan dimensions, the podium roof steps and the terrace extent.

**Next (Gate 10):** cost structure and the school-tier budget.

---

Photographs: `Sara Kulturhus.jpg` by Papmeister (2022-02-18, CC BY-SA 4.0); `Sara Kulturhus juli 2023.png` and `Sara Kulturhus juli 2021.jpg` by Spisen (2023-07-09 / 2021-07-22, CC BY-SA 4.0), via Wikimedia Commons. Attribution required if reused.
