---
name: shopee-kiem-toan-tai-chinh
description: Kiểm toán tài chính Shopee hàng ngày cho shop thời trang (Doanh thu thực nhận về ví, số đơn bán/hủy/hoàn, bóc tách 100% các loại phí sàn & thuế & hoa hồng AMS, chi phí Quảng cáo kèm VAT 8%, và Lợi nhuận ròng cuối cùng). Tự động lưu lịch sử kiểm toán theo ngày, phát hiện và ghi nhật ký thay đổi nếu số liệu biến động, đồng thời cập nhật Dashboard HTML tương tác kèm đề xuất hành động. Dùng skill này mỗi khi người dùng nói "kiểm toán shopee", "chạy kiểm toán hôm nay", "cập nhật dashboard kiểm toán", "theo dõi lãi lỗ shopee", hoặc muốn kiểm tra doanh thu thực nhận, các loại phí sàn và lợi nhuận cuối cùng.
---

# Kiểm toán Tài chính Shopee Hàng Ngày

Mục tiêu: giúp chủ shop theo dõi **tiền thật về ví và lãi ròng cuối cùng** mỗi ngày trên Shopee Seller Center, tự động lưu lịch sử, phát hiện thay đổi so với phiên trước và cập nhật dashboard HTML dễ đọc.

## Cấu trúc lưu trữ

- Kho lịch sử gốc (JSON): `shopee-ads/kiem-toan/lich-su-kiem-toan.json`
- Bảng lịch sử theo ngày (CSV): `shopee-ads/kiem-toan/lich-su-kiem-toan.csv`
- Nhật ký thay đổi giữa các phiên: `shopee-ads/kiem-toan/nhat-ky-thay-doi.md`
- Dashboard HTML (luôn tự động đồng bộ): `shopee-ads/kiem-toan/dashboard.html` và `shopee-ads/kiem-toan-shopee-2026-12.html`
- Script cập nhật & sinh dashboard: `.claude/skills/shopee-kiem-toan-tai-chinh/scripts/cap_nhat_kiem_toan.py`

## Quy tắc kiểm toán bắt buộc

1. **Khớp số học 100% trên Escrow:** `net_product_sales - voucher - platform_fees - tax = escrow_payout`.
2. **Không tính trùng Ads tự động:** Khoản `Phí DVHT Nạp Tiền Tự Động` (`auto_topup_ads`) đã bị trừ trực tiếp trong Escrow -> khi trừ tổng chi phí Ads (+8% VAT nạp tiền), phải khấu trừ lại `auto_topup_ads` để không trừ hai lần.
3. **Tính đủ VAT 8% nạp tiền Ads:** `ads_with_vat = round(ads_reported * 1.08)`.
4. **Tính đủ phí hoàn & đóng gói:**
   - Phí PiShip `-2.700đ/đơn` bị trừ trên **cả đơn giao thất bại lẫn đơn trả hàng/hoàn tiền**.
   - Chi phí đóng gói: `5.000đ/đơn × tổng số đơn đã gửi`.
5. **Giá vốn (COGS):** Đối chiếu cơ cấu SKU từ `shopee-ads/bang-gia-von-hoa-von.md` (mặc định bình quân trọng số `48%` trên DT gộp sau hoàn, có thanh trượt `40% - 54%` trên dashboard).
6. **Chỉ cập nhật khi có thay đổi:** Nếu chạy lại cùng ngày mà các chỉ số không đổi so với bản đã lưu, script báo `NO_CHANGE` và không ghi trùng vào lịch sử.

## Quy trình chạy kiểm toán hàng ngày (4 bước)

### Bước 1: Thu thập dữ liệu trực tiếp qua `browser` subagent

Gọi `browser` subagent truy cập Shopee Seller Center (`thaongoc.aobaba`) lấy đủ 3 nhóm dữ liệu cho kỳ **30 ngày gần nhất** (và 7 ngày cho Ads):

1. **Tài chính -> Doanh thu** (`https://banhang.shopee.vn/portal/finance/income`):
   - `pending_payout` (Sẽ thanh toán) & `pending_orders`.
   - Toàn bộ đơn **Đã thanh toán** trong 30 ngày qua: `settled_orders_total`, `settled_orders_success`, `settled_orders_returned`, `gross_sales_all`, `refunds_amount`, `net_product_sales`, `escrow_payout`.
   - Bóc tách đủ các loại phí: `commission_fee` (Phí cố định), `transaction_fee` (Phí giao dịch), `service_fee` (Phí hạ tầng), `piship_fee` (PiShip), `ams_fee` (Hoa hồng Affiliate AMS), `auto_topup_ads`, `voucher_shop`, `voucher_cofund`, `tax_vat` (1%), `tax_pit` (0,5%), `shipping_net`.
2. **Đơn hàng Đã hủy & Trả hàng/Hoàn tiền** (`https://banhang.shopee.vn/portal/sale/returnrefundcancel`) + **Phân tích bán hàng** (`https://banhang.shopee.vn/datacenter/overview`):
   - `placed_total`, `placed_gmv`, `placed_gmv_growth_pct`.
   - Tách rõ: `cancelled_before_ship` (và `cancelled_reordered`), `delivery_failed`, `returned_buyer` (`returned_change_of_mind`, `returned_not_as_described`).
3. **Quảng cáo Shopee** (`https://banhang.shopee.vn/portal/marketing/pas/index`):
   - `wallet_balance`, `today_spend`.
   - Số liệu **30 ngày qua** (`d30`) và **7 ngày qua** (`d7`): `spend`, `gmv`, `roas`, `acos_pct`, `orders`, `items`, `cpo`, `ctr_pct`, `atc_rate_pct`.

### Bước 2: Lưu snapshot JSON tạm & chạy script cập nhật

Ghi dữ liệu vừa thu thập thành file JSON tạm (ví dụ trong thư mục scratch của hội thoại) theo đúng cấu trúc một phần tử trong `snapshots` của `shopee-ads/kiem-toan/lich-su-kiem-toan.json`, rồi chạy:

```bash
python3 .claude/skills/shopee-kiem-toan-tai-chinh/scripts/cap_nhat_kiem_toan.py --snapshot "<duong-dan-snapshot.json>"
```

Script tự động thực hiện:
- Đối chiếu với phiên gần nhất (`NO_CHANGE` / `UPDATED` / `ADDED`).
- Lưu lịch sử vào `lich-su-kiem-toan.json`, xuất lại `lich-su-kiem-toan.csv`, và ghi chi tiết biến động vào `nhat-ky-thay-doi.md`.
- Sinh lại Dashboard HTML mới nhất tại `shopee-ads/kiem-toan/dashboard.html` và `shopee-ads/kiem-toan-shopee-2026-12.html`.

### Bước 3: Báo cáo ngắn gọn cho chủ shop

Trình bày ngắn gọn bằng tiếng Việt (không dùng dấu gạch ngang dài em-dash, dùng dấu `-`):
1. **Trạng thái cập nhật:** Mới thêm (`ADDED`), Cập nhật trong ngày (`UPDATED`), hay Không đổi (`NO_CHANGE`).
2. **Biến động so với phiên trước** (nếu có): Doanh thu sau hoàn, Tiền về ví, Tổng % phí sàn, Hoa hồng AMS, Đơn mất phí `-2.700đ`, ROAS 30N / 7N, Lợi nhuận ròng.
3. **Cảnh báo bất thường** (chỉ nêu nếu có): tổng phí sàn tăng vượt mốc, AMS tăng đột biến, đơn hoàn mới về cần kiểm tra, hoặc ROAS 7 ngày tụt dưới `8,5`.
4. **Link mở Dashboard HTML** để xem biểu đồ, mô phỏng lãi và checklist hành động.
