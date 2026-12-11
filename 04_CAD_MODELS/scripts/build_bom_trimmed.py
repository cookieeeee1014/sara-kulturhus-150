"""Build SARA_150_BOM_Trimmed.xlsx - the 'everything the school can supply is free' budget.

Reads 05_MATERIALS/SARA_150_BOM.xlsx (BOM sheet, standard tier) and writes a
four-sheet workbook: line-by-line decisions, tier comparison, shopping order,
assumptions.  Nothing in the source workbook is modified.

    python build_bom_trimmed.py
"""
import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "05_MATERIALS", "SARA_150_BOM.xlsx")
DST = os.path.join(ROOT, "05_MATERIALS", "SARA_150_BOM_Trimmed.xlsx")

BORROW = "校內資源"
BUY = "自購"
DROP = "不採購"

# material id -> (decision, reason)   ids '-' fall back to the name rules below
BY_ID = {
    "MAT-MDF18": (BORROW, "工房餘料（裁剩 18 mm MDF）"),
    "MAT-PINE18x40": (BORROW, "工房餘料（松木條）"),
    "MAT-M3": (BUY, "五金，無替代"),
    "MAT-BASS3x3": (BUY, "主材：巴沙木條 3×3，30 支"),
    "MAT-BRASS-SQ1.5": (BUY, "桁架方棒，唯一「真結構」"),
    "MAT-BRASS-R1": (BUY, "桁架圓棒"),
    "MAT-BRASS-R3": (BUY, "斜撐用細圓棒"),
    "MAT-CLT1.5": (BORROW, "與樺木板同料，向工房索取 1.5 mm 夾板"),
    "MAT-CEM": (BUY, "講台木紋混凝土質感，不能省"),
    "MAT-PLY2": (BORROW, "工房庫存 2 mm 樺木板（22 個雷射檔共用）"),
    "MAT-STY1-BLK": (BORROW, "剩料"),
    "MAT-STY1-GRY": (BORROW, "剩料"),
    "MAT-ACR1": (BORROW, "系上有壓克力庫存；沒有就別省（會明顯變醜）"),
    "MAT-VINYL05": (DROP, "改用遮蔽膠帶畫線條"),
    "MAT-BASS1": (BUY, "立面鰭片用巴沙木片 9 張"),
}
BY_NAME = {
    "Laser cutting service": (BORROW, "系上雷切機，0 元"),
    "Podium cladding allowance": (BORROW, "用裁切剩料拼"),
    "Roof PV / terrace detail": (BORROW, "剩料"),
    "1:150 scale figures": (DROP, "作業不擺人偶"),
    "SOT-23 to DIP adapter PCB": (BORROW, "實驗室零件箱"),
    "Resistor kit 1/4 W": (BORROW, "實驗室零件箱"),
    "Protection: fuse holder": (BORROW, "實驗室零件箱"),
    "Tactile switch 12 mm": (BORROW, "實驗室零件箱"),
    "Perfboard 7 x 9 cm": (BORROW, "實驗室零件箱"),
    "Silicone wire": (BORROW, "電子實驗室線材箱"),
    "Kynar wire-wrap": (BORROW, "電子實驗室線材箱"),
    "JST-XH kit": (BORROW, "電子實驗室線材箱"),
    "Heat-shrink": (BORROW, "電子實驗室線材箱"),
}
BY_GROUP_ALWAYS = {
    "BOM-13": (BORROW, "工具為重複使用，向工房/實驗室借用"),
    "BOM-12": (BORROW, "膠、漆、砂紙為工房共用耗材"),
    "BOM-09": (DROP, "作業不施作景觀（樹/路燈/長椅/假雪）"),
}
BUY_DEFAULT_REASON = "無替代品，需自購"

THIN = Side(style="thin", color="C8C8C8")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEAD_FILL = PatternFill("solid", fgColor="1F3B57")
HEAD_FONT = Font(bold=True, color="FFFFFF", size=10)
BAND = PatternFill("solid", fgColor="F2F4F7")
GREEN = PatternFill("solid", fgColor="FFF2CC")
GREY = PatternFill("solid", fgColor="EDEDED")


def read_source():
    ws = openpyxl.load_workbook(SRC, data_only=True)["BOM"]
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] and str(r[0]).startswith("BOM-") and r[1] and r[2] and r[11] is not None:
            out.append(dict(group=r[0], mat=str(r[1]), name=str(r[2]), spec=str(r[3] or ""),
                            unit=str(r[5] or ""), qty=float(r[7] or 0),
                            price=float(r[10] or 0), ext=float(r[11])))
    return out


def decide(row):
    if row["group"] in BY_GROUP_ALWAYS:
        return BY_GROUP_ALWAYS[row["group"]]
    if row["mat"] in BY_ID:
        return BY_ID[row["mat"]]
    for key, val in BY_NAME.items():
        if row["name"].startswith(key):
            return val
    return (BUY, BUY_DEFAULT_REASON)


def style_header(ws, ncol, row=1):
    for c in range(1, ncol + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill, cell.font = HEAD_FILL, HEAD_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row].height = 30
    ws.freeze_panes = f"A{row + 1}"   # string only - ws.cell() would instantiate A2 and push appends down


def build():
    rows = read_source()
    dec = [(r, *decide(r)) for r in rows]
    std_total = sum(r["ext"] for r in rows)
    now_total = sum(r["ext"] for r, d, _ in dec if d == BUY)

    wb = openpyxl.Workbook()
    # ---------------- sheet 1 : line items ----------------
    ws = wb.active
    ws.delete_rows(1, 1)          # a fresh sheet reserves row 1; drop it so headers land on row 1
    ws.title = "1_砍過的清單"
    head = ["Group", "Material ID", "項目", "規格", "單位", "原數量", "原單價",
            "原小計", "判定", "現在的數量", "現在的單價", "現在成本", "理由 / 來源"]
    ws.append(head)
    style_header(ws, len(head))
    for i, (r, d, why) in enumerate(dec):
        q = r["qty"] if d == BUY else 0
        p = r["price"] if d == BUY else 0
        ws.append([r["group"], r["mat"], r["name"], r["spec"][:70], r["unit"],
                   r["qty"], r["price"], None, d, q, p, None, why])
        n = ws.max_row
        ws.cell(row=n, column=8, value=f"=F{n}*G{n}")
        ws.cell(row=n, column=12, value=f"=J{n}*K{n}")
        for c in (6, 7, 8, 10, 11, 12):
            ws.cell(row=n, column=c).number_format = "#,##0"
        for c in range(1, 14):
            ws.cell(row=n, column=c).border = BORDER
            if i % 2:
                ws.cell(row=n, column=c).fill = BAND
        fill = {BUY: GREEN, BORROW: GREY, DROP: GREY}[d]
        ws.cell(row=n, column=9).fill = fill
        ws.cell(row=n, column=12).fill = fill
        ws.cell(row=n, column=9).alignment = Alignment(horizontal="center")
    last = ws.max_row
    ws.append([])
    s = ws.max_row + 1
    ws.cell(row=s, column=1, value="小計")
    ws.cell(row=s, column=8, value=f"=SUM(H2:H{last})").number_format = "#,##0"
    ws.cell(row=s, column=11, value="標準 → 校內全用")
    ws.cell(row=s, column=12, value=f"=SUM(L2:L{last})").number_format = "#,##0"
    for c in (1, 8, 11, 12):
        ws.cell(row=s, column=c).font = Font(bold=True, size=11)
        ws.cell(row=s, column=c).border = BORDER
    widths = [9, 17, 38, 34, 7, 8, 9, 10, 11, 10, 10, 11, 44]
    for c, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(c)].width = w

    # ---------------- sheet 2 : tiers ----------------
    w2 = wb.create_sheet("2_四檔比較")
    w2.delete_rows(1, 1)
    grp_std, grp_d = {}, {}
    for r, d, _ in dec:
        grp_std[r["group"]] = grp_std.get(r["group"], 0.0) + r["ext"]
        if d == BUY:
            grp_d[r["group"]] = grp_d.get(r["group"], 0.0) + r["ext"]
    h2 = ["等級", "小計", "備用金", "總額", "省下", "省多少 %", "說明"]
    w2.append(h2)
    style_header(w2, len(h2))
    tiers = [
        ("A 原案", 21723, 0.15, "含工具、雷射代工、人偶、景觀"),
        ("B 學校版", 13153, 0.10, "工具/雷射/人偶歸零，場景縮小，燈光全留"),
        ("C 只做建築", 8510, 0.10, "不接電、不做景觀"),
        ("D 校內全用", now_total, 0.10, "工具/雷射/樺木/耗材/線材/壓克力/底板"
                                       "/景觀全部轉校內資源（本檔的金額）"),
    ]
    for name, sub, cont, note in tiers:
        w2.append([name, sub, cont,
                   f"=ROUND(B{w2.max_row+1}*(1+C{w2.max_row+1}),0)",
                   f"=$D$2-D{w2.max_row+1}",
                   f"=E{w2.max_row+1}/$D$2", note])
    for r in range(2, 6):
        for c in (2, 4, 5):
            w2.cell(row=r, column=c).number_format = "#,##0"
        w2.cell(row=r, column=3).number_format = "0%"
        w2.cell(row=r, column=6).number_format = "0.0%"
        w2.cell(row=r, column=2).font = Font(bold=True, size=10)
        for c in range(1, 8):
            w2.cell(row=r, column=c).border = BORDER
            if r == 5:
                w2.cell(row=r, column=c).fill = GREEN
                w2.cell(row=r, column=c).font = Font(bold=True, size=10)

    w2.append([])
    w2.append(["分組：標準 vs 校內全用"])
    w2.cell(row=w2.max_row, column=1).font = Font(bold=True, size=11)
    w2.append(["Group", "標準", "砍掉", "校內全用", "占 D 小計", "說明"])
    hr = w2.max_row
    for c in range(1, 7):
        w2.cell(row=hr, column=c).font = Font(bold=True)
        w2.cell(row=hr, column=c).fill = PatternFill("solid", fgColor="DCE3EA")
    gstart = hr + 1
    label = {"BOM-01": "底板 / 松木 / M3", "BOM-02": "巴沙木 / 黃銅 / CLT",
             "BOM-03": "水泥漿", "BOM-04": "樺木板 2 mm", "BOM-05": "苯乙烯 / 飾板",
             "BOM-06": "壓克力 / vinyl", "BOM-07": "屋頂 PV / 露台",
             "BOM-08": "巴沙木片 / 人偶", "BOM-09": "景觀元件",
             "BOM-10": "電子", "BOM-11": "線材 / 接頭",
             "BOM-12": "膠 / 漆 / 砂紙", "BOM-13": "工具"}
    for g in sorted(grp_std):
        s_std = grp_std[g]
        s_d = grp_d.get(g, 0.0)
        w2.append([g, round(s_std), f"=B{w2.max_row+1}-D{w2.max_row+1}", round(s_d),
                   f"=D{w2.max_row+1}/{now_total}", label.get(g, "")])
        rr = w2.max_row
        for c in (2, 3, 4):
            w2.cell(row=rr, column=c).number_format = "#,##0"
        w2.cell(row=rr, column=5).number_format = "0.0%"
        for c in range(1, 7):
            w2.cell(row=rr, column=c).border = BORDER
    w2.append(["合計", f"=SUM(B{gstart}:B{w2.max_row})", f"=SUM(C{gstart}:C{w2.max_row})",
               f"=SUM(D{gstart}:D{w2.max_row})", f"=D{w2.max_row+1}/{now_total}", ""])
    rr = w2.max_row
    for c in (2, 3, 4):
        w2.cell(row=rr, column=c).number_format = "#,##0"
        w2.cell(row=rr, column=c).font = Font(bold=True)
    w2.cell(row=rr, column=5).number_format = "0.0%"
    w2.cell(row=rr, column=5).font = Font(bold=True)
    w2.cell(row=rr, column=1).font = Font(bold=True)
    widths2 = [30, 12, 10, 13, 11, 44]
    for c, wd in enumerate(widths2, 1):
        w2.column_dimensions[get_column_letter(c)].width = wd

    # ---------------- sheet 3 : shopping order ----------------
    w3 = wb.create_sheet("3_採購順序")
    w3.delete_rows(1, 1)
    w3.append(["批次", "項目", "數量", "單價", "小計", "為什麼先買 / 何時買"])
    style_header(w3, 6)
    batches = [
        (1, "MAT-BASS3x3", "巴沙木條 3×3", "先買：整棟的立面鰭片與細部都靠它"),
        (1, "MAT-BRASS-SQ1.5", "黃銅方棒 1.5", "先買：斜撐桁架，鋼構的「真結構」"),
        (1, "MAT-BRASS-R1", "黃銅圓棒 1.0", "先買：斜撐備料"),
        (1, "MAT-BRASS-R3", "黃銅圓棒 3.0", "先買：節點"),
        (2, "LED2700", "LED 燈條 2700K ×2", "第二：旅館層主色，光效佔整件作品 70% 的印象"),
        (2, "LED3000", "LED 燈條 3000K", "第二：室內公共區"),
        (2, "LED4000", "LED 燈條 4000K", "第二：工作照明（可延後）"),
        (2, "ESP32", "ESP32-DevKitC", "第二：控制器，先燒錄再組裝"),
        (2, "PSU", "12 V 5 A 電源", "第二：通電測試需要"),
        (2, "MOSFET", "AO3400A ×20", "第二：12 通道驅動"),
        (2, "BUCK", "MP1584 降壓 ×2", "第二：5 V 給控制板"),
        (2, "LED0603", "0603 暖白 LED", "第二：房間小燈（零件箱有就免）"),
        (3, "MAT-BASS1", "巴沙木片 ×9", "第三：立面板，等立面定位確定再買"),
        (3, "MAT-CEM", "水泥漿", "第三：講台最後施作"),
        (3, "MAT-M3", "M3 銅釘 + 螺絲", "第三：組立時才用"),
        (3, "DCJACK", "DC 電源座", "第三：外殼開孔前"),
    ]
    price = {"MAT-BASS3x3": 450, "MAT-BRASS-SQ1.5": 630, "MAT-BRASS-R1": 320, "MAT-BRASS-R3": 140,
             "LED2700": 500, "LED3000": 250, "LED4000": 250, "ESP32": 250, "PSU": 350,
             "MOSFET": 60, "BUCK": 90, "LED0603": 220, "MAT-BASS1": 495, "MAT-CEM": 350,
             "MAT-M3": 120, "DCJACK": 40}
    for b, key, label, why in batches:
        w3.append([b, label, 1, price[key], f"=C{w3.max_row+1}*D{w3.max_row+1}", why])
        rr = w3.max_row
        w3.cell(row=rr, column=4).number_format = "#,##0"
        w3.cell(row=rr, column=5).number_format = "#,##0"
        for c in range(1, 7):
            w3.cell(row=rr, column=c).border = BORDER
        fill = {1: PatternFill("solid", fgColor="FFE2E2"),
                2: PatternFill("solid", fgColor="FFF2CC"),
                3: PatternFill("solid", fgColor="E2F0D9")}[b]
        w3.cell(row=rr, column=1).fill = fill
        w3.cell(row=rr, column=1).alignment = Alignment(horizontal="center")
    w3.append([])
    w3.append(["", "合計", "", "", f"=SUM(E2:E{len(batches)+1})", ""])
    rr = w3.max_row
    w3.cell(row=rr, column=2).font = Font(bold=True)
    w3.cell(row=rr, column=5).font = Font(bold=True)
    w3.cell(row=rr, column=5).number_format = "#,##0"
    for c, wd in enumerate([8, 24, 8, 10, 12, 54], 1):
        w3.column_dimensions[get_column_letter(c)].width = wd

    # ---------------- sheet 4 : assumptions ----------------
    w4 = wb.create_sheet("4_假設與風險")
    w4.delete_rows(1, 1)
    w4.append(["條目", "內容"])
    style_header(w4, 2)
    notes = [
        ("價格來源", "SARA_150_BOM.xlsx 標準欄（2026-12，台灣零售，E 級估算，不是報價）。"),
        ("判「校內資源」的原則", "系上工房或電子實驗室在正常教學使用中一定有的東西：工具、雷切機、樺木板庫存、"
                                 "膠漆砂紙、線材接頭、小型電子零件、裁切剩料、壓克力庫存。"),
        ("判「自購」的原則", "沒有替代品或替代會明顯掉品質：巴沙木、黃銅桿、LED 燈條、控制板與電源、水泥漿、M3 五金。"),
        ("判「不採購」的原則", "作業不需要的敘事元素：1:150 人偶、景觀（樹/路燈/長椅/道路漆/假雪）、vinyl 條。"),
        ("備用金", "標準版 15%；校內全用版改 10%，因為基數從 21,723 掉到 4,515，"
                   "備用金的用途是吸收單價誤差，不是吸收「忘記買」。"),
        ("「0 元」不是真的 0", "工房耗材、老師的材料費、雷切機耗材都在燒錢。報告要寫「校內資源借用」並註明來源，"
                                "不要寫成免費，否則評審會追問。"),
        ("最大風險不是錢", "工具借用＝受工房開放時段限制。原 111 工時 / 45 天要徑假設「工具在手」，"
                            "改成借用後排程至少 +20% 緩衝。"),
        ("壓克力", "系上有庫存就 0；沒有就自己買 600，不要用描圖紙替代（玻璃帷幕的賣相全靠它）。"),
        ("現金流", "第一批 2,035 就能開工（巴沙木＋黃銅），全部 4,515；"
                    "就算最後超支 10%，也只有 450。"),
    ]
    for k, v in notes:
        w4.append([k, v])
        rr = w4.max_row
        w4.cell(row=rr, column=1).font = Font(bold=True, size=10)
        w4.cell(row=rr, column=2).alignment = Alignment(wrap_text=True, vertical="top")
        for c in (1, 2):
            w4.cell(row=rr, column=c).border = BORDER
        w4.row_dimensions[rr].height = 46
    w4.column_dimensions["A"].width = 22
    w4.column_dimensions["B"].width = 100

    wb.save(DST)
    print(f"wrote {DST}")
    print(f"standard subtotal {std_total:,.0f}  ->  trimmed subtotal {now_total:,.0f}"
          f"  (+10% = {now_total*1.10:,.0f})")
    print("groups (self-buy only):")
    for g in sorted(grp_d):
        if grp_d[g] > 0:
            print(f"  {g} {grp_d[g]:8,.0f}  {grp_d[g]/now_total*100:4.1f}%")


if __name__ == "__main__":
    build()
