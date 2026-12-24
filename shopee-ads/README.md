# Thư mục theo dõi Shopee Ads - Thảo Ngọc Áo Bà Ba (`thaongoc.aobaba`)

Cập nhật lần cuối: **23/12/2026 (21:47 GMT+7)**

## Cấu trúc thư mục

```text
shopee-ads/
├── README.md                                  # Trang tổng quan & hướng dẫn mở file
├── theo-doi-chien-dich.md                     # Cấu trúc 5 chiến dịch chuẩn, ROAS từng mã & quy tắc vận hành
├── bang-gia-von-hoa-von.md                    # Bảng giá vốn, ROAS hòa vốn (đã tính VAT 8%), lãi ròng & cảnh báo tồn kho
├── nhat-ky-theo-gio.csv                       # Nhật ký kiểm tra tự động mỗi 1 giờ (09:00 - 21:00)
├── nhat-ky-theo-ngay.csv                      # Tổng hợp chi phí, đơn hàng, doanh thu, ROAS theo ngày
├── lich-su-nap-tien.md                        # Theo dõi ngày giờ nạp tiền quảng cáo, VAT 8% & tổng chi thực tế
├── bao-cao-chi-tiet/
│   └── 2026-12-23-chi-tiet-chien-dich.md      # Ảnh chụp chi tiết từng SKU (Hôm nay + 7 ngày qua)
├── lich-su-chinh-sua/
│   └── nhat-ky-thay-doi.md                    # Nhật ký mọi lần bật/tắt chiến dịch, đổi ROAS, đổi ngân sách
└── file-xuat/
    └── README.md                              # Nơi lưu các file .xlsx / .csv xuất từ Shopee & TikTok
```

## Tóm tắt cấu trúc đang chạy (từ tối 23/12/2026 - 0 trùng lặp SP)

| Chiến dịch | Campaign ID | SP đang chạy | Ngân sách/ngày | ROAS mục tiêu | Đẩy nhanh | Hỗ trợ Kinh phí |
|---|---|---|---:|---:|---|---|
| **CD: Áo lẻ 1** | `208072841` | `A004`, `A008`, `A009`, `A005` Áo lẻ (4 SP) | `150.000đ` | `18.0` | Tắt | Ngưng xét duyệt |
| **CD: Bộ 2** | `208194525` | `A004 Bộ` (1 SP độc quyền) | `150.000đ` | `16.0` | Tắt | Ngưng xét duyệt |
| **CD: Bộ 1** | `208097441` | `A009 Bộ`, `A007 Bộ` (2 SP) | `150.000đ` | `18.0` | Tắt | **Hợp lệ** |
| **CD: SET Bộ 3** | `208400323` | `A008 Bộ`, `A005 Bộ` (2 SP) | `100.000đ` | `18.0` | Tắt | **Hợp lệ** |
| **CD: A006 + Quần** | `208415402` | `A006 Áo lẻ`, `Quần ống rộng` (2 SP) | `100.000đ` | `18.0` | Tắt | **Hợp lệ** |

- **GMS (Tự động cấp Shop - `202498567`):** Đã dừng hẳn tối 23/12.
- **Tổng ngân sách ngày:** `650.000đ/ngày` (11 SP đang chạy, 0 trùng lặp).
- **Lịch kiểm tra tự động:** Mỗi đầu giờ từ **09:00 - 21:00 hàng ngày (GMT+7)**, ghi trực tiếp vào `nhat-ky-theo-gio.csv`.
