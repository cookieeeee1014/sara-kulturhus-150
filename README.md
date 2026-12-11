# SARA KULTURHUS 1:150 — 檔案導覽 (README)

Sara Kulturhus（Skellefteå，White Arkitekter 2021，20 層 / 72.8 m）的 **1:150 實體模型 + 完整文件包**。
所有尺寸由單一檔案 `04_CAD_MODELS/scripts/sara_geom.py` 產生，其他檔案都是它的下游。

## 交作業先看這四個

| 檔案 | 內容 |
|---|---|
| `08_PRESENTATION/Final_Report.pdf` | 5 頁技術報告，全部圖紙與數字的入口 |
| `08_PRESENTATION/Presentation.pptx` | 11 頁簡報（含 Gate 09 量測、Gate 10 成本） |
| `01_RESEARCH/GATE09_Report.md` | **立面照量測**：怎麼把 D 級假設換成 C 級 |
| `01_RESEARCH/GATE10_Report.md` | **成本拆解**：TWD 24,981 花在哪、學校版怎麼砍 |
| `05_MATERIALS/SARA_150_BOM_Trimmed.xlsx` | **砍過的預算**：工具/雷射/樺木板/耗材全轉校內資源 → 現金 4,515 |

## 資料夾

```
01_RESEARCH/         Gate 01-10 報告、尺寸表、參考資料庫、量測用照片
02_ARCHITECTURAL_DRAWINGS/  GA 圖集 A3（8 頁）、Details
03_STRUCTURAL/       零件表、定位表、排版與雷射切割計畫
04_CAD_MODELS/       STL x4、DXF x18（CUT/MARK/LABEL 分層）、生成腳本
05_MATERIALS/        BOM xlsx（三檔價格）、BOM_Trimmed xlsx（校內資源版）、BOM_School_Tier.csv
06_ELECTRONICS/      電路圖、配線圖、元件表、ESP32 韌體
07_CONSTRUCTION/     施工手冊 11 階段、品質檢查表、組裝圖
08_PRESENTATION/     報告、簡報、12 張渲染、9 張分析圖
```

## 關鍵數字

- 比例 1:150；總高 485.3 mm（= 72.8 m，B 級）；平面 808.4 × 393.8 mm
- 底板 1200 × 800 × 18 mm MDF，內含 40 mm 電路腔
- 樓層：F1-F5 講台 23.0 m；**F6-F20 共 15 層 × 3.2 m（C 級，照片量測）**；屋頂帶 1.8 m
- 零件 73 種 / 985 件；18 張雷射板 + 43 枝條料；11 個施工階段、111 工時

## 重建順序

```bash
cd 04_CAD_MODELS/scripts
for s in build_gate03 build_gate04 build_gate05 build_gate06 build_gate07 build_gate08 build_gate09; do python $s.py; done
python build_bom_trimmed.py   # 產生 SARA_150_BOM_Trimmed.xlsx（砍過的預算）
python audit_gate08.py        # 10 項一致性檢查，應全部 PASS
```

需求：Python 3.10+、numpy、matplotlib、openpyxl、pymupdf、python-pptx；照片量測另需 Pillow、scipy。

## 已知限制

- 沒有官方圖（bygglov handlingar）：平面 C 級、塔樓尺寸 D 級、樓層 C 級（±0.1 m）
- 講台內部、屋頂退縮、露台範圍、入口位置未經查證
- 模組數 208 vs 官方 205 未解
- 價格為 E 級估算（2026-12，台灣零售），不是報價
- 渲染為 LOD 100 色塊，非寫實

## 授權

量測用照片來自 Wikimedia Commons，CC BY-SA 4.0：
`Sara Kulturhus.jpg` © Papmeister (2022-02-18)；`Sara Kulturhus juli 2023.png`、`Sara Kulturhus juli 2021.jpg` © Spisen (2023-07-09 / 2021-07-22)。
再利用時必須標註作者與授權。
