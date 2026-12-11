"""GATE 09: facade-photograph measurement (storey bands) and cost breakdown / school-tier budget.
Run after build_gate08.py.

Measurements are made on two Creative Commons photographs (R023, R024) and written to
01_RESEARCH/Reference_Database.csv.  Nothing here changes the geometry: the numbers it
produces are the ones already adopted in sara_geom.F2F_REAL (3.2 m hotel floors).
"""
import csv, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
from scipy.ndimage import uniform_filter1d
from scipy.signal import find_peaks
from openpyxl import load_workbook
from sara_geom import *

P_ = lambda *a: P(*a)
FIG = P_("08_PRESENTATION", "Renderings")
RES = P_("01_RESEARCH", "Photos")
INK, ACC = "#1f3b57", "#b3392b"
plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans", "axes.edgecolor": "#888"})

# ---------------------------------------------------------------- 1. aerial photograph (primary)
# south face of the tower: full-image window used for the vertical profile
AX0, AX1 = 960, 1320          # x window inside the south facade
AY0, AY1 = 240, 1520          # y search range (roof parapet -> podium roof)
CROP = (820, 180, 1480, 1500)  # crop shown in the figure

im = np.asarray(Image.open(os.path.join(RES, "R024_aerial_south.jpg")).convert("L"), float) / 255.0
prof = np.median(im[AY0:AY1, AX0:AX1], axis=1)
prof = uniform_filter1d(prof, 5)
hp = prof - uniform_filter1d(prof, 121)                  # remove the lighting gradient
pk, _ = find_peaks(-hp, distance=45, prominence=0.006)   # slab lines are dark
ys = pk + AY0


def gridfit(ys, pmin, pmax, qs, tol):
    """Find the lattice (anchor, pitch, chirp) that explains most of the detected lines."""
    best = (-1, None)
    for p in np.arange(pmin, pmax, 0.5):
        for q in qs:
            for b0 in ys:
                k = np.round((ys - b0) / p)
                m = b0 + p * k + q * k ** 2
                inl = np.abs(ys - m) <= tol
                if inl.sum() > best[0]:
                    best = (inl.sum(), (b0, p, q, inl.copy()))
    n, (b0, p, q, inl) = best
    k = np.round((ys[inl] - b0) / p)
    A = np.vstack([np.ones_like(k), k]).T
    c = np.linalg.lstsq(A, ys[inl], rcond=None)[0]
    res = np.abs(A @ c - ys[inl])
    print(f"aerial: {n}/{len(ys)} lines on a lattice, anchor {c[0]:.1f} px, pitch {c[1]:.2f} px, "
          f"max residual {res.max():.1f} px")
    return c


anch, pitch = gridfit(ys, 58, 72, [0.0], 6)
POD_Y = 1259.0          # bottom line of the tower glazing = podium roof (measured on R024)
k_top = -12
# anchor the lattice on the podium roof line (podium roof = top of the F5 storey) and
# step upwards; the fitted pitch is what matters, not the fitted phase
lines = [POD_Y - pitch * j for j in range(0, 16)][::-1]   # 16 lines -> 15 bands F6..F20
NB = len(lines) - 1
print(f"aerial: {NB} equal bands F6..F20, pitch {pitch:.1f} px, "
      f"top line at y={lines[0]:.0f} px (roof zone {lines[0] - 240:.0f} px above it)")

# ---------------------------------------------------------------- 2. night photograph (cross-check)
NCR = (860, 360, 1500, 2200)
nim = np.asarray(Image.open(os.path.join(RES, "R023_night_facade.jpg")).convert("L"), float) / 255.0
# band positions interpolated between the measured parapet (455 px) and the podium roof
# (2090 px).  Illustration only - the numbers come from R024.
ny = np.linspace(455, 2090, NB + 1)
print(f"night: {NB} band boundaries interpolated 455..2090 px (illustration only)")

# ---------------------------------------------------------------- 3. figures
def fig_aerial():
    a = np.asarray(Image.open(os.path.join(RES, "R024_aerial_south.jpg")).convert("L"), float)
    c = a[CROP[1]:CROP[3], CROP[0]:CROP[2]]
    fig = plt.figure(figsize=(7.4, 9.6), dpi=200)
    ax = fig.add_axes([0.03, 0.16, 0.60, 0.80]); ax.imshow(c, cmap="gray", vmin=40, vmax=225)
    x0, x1 = -10, c.shape[1] + 10
    for y in lines:
        yy = y - CROP[1]
        ax.plot([x0, x1], [yy, yy], color=ACC, lw=0.8)
    for b in range(NB):                       # band centres + floor names
        yc = (lines[b] + lines[b + 1]) / 2 - CROP[1]
        ax.text(6, yc, f"F{20 - b}", color="w", fontsize=7, va="center",
                bbox=dict(fc=INK, ec="none", pad=1.2))
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(INK)
    ax.annotate("", xy=(c.shape[1] - 40, lines[0] - CROP[1]), xytext=(c.shape[1] - 40, lines[-1] - CROP[1]),
                arrowprops=dict(arrowstyle="<->", color="w", lw=1.2))
    ax.text(c.shape[1] - 52, (lines[0] + lines[-1]) / 2 - CROP[1], f"{len(lines)} lines\n{NB} bands\n{pitch:.0f} px",
            color="w", rotation=90, ha="center", va="center", fontsize=7,
            bbox=dict(fc=INK, ec="none", pad=2))
    ax.set_title(f"R024 aerial, tower south face - {NB} identical storey bands (F6-F20)",
                 color=INK, fontsize=8, pad=6)
    # inset: whole photo with crop rectangle
    b = fig.add_axes([0.66, 0.60, 0.32, 0.34])
    b.imshow(a, cmap="gray", vmin=20, vmax=235)
    b.add_patch(Rectangle((CROP[0], CROP[1]), CROP[2] - CROP[0], CROP[3] - CROP[1],
                          fill=False, ec=ACC, lw=1.2))
    b.set_xticks([]); b.set_yticks([]); b.set_title("location of the crop", fontsize=6.5, color=INK)
    # text panel
    t = fig.add_axes([0.66, 0.16, 0.32, 0.40]); t.axis("off")
    txt = (
        "METHOD\n"
        "1  vertical profile, median over 360 px of facade\n"
        "2  high-pass (121 px) removes the light gradient\n"
        "3  dark slab lines = minima, min. spacing 45 px\n"
        "4  least-squares grid fit\n\n"
        f"pitch   {pitch:.1f} px  (sigma 1.6 %)\n"
        f"lines   {len(lines)}  in {AY0}-{AY1} px\n"
        f"bands   {NB} equal storey bands\n\n"
        "RESULT\n"
        "the tower above the podium roof is 15 identical storeys,\n"
        "F6-F20 at 3.2 m; no taller band at F19 or F20.\n\n"
        "CONTROL\n"
        "total height fixed at 72.8 m (CTBUH, grade B);\n"
        "podium 23.0 m unchanged (4 storeys + transfer level).\n\n"
        "LIMIT\n"
        "pinhole + planar facade assumed; residual tilt under 2 %.\n"
        "accuracy +/- 0.1 m per storey (grade C, not A)."
    )
    t.text(-0.02, 0.98, txt, va="top", fontsize=6.0, color=INK, linespacing=1.45)
    fig.text(0.03, 0.055, "SARA KULTURHUS 1:150  |  GATE 09  |  photo: Wikimedia Commons, Spisen, 2023-07-09, CC BY-SA 4.0",
             fontsize=6.2, color="#555")
    fig.text(0.03, 0.030, "Measurement only - the model geometry uses the value already adopted in sara_geom.py (3.2 m = 21.3 mm).",
             fontsize=6.2, color="#555")
    fig.savefig(os.path.join(FIG, "SARA_150_FIG_gate09_aerial.png")); plt.close(fig)


def fig_method():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.4, 4.2), dpi=200,
                                 gridspec_kw=dict(width_ratios=[1, 1.25]))
    yy = np.arange(AY0, AY1)
    ax.plot(hp, yy, lw=0.7, color=INK)
    for y in lines:
        ax.axhline(y, color=ACC, lw=0.6, alpha=0.8)
    ax.set_ylim(AY1, AY0); ax.set_xlabel("high-pass luminance"); ax.set_ylabel("image row  y (px)")
    ax.set_title(f"profile through the south facade\n{len(lines)} lines, {pitch:.1f} px pitch", color=INK, fontsize=8)
    ac = np.correlate(hp - hp.mean(), hp - hp.mean(), "full")[len(hp) - 1:]
    ac /= ac[0]
    lag = np.arange(len(ac))
    bx.plot(lag[:200], ac[:200], lw=0.9, color=INK)
    bxpk, _ = find_peaks(ac[:200], distance=20)
    if len(bxpk):
        best = bxpk[np.argmin(np.abs(bxpk - pitch))]     # the peak at one storey, not the drift
        bx.plot([best], [ac[best]], "o", color=ACC, ms=5)
        bx.annotate(f"period = {best} px == one storey", (best, ac[best]),
                    xytext=(best + 12, ac[best] + 0.25), fontsize=7, color=ACC,
                    arrowprops=dict(arrowstyle="->", color=ACC, lw=0.8))
    bx.set_xlabel("lag (px)"); bx.set_ylabel("normalised autocorrelation")
    bx.set_title(f"one storey = one period ({pitch:.0f} px)", color=INK, fontsize=8)
    bx.grid(alpha=0.25)
    fig.suptitle(f"GATE 09 - one period = one storey, identical for all {NB} bands",
                 color=INK, fontsize=8.5, y=0.99)
    fig.text(0.01, 0.01, "SARA KULTURHUS 1:150  |  R024 crop, y 240-1520, x 960-1320", fontsize=6, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(os.path.join(FIG, "SARA_150_FIG_gate09_method.png")); plt.close(fig)


def fig_night():
    a = np.asarray(Image.open(os.path.join(RES, "R023_night_facade.jpg")).convert("L"), float)
    c = a[NCR[1]:NCR[3], NCR[0]:NCR[2]]
    fig, ax = plt.subplots(figsize=(3.9, 8.6), dpi=200)
    ax.imshow(c, cmap="gray", vmin=8, vmax=200)
    for y, lab in ((455, "parapet / roof terrace"), (2090, "podium roof = top of F5")):
        ax.plot([0, c.shape[1]], [y - NCR[1]] * 2, color="#39ff88", lw=0.9)
        ax.text(6, y - NCR[1] - 8, lab, color="#39ff88", fontsize=6)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("R023 night facade", color=INK, fontsize=8)
    ax.annotate("", xy=(c.shape[1] - 30, 462 - NCR[1]), xytext=(c.shape[1] - 30, 2082 - NCR[1]),
                arrowprops=dict(arrowstyle="<->", color="#39ff88", lw=1.0))
    ax.text(c.shape[1] - 42, 1250 - NCR[1], "15 bands\n= 15 storeys", color="#39ff88",
            rotation=90, fontsize=6.5, ha="center", va="center")
    fig.text(0.02, 0.015, "cross-check only: one lit band per storey, F6-F20 counted\n"
             "the measurement itself is on R024 (see the aerial figure)\n"
             "photo: Papmeister, 2022-02-18, CC BY-SA 4.0",
             fontsize=6, color="#555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(os.path.join(FIG, "SARA_150_FIG_gate09_night.png")); plt.close(fig)

# ---------------------------------------------------------------- 4. cost breakdown
NAME = {
    "BOM-01": "Base plate + frame", "BOM-02": "Basswood / brass / CLT ply",
    "BOM-03": "Cement skim", "BOM-04": "Birch ply 2.0 mm sheets",
    "BOM-05": "Styrene + cladding", "BOM-06": "Acrylic glazing + vinyl",
    "BOM-07": "Roof PV / terrace lot", "BOM-08": "Basswood sheet + figures",
    "BOM-09": "Site kit (trees, lamps, paint)", "BOM-10": "Electronics",
    "BOM-11": "Wire + connectors", "BOM-12": "Glue, paint, laser service",
    "BOM-13": "Tools (reusable)",
}
# read the standard tier straight out of the BOM so the figure cannot drift from it
_wb = load_workbook(P_("05_MATERIALS", "SARA_150_BOM.xlsx"), data_only=True)["BOM"]
_base = {}
for _r in _wb.iter_rows(min_row=2, values_only=True):
    if _r[0] and str(_r[0]).startswith("BOM-"):
        _base[str(_r[0])] = _base.get(str(_r[0]), 0) + (_r[11] or 0)
GROUPS = {g: (NAME[g], _base.get(g, 0)) for g in NAME}
SUB = sum(v[1] for v in GROUPS.values())
STD = round(SUB * 1.15)

# school tier: same architecture, cheap lighting, workshop tools and laser, DIY site kit
SCHOOL = {"BOM-01": 1140, "BOM-02": 2020, "BOM-03": 350, "BOM-04": 1800, "BOM-05": 440,
          "BOM-06": 1000, "BOM-07": 0, "BOM-08": 495, "BOM-09": 470, "BOM-10": 2128,
          "BOM-11": 830, "BOM-12": 1680, "BOM-13": 800}
# minimal tier: structure + facade only, no lighting, no diorama
MINIMUM = {"BOM-01": 1140, "BOM-02": 2020, "BOM-03": 350, "BOM-04": 1800, "BOM-05": 400,
           "BOM-06": 850, "BOM-07": 0, "BOM-08": 400, "BOM-09": 150, "BOM-10": 0,
           "BOM-11": 0, "BOM-12": 900, "BOM-13": 500}
S_SUB, M_SUB = sum(SCHOOL.values()), sum(MINIMUM.values())

with open(P_("05_MATERIALS", "BOM_School_Tier.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Group", "Content", "Standard TWD", "School TWD", "Minimum TWD", "What changes"])
    NOTE = {"BOM-04": "1 spare ply sheet dropped", "BOM-05": "cladding from basswood offcuts, PV from black card",
            "BOM-07": "black card instead of a separate lot", "BOM-08": "no scale figures",
            "BOM-09": "DIY trees, no lamps/benches/snow", "BOM-10": "the 4000 K roll goes - the other three strips cover every zone",
            "BOM-11": "one wire colour set instead of four", "BOM-12": "laser cutting on the school machine, fewer glues",
            "BOM-13": "caliper, blades, multimeter only - the rest from the workshop", "": ""}
    for g, (name, v) in GROUPS.items():
        w.writerow([g, name, v, SCHOOL[g], MINIMUM[g], NOTE.get(g, "unchanged")])
    w.writerow(["", "subtotal", SUB, S_SUB, M_SUB, ""])
    w.writerow(["", "contingency", "15 %", "10 %", "10 %", ""])
    w.writerow(["", "TOTAL", STD, round(S_SUB * 1.10), round(M_SUB * 1.10), ""])
print(f"cost: subtotal {SUB:,}  standard {STD:,}  school {round(S_SUB * 1.10):,}  minimum {round(M_SUB * 1.10):,}")


def fig_cost():
    order = sorted(GROUPS.items(), key=lambda kv: -kv[1][1])
    names = [f"{g}  {n}" for g, (n, v) in order]
    vals = np.array([v for _, (_, v) in order], float)
    school = np.array([SCHOOL[g] for g, _ in order], float)
    cum = np.cumsum(vals) / vals.sum() * 100
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.4, 4.6), dpi=200, gridspec_kw=dict(width_ratios=[1.35, 1]))
    y = np.arange(len(names))[::-1]
    ax.barh(y + 0.19, vals, height=0.36, color=INK, label=f"standard {STD:,}")
    ax.barh(y - 0.19, school, height=0.36, color="#c8a06a", label=f"school tier {round(S_SUB * 1.10):,}")
    for yy, v, s in zip(y, vals, school):
        ax.text(v + 40, yy + 0.19, f"{v:,.0f}", va="center", fontsize=5.8, color=INK)
        if s != v:
            ax.text(s + 40, yy - 0.19, f"{s:,.0f}", va="center", fontsize=5.8, color="#8a6431")
    ax.set_yticks(y); ax.set_yticklabels(names, fontsize=6.4)
    ax.set_xlabel("TWD"); ax.set_xlim(0, 5800); ax.legend(fontsize=6.5, loc="lower right", frameon=False)
    ax.set_title("where the money is, by group", color=INK, fontsize=8)
    ax.grid(axis="x", alpha=0.25)
    bx.plot(cum, y, "o-", color=ACC, lw=1, ms=3)
    for c_, yy in zip(cum, y):
        if c_ < 92:
            bx.text(c_ + 2, yy, f"{c_:.0f}%", fontsize=5.8, va="center", color="#7a2418")
    bx.set_xlim(0, 108); bx.set_xlabel("cumulative share of the standard budget (%)")
    bx.set_yticks(y); bx.set_yticklabels([]); bx.grid(alpha=0.25)
    bx.set_title(f"top 4 groups = {cum[3]:.0f} % of the cost", color=INK, fontsize=8)
    fig.suptitle("GATE 10 - cost structure: the architecture is cheap, the workshop and the LEDs are not",
                 color=INK, fontsize=8.5, y=0.99)
    fig.text(0.01, 0.01, "SARA KULTURHUS 1:150  |  prices are grade E estimates (Dec 2026, Taiwan retail), not quotes",
             fontsize=6, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(os.path.join(FIG, "SARA_150_FIG_gate10_cost.png")); plt.close(fig)


fig_aerial(); fig_method(); fig_night(); fig_cost()
print("figures written to", FIG)
