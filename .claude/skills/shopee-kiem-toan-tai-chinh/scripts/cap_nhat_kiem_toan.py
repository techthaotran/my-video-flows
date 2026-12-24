#!/usr/bin/env python3
"""
Cập nhật lịch sử kiểm toán tài chính Shopee & sinh lại HTML Dashboard.
- Tự động phát hiện thay đổi so với bản lưu gần nhất (không ghi trùng nếu số liệu không đổi).
- Lưu lịch sử vào JSON + CSV + Markdown changelog.
- Sinh dashboard HTML sạch, dễ đọc, có tab, mô phỏng lãi và xem lịch sử theo ngày.
"""

import argparse
import csv
import json
import os
import sys
from pathlib import Path


def calc_metrics(s: dict) -> dict:
    f = s["fees"]
    total_voucher = f["voucher_shop"] + f["voucher_cofund"]
    total_platform = (
        f["commission_fee"]
        + f["transaction_fee"]
        + f["service_fee"]
        + f["piship_fee"]
        + f["ams_fee"]
        + f["auto_topup_ads"]
    )
    total_tax = f["tax_vat"] + f["tax_pit"]
    total_deductions = total_voucher + total_platform + total_tax

    net_sales = s["net_product_sales"]
    escrow = s["escrow_payout"]
    fee_pct = (total_deductions / net_sales * 100) if net_sales else 0.0

    ads_d30 = s["ads"]["d30"]
    vat_rate = s["ads"].get("vat_rate", 0.08)
    ads_with_vat = round(ads_d30["spend"] * (1 + vat_rate))
    ads_additional = ads_with_vat - f["auto_topup_ads"]

    pack_per = s["orders_30d"].get("packaging_per_order", 5000)
    packaging = s["settled_orders_total"] * pack_per

    cogs_pct = s.get("default_cogs_pct", 48.0)
    cogs = round(net_sales * (cogs_pct / 100.0))

    net_profit = escrow - ads_additional - packaging - cogs
    net_margin = (net_profit / net_sales * 100) if net_sales else 0.0

    pen_orders = s["orders_30d"]["delivery_failed"] + s["orders_30d"]["returned_buyer"]
    pen_fee = pen_orders * s["orders_30d"].get("piship_penalty_per_order", 2700)

    return {
        "total_voucher": total_voucher,
        "total_platform": total_platform,
        "total_tax": total_tax,
        "total_deductions": total_deductions,
        "fee_pct": round(fee_pct, 2),
        "ads_with_vat": ads_with_vat,
        "ads_additional": ads_additional,
        "packaging": packaging,
        "cogs": cogs,
        "net_profit": net_profit,
        "net_margin": round(net_margin, 2),
        "pen_orders": pen_orders,
        "pen_fee": pen_fee,
    }


def fmt_vnd(n: float, sign: bool = False) -> str:
    prefix = "-" if n < 0 else ("+" if sign and n > 0 else "")
    return f"{prefix}{abs(round(n)):,}".replace(",", ".") + "đ"


def compare_snapshots(old: dict, new: dict) -> list[str]:
    """Return human-readable list of changed metrics between two snapshots."""
    mo = calc_metrics(old)
    mn = calc_metrics(new)
    diffs = []

    checks = [
        ("DT gộp sau hoàn", old["net_product_sales"], new["net_product_sales"], "vnd"),
        ("Thực nhận về ví", old["escrow_payout"], new["escrow_payout"], "vnd"),
        ("Chờ giải ngân", old["pending_payout"], new["pending_payout"], "vnd"),
        ("Tổng phí & thuế (%)", mo["fee_pct"], mn["fee_pct"], "pct"),
        ("Hoa hồng AMS", old["fees"]["ams_fee"], new["fees"]["ams_fee"], "vnd"),
        ("Đơn mất phí -2.700đ", mo["pen_orders"], mn["pen_orders"], "int"),
        ("Chi phí Ads 30N (+VAT)", mo["ads_with_vat"], mn["ads_with_vat"], "vnd"),
        ("ROAS 30N", old["ads"]["d30"]["roas"], new["ads"]["d30"]["roas"], "num"),
        ("ROAS 7N", old["ads"]["d7"]["roas"], new["ads"]["d7"]["roas"], "num"),
        ("Số dư ví Ads", old["ads"]["wallet_balance"], new["ads"]["wallet_balance"], "vnd"),
        ("Lợi nhuận ròng (COGS TB)", mo["net_profit"], mn["net_profit"], "vnd"),
    ]

    for label, v_old, v_new, kind in checks:
        if v_old != v_new:
            delta = v_new - v_old
            if kind == "vnd":
                diffs.append(f"- **{label}:** `{fmt_vnd(v_old)}` -> `{fmt_vnd(v_new)}` ({fmt_vnd(delta, True)})")
            elif kind == "pct":
                diffs.append(f"- **{label}:** `{v_old:.2f}%` -> `{v_new:.2f}%` ({delta:+.2f} đ%)")
            elif kind == "int":
                diffs.append(f"- **{label}:** `{v_old}` -> `{v_new}` ({delta:+d})")
            else:
                diffs.append(f"- **{label}:** `{v_old:.2f}` -> `{v_new:.2f}` ({delta:+.2f})")
    return diffs


def write_csv(history: dict, csv_path: Path) -> None:
    fieldnames = [
        "audit_date",
        "audit_time",
        "period_label",
        "settled_orders_success",
        "settled_orders_returned",
        "net_product_sales",
        "escrow_payout",
        "pending_payout",
        "total_deductions",
        "fee_pct",
        "ams_fee",
        "penalty_orders",
        "penalty_fee",
        "ads_spend_30d",
        "ads_with_vat_30d",
        "roas_30d",
        "roas_7d",
        "wallet_balance",
        "default_cogs_pct",
        "net_profit_est",
        "net_margin_pct",
        "notes",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for s in history["snapshots"]:
            m = calc_metrics(s)
            w.writerow({
                "audit_date": s["audit_date"],
                "audit_time": s.get("audit_time", ""),
                "period_label": s["period_label"],
                "settled_orders_success": s["settled_orders_success"],
                "settled_orders_returned": s["settled_orders_returned"],
                "net_product_sales": s["net_product_sales"],
                "escrow_payout": s["escrow_payout"],
                "pending_payout": s["pending_payout"],
                "total_deductions": m["total_deductions"],
                "fee_pct": m["fee_pct"],
                "ams_fee": s["fees"]["ams_fee"],
                "penalty_orders": m["pen_orders"],
                "penalty_fee": m["pen_fee"],
                "ads_spend_30d": s["ads"]["d30"]["spend"],
                "ads_with_vat_30d": m["ads_with_vat"],
                "roas_30d": s["ads"]["d30"]["roas"],
                "roas_7d": s["ads"]["d7"]["roas"],
                "wallet_balance": s["ads"]["wallet_balance"],
                "default_cogs_pct": s.get("default_cogs_pct", 48.0),
                "net_profit_est": m["net_profit"],
                "net_margin_pct": m["net_margin"],
                "notes": s.get("notes", ""),
            })


def append_changelog(md_path: Path, title: str, lines: list[str]) -> None:
    if not md_path.exists():
        md_path.write_text("# Nhật ký thay đổi Kiểm toán Tài chính Shopee\n\n", encoding="utf-8")
    existing = md_path.read_text(encoding="utf-8")
    block = f"## {title}\n" + "\n".join(lines) + "\n\n"
    md_path.write_text(existing + block, encoding="utf-8")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Kiểm Toán Tài Chính Shopee - __SHOP_NAME__</title>
  <style>
    :root {
      --bg: #f6f8fb;
      --surface: #ffffff;
      --subtle: #f8fafc;
      --border: #e5e7eb;
      --border-strong: #cbd5e1;
      --text: #111827;
      --text-2: #374151;
      --muted: #6b7280;
      --accent: #ea580c;
      --accent-soft: #fff7ed;
      --green: #059669;
      --green-soft: #ecfdf5;
      --red: #dc2626;
      --red-soft: #fef2f2;
      --amber: #d97706;
      --amber-soft: #fffbeb;
      --blue: #2563eb;
      --blue-soft: #eff6ff;
      --purple: #7c3aed;
      --radius: 16px;
      --shadow: 0 1px 2px rgba(15, 23, 42, 0.04), 0 6px 20px rgba(15, 23, 42, 0.04);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      font-size: 14.5px;
      line-height: 1.6;
      padding: 28px 20px 72px;
      -webkit-font-smoothing: antialiased;
    }

    .wrap { max-width: 1140px; margin: 0 auto; }

    /* Top Header */
    .topbar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      margin-bottom: 22px;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 14px;
    }
    .logo {
      width: 48px;
      height: 48px;
      border-radius: 14px;
      background: linear-gradient(135deg, #ea580c, #f97316);
      color: #fff;
      font-weight: 800;
      font-size: 18px;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 4px 12px rgba(234, 88, 12, 0.22);
      flex-shrink: 0;
    }
    .brand h1 { font-size: 21px; font-weight: 800; letter-spacing: -0.4px; }
    .brand p { font-size: 13px; color: var(--muted); margin-top: 2px; }

    .controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
    }
    select.date-select {
      font-family: inherit;
      font-size: 13.5px;
      font-weight: 600;
      padding: 9px 14px;
      border-radius: 10px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text);
      cursor: pointer;
    }
    .btn {
      font-family: inherit;
      font-size: 13.5px;
      font-weight: 600;
      padding: 9px 15px;
      border-radius: 10px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text);
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .btn:hover { background: var(--subtle); }
    .btn.primary {
      background: var(--text);
      border-color: var(--text);
      color: #fff;
    }
    .btn.primary:hover { background: #1f2937; }

    /* Navigation Tabs */
    .tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      background: var(--surface);
      padding: 6px;
      border-radius: 14px;
      border: 1px solid var(--border);
      box-shadow: var(--shadow);
      margin-bottom: 24px;
    }
    .tab-btn {
      flex: 1;
      min-width: 165px;
      font-family: inherit;
      font-size: 13.5px;
      font-weight: 600;
      padding: 11px 16px;
      border-radius: 10px;
      border: none;
      background: transparent;
      color: var(--muted);
      cursor: pointer;
      transition: all 0.15s ease;
      text-align: center;
    }
    .tab-btn:hover { color: var(--text); background: var(--subtle); }
    .tab-btn.active {
      background: var(--accent-soft);
      color: #c2410c;
      font-weight: 700;
    }

    .tab-panel { display: none; }
    .tab-panel.active { display: block; animation: fadeIn 0.2s ease; }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: translateY(0); } }

    /* Verdict Banner */
    .verdict {
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 5px solid var(--accent);
      border-radius: var(--radius);
      padding: 20px 24px;
      box-shadow: var(--shadow);
      margin-bottom: 24px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
    }
    .verdict h2 { font-size: 16px; font-weight: 800; color: var(--text); margin-bottom: 6px; }
    .verdict p { font-size: 14px; color: var(--text-2); max-width: 820px; }

    /* Pills */
    .pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 12px;
      font-weight: 700;
      padding: 5px 11px;
      border-radius: 999px;
      white-space: nowrap;
    }
    .pill.green { background: var(--green-soft); color: var(--green); }
    .pill.red { background: var(--red-soft); color: var(--red); }
    .pill.amber { background: var(--amber-soft); color: var(--amber); }
    .pill.blue { background: var(--blue-soft); color: var(--blue); }
    .pill.gray { background: #f1f5f9; color: #475569; }

    /* 4 Spacious KPI Cards */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 18px;
      margin-bottom: 24px;
    }
    @media (max-width: 960px) { .kpi-grid { grid-template-columns: repeat(2, 1fr); } }
    @media (max-width: 560px) { .kpi-grid { grid-template-columns: 1fr; } }

    .kpi {
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 4px solid var(--border-strong);
      border-radius: var(--radius);
      padding: 20px 22px;
      box-shadow: var(--shadow);
    }
    .kpi.blue { border-top-color: var(--blue); }
    .kpi.red { border-top-color: var(--red); }
    .kpi.orange { border-top-color: var(--accent); }
    .kpi.green { border-top-color: var(--green); }
    .kpi-label {
      font-size: 12px;
      font-weight: 700;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.4px;
      margin-bottom: 10px;
    }
    .kpi-val {
      font-size: 26px;
      font-weight: 800;
      letter-spacing: -0.6px;
      font-variant-numeric: tabular-nums;
      margin-bottom: 8px;
    }
    .kpi-meta { font-size: 13px; color: var(--muted); line-height: 1.5; }

    .text-green { color: var(--green); }
    .text-red { color: var(--red); }
    .text-amber { color: var(--amber); }
    .text-blue { color: var(--blue); }
    .text-orange { color: var(--accent); }

    /* Cards & Grids */
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px 26px;
      box-shadow: var(--shadow);
      margin-bottom: 24px;
    }
    .card-head {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      margin-bottom: 20px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--border);
    }
    .card-title { font-size: 17px; font-weight: 800; letter-spacing: -0.2px; }
    .card-sub { font-size: 13px; color: var(--muted); margin-top: 3px; }

    .grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 24px;
      margin-bottom: 24px;
    }
    .grid-2 .card { margin-bottom: 0; }
    @media (max-width: 900px) { .grid-2 { grid-template-columns: 1fr; } }

    /* Spacious Waterfall */
    .wf-list { display: flex; flex-direction: column; gap: 14px; }
    .wf-row {
      display: grid;
      grid-template-columns: 260px 1fr 135px 68px;
      align-items: center;
      gap: 16px;
    }
    @media (max-width: 760px) {
      .wf-row { grid-template-columns: 160px 1fr 105px 54px; font-size: 13px; gap: 10px; }
    }
    .wf-name { font-weight: 600; color: var(--text); }
    .wf-name small { display: block; font-size: 12px; font-weight: 400; color: var(--muted); }
    .wf-track { height: 24px; background: #f1f5f9; border-radius: 7px; overflow: hidden; }
    .wf-fill { height: 100%; border-radius: 7px; transition: width 0.3s ease; }
    .wf-val { text-align: right; font-weight: 700; font-variant-numeric: tabular-nums; }
    .wf-pct { text-align: right; font-size: 12.5px; color: var(--muted); font-variant-numeric: tabular-nums; }
    .wf-row.total {
      padding-top: 14px;
      margin-top: 4px;
      border-top: 2px solid var(--border);
      font-size: 15.5px;
    }

    /* Tables */
    .table-wrap { overflow-x: auto; }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13.5px;
      font-variant-numeric: tabular-nums;
    }
    th, td {
      padding: 12px 12px;
      border-bottom: 1px solid #f1f5f9;
      text-align: left;
    }
    th {
      font-size: 11.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.4px;
      color: var(--muted);
      background: var(--subtle);
    }
    tbody tr:hover { background: #fafafa; }
    td.num, th.num { text-align: right; }
    tr.subtotal td {
      background: var(--subtle);
      font-weight: 700;
      border-top: 1.5px solid var(--border-strong);
      border-bottom: 1.5px solid var(--border-strong);
    }

    /* Donut + Legend */
    .donut-wrap {
      display: grid;
      grid-template-columns: 180px 1fr;
      gap: 24px;
      align-items: center;
      margin-bottom: 20px;
    }
    @media (max-width: 560px) { .donut-wrap { grid-template-columns: 1fr; justify-items: center; } }
    .legend { display: flex; flex-direction: column; gap: 10px; width: 100%; }
    .legend-row { display: flex; justify-content: space-between; align-items: center; font-size: 13.5px; gap: 10px; }
    .legend-l { display: flex; align-items: center; gap: 9px; color: var(--text-2); }
    .dot { width: 11px; height: 11px; border-radius: 3px; flex-shrink: 0; }

    /* Stacked bar */
    .stacked {
      display: flex;
      height: 32px;
      border-radius: 9px;
      overflow: hidden;
      margin-bottom: 18px;
      background: #f1f5f9;
    }
    .seg {
      display: flex;
      align-items: center;
      justify-content: center;
      color: #fff;
      font-size: 12px;
      font-weight: 700;
      white-space: nowrap;
      overflow: hidden;
    }

    /* Pills & Segmented Controls */
    .seg-group { display: flex; flex-wrap: wrap; gap: 6px; }
    .seg-btn {
      font-family: inherit;
      font-size: 12.5px;
      font-weight: 600;
      padding: 6px 12px;
      border-radius: 8px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text-2);
      cursor: pointer;
    }
    .seg-btn.active, .seg-btn:hover {
      background: var(--accent-soft);
      border-color: #fb923c;
      color: #c2410c;
    }

    /* Simulator */
    .sim-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 24px;
      align-items: start;
    }
    @media (max-width: 860px) { .sim-grid { grid-template-columns: 1fr; } }
    .slider-group { margin-bottom: 18px; }
    .slider-head { display: flex; justify-content: space-between; font-size: 13.5px; font-weight: 600; margin-bottom: 8px; }
    input[type="range"] { width: 100%; accent-color: var(--accent); cursor: pointer; height: 6px; }
    .sim-outputs {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      margin-bottom: 14px;
    }
    .sim-box {
      background: var(--subtle);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 12px;
      text-align: center;
    }
    .sim-box .lbl { font-size: 12px; color: var(--muted); margin-bottom: 6px; }
    .sim-box .val { font-size: 19px; font-weight: 800; font-variant-numeric: tabular-nums; }

    /* Action Checklist */
    .action-cols {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 18px;
    }
    @media (max-width: 900px) { .action-cols { grid-template-columns: 1fr; } }
    .action-col {
      background: var(--subtle);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 18px;
    }
    .action-col-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 13px;
      font-weight: 800;
      margin-bottom: 14px;
    }
    .task {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px;
      margin-bottom: 12px;
      display: flex;
      gap: 11px;
      align-items: flex-start;
      cursor: pointer;
    }
    .task:last-child { margin-bottom: 0; }
    .task input { margin-top: 3px; width: 17px; height: 17px; accent-color: var(--green); flex-shrink: 0; cursor: pointer; }
    .task.done { opacity: 0.55; }
    .task.done .task-title { text-decoration: line-through; }
    .task-title { font-size: 13.5px; font-weight: 700; margin-bottom: 4px; }
    .task-desc { font-size: 12.5px; color: var(--text-2); margin-bottom: 8px; }
    .impact {
      display: inline-block;
      font-size: 11.5px;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 6px;
      background: var(--green-soft);
      color: var(--green);
    }

    .callout {
      background: var(--subtle);
      border: 1px dashed var(--border-strong);
      border-radius: 12px;
      padding: 14px 16px;
      font-size: 13px;
      color: var(--text-2);
      margin-top: 16px;
    }

    .footer {
      text-align: center;
      font-size: 12.5px;
      color: var(--muted);
      margin-top: 28px;
    }

    @media print {
      body { background: #fff; padding: 0; }
      .tabs, .controls, .seg-group, input[type="range"] { display: none !important; }
      .tab-panel { display: block !important; margin-bottom: 24px; }
      .card, .kpi, .verdict { box-shadow: none; break-inside: avoid; }
    }
  </style>
</head>
<body>
  <div class="wrap">
    <!-- TOP BAR -->
    <header class="topbar">
      <div class="brand">
        <div class="logo">TN</div>
        <div>
          <h1>Kiểm Toán Tài Chính Shopee · __SHOP_NAME__</h1>
          <p id="header-sub">Shop ID: <strong>__SHOP_ID__</strong></p>
        </div>
      </div>
      <div class="controls">
        <select id="snapshot-select" class="date-select" onchange="selectSnapshot(this.value)" aria-label="Chọn ngày kiểm toán"></select>
        <button class="btn" onclick="togglePrintAll()">Xem tất cả</button>
        <button class="btn primary" onclick="window.print()">In / Lưu PDF</button>
      </div>
    </header>

    <!-- TABS -->
    <nav class="tabs" role="tablist">
      <button class="tab-btn active" onclick="switchTab('overview', this)">1. Tổng quan &amp; Lãi ròng</button>
      <button class="tab-btn" onclick="switchTab('fees', this)">2. Phí sàn &amp; Đơn hủy/hoàn</button>
      <button class="tab-btn" onclick="switchTab('actions', this)">3. Mô phỏng &amp; Hành động</button>
      <button class="tab-btn" onclick="switchTab('history', this)">4. Lịch sử kiểm toán (<span id="hist-count">1</span>)</button>
    </nav>

    <!-- TAB 1: OVERVIEW & P&L -->
    <section id="tab-overview" class="tab-panel active">
      <div class="verdict">
        <div>
          <h2 id="verdict-title">Kết luận nhanh</h2>
          <p id="verdict-body"></p>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <span class="pill blue" id="pill-pending">Chờ giải ngân</span>
          <span class="pill green" id="pill-roas7">ROAS 7N</span>
        </div>
      </div>

      <!-- 4 HERO KPI CARDS -->
      <div class="kpi-grid">
        <div class="kpi blue">
          <div class="kpi-label">Thực nhận về ví (Escrow)</div>
          <div class="kpi-val text-blue" id="kpi-escrow">0đ</div>
          <div class="kpi-meta" id="kpi-escrow-sub"></div>
        </div>
        <div class="kpi red">
          <div class="kpi-label">Tổng phí sàn + Thuế + Voucher</div>
          <div class="kpi-val text-red" id="kpi-fees">0đ</div>
          <div class="kpi-meta" id="kpi-fees-sub"></div>
        </div>
        <div class="kpi orange">
          <div class="kpi-label">Chi phí Ads thực (+8% VAT)</div>
          <div class="kpi-val text-orange" id="kpi-ads">0đ</div>
          <div class="kpi-meta" id="kpi-ads-sub"></div>
        </div>
        <div class="kpi green" id="kpi-profit-card">
          <div class="kpi-label">Lợi nhuận ròng cuối cùng</div>
          <div class="kpi-val text-green" id="kpi-profit">0đ</div>
          <div class="kpi-meta" id="kpi-profit-sub"></div>
        </div>
      </div>

      <!-- WATERFALL P&L -->
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Báo cáo Kết quả Kinh doanh &amp; Dòng tiền (P&amp;L)</div>
            <div class="card-sub" id="pnl-sub"></div>
          </div>
          <div class="seg-group">
            <span style="font-size:12.5px; color:var(--muted); align-self:center; margin-right:4px;">Giá vốn COGS:</span>
            <button class="seg-btn" id="cogs-46" onclick="setCogs(46)">46%</button>
            <button class="seg-btn active" id="cogs-48" onclick="setCogs(48)">48% (TB)</button>
            <button class="seg-btn" id="cogs-50" onclick="setCogs(50)">50%</button>
          </div>
        </div>
        <div class="wf-list" id="wf-list"></div>
        <div class="callout" id="pnl-note"></div>
      </div>

      <!-- ADS 30D VS 7D -->
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Hiệu quả Quảng cáo Shopee: 30 ngày qua vs 7 ngày gần nhất</div>
            <div class="card-sub" id="ads-wallet-sub"></div>
          </div>
          <span class="pill green" id="ads-trend-pill">Đang cải thiện</span>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Chỉ số Quảng cáo</th>
                <th class="num">30 ngày qua</th>
                <th class="num">7 ngày gần nhất</th>
                <th class="num">Đánh giá xu hướng</th>
              </tr>
            </thead>
            <tbody id="ads-compare-body"></tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- TAB 2: FEES & CANCELLATIONS -->
    <section id="tab-fees" class="tab-panel">
      <div class="grid-2">
        <!-- FEES -->
        <div class="card">
          <div class="card-head">
            <div>
              <div class="card-title">Bóc tách 100% Các loại phí sàn &amp; Thuế</div>
              <div class="card-sub" id="fee-sub"></div>
            </div>
            <span class="pill red" id="fee-badge"></span>
          </div>

          <div class="donut-wrap">
            <svg viewBox="0 0 180 180" width="176" height="176" id="fee-donut"></svg>
            <div class="legend" id="fee-legend"></div>
          </div>

          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Loại phí</th>
                  <th class="num">Số tiền</th>
                  <th class="num">% DT gộp</th>
                  <th>Ghi chú</th>
                </tr>
              </thead>
              <tbody id="fee-table-body"></tbody>
            </table>
          </div>
        </div>

        <!-- ORDERS & RETURNS -->
        <div class="card">
          <div class="card-head">
            <div>
              <div class="card-title">Kiểm toán Đơn bán, Đơn hủy &amp; Hoàn tiền</div>
              <div class="card-sub" id="order-sub"></div>
            </div>
            <span class="pill amber" id="penalty-badge"></span>
          </div>

          <div class="stacked" id="order-stacked"></div>

          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Trạng thái đơn</th>
                  <th class="num">Số đơn</th>
                  <th class="num">Phí -2.700đ</th>
                  <th>Bản chất</th>
                </tr>
              </thead>
              <tbody id="order-table-body"></tbody>
            </table>
          </div>

          <div class="callout" id="order-callout"></div>
        </div>
      </div>
    </section>

    <!-- TAB 3: SIMULATOR & ACTIONS -->
    <section id="tab-actions" class="tab-panel">
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Mô phỏng Lợi nhuận &amp; Kịch bản Tăng phí 01/01/2027</div>
            <div class="card-sub">Kiểm tra nhanh lợi nhuận ròng khi thay đổi Giá vốn, Phí sàn hoặc ROAS mục tiêu</div>
          </div>
          <div class="seg-group">
            <button class="seg-btn active" onclick="applyPreset('actual', this)">Thực tế 30N</button>
            <button class="seg-btn" onclick="applyPreset('roas7d', this)">Giữ ROAS 7N</button>
            <button class="seg-btn" onclick="applyPreset('jan2027', this)">Phí 01/01/2027 (+2%)</button>
            <button class="seg-btn" onclick="applyPreset('target', this)">Mục tiêu T1/2027</button>
          </div>
        </div>

        <div class="sim-grid">
          <div>
            <div class="slider-group">
              <div class="slider-head">
                <span>Tỷ lệ Giá vốn (COGS %)</span>
                <span class="text-blue" id="sim-cogs-lbl">48,0%</span>
              </div>
              <input type="range" id="sim-cogs" min="40" max="54" step="0.5" value="48" oninput="updateSim()" />
            </div>

            <div class="slider-group">
              <div class="slider-head">
                <span>Tổng Phí sàn + Thuế + Voucher (%)</span>
                <span class="text-red" id="sim-fee-lbl">27,23%</span>
              </div>
              <input type="range" id="sim-fee" min="24" max="32" step="0.1" value="27.23" oninput="updateSim()" />
            </div>

            <div class="slider-group" style="margin-bottom:0;">
              <div class="slider-head">
                <span>ROAS báo cáo Ads (đã tính +8% VAT nạp ví)</span>
                <span class="text-green" id="sim-roas-lbl">5,74</span>
              </div>
              <input type="range" id="sim-roas" min="4.0" max="14.0" step="0.05" value="5.74" oninput="updateSim()" />
            </div>
          </div>

          <div>
            <div class="sim-outputs">
              <div class="sim-box">
                <div class="lbl">Lãi ròng / tháng</div>
                <div class="val" id="sim-profit">0đ</div>
              </div>
              <div class="sim-box">
                <div class="lbl">Biên lãi ròng</div>
                <div class="val" id="sim-margin">0%</div>
              </div>
              <div class="sim-box">
                <div class="lbl">ROAS hòa vốn</div>
                <div class="val text-amber" id="sim-be">0</div>
              </div>
            </div>
            <div class="callout" style="margin-top:0;" id="sim-comment"></div>
          </div>
        </div>
      </div>

      <!-- ACTION PLAN -->
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Đề xuất Hành động Theo Thứ Tự Ưu Tiên</div>
            <div class="card-sub">Trạng thái tích chọn được tự động lưu trên trình duyệt của bạn</div>
          </div>
          <span class="pill green">Tiềm năng tăng lãi: +1,8tr đến +2,5tr/tháng</span>
        </div>

        <div class="action-cols">
          <div class="action-col">
            <div class="action-col-head"><span>LÀM NGAY</span><span class="pill red">Ưu tiên 1</span></div>
            <label class="task"><input type="checkbox" data-task="t1" onchange="saveTask(this)"><div><div class="task-title">Kiểm tra hàng hoàn vừa về</div><div class="task-desc">Xác nhận đơn hoàn <code>261219AG2TK2HK</code> (A004 Áo lẻ) trên Seller Center để thu hồi kho.</div><span class="impact">Tránh thất thoát hàng</span></div></label>
            <label class="task"><input type="checkbox" data-task="t2" onchange="saveTask(this)"><div><div class="task-title">Rà soát hoa hồng AMS ẩn (-153,6k)</div><div class="task-desc">Kiểm tra cài đặt Tiếp thị liên kết để không bật hoa hồng 7-8% trên các mã Áo lẻ biên mỏng (đẩy tổng phí lên 34,8%).</div><span class="impact">Tiết kiệm 150k - 300k/tháng</span></div></label>
            <label class="task"><input type="checkbox" data-task="t3" onchange="saveTask(this)"><div><div class="task-title">Giữ kỷ luật Ads ROAS &gt;= 9,0</div><div class="task-desc">Không bật lại GMS Auto; giữ 5 chiến dịch khóa thầu ROAS 16-18 như 7 ngày qua.</div><span class="impact">+1,31 triệu lãi/tháng</span></div></label>
          </div>

          <div class="action-col">
            <div class="action-col-head"><span>TRONG TUẦN</span><span class="pill amber">Ưu tiên 2</span></div>
            <label class="task"><input type="checkbox" data-task="t4" onchange="saveTask(this)"><div><div class="task-title">Nhập thêm size đứt A006 Áo lẻ</div><div class="task-desc">Bổ sung Size 1, Size 5, Xanh dương Size 3 - mã áo lẻ biên dày nhất shop (COGS 38,5%).</div><span class="impact">Hạ COGS TB về ~46%</span></div></label>
            <label class="task"><input type="checkbox" data-task="t5" onchange="saveTask(this)"><div><div class="task-title">Chặn trả hàng A005 &amp; A006</div><div class="task-desc">Thêm ảnh/clip cận chất vải thật + bảng size chi tiết ảnh 2-3 để giảm lỗi "Đổi ý" &amp; "Khác mô tả".</div><span class="impact">Giảm lỗ hoàn ~300k/tháng</span></div></label>
            <label class="task"><input type="checkbox" data-task="t6" onchange="saveTask(this)"><div><div class="task-title">Kéo lại Shopee Video &amp; sửa A009 Bộ</div><div class="task-desc">Đăng đều Video gắn giỏ hàng (đang tụt còn 3% DS) và rà mô tả A009 Bộ (tỷ lệ thoát 36,2%).</div><span class="impact">Tăng đơn tự nhiên 0đ Ads</span></div></label>
          </div>

          <div class="action-col">
            <div class="action-col-head"><span>TRƯỚC 31/12</span><span class="pill blue">Đón phí +2%</span></div>
            <label class="task"><input type="checkbox" data-task="t7" onchange="saveTask(this)"><div><div class="task-title">Hạ giảm giá Áo Lẻ từ 11% -> 7-8%</div><div class="task-desc">Khi KM hết hạn 31/12, tạo lại mức giảm nhẹ hơn (A004/A005 lên ~174k-176k) để bù phí tăng 01/01/2027.</div><span class="impact">+6k - 8k lãi/áo lẻ</span></div></label>
            <label class="task"><input type="checkbox" data-task="t8" onchange="saveTask(this)"><div><div class="task-title">Nâng Deal Sốc Quần kèm -> 99k-105k</div><div class="task-desc">Hạ giảm giá Deal Sốc từ 40% xuống 30-33% (giá 90k hiện chỉ dư ~5,7k trước ads khi phí lên 27%).</div><span class="impact">+12k - 17k lãi/quần kèm</span></div></label>
            <label class="task"><input type="checkbox" data-task="t9" onchange="saveTask(this)"><div><div class="task-title">Dồn lực Set Bộ (0% trả hàng)</div><div class="task-desc">Ưu tiên ngân sách cho A004, A008, A009, A007 Bộ - biên dày gấp đôi và không dính đơn hoàn.</div><span class="impact">Giữ biên lãi ròng &gt;= 10%</span></div></label>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 4: AUDIT HISTORY -->
    <section id="tab-history" class="tab-panel">
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Lịch sử Các Phiên Kiểm Toán Theo Ngày</div>
            <div class="card-sub">Tự động lưu trữ tại <code>shopee-ads/kiem-toan/lich-su-kiem-toan.json</code> &amp; đối chiếu thay đổi sau mỗi lần chạy skill</div>
          </div>
          <span class="pill blue" id="hist-badge">1 phiên đã lưu</span>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Ngày kiểm toán</th>
                <th>Kỳ dữ liệu</th>
                <th class="num">DT sau hoàn</th>
                <th class="num">Thực nhận ví</th>
                <th class="num">% Phí &amp; Thuế</th>
                <th class="num">Ads (+VAT)</th>
                <th class="num">ROAS 30N / 7N</th>
                <th class="num">Đơn -2.7k</th>
                <th class="num">Lãi ròng (TB)</th>
                <th>Ghi chú</th>
              </tr>
            </thead>
            <tbody id="history-body"></tbody>
          </table>
        </div>
        <div class="callout" id="history-diff-box"></div>
      </div>
    </section>

    <footer class="footer">
      Dashboard Kiểm Toán Tự Động · Thảo Ngọc Áo Bà Ba (<code>__SHOP_ID__</code>) · Chạy 100% offline.
    </footer>
  </div>

  <script>
    const HISTORY = __HISTORY_JSON__;
    let currentIndex = HISTORY.snapshots.length - 1;
    let activeCogs = HISTORY.snapshots[currentIndex].default_cogs_pct || 48;

    const fmtVnd = (n, sign = false) => {
      const p = n < 0 ? '-' : (sign && n > 0 ? '+' : '');
      return p + Math.abs(Math.round(n)).toLocaleString('vi-VN') + 'đ';
    };
    const fmtPct = (n, dec = 2) => n.toFixed(dec).replace('.', ',') + '%';

    function calc(s, cogsPctOverride) {
      const f = s.fees;
      const voucher = f.voucher_shop + f.voucher_cofund;
      const platform = f.commission_fee + f.transaction_fee + f.service_fee + f.piship_fee + f.ams_fee + f.auto_topup_ads;
      const tax = f.tax_vat + f.tax_pit;
      const totalFees = voucher + platform + tax;
      const feePct = (totalFees / s.net_product_sales) * 100;

      const vatRate = s.ads.vat_rate ?? 0.08;
      const adsWithVat = Math.round(s.ads.d30.spend * (1 + vatRate));
      const adsAdd = adsWithVat - f.auto_topup_ads;
      const packaging = s.settled_orders_total * (s.orders_30d.packaging_per_order ?? 5000);
      const cogsPct = cogsPctOverride ?? s.default_cogs_pct ?? 48;
      const cogs = Math.round(s.net_product_sales * (cogsPct / 100));
      const profit = s.escrow_payout - adsAdd - packaging - cogs;
      const margin = (profit / s.net_product_sales) * 100;

      const adsIf7d = Math.round((s.ads.d30.gmv / s.ads.d7.roas) * (1 + vatRate));
      const profitIf7d = profit + (adsWithVat - adsIf7d);

      const penOrders = s.orders_30d.delivery_failed + s.orders_30d.returned_buyer;
      const penFee = penOrders * (s.orders_30d.piship_penalty_per_order ?? 2700);
      return { voucher, platform, tax, totalFees, feePct, adsWithVat, adsAdd, packaging, cogsPct, cogs, profit, margin, profitIf7d, penOrders, penFee };
    }

    function renderSnapshot(idx) {
      currentIndex = idx;
      const s = HISTORY.snapshots[idx];
      const m = calc(s, activeCogs);

      // Header
      document.getElementById('header-sub').innerHTML =
        `Shop ID: <strong>${HISTORY.shop_id}</strong> · Kỳ dữ liệu: <strong>${s.period_label}</strong> · Kiểm toán lúc ${s.audit_time} ngày ${s.audit_date}`;

      // Verdict
      const roasGain = ((s.ads.d7.roas - s.ads.d30.roas) / s.ads.d30.roas * 100).toFixed(0);
      document.getElementById('verdict-title').textContent =
        m.profit >= 0
          ? `Lợi nhuận ròng ${fmtVnd(m.profit, true)} (${fmtPct(m.margin)}) - Tổng phí sàn thực tế ${fmtPct(m.feePct)}`
          : `Cảnh báo lỗ ${fmtVnd(m.profit, true)} (${fmtPct(m.margin)}) - Cần tối ưu ngay Ads & Phí sàn`;
      document.getElementById('verdict-body').innerHTML =
        `Shop thực nhận <strong>${fmtVnd(s.escrow_payout)}</strong> về ví (${fmtPct(s.escrow_payout / s.net_product_sales * 100)} DT sau hoàn). ` +
        `Chi phí Ads 30N gồm VAT 8% là <strong>${fmtVnd(m.adsWithVat)}</strong> (ROAS ${s.ads.d30.roas.toFixed(2).replace('.', ',')}). ` +
        `<strong>Điểm sáng:</strong> 7 ngày qua ROAS tăng lên <strong>${s.ads.d7.roas.toFixed(2).replace('.', ',')}</strong> (+${roasGain}%) — giữ nhịp này lãi ròng ước đạt <strong class="text-green">${fmtVnd(m.profitIf7d, true)}/tháng</strong>.`;
      document.getElementById('pill-pending').textContent = `Chờ giải ngân: ${fmtVnd(s.pending_payout)} (${s.pending_orders} đơn)`;
      document.getElementById('pill-roas7').textContent = `ROAS 7N: ${s.ads.d7.roas.toFixed(2).replace('.', ',')} ↑`;

      // 4 Hero KPIs
      document.getElementById('kpi-escrow').textContent = fmtVnd(s.escrow_payout);
      document.getElementById('kpi-escrow-sub').innerHTML =
        `DT gộp sau hoàn: <strong>${fmtVnd(s.net_product_sales)}</strong><br>${s.settled_orders_success} đơn thành công / ${s.settled_orders_total} đơn giải ngân`;

      document.getElementById('kpi-fees').textContent = fmtVnd(-m.totalFees);
      document.getElementById('kpi-fees-sub').innerHTML =
        `Chiếm <strong class="text-red">${fmtPct(m.feePct)}</strong> DT sau hoàn<br>Gồm cả AMS ẩn ${fmtVnd(s.fees.ams_fee)} &amp; Thuế ${fmtVnd(m.tax)}`;

      document.getElementById('kpi-ads').textContent = fmtVnd(-m.adsWithVat);
      document.getElementById('kpi-ads-sub').innerHTML =
        `ROAS 30N: <strong>${s.ads.d30.roas.toFixed(2).replace('.', ',')}</strong> · 7N: <strong class="text-green">${s.ads.d7.roas.toFixed(2).replace('.', ',')}</strong><br>Số dư ví Ads: ${fmtVnd(s.ads.wallet_balance)}`;

      const pEl = document.getElementById('kpi-profit');
      pEl.textContent = fmtVnd(m.profit, true);
      pEl.className = 'kpi-val ' + (m.profit >= 0 ? 'text-green' : 'text-red');
      document.getElementById('kpi-profit-card').className = 'kpi ' + (m.profit >= 0 ? 'green' : 'red');
      document.getElementById('kpi-profit-sub').innerHTML =
        `Biên ròng: <strong>${fmtPct(m.margin)}</strong> (COGS ${activeCogs}%)<br>Nếu giữ ROAS 7N: <strong class="text-green">${fmtVnd(m.profitIf7d, true)}</strong>`;

      // Waterfall
      document.getElementById('pnl-sub').textContent = `Đối soát ${s.settled_orders_total}/${s.settled_orders_total} đơn đã giải ngân (${s.period_label})`;
      const base = s.gross_sales_all;
      const wfRows = [
        { name: `Doanh thu gộp (${s.settled_orders_total} đơn giải ngân)`, sub: 'Tổng giá SP trước hoàn trả', val: s.gross_sales_all, pct: s.gross_sales_all / s.net_product_sales * 100, color: '#3b82f6' },
        { name: `Trừ: Hoàn trả (${s.settled_orders_returned} đơn)`, sub: 'Trả hàng & giao thất bại đã tất toán', val: -s.refunds_amount, pct: -s.refunds_amount / s.net_product_sales * 100, color: '#ef4444' },
        { name: '= Doanh thu gộp sau hoàn (100%)', sub: 'Nền tính tỷ lệ chi phí & biên lãi', val: s.net_product_sales, pct: 100, color: '#1d4ed8' },
        { name: 'Trừ: Phí sàn + Thuế + Voucher Shop', sub: 'Cố định, GD 6%, Hạ tầng, PiShip, AMS, Thuế 1,5%', val: -m.totalFees, pct: -m.feePct, color: '#dc2626' },
        { name: '= Tiền thực nhận về ví Shopee', sub: 'Khớp 100% Tài chính -> Doanh thu', val: s.escrow_payout, pct: s.escrow_payout / s.net_product_sales * 100, color: '#0284c7' },
        { name: 'Trừ: Chi phí Ads (+8% VAT nạp ví)', sub: `${fmtVnd(m.adsWithVat)} (đã trừ trùng ${fmtVnd(s.fees.auto_topup_ads)} auto top-up)`, val: -m.adsAdd, pct: -m.adsAdd / s.net_product_sales * 100, color: '#ea580c' },
        { name: 'Trừ: Đóng gói & vận hành', sub: `${s.settled_orders_total} đơn × 5.000đ/đơn`, val: -m.packaging, pct: -m.packaging / s.net_product_sales * 100, color: '#f59e0b' },
        { name: `Trừ: Giá vốn hàng bán (COGS ${activeCogs}%)`, sub: 'Ước tính theo cơ cấu SKU bán ra từ ShipXanh', val: -m.cogs, pct: -activeCogs, color: '#64748b' },
        { name: '= LỢI NHUẬN RÒNG CUỐI CÙNG', sub: 'Tiền lãi thực giữ lại sau toàn bộ chi phí', val: m.profit, pct: m.margin, color: m.profit >= 0 ? '#059669' : '#dc2626', isTotal: true }
      ];
      document.getElementById('wf-list').innerHTML = wfRows.map(r => {
        const w = Math.max(2, Math.min(100, Math.abs(r.val) / base * 100));
        const cls = r.isTotal ? (r.val >= 0 ? 'text-green' : 'text-red') : (r.val < 0 ? 'text-red' : '');
        return `
          <div class="wf-row ${r.isTotal ? 'total' : ''}">
            <div class="wf-name">${r.name}<small>${r.sub}</small></div>
            <div class="wf-track"><div class="wf-fill" style="width:${w.toFixed(1)}%; background:${r.color};"></div></div>
            <div class="wf-val ${cls}">${fmtVnd(r.val, r.val < 0 || r.isTotal)}</div>
            <div class="wf-pct">${r.pct.toFixed(1).replace('.', ',')}%</div>
          </div>`;
      }).join('');

      document.getElementById('pnl-note').innerHTML =
        `<strong>Ghi chú kiểm toán:</strong> ${s.notes}`;

      // Ads compare table
      const d30 = s.ads.d30, d7 = s.ads.d7;
      document.getElementById('ads-wallet-sub').innerHTML =
        `Số dư ví Ads hiện tại: <strong>${fmtVnd(s.ads.wallet_balance)}</strong> · Chi phí hôm nay: ${fmtVnd(s.ads.today_spend)}`;
      document.getElementById('ads-trend-pill').textContent = `ROAS tăng +${roasGain}%`;
      const adsRows = [
        ['Chi phí Ads (Báo cáo)', fmtVnd(d30.spend), fmtVnd(d7.spend), '<span class="text-green">Giảm đốt tiền</span>'],
        ['Chi phí Ads thực chi (+8% VAT)', `<strong>${fmtVnd(m.adsWithVat)}</strong>`, `<strong>${fmtVnd(Math.round(d7.spend * 1.08))}</strong>`, 'Tiền túi thực'],
        ['Doanh số Ads (GMV)', fmtVnd(d30.gmv), fmtVnd(d7.gmv), 'Chiếm 95-100% DS shop'],
        ['<strong>ROAS thực tế</strong>', `<strong class="text-amber">${d30.roas.toFixed(2).replace('.', ',')}</strong>`, `<strong class="text-green">${d7.roas.toFixed(2).replace('.', ',')}</strong>`, `<strong class="text-green">+${roasGain}% ↑</strong>`],
        ['ACOS (Chi phí / GMV)', `<span class="text-red">${fmtPct(d30.acos_pct)}</span>`, `<span class="text-green">${fmtPct(d7.acos_pct)}</span>`, `<span class="text-green">${(d7.acos_pct - d30.acos_pct).toFixed(2).replace('.', ',')} đ% ↓</span>`],
        ['Chi phí / Đơn hàng (CPO)', `<span class="text-red">${fmtVnd(d30.cpo)}</span>`, `<span class="text-green">${fmtVnd(d7.cpo)}</span>`, `<span class="text-green">Giảm ${fmtVnd(d30.cpo - d7.cpo)}/đơn</span>`],
        ['Đơn hàng / Sản phẩm', `${d30.orders} / ${d30.items}`, `${d7.orders} / ${d7.items}`, 'Ổn định'],
        ['Tỷ lệ nhấp (CTR)', fmtPct(d30.ctr_pct), fmtPct(d7.ctr_pct), '<span class="text-green">Tăng tốt ↑</span>']
      ];
      document.getElementById('ads-compare-body').innerHTML = adsRows.map(r =>
        `<tr><td>${r[0]}</td><td class="num">${r[1]}</td><td class="num">${r[2]}</td><td class="num">${r[3]}</td></tr>`
      ).join('');

      // TAB 2: FEES DONUT & TABLE
      const f = s.fees;
      document.getElementById('fee-sub').innerHTML = `Tổng cắt trừ: <strong>${fmtVnd(-m.totalFees)}</strong> trên DT gộp ${fmtVnd(s.net_product_sales)}`;
      document.getElementById('fee-badge').textContent = `Tổng phí: ${fmtPct(m.feePct)}`;

      const groups = [
        { label: 'Phí cố định (16,5% mới)', val: f.commission_fee, color: '#ea580c' },
        { label: 'Phí giao dịch (6% cả ship)', val: f.transaction_fee, color: '#2563eb' },
        { label: 'Hạ tầng (3k) + PiShip (2,7k)', val: f.service_fee + f.piship_fee, color: '#f59e0b' },
        { label: 'Thuế GTGT 1% + TNCN 0,5%', val: m.tax, color: '#7c3aed' },
        { label: 'Voucher + AMS + AutoAds', val: m.voucher + f.ams_fee + f.auto_topup_ads, color: '#10b981' }
      ];
      const circ = 2 * Math.PI * 64;
      let offset = 0;
      const circles = groups.map(g => {
        const dash = (g.val / m.totalFees) * circ;
        const c = `<circle cx="90" cy="90" r="64" fill="none" stroke="${g.color}" stroke-width="24" stroke-dasharray="${dash.toFixed(1)} ${circ.toFixed(1)}" stroke-dashoffset="${(-offset).toFixed(1)}" transform="rotate(-90 90 90)" />`;
        offset += dash;
        return c;
      }).join('');
      document.getElementById('fee-donut').innerHTML =
        `<circle cx="90" cy="90" r="64" fill="none" stroke="#f1f5f9" stroke-width="24" />${circles}` +
        `<text x="90" y="84" text-anchor="middle" font-size="11" fill="#6b7280" font-weight="600">TỔNG PHÍ</text>` +
        `<text x="90" y="104" text-anchor="middle" font-size="18" fill="#111827" font-weight="800">${fmtPct(m.feePct)}</text>`;

      document.getElementById('fee-legend').innerHTML = groups.map(g =>
        `<div class="legend-row"><span class="legend-l"><span class="dot" style="background:${g.color}"></span>${g.label}</span><strong>${fmtVnd(-g.val)} (${fmtPct(g.val / s.net_product_sales * 100)})</strong></div>`
      ).join('');

      const feeItems = [
        ['Phí cố định (Commission)', -f.commission_fee, 'Đơn mới T12 áp 16,50%'],
        ['Phí xử lý giao dịch', -f.transaction_fee, '6,00% gồm cả phí ship khách trả'],
        ['Phí hạ tầng (Service)', -f.service_fee, 'Cố định -3.000đ × đơn thành công'],
        ['Phí PiShip', -f.piship_fee, '-2.700đ × 87 đơn (trừ cả 7 đơn hoàn)'],
        ['Thuế GTGT (1%) + TNCN (0,5%)', -m.tax, 'Shopee khấu trừ & nộp thay'],
        ['Voucher Shop + Đồng tài trợ', -m.voucher, `Shop ${fmtVnd(f.voucher_shop)} + Co-fund ${fmtVnd(f.voucher_cofund)}`],
        ['Hoa hồng Affiliate (AMS)', -f.ams_fee, 'Phí ẩn (~7,4% trên đơn dính AMS)'],
        ['Nạp Ads tự động từ đơn', -f.auto_topup_ads, 'Đã khử trùng ở dòng Ads'],
        ['Phí vận chuyển ròng', f.shipping_net, 'Ship hoàn đã được PiShip bù đủ']
      ];
      document.getElementById('fee-table-body').innerHTML =
        feeItems.map(r => `<tr><td>${r[0]}</td><td class="num ${r[1] < 0 ? 'text-red' : 'text-green'}">${fmtVnd(r[1])}</td><td class="num">${fmtPct(Math.abs(r[1]) / s.net_product_sales * 100)}</td><td>${r[2]}</td></tr>`).join('') +
        `<tr class="subtotal"><td>Tổng cắt trừ trên Escrow</td><td class="num text-red">${fmtVnd(-m.totalFees)}</td><td class="num">${fmtPct(m.feePct)}</td><td>Thực nhận ví: ${fmtPct(s.escrow_payout / s.net_product_sales * 100)}</td></tr>`;

      // TAB 2: ORDERS & RETURNS
      const o = s.orders_30d;
      const successOrders = o.placed_total - o.cancelled_before_ship - o.delivery_failed - o.returned_buyer;
      document.getElementById('order-sub').textContent = `Tổng ${o.placed_total} đơn đặt (${successOrders} thành công · ${o.cancelled_before_ship} hủy sớm · ${o.delivery_failed} giao thất bại · ${o.returned_buyer} trả hàng)`;
      document.getElementById('penalty-badge').textContent = `Mất phí -2.700đ: ${m.penOrders} đơn (${fmtVnd(-m.penFee)})`;

      const pS = (successOrders / o.placed_total * 100).toFixed(1);
      const pC = (o.cancelled_before_ship / o.placed_total * 100).toFixed(1);
      const pF = (o.delivery_failed / o.placed_total * 100).toFixed(1);
      const pR = (o.returned_buyer / o.placed_total * 100).toFixed(1);
      document.getElementById('order-stacked').innerHTML = `
        <div class="seg" style="width:${pS}%; background:#059669;">${successOrders} Thành công (${pS}%)</div>
        <div class="seg" style="width:${pC}%; background:#94a3b8;">${o.cancelled_before_ship} Hủy sớm</div>
        <div class="seg" style="width:${pF}%; background:#f59e0b;">${o.delivery_failed} Bom</div>
        <div class="seg" style="width:${pR}%; background:#dc2626;">${o.returned_buyer} Trả</div>`;

      document.getElementById('order-table-body').innerHTML = `
        <tr><td><strong>Hủy trước khi giao</strong></td><td class="num"><strong>${o.cancelled_before_ship}</strong></td><td class="num text-green">0đ</td><td><strong>${o.cancelled_reordered}/${o.cancelled_before_ship} đơn là hủy để đặt lại</strong> (đổi size, màu, voucher)</td></tr>
        <tr><td><strong>Giao hàng thất bại</strong></td><td class="num text-amber"><strong>${o.delivery_failed}</strong></td><td class="num text-red">${fmtVnd(-o.delivery_failed * o.piship_penalty_per_order)}</td><td>Chủ yếu Áo lẻ/Quần (7/9 đơn)</td></tr>
        <tr><td><strong>Trả hàng - Đổi ý</strong></td><td class="num text-red"><strong>${o.returned_change_of_mind}</strong></td><td class="num text-red">${fmtVnd(-o.returned_change_of_mind * o.piship_penalty_per_order)}</td><td>100% Áo lẻ/Quần (A005, A006, Quần)</td></tr>
        <tr><td><strong>Trả hàng - Khác mô tả</strong></td><td class="num text-red"><strong>${o.returned_not_as_described}</strong></td><td class="num text-red">${fmtVnd(-o.returned_not_as_described * o.piship_penalty_per_order)}</td><td>Áo lẻ thun gấm A006</td></tr>
        <tr class="subtotal"><td>Tổng mất phí hoàn (-2.700đ)</td><td class="num text-red">${m.penOrders} đơn</td><td class="num text-red">${fmtVnd(-m.penFee)}</td><td>Lỗ thực gồm đóng gói + ads: ~${fmtVnd(m.penOrders * (o.piship_penalty_per_order + o.packaging_per_order + s.ads.d30.cpo))}</td></tr>`;

      document.getElementById('order-callout').innerHTML =
        `<strong>Điểm sáng nổi bật:</strong> Toàn bộ <strong>4 mã Set Bộ chủ lực (A004, A008, A009, A007)</strong> có tỷ lệ trả hàng = <strong>0%</strong> và giao thất bại = <strong>0%</strong>. Mỗi đơn bom/trả trên Áo lẻ gây lỗ thực ~<strong>${fmtVnd(o.piship_penalty_per_order + o.packaging_per_order + s.ads.d30.cpo)}</strong> (2,7k PiShip + 5k gói + ${fmtVnd(s.ads.d30.cpo)} ads không hoàn).`;

      // Sync simulator inputs to current snapshot
      document.getElementById('sim-cogs').value = activeCogs;
      document.getElementById('sim-fee').value = m.feePct.toFixed(2);
      document.getElementById('sim-roas').value = s.ads.d30.roas.toFixed(2);
      updateSim();
    }

    function renderHistory() {
      const snaps = HISTORY.snapshots;
      document.getElementById('hist-count').textContent = snaps.length;
      document.getElementById('hist-badge').textContent = `${snaps.length} phiên đã lưu`;

      const sel = document.getElementById('snapshot-select');
      sel.innerHTML = snaps.map((s, i) =>
        `<option value="${i}" ${i === currentIndex ? 'selected' : ''}>Kiểm toán: ${s.audit_date} (${s.audit_time})</option>`
      ).join('');

      document.getElementById('history-body').innerHTML = [...snaps].reverse().map((s, revIdx) => {
        const realIdx = snaps.length - 1 - revIdx;
        const m = calc(s);
        return `
          <tr style="cursor:pointer; ${realIdx === currentIndex ? 'background:#fff7ed;' : ''}" onclick="selectSnapshot(${realIdx}); switchTab('overview', document.querySelector('.tab-btn'));">
            <td><strong>${s.audit_date}</strong> <small style="color:var(--muted)">${s.audit_time}</small></td>
            <td>${s.period_label}</td>
            <td class="num">${fmtVnd(s.net_product_sales)}</td>
            <td class="num text-blue"><strong>${fmtVnd(s.escrow_payout)}</strong></td>
            <td class="num text-red">${fmtPct(m.feePct)}</td>
            <td class="num">${fmtVnd(m.adsWithVat)}</td>
            <td class="num">${s.ads.d30.roas.toFixed(2).replace('.', ',')} / <strong class="text-green">${s.ads.d7.roas.toFixed(2).replace('.', ',')}</strong></td>
            <td class="num">${m.penOrders}</td>
            <td class="num ${m.profit >= 0 ? 'text-green' : 'text-red'}"><strong>${fmtVnd(m.profit, true)}</strong></td>
            <td style="max-width:220px; font-size:12px; color:var(--muted);">${s.notes || ''}</td>
          </tr>`;
      }).join('');

      const diffBox = document.getElementById('history-diff-box');
      if (snaps.length < 2) {
        diffBox.innerHTML = `<strong>So sánh biến động theo ngày:</strong> Hiện mới có 1 phiên kiểm toán nền (${snaps[0].audit_date}). Khi bạn chạy lại skill kiểm toán vào ngày mai, hệ thống sẽ tự động lưu phiên mới (chỉ cập nhật khi số liệu có thay đổi) và hiển thị chi tiết biến động tăng/giảm tại đây.`;
      } else {
        const prev = snaps[snaps.length - 2];
        const curr = snaps[snaps.length - 1];
        const mp = calc(prev), mc = calc(curr);
        diffBox.innerHTML =
          `<strong>Biến động phiên mới nhất (${curr.audit_date}) so với (${prev.audit_date}):</strong> ` +
          `DT sau hoàn <strong>${fmtVnd(curr.net_product_sales - prev.net_product_sales, true)}</strong> · ` +
          `Thực nhận ví <strong>${fmtVnd(curr.escrow_payout - prev.escrow_payout, true)}</strong> · ` +
          `Phí sàn <strong>${(mc.feePct - mp.feePct >= 0 ? '+' : '') + (mc.feePct - mp.feePct).toFixed(2).replace('.', ',')} đ%</strong> · ` +
          `ROAS 7N <strong>${(curr.ads.d7.roas - prev.ads.d7.roas >= 0 ? '+' : '') + (curr.ads.d7.roas - prev.ads.d7.roas).toFixed(2).replace('.', ',')}</strong> · ` +
          `Lãi ròng <strong>${fmtVnd(mc.profit - mp.profit, true)}</strong>.`;
      }
    }

    function selectSnapshot(idx) {
      renderSnapshot(parseInt(idx, 10));
      renderHistory();
    }

    function setCogs(pct) {
      activeCogs = pct;
      ['46', '48', '50'].forEach(p => {
        const el = document.getElementById('cogs-' + p);
        if (el) el.classList.toggle('active', parseInt(p, 10) === pct);
      });
      renderSnapshot(currentIndex);
    }

    function updateSim() {
      const s = HISTORY.snapshots[currentIndex];
      const cogsPct = parseFloat(document.getElementById('sim-cogs').value);
      const feePct = parseFloat(document.getElementById('sim-fee').value);
      const roas = parseFloat(document.getElementById('sim-roas').value);

      document.getElementById('sim-cogs-lbl').textContent = fmtPct(cogsPct, 1);
      document.getElementById('sim-fee-lbl').textContent = fmtPct(feePct, 2);
      document.getElementById('sim-roas-lbl').textContent = roas.toFixed(2).replace('.', ',');

      const rev = s.net_product_sales;
      const fees = rev * (feePct / 100);
      const cogs = rev * (cogsPct / 100);
      const pack = s.settled_orders_total * (s.orders_30d.packaging_per_order ?? 5000);
      const vatRate = s.ads.vat_rate ?? 0.08;
      const adsWithVat = (s.ads.d30.gmv / roas) * (1 + vatRate);
      const profit = rev - fees - cogs - pack - adsWithVat + s.fees.auto_topup_ads;
      const margin = (profit / rev) * 100;

      const beforeAds = rev - fees - cogs - pack + s.fees.auto_topup_ads;
      const beRoas = beforeAds > 0 ? (s.ads.d30.gmv * (1 + vatRate)) / beforeAds : 99;

      const pEl = document.getElementById('sim-profit');
      const mEl = document.getElementById('sim-margin');
      pEl.textContent = fmtVnd(profit, true);
      pEl.className = 'val ' + (profit >= 0 ? 'text-green' : 'text-red');
      mEl.textContent = fmtPct(margin);
      mEl.className = 'val ' + (margin >= 10 ? 'text-green' : (margin >= 0 ? 'text-amber' : 'text-red'));
      document.getElementById('sim-be').textContent = beRoas >= 99 ? 'Lỗ' : beRoas.toFixed(2).replace('.', ',');

      const cmt = document.getElementById('sim-comment');
      if (profit < 0) {
        cmt.innerHTML = `<strong class="text-red">Cảnh báo lỗ:</strong> Với phí ${fmtPct(feePct)} và COGS ${fmtPct(cogsPct, 1)}, ROAS ${roas.toFixed(2)} đang thấp hơn mức hòa vốn (${beRoas.toFixed(2)}).`;
      } else if (margin < 8) {
        const roas10 = (s.ads.d30.gmv * (1 + vatRate)) / Math.max(1, beforeAds - rev * 0.10);
        cmt.innerHTML = `<strong class="text-amber">Biên lãi mỏng (${fmtPct(margin, 1)}):</strong> Để đạt biên lãi ròng >= 10%, cần đẩy ROAS lên tối thiểu <strong>${roas10.toFixed(2).replace('.', ',')}</strong> hoặc giảm COGS.`;
      } else {
        cmt.innerHTML = `<strong class="text-green">Vùng lợi nhuận khỏe (${fmtPct(margin, 1)}):</strong> Giữ lại <strong>${fmtVnd(profit)}/tháng</strong> sau toàn bộ phí sàn, thuế, đóng gói, giá vốn và VAT nạp ads.`;
      }
    }

    function applyPreset(type, btn) {
      const s = HISTORY.snapshots[currentIndex];
      const m = calc(s);
      btn.parentElement.querySelectorAll('.seg-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      if (type === 'actual') {
        document.getElementById('sim-cogs').value = 48;
        document.getElementById('sim-fee').value = m.feePct.toFixed(2);
        document.getElementById('sim-roas').value = s.ads.d30.roas.toFixed(2);
      } else if (type === 'roas7d') {
        document.getElementById('sim-cogs').value = 48;
        document.getElementById('sim-fee').value = m.feePct.toFixed(2);
        document.getElementById('sim-roas').value = s.ads.d7.roas.toFixed(2);
      } else if (type === 'jan2027') {
        document.getElementById('sim-cogs').value = 48;
        document.getElementById('sim-fee').value = (m.feePct + 2).toFixed(2);
        document.getElementById('sim-roas').value = s.ads.d7.roas.toFixed(2);
      } else if (type === 'target') {
        document.getElementById('sim-cogs').value = 46;
        document.getElementById('sim-fee').value = 28.0;
        document.getElementById('sim-roas').value = 10.5;
      }
      updateSim();
    }

    function switchTab(id, btn) {
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.getElementById('tab-' + id).classList.add('active');
      if (btn) btn.classList.add('active');
    }

    let showingAll = false;
    function togglePrintAll() {
      showingAll = !showingAll;
      document.querySelectorAll('.tab-panel').forEach((p, i) => {
        if (showingAll) p.classList.add('active');
        else p.classList.toggle('active', i === 0);
      });
      if (!showingAll) {
        document.querySelectorAll('.tab-btn').forEach((b, i) => b.classList.toggle('active', i === 0));
      }
    }

    // Persist checklist in localStorage
    function saveTask(cb) {
      cb.closest('.task').classList.toggle('done', cb.checked);
      const saved = JSON.parse(localStorage.getItem('tn_audit_tasks') || '{}');
      saved[cb.dataset.task] = cb.checked;
      localStorage.setItem('tn_audit_tasks', JSON.stringify(saved));
    }
    function loadTasks() {
      const saved = JSON.parse(localStorage.getItem('tn_audit_tasks') || '{}');
      document.querySelectorAll('.task input[data-task]').forEach(cb => {
        if (saved[cb.dataset.task]) {
          cb.checked = true;
          cb.closest('.task').classList.add('done');
        }
      });
    }

    renderSnapshot(currentIndex);
    renderHistory();
    loadTasks();
  </script>
</body>
</html>
"""


def render_html(history: dict, output_paths: list[Path]) -> None:
    html = (
        HTML_TEMPLATE
        .replace("__SHOP_NAME__", history.get("shop_name", "Shopee Shop"))
        .replace("__SHOP_ID__", history.get("shop_id", ""))
        .replace("__HISTORY_JSON__", json.dumps(history, ensure_ascii=False))
    )
    for p in output_paths:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Cập nhật lịch sử kiểm toán Shopee & sinh HTML dashboard.")
    parser.add_argument("--history", default="shopee-ads/kiem-toan/lich-su-kiem-toan.json")
    parser.add_argument("--snapshot", help="File JSON chứa phiên kiểm toán mới cần đối chiếu & cập nhật")
    parser.add_argument("--csv", default="shopee-ads/kiem-toan/lich-su-kiem-toan.csv")
    parser.add_argument("--changelog", default="shopee-ads/kiem-toan/nhat-ky-thay-doi.md")
    parser.add_argument(
        "--outputs",
        nargs="+",
        default=[
            "shopee-ads/kiem-toan-shopee-2026-12.html",
            "shopee-ads/kiem-toan/dashboard.html",
        ],
    )
    args = parser.parse_args()

    history_path = Path(args.history)
    if not history_path.exists():
        print(f"ERROR: Không tìm thấy file lịch sử {history_path}", file=sys.stderr)
        return 1

    history = json.loads(history_path.read_text(encoding="utf-8"))
    snaps = history.setdefault("snapshots", [])

    status = "REBUILT_ONLY"
    if args.snapshot:
        new_snap = json.loads(Path(args.snapshot).read_text(encoding="utf-8"))
        existing_idx = next((i for i, s in enumerate(snaps) if s["audit_date"] == new_snap["audit_date"]), None)

        if existing_idx is not None:
            diffs = compare_snapshots(snaps[existing_idx], new_snap)
            if not diffs:
                status = "NO_CHANGE"
                print(f"NO_CHANGE: Số liệu ngày {new_snap['audit_date']} không thay đổi so với bản đã lưu.")
            else:
                snaps[existing_idx] = new_snap
                history_path.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
                append_changelog(
                    Path(args.changelog),
                    f"{new_snap['audit_date']} {new_snap.get('audit_time', '')} - Cập nhật trong ngày",
                    diffs,
                )
                status = "UPDATED"
                print(f"UPDATED: Đã cập nhật ngày {new_snap['audit_date']} ({len(diffs)} chỉ số thay đổi).")
                for d in diffs:
                    print(d)
        else:
            prev = snaps[-1] if snaps else None
            snaps.append(new_snap)
            snaps.sort(key=lambda x: x["audit_date"])
            history_path.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
            diffs = compare_snapshots(prev, new_snap) if prev else ["- Khởi tạo phiên kiểm toán nền đầu tiên."]
            append_changelog(
                Path(args.changelog),
                f"{new_snap['audit_date']} {new_snap.get('audit_time', '')} - Phiên kiểm toán mới",
                diffs or ["- Không thay đổi chỉ số chính so với phiên trước."],
            )
            status = "ADDED"
            print(f"ADDED: Đã lưu phiên kiểm toán mới ngày {new_snap['audit_date']}.")
            for d in diffs:
                print(d)

    write_csv(history, Path(args.csv))
    if not Path(args.changelog).exists() and snaps:
        latest = snaps[-1]
        m = calc_metrics(latest)
        append_changelog(
            Path(args.changelog),
            f"{latest['audit_date']} {latest.get('audit_time', '')} - Khởi tạo phiên kiểm toán nền",
            [
                f"- **Kỳ dữ liệu:** {latest['period_label']}",
                f"- **DT sau hoàn:** `{fmt_vnd(latest['net_product_sales'])}` | **Thực nhận ví:** `{fmt_vnd(latest['escrow_payout'])}`",
                f"- **Tổng phí sàn + Thuế + Voucher:** `{fmt_vnd(m['total_deductions'])}` (`{m['fee_pct']:.2f}%`)",
                f"- **Ads 30N (+8% VAT):** `{fmt_vnd(m['ads_with_vat'])}` (ROAS 30N: `{latest['ads']['d30']['roas']}` | 7N: `{latest['ads']['d7']['roas']}`)",
                f"- **Lợi nhuận ròng ước tính (COGS {latest.get('default_cogs_pct', 48)}%):** `{fmt_vnd(m['net_profit'], True)}` (`{m['net_margin']:.2f}%`)",
            ],
        )

    render_html(history, [Path(p) for p in args.outputs])
    print(f"DONE ({status}): Đã cập nhật CSV, Changelog và HTML Dashboard ({len(snaps)} phiên).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
