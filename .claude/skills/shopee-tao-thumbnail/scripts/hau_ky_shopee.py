#!/usr/bin/env python3
"""Hậu kỳ bộ ảnh thumbnail Shopee 3:4: xoá dấu sao watermark góc phải dưới bằng đảo alpha đa ảnh
(giữ nguyên 100% vân gạch/gỗ gốc) và nén chuẩn Shopee 1200x1600 progressive JPG.

Cách dùng:
  /Users/ggj/.venvs/video-gu/bin/python3 hau_ky_shopee.py <thư_mục_ảnh> [tuỳ chọn]

Tuỳ chọn:
  --out <thư_mục_ra>       Mặc định ghi đè trực tiếp vào <thư_mục_ảnh>.
  --check <file.png>       Lưu ảnh ghép trước/sau vùng dấu sao để kiểm tra QC.
  --width 1200 --height 1600   Kích thước xuất (0 để giữ nguyên kích thước gốc).
  --quality 88             Chất lượng JPG (mặc định 88, progressive + optimize).
  --no-dewatermark         Chỉ nén, bỏ qua bước xoá watermark.
"""
import argparse
import glob
import os
import cv2
import numpy as np
from PIL import Image


def detect_and_clean_group(paths: list[str], imgs: list[np.ndarray]):
    """Phát hiện dấu sao cố định bằng median đa ảnh và đảo alpha bằng k_global đồng nhất."""
    h, w = imgs[0].shape[:2]
    box = min(500, int(min(h, w) * 0.35))
    rx0, ry0 = w - box, h - box

    excess_stack = []
    for im in imgs:
        roi = im[ry0:h, rx0:w].astype(np.float32)
        ksize = 151 if box >= 350 else (75 if box >= 180 else 41)
        bg = cv2.medianBlur(roi.astype(np.uint8), ksize).astype(np.float32)
        excess_stack.append((roi - bg).mean(axis=2))

    med_diff = np.median(np.stack(excess_stack, axis=0), axis=0)
    peak = float(np.percentile(med_diff, 99.5))
    if peak < 10.0:
        print("Không phát hiện dấu sao watermark rõ ở góc phải dưới -> giữ nguyên pixel.")
        return imgs, []

    star_bin = (med_diff > max(9.0, peak * 0.35)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(star_bin)
    if n < 2:
        return imgs, []
    idx = 1 + int(np.argmax(st[1:, 4]))
    x, y, bw, bh, area = st[idx]
    if area < 80:
        return imgs, []

    pad = 30
    x1, y1 = max(0, x - pad), max(0, y - pad)
    x2, y2 = min(box, x + bw + pad), min(box, y + bh + pad)
    gx1, gy1, gx2, gy2 = rx0 + x1, ry0 + y1, rx0 + x2, ry0 + y2

    star_mask = (lab[y1:y2, x1:x2] == idx).astype(np.uint8)
    star_mask = cv2.morphologyEx(star_mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    dil_inpaint = cv2.dilate(star_mask, np.ones((11, 11), np.uint8))
    dil_support = cv2.dilate(star_mask, np.ones((9, 9), np.uint8))
    interior = cv2.erode(star_mask, np.ones((5, 5), np.uint8))
    if interior.sum() < 20:
        interior = cv2.erode(star_mask, np.ones((3, 3), np.uint8))

    alpha_maps = []
    k_vals = []
    for im in imgs:
        sub = im[gy1:gy2, gx1:gx2]
        bg = cv2.inpaint(sub, dil_inpaint, 7, cv2.INPAINT_TELEA).astype(np.float32)
        r = sub.astype(np.float32)
        a = ((r - bg) / np.maximum(255.0 - bg, 25.0)).mean(axis=2)
        alpha_maps.append(a)
        k_vals.append(float(np.median(a[interior > 0])))

    alpha_med = np.clip(np.median(np.stack(alpha_maps, axis=0), axis=0), 0.0, 0.85)
    alpha_clean = np.where(dil_support > 0, alpha_med, 0.0).astype(np.float32)
    alpha_core = float(np.median(alpha_clean[interior > 0]))
    profile = np.clip(alpha_clean / max(alpha_core, 0.05), 0.0, 1.0)
    profile = cv2.GaussianBlur(profile, (3, 3), 0.6)
    profile = np.where(interior > 0, 1.0, profile)

    print(f"Detected star ({bw}x{bh}) at ({rx0+x},{ry0+y}), optimizing (k, c) per image...")

    cleaned_imgs = []
    cols = []
    edge_band = (cv2.dilate(star_mask, np.ones((5, 5), np.uint8)) - cv2.erode(star_mask, np.ones((3, 3), np.uint8))) > 0
    edge = (cv2.dilate(star_mask, np.ones((3, 3), np.uint8)) - cv2.erode(star_mask, np.ones((3, 3), np.uint8))).astype(np.uint8)
    soft = cv2.GaussianBlur(edge.astype(np.float32), (3, 3), 0.8)[..., None] * 0.65

    for p_img, im in zip(paths, imgs):
        sub = im[gy1:gy2, gx1:gx2]
        r = sub.astype(np.float32)
        bg_ip = cv2.inpaint(sub, dil_inpaint, 7, cv2.INPAINT_TELEA).astype(np.float32)

        best_k, best_c, best_loss = 0.30, 250.0, 1e18
        for c_val in (225.0, 238.0, 250.0, 255.0):
            for cand_k in np.linspace(0.16, 0.72, 57):
                a3 = (cand_k * profile)[..., None]
                cand = np.clip((r - a3 * c_val) / np.maximum(1.0 - a3, 0.18), 0, 255)
                gx = np.abs(cand[:, 1:] - cand[:, :-1]).mean(axis=2)
                gy = np.abs(cand[1:, :] - cand[:-1, :]).mean(axis=2)
                edge_grad = gx[edge_band[:, :-1]].mean() + gy[edge_band[:-1, :]].mean()
                mean_err = abs(cand[interior > 0].mean() - bg_ip[interior > 0].mean())
                loss = edge_grad + 0.35 * mean_err
                if loss < best_loss:
                    best_loss = loss
                    best_k = float(cand_k)
                    best_c = float(c_val)

        a3 = (best_k * profile)[..., None]
        unblended = np.clip((r - a3 * best_c) / np.maximum(1.0 - a3, 0.18), 0, 255).astype(np.uint8)
        ip = cv2.inpaint(unblended, edge, 3, cv2.INPAINT_TELEA)
        cleaned = np.clip(unblended * (1.0 - soft) + ip * soft, 0, 255).astype(np.uint8)
        print(f"  {os.path.basename(p_img):36s} k={best_k:.3f} c={best_c:.0f}")
        out = im.copy()
        out[gy1:gy2, gx1:gx2] = cleaned
        cleaned_imgs.append(out)
        cols.append(np.vstack([sub, cleaned]))

    return cleaned_imgs, cols


def main():
    p = argparse.ArgumentParser(description="Xoá watermark đa ảnh và nén chuẩn Shopee 3:4.")
    p.add_argument("input_dir", help="Thư mục chứa ảnh đầu vào (.jpg/.jpeg/.png)")
    p.add_argument("--out", default="", help="Thư mục đầu ra (mặc định ghi đè input_dir)")
    p.add_argument("--check", default="", help="Đường dẫn ảnh ghép trước/sau kiểm tra QC")
    p.add_argument("--width", type=int, default=1200, help="Chiều rộng xuất (0 = giữ nguyên)")
    p.add_argument("--height", type=int, default=1600, help="Chiều cao xuất (0 = giữ nguyên)")
    p.add_argument("--quality", type=int, default=88, help="Chất lượng JPG (mặc định 88)")
    p.add_argument("--no-dewatermark", action="store_true", help="Bỏ qua bước xoá watermark")
    args = p.parse_args()

    out_dir = args.out or args.input_dir
    os.makedirs(out_dir, exist_ok=True)

    paths = sorted(
        f for ext in ("*.jpg", "*.jpeg", "*.png")
        for f in glob.glob(os.path.join(args.input_dir, ext))
    )
    if not paths:
        raise SystemExit(f"Không tìm thấy ảnh trong: {args.input_dir}")

    loaded = [(pt, cv2.imread(pt)) for pt in paths]
    by_shape: dict[tuple[int, int], list[int]] = {}
    for i, (_, im) in enumerate(loaded):
        if im is None:
            raise SystemExit(f"Không đọc được ảnh: {loaded[i][0]}")
        by_shape.setdefault(im.shape[:2], []).append(i)

    final_imgs = [im for _, im in loaded]
    all_cols = []
    if not args.no_dewatermark:
        for shape, idxs in by_shape.items():
            g_paths = [loaded[i][0] for i in idxs]
            g_imgs = [loaded[i][1] for i in idxs]
            cleaned, cols = detect_and_clean_group(g_paths, g_imgs)
            for idx, cim in zip(idxs, cleaned):
                final_imgs[idx] = cim
            all_cols.extend(cols)

    for (pt, _), im in zip(loaded, final_imgs):
        old_kb = os.path.getsize(pt) / 1024
        rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        pil_im = Image.fromarray(rgb)
        if args.width > 0 and args.height > 0:
            pil_im = pil_im.resize((args.width, args.height), Image.Resampling.LANCZOS)
        base = os.path.splitext(os.path.basename(pt))[0] + ".jpg"
        dst = os.path.join(out_dir, base)
        pil_im.save(dst, "JPEG", quality=args.quality, optimize=True, progressive=True)
        new_kb = os.path.getsize(dst) / 1024
        print(f"{base:42s}: {old_kb:6.1f} KB -> {new_kb:5.1f} KB ({pil_im.size[0]}x{pil_im.size[1]})")

    if args.check and all_cols:
        max_h = max(c.shape[0] for c in all_cols)
        norm = [
            cv2.resize(c, (int(c.shape[1] * max_h / c.shape[0]), max_h)) if c.shape[0] != max_h else c
            for c in all_cols
        ]
        os.makedirs(os.path.dirname(os.path.abspath(args.check)), exist_ok=True)
        cv2.imwrite(args.check, np.hstack(norm))
        print(f"Saved check sheet: {args.check}")


if __name__ == "__main__":
    main()
