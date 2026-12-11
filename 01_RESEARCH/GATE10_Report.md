# GATE 10: Cost structure and the school-tier budget

Files:
- `05_MATERIALS/SARA_150_BOM.xlsx`: the full bill of materials, three price tiers per line
- `05_MATERIALS/BOM_School_Tier.csv`: the same groups, with what is cut and what it saves
- `08_PRESENTATION/Renderings/SARA_150_FIG_gate10_cost.png`: where the money is
- `04_CAD_MODELS/scripts/build_gate09.py` (function `fig_cost`): the figure and the CSV are generated, not hand-drawn

## 1 The number that was questioned

The standard tier totals **TWD 24,981**. That is not a mistake in the arithmetic, and it is not outrageous for what is described: 985 parts, 111 work-hours, a lit interior and an 8-storey-scale model 1.2 m wide. It is the **wrong tier for a school assignment**, and the reason is visible the moment the total is broken down.

## 2 Where the money actually goes

Standard tier, by BOM group (subtotal 21,723 TWD, + 15 % contingency):

| Group | Content | TWD | Share |
|---|---|---|---|
| BOM-13 | Tools (multimeter, mat, chopper, iron, clamps...) | **5,000** | 23.0 % |
| BOM-12 | Glue, paint, sandpaper, **laser cutting service 1,500** | **3,180** | 14.6 % |
| BOM-10 | Electronics (ESP32, 12 channels, 4 LED rolls) | **2,378** | 10.9 % |
| BOM-04 | Birch ply 2.0 mm, 5 sheets at 450 | **2,250** | 10.4 % |
| BOM-02 | Basswood 3x3, brass rod, CLT ply | 2,020 | 9.3 % |
| BOM-09 | Site kit: trees, lamps, benches, paint, snow | 1,440 | 6.6 % |
| BOM-01 | Base plate, frame, inserts | 1,140 | 5.2 % |
| BOM-11 | Wire, JST, heat-shrink | 1,030 | 4.7 % |
| BOM-08 | Basswood sheet + 100 scale figures | 895 | 4.1 % |
| BOM-06 | Acrylic glazing + vinyl mullions | 1,000 | 4.6 % |
| BOM-05 | Styrene + podium cladding allowance | 840 | 3.9 % |
| BOM-03 | Cement skim | 350 | 1.6 % |
| BOM-07 | Roof PV / terrace lot | 200 | 0.9 % |

Read it as four claims:

1. **A quarter of the budget is tools.** They are reusable, they are not part of the model, and a model-making workshop already has almost all of them. This is the single largest line.
2. **The laser bill is real money.** 1,500 TWD for about 1-2 h of machine time, and 47 % of the whole "consumables" group. Every architecture school has the machine.
3. **The electronics are 11 % but they are also 20 % of the drawing content** - the circuit, the firmware, the wiring diagram, the 62-row LED schedule. Cutting them saves money and loses a large part of the project.
4. **The architecture itself - base, plywood, basswood, brass, acrylic, cladding - is 7,250 TWD, i.e. 33 %.** The building is the cheap part. The model gets expensive in the *diorama* (trees, figures, lamps, benches, snow: 1,840) and in the *service* (tools + laser: 6,500).

Cumulative: the top 4 groups are 59 % of the subtotal; the top 6 are 75 %.

## 3 Three tiers

| Tier | Total TWD | What it is |
|---|---|---|
| **A - as designed** | **24,981** | Competition model: own tools, laser service, lit model, full site diorama |
| **B - school tier** | **14,468** | Same building and same lighting; borrowed tools and laser, no figures, smaller site kit, one LED colour fewer |
| **C - building only** | **9,361** | Structure, facade, base. No lighting, no diorama. Still a complete architectural model |

### Tier B: the cuts, line by line

| Change | Saves |
|---|---|
| Tools: keep caliper + blades + multimeter, borrow the rest | -4,200 |
| Laser cutting on the school machine | -1,500 |
| Drop the 100 scale figures | -400 |
| Trees made from wire and foam; no lamps, benches, snow | -970 |
| 4 ply sheets instead of 5 (no spare) | -450 |
| Podium cladding from basswood offcuts, PV from one black sheet | -400 |
| Drop the 4000 K strip (2700 K + 3000 K cover every zone) | -250 |
| One wire set instead of four colours | -200 |
| **Total cut** | **-8,570** (subtotal 21,723 -> 13,153) |

### What tier B keeps

The measured 1:150 building, the CLT cores split at F5, the four brass trusses, the acrylic curtain wall with real mullions, the engraved slabs, all 18 cut files - and the lighting system: ESP32, 12 MOSFET channels, three colour temperatures, seven modes, the Wi-Fi UI. If the lighting is the part of the assignment being marked, tier B is the cheapest honest way to keep it.

## 4 What the prices are, and what they are not

Every price is grade **E**: typical Taiwan retail (model shops, lumber yards, online marketplaces), December 2026, **not a quote and not a checked listing**. Expect +/-20 % on the materials and larger swings on imported electronics. Two lines are deliberately conservative: the brass rod (630) and the birch ply (450/sheet) are the two items people under-budget most often.

The cheap alternatives that were rejected on purpose:
- **1.5 mm styrene instead of brass for the trusses** (-1,000): cheaper, but the trusses are the one place where the model's claim - "the real system types in real materials" - is visible in the silhouette. Keep the brass.
- **Printed 1:150 furniture decals instead of trees and lamps** (-1,000): faster, but at 1:150 a printed flat reads as a mistake next to a 3D model. Better to have fewer objects.

## 5 Rule of thumb for the next model

For a model of this kind (large footprint, lit, detailed facade), the split that repeats is roughly: **materials 55 %, service and consumables 25 %, electronics 15 %, contingency 5 %** - once tools are excluded. If a budget is quoted with tools inside, it is not a model budget, it is a workshop budget.

## Gate result

**Passes.** The standard figure is explained line by line; the school tier is 42 % cheaper and loses no architecture; the building-only tier is 63 % cheaper and still submittable. The BOM now carries the tiers, so the choice is explicit instead of hidden in one number.

**Next:** build tier B, then run the Final Inspection Checklist.

## D 檔：把校內資源當 0（追加，2026-12-12）

如果把「系上本來就有」的東西全部不計現金支出，清單如下（逐項判定見
`05_MATERIALS/SARA_150_BOM_Trimmed.xlsx`，可重跑 `build_bom_trimmed.py` 重生）：

| 群組 | 標準 | 轉校內資源 | 還要買 |
|---|---|---|---|
| BOM-10 電子 | 2,378 | 408（電阻/洞洞板/保險絲/開關/轉板） | 1,970 |
| BOM-02 巴沙木+黃銅 | 2,020 | 480（CLT 夾板） | 1,540 |
| BOM-12 膠/漆/砂紙 | 1,680 | 1,680（工房共用） | 0 |
| BOM-09 景觀 | 1,440 | 1,440（不施作） | 0 |
| BOM-01 底板+松木 | 1,140 | 1,020（工房餘料） | 120（M3） |
| BOM-11 線材接頭 | 1,030 | 990（實驗室線材箱） | 40（DC 座） |
| BOM-06 壓克力+vinyl | 1,000 | 1,000 | 0 |
| BOM-08 巴沙木片+人偶 | 895 | 400（人偶不採購） | 495 |
| BOM-05 飾板+苯乙烯 | 840 | 840（剩料） | 0 |
| BOM-03 水泥漿 | 350 | 0 | 350 |
| BOM-07 PV/露台 | 200 | 200（剩料） | 0 |
| BOM-04 樺木板 / BOM-13 工具 | 7,250 | 7,250 | 0 |
| **小計** | **21,723** | **17,208** | **4,515** |

加 10% 備用金 = **4,967**，比原案 24,981 少 80%。剩下 4,515 幾乎都是沒有替代品的
材料：LED 燈條 1,000、黃銅桿 1,090、巴沙木 945、控制板與電源 750、水泥漿 350、
巴沙木片 495。

三點必須寫進報告，否則會被追問：

1. **「0」不是真的 0**：工房耗材、老師的材料費、雷切機耗材都在燒錢，要寫「校內資源借用」並註明來源。
2. **備用金比例要下調**：基數從 21,723 掉到 4,515，仍用 15% 就多算了，改 10%。
3. **最大的風險不是錢，是排程**：借用工具＝受工房開放時段限制，原 111 工時 / 45 天要徑假設「工具在手」，至少加 20% 緩衝。
