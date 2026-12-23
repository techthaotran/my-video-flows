#!/usr/bin/env python3
"""Shopee 1:1 split cover ("ghép đôi") — standalone (zero dependency on deleted shopee_thumb).

Supports 3:4 or 1:1 sources, seamless center join (no divider), exact eye/shoulder alignment
via per-side zoom & y_offset, pill logo extracted directly from assets/logo-thao-ngoc.jpg,
and optional bottom tag lines (empty list = clean pill-logo-only cover).

Usage:
  /Users/ggj/.venvs/video-gu/bin/python3 ghep_doi.py config.json

Example config.json:
{
  "outdir": "/Users/ggj/MyWork/my-video-flows/output/A007/anh-moi",
  "logo": "/Users/ggj/MyWork/my-video-flows/assets/logo-thao-ngoc.jpg",
  "size": 1200,
  "lines": [],
  "jobs": [
    {
      "out": "01-bia-ghep-doi-hong-phan-xanh-com.jpg",
      "left": "/path/H1.jpg",
      "right": "/path/X1.jpg",
      "left_xc": 0.47, "left_y": 0.0, "left_zoom": 1.0,
      "right_xc": 0.515, "right_y": 0.070, "right_zoom": 1.10,
      "check188": "/tmp/bia_188px.jpg"
    }
  ]
}
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

N = 1200
GRAD_FROM, GRAD_LEN, GRAD_MAX = 860, 240, 0.5
ACCENT_PX, LINE_PX, SMALL_PX, BOTTOM = 92, 62, 54, 14
ACCENT_COLOR = (255, 184, 34)
FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Avenir Next Condensed.ttc",
    "/System/Library/Fonts/Avenir Next Condensed.ttc",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]


def load_font(px: int) -> ImageFont.FreeTypeFont:
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            try:
                # Index 2 on Avenir Next Condensed.ttc is Demi Bold; fallback to 0
                idx = 2 if p.endswith(".ttc") else 0
                return ImageFont.truetype(p, px, index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(p, px)
                except Exception:
                    continue
    return ImageFont.load_default()


def extract_logo_parts(logo_path: str):
    """Extract circular 'tn' mark and 'THẢO NGỌC' wordmark as crisp RGBA from assets/logo-thao-ngoc.jpg."""
    logo = np.array(Image.open(logo_path).convert("RGB"))
    lh, lw = logo.shape[:2]
    gray = logo.mean(axis=2)
    # Exclude rounded grey outer frame (40px margin)
    inner = gray[80:lh - 80, 60:lw - 60]
    row_ink = (inner < 185).any(axis=1)

    bands = []
    in_b = False
    y0 = 0
    for i, val in enumerate(row_ink):
        y = i + 80
        if val and not in_b:
            y0 = y
            in_b = True
        elif not val and in_b:
            bands.append((y0, y))
            in_b = False
    if in_b:
        bands.append((y0, lh - 80))

    # Merge diacritic gaps (< 10px: Ả above, dot under Ọ) while keeping FASHION (gap ~12px) separate
    merged = []
    for a, b in bands:
        if merged and a - merged[-1][1] < 10:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))

    def crop_rgba(ya: int, yb: int, x_margin: int = 50, pad: int = 6) -> Image.Image:
        sub = logo[ya:yb, x_margin:lw - x_margin]
        g = sub.mean(axis=2)
        cols = np.where((g < 185).any(axis=0))[0]
        x0 = x_margin + max(0, int(cols.min()) - pad)
        x1 = x_margin + min(sub.shape[1], int(cols.max()) + pad + 1)
        crop = logo[max(0, ya - pad):min(lh, yb + pad), x0:x1].astype(np.float32)
        lum = crop.mean(axis=2)
        alpha = np.clip((235.0 - lum) / 200.0, 0.0, 1.0)
        rgba = np.zeros((crop.shape[0], crop.shape[1], 4), dtype=np.uint8)
        rgba[..., 0:3] = 15
        rgba[..., 3] = (alpha * 255).astype(np.uint8)
        return Image.fromarray(rgba)

    # Band 0 = circular tn mark, Band 1 = THẢO NGỌC (Band 2 = FASHION, ignored)
    if len(merged) < 2:
        raise SystemExit(f"Không tách được dấu tròn + chữ thương hiệu từ {logo_path}")
    return crop_rgba(*merged[0], x_margin=70), crop_rgba(*merged[1], x_margin=40)


def crop_panel(path: str, xc: float, y_frac: float, zoom: float, wk: int) -> Image.Image:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    ch = int(round(h / zoom))
    cw = ch // 2  # strict 1:2 strip
    if cw > w:
        cw = w
        ch = min(h, cw * 2)
    cx = int(round(w * xc))
    x0 = max(0, min(w - cw, cx - cw // 2))
    y0 = max(0, min(h - ch, int(round(h * y_frac))))
    return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((wk // 2, wk), Image.Resampling.LANCZOS)


def build(job: dict, cfg: dict, mark_rgba: Image.Image, word_rgba: Image.Image):
    out_size = int(job.get("size", cfg.get("size", 1200)))
    wk = out_size * 2  # 2x supersampling
    S = lambda v: round(v * wk / N)

    cv = Image.new("RGB", (wk, wk))
    left_im = crop_panel(
        job["left"],
        float(job.get("left_xc", 0.50)),
        float(job.get("left_y", 0.0)),
        float(job.get("left_zoom", 1.0)),
        wk,
    )
    right_im = crop_panel(
        job["right"],
        float(job.get("right_xc", 0.50)),
        float(job.get("right_y", 0.0)),
        float(job.get("right_zoom", 1.0)),
        wk,
    )
    cv.paste(left_im, (0, 0))
    cv.paste(right_im, (wk // 2, 0))

    raw_lines = job.get("lines", cfg.get("lines", []))
    if raw_lines:
        y = np.arange(wk, dtype=np.float32) * (N / wk)
        g = (np.clip((y - GRAD_FROM) / GRAD_LEN, 0, 1) * GRAD_MAX)[:, None, None]
        cv = Image.fromarray((np.array(cv, dtype=np.float32) * (1.0 - g)).astype(np.uint8))

    cv = cv.convert("RGBA")

    if raw_lines:
        lines = [(t.lstrip("*"), t.startswith("*")) for t in raw_lines]
        sizes = [ACCENT_PX if a else (LINE_PX if i == 0 else SMALL_PX) for i, (_, a) in enumerate(lines)]
        pitch = [round(s * 1.2) for s in sizes]
        for i, (_, a) in enumerate(lines):
            if a and i:
                pitch[i] += round(sizes[i] * 0.3)
            if a and i + 1 < len(lines):
                pitch[i + 1] += 12
        base = N - BOTTOM - pitch[-1] * 0.25
        ys = []
        yy = base
        for pt in reversed(pitch):
            ys.append(yy)
            yy -= pt
        ys.reverse()

        sh = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        put = []
        for (t, a), s, by in zip(lines, sizes, ys):
            f = load_font(S(s))
            put.append((t, a, f, by))
            sd.text((wk / 2, S(by + 4)), t, font=f, fill=(0, 0, 0, 175), anchor="ms")
        cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S(5))))
        d = ImageDraw.Draw(cv)
        for t, a, f, by in put:
            fill = (ACCENT_COLOR if a else (255, 255, 255)) + (255,)
            d.text((wk / 2, S(by)), t, font=f, fill=fill, anchor="ms")

    # Top centered white capsule pill with circular "tn" + "THẢO NGỌC"
    mh = S(68)
    m_im = mark_rgba.resize((round(mark_rgba.width * mh / mark_rgba.height), mh), Image.Resampling.LANCZOS)
    wh = S(52)
    w_im = word_rgba.resize((round(word_rgba.width * wh / word_rgba.height), wh), Image.Resampling.LANCZOS)

    gap = S(18)
    pad_x = S(40)
    ph = S(100)
    pw = m_im.width + gap + w_im.width + pad_x * 2
    px = (wk - pw) // 2
    py = S(16)

    pill = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((px, py, px + pw, py + ph), radius=ph // 2, fill=(255, 255, 255, 250))
    shadow = pill.filter(ImageFilter.GaussianBlur(S(8)))
    sh_arr = np.array(shadow)
    sh_arr[..., 0:3] = 0
    sh_arr[..., 3] = (sh_arr[..., 3].astype(np.float32) * 0.30).astype(np.uint8)
    cv.alpha_composite(Image.fromarray(sh_arr), (0, S(3)))
    cv.alpha_composite(pill)

    bx = px + pad_x
    cv.alpha_composite(m_im, (bx, py + (ph - m_im.height) // 2))
    cv.alpha_composite(w_im, (bx + m_im.width + gap, py + (ph - w_im.height) // 2 - S(3)))

    final = cv.convert("RGB").resize((out_size, out_size), Image.Resampling.LANCZOS)
    outdir = cfg.get("outdir", ".")
    os.makedirs(outdir, exist_ok=True)
    out_path = os.path.join(outdir, job["out"])
    final.save(out_path, "JPEG", quality=92, subsampling=0, optimize=True, progressive=True)
    print(f"Saved {out_path} ({final.size[0]}x{final.size[1]}, {os.path.getsize(out_path)/1024:.1f} KB)")

    if job.get("check188"):
        os.makedirs(os.path.dirname(os.path.abspath(job["check188"])), exist_ok=True)
        final.resize((188, 188), Image.Resampling.LANCZOS).save(job["check188"], "JPEG", quality=90)
        print(f"Saved 188px check: {job['check188']}")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: ghep_doi.py config.json")
    cfg = json.load(open(sys.argv[1]))
    default_logo = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../../../assets/logo-thao-ngoc.jpg")
    )
    logo_path = cfg.get("logo", default_logo)
    mark_rgba, word_rgba = extract_logo_parts(logo_path)
    for job in cfg["jobs"]:
        build(job, cfg, mark_rgba, word_rgba)


if __name__ == "__main__":
    main()
