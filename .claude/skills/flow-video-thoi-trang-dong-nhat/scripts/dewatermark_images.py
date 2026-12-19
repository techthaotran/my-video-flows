#!/usr/bin/env python3
"""Xoá dấu sao watermark Gemini ở góc dưới phải ảnh tĩnh bằng đảo phép trộn alpha theo từng ảnh.

Giữ nguyên 100% vân nền (gạch đá, vải gấm tay áo...) thay vì làm mờ/delogo tạo vệt chữ nhật.

Cách dùng:
  /Users/ggj/.venvs/video-gu/bin/python3 dewatermark_images.py <thư_mục_ra> img1.png img2.png ...
  Tuỳ chọn:
    --check <đường_dẫn_ảnh_so_sánh.png>   Lưu ảnh ghép trước/sau vùng góc dưới phải để kiểm tra.
    --names C1,C2,C3,...                  Đặt tên file đầu ra (mặc định giữ nguyên tên gốc).
"""
import argparse
import os
import sys
import cv2
import numpy as np


def detect_star_mask(images: list[np.ndarray]):
    """Tìm vị trí và hình dạng ngôi sao ở góc dưới phải trên tập ảnh cùng kích thước."""
    h, w = images[0].shape[:2]
    box = min(400, int(min(h, w) * 0.3))
    rx0, ry0 = w - box, h - box

    # Chọn ảnh có ngôi sao tương phản rõ nhất (thường có max diff cao nhất so với viền)
    best_mask = None
    best_roi = None
    best_score = -1.0

    for im in images:
        roi = im[ry0:h, rx0:w].astype(np.float32)
        gray = roi.mean(2)
        bg_est = cv2.medianBlur(roi.astype(np.uint8), 75 if box >= 200 else 41).mean(2)
        diff = gray - bg_est
        score = float(np.percentile(diff, 99.2))
        if score > best_score:
            best_score = score
            best_roi = roi

    if best_roi is None or best_score < 12.0:
        raise SystemExit("Không phát hiện dấu sao watermark rõ ở góc dưới phải.")

    gray = best_roi.mean(2)
    border = np.concatenate([gray[:20, :].ravel(), gray[-20:, :].ravel(), gray[:, :20].ravel(), gray[:, -20:].ravel()])
    border_med = float(np.median(border))
    thr = max(14.0, min(28.0, best_score * 0.45))
    star_bin = ((gray - border_med) > thr).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(star_bin)
    if n < 2:
        raise SystemExit("Không tách được vùng ngôi sao watermark.")
    idx = 1 + int(np.argmax(st[1:, 4]))
    x, y, bw, bh, _ = st[idx]
    star_local = (lab == idx).astype(np.uint8)

    pad = 36
    x1, y1 = max(0, x - pad), max(0, y - pad)
    x2, y2 = min(box, x + bw + pad), min(box, y + bh + pad)
    gx1, gy1, gx2, gy2 = rx0 + x1, ry0 + y1, rx0 + x2, ry0 + y2

    sub_mask = cv2.morphologyEx(star_local[y1:y2, x1:x2], cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    sub_roi = best_roi[y1:y2, x1:x2]

    interior = cv2.erode(sub_mask, np.ones((7, 7), np.uint8))
    if interior.sum() < 20:
        interior = cv2.erode(sub_mask, np.ones((3, 3), np.uint8))

    bg = cv2.inpaint(sub_roi.astype(np.uint8), cv2.dilate(sub_mask, np.ones((7, 7), np.uint8)), 7, cv2.INPAINT_TELEA).astype(np.float32)
    a_raw = ((sub_roi - bg) / np.maximum(255.0 - bg, 20.0)).mean(2)
    a_core = float(np.median(a_raw[interior > 0]))
    dil5 = cv2.dilate(sub_mask, np.ones((5, 5), np.uint8))
    profile = np.clip(a_raw / max(a_core, 0.1), 0.0, 1.0)
    profile = np.where(interior > 0, 1.0, np.where(dil5 > 0, profile, 0.0))
    profile = cv2.GaussianBlur(profile.astype(np.float32), (3, 3), 0.7)
    profile = np.where(dil5 > 0, profile, 0.0)

    return (gx1, gy1, gx2, gy2), sub_mask, interior, profile


def clean_one(full: np.ndarray, box, sub_mask: np.ndarray, interior: np.ndarray, profile: np.ndarray):
    gx1, gy1, gx2, gy2 = box
    before = full[gy1:gy2, gx1:gx2].copy()
    r = before.astype(np.float32)

    bg = cv2.inpaint(before, cv2.dilate(sub_mask, np.ones((7, 7), np.uint8)), 7, cv2.INPAINT_TELEA).astype(np.float32)
    k_est = ((r - bg) / np.maximum(255.0 - bg, 20.0)).mean(2)
    k = float(np.clip(np.median(k_est[interior > 0]), 0.0, 0.90))

    alpha = (k * profile)[..., None]
    unblended = np.clip((r - alpha * 255.0) / np.maximum(1.0 - alpha, 0.12), 0, 255).astype(np.uint8)

    edge_w = 9 if k > 0.65 else 5
    edge = cv2.dilate(sub_mask, np.ones((edge_w, edge_w), np.uint8)) - cv2.erode(sub_mask, np.ones((5, 5), np.uint8))
    soft = cv2.GaussianBlur(edge.astype(np.float32), (5, 5), 1.0)[..., None]
    ip = cv2.inpaint(unblended, edge, 4 if k > 0.65 else 3, cv2.INPAINT_TELEA)
    cleaned = np.clip(unblended * (1.0 - soft * 0.85) + ip * (soft * 0.85), 0, 255).astype(np.uint8)

    out = full.copy()
    out[gy1:gy2, gx1:gx2] = cleaned
    return out, before, cleaned, k


def main():
    p = argparse.ArgumentParser(description="Xoá dấu sao watermark Gemini trên ảnh tĩnh bằng đảo alpha theo từng ảnh.")
    p.add_argument("out_dir", help="Thư mục lưu ảnh sau khi xoá watermark")
    p.add_argument("images", nargs="+", help="Danh sách ảnh đầu vào (nên cùng kích thước)")
    p.add_argument("--check", default="", help="Đường dẫn lưu ảnh ghép so sánh trước/sau")
    p.add_argument("--names", default="", help="Danh sách tên đầu ra cách nhau bằng dấu phẩy (vd: C1.png,C2.png)")
    args = p.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    loaded = []
    for path in args.images:
        im = cv2.imread(path)
        if im is None:
            raise SystemExit(f"Không đọc được ảnh: {path}")
        loaded.append((path, im))

    names = [n.strip() for n in args.names.split(",") if n.strip()] if args.names else []
    if names and len(names) != len(loaded):
        raise SystemExit("Số lượng --names phải khớp số ảnh đầu vào.")

    # Nhóm theo kích thước để xử lý sạch kể cả khi bộ ảnh có 2 kích thước khác nhau
    by_shape: dict[tuple[int, int], list[int]] = {}
    for i, (_, im) in enumerate(loaded):
        by_shape.setdefault(im.shape[:2], []).append(i)

    results = [None] * len(loaded)
    cols = [None] * len(loaded)
    for shape, idxs in by_shape.items():
        group_imgs = [loaded[i][1] for i in idxs]
        box, sub_mask, interior, profile = detect_star_mask(group_imgs)
        for i in idxs:
            path, im = loaded[i]
            out, before, cleaned, k = clean_one(im, box, sub_mask, interior, profile)
            out_name = names[i] if names else os.path.basename(path)
            dst = os.path.join(args.out_dir, out_name)
            cv2.imwrite(dst, out)
            results[i] = (dst, k)
            cols[i] = np.vstack([before, cleaned])
            print(f"{out_name}: k={k:.3f} -> {dst}")

    if args.check:
        # Chuẩn hoá chiều cao cột nếu có nhiều kích thước
        max_h = max(c.shape[0] for c in cols)
        norm_cols = [cv2.resize(c, (int(c.shape[1] * max_h / c.shape[0]), max_h)) if c.shape[0] != max_h else c for c in cols]
        os.makedirs(os.path.dirname(os.path.abspath(args.check)), exist_ok=True)
        cv2.imwrite(args.check, np.hstack(norm_cols))
        print(f"Saved check sheet: {args.check}")


if __name__ == "__main__":
    main()
