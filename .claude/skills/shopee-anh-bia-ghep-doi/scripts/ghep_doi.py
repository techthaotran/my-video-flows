"""Shopee 1:1 "ghép đôi" cover: two colour variants of the same garment side by side, logo capsule centred on top, tag text at the bottom.
Usage:  python3 -I ghep_doi.py config.json
config = {
  "outdir": "/path/out",
  "model": "/Users/ggj/models/u2net_human_seg.onnx",
  "brand": "THẢO NGỌC",                                   # shop name in the logo capsule
  "lines": ["FORM CHUẨN DÁNG", "*TÔN EO THON", "CHẤT LIỆU THUN THOÁNG MÁT"],   # bottom text, "*" = accent line (big, amber)
  "jobs": [{"out": "bia-vang-do.jpg",
            "left":  "/path/vang-3.jpg",                  # left panel photo (the colour that comes first)
            "right": "/path/do-1.jpg"}]                   # right panel photo, same pose, same framing as the left
}
Each panel is a 1:2 strip (600 x 1200) cut from the full height of a square source, centred on the person's mask,
so the two halves butt together with NO gap and no divider line. Fails (no file written) if an arm touches a panel edge,
so nothing is cut off at the sleeve/hand. No mirrored or blurred filler is ever added.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../shopee-anh-bia-thoi-trang/scripts')
import shopee_thumb as st

CFG = json.load(open(sys.argv[1])) if len(sys.argv) > 1 and __name__ == '__main__' else {}
st.CFG.update(CFG)
N = 1200; PW = N // 2   # logical layout grid (all px constants below are on this 1200 grid)
OUT = int(CFG.get("size", 2048))   # exported square size, 2048 = 2K; sources are 2048 so nothing is downscaled
K = 2 * OUT / N           # work-canvas scale: 2x supersampling over the output for crisp text
WK = round(N * K)         # work canvas side (px)
S = lambda v: round(v * K)
EDGE_MARGIN = 10          # px on the 1200 canvas an arm must stay clear of the panel edge
GRAD_FROM, GRAD_LEN, GRAD_MAX = 860, 240, 0.5   # bottom darkening so white text reads over light trousers
ACCENT_PX, LINE_PX, SMALL_PX, BOTTOM = 92, 62, 54, 10   # accent line / first line / later lines px; gap under the last baseline
PILL_H = 104


def panel(path):
    img = np.array(Image.open(path).convert('RGB'))
    h, w = img.shape[:2]
    cw = h // 2                                   # 1:2 strip, full height
    pm = st.person_mask(img)
    cols = np.where((pm > 0.3).any(0))[0]
    cx = (int(cols.min()) + int(cols.max())) // 2
    l = max(0, min(w - cw, cx - cw // 2))
    s = PW / cw
    left, right = (int(cols.min()) - l) * s, (int(cols.max()) - l) * s
    if left < EDGE_MARGIN or right > PW - EDGE_MARGIN:
        raise SystemExit(f'LỖI: {os.path.basename(path)}: tay/áo chạm mép dải (trái {left:.0f}px, phải {PW - right:.0f}px). '
                         'Chọn ảnh dáng gọn hơn (tay sát người) hoặc cần ảnh nguồn rộng hơn; không cắt tay.')
    if h < OUT:
        print(f'CẢNH BÁO: {os.path.basename(path)} cao {h}px < {OUT}px, ảnh bị phóng to nên sẽ mềm. Dùng ảnh nguồn >= {OUT}px.')
    return Image.fromarray(img).crop((l, 0, l + cw, h)).resize((WK // 2, WK), Image.LANCZOS)


def build(job):
    cv = Image.new('RGB', (WK, WK)); cv.paste(panel(job['left']), (0, 0)); cv.paste(panel(job['right']), (WK // 2, 0))
    y = np.arange(WK, dtype=np.float32) / K
    g = (np.clip((y - GRAD_FROM) / GRAD_LEN, 0, 1) * GRAD_MAX)[:, None, None]
    cv = Image.fromarray((np.array(cv).astype(np.float32) * (1 - g)).astype(np.uint8))
    cv = cv.convert('RGBA')
    lines = [(t.lstrip('*'), t.startswith('*')) for t in CFG['lines']]
    sizes = [ACCENT_PX if a else (LINE_PX if i == 0 else SMALL_PX) for i, (t, a) in enumerate(lines)]
    pitch = [round(s * 1.2) for s in sizes]
    for i, (_, a) in enumerate(lines):   # accent caps carry tall marks (Ễ, Ặ): open the gap above an accent line
        if a and i:
            pitch[i] += round(sizes[i] * 0.3)
        if a and i + 1 < len(lines):   # dot under Ặ: keep it off the next line
            pitch[i + 1] += 12
    base = N - BOTTOM - pitch[-1] * 0.25
    ys = []; yy = base
    for p in reversed(pitch): ys.append(yy); yy -= p
    ys.reverse()
    sh = Image.new('RGBA', cv.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); put = []
    for (t, a), s, by in zip(lines, sizes, ys):
        f = st.open_font(st.FC, S(s)); put.append((t, a, f, by))
        sd.text((WK / 2, S(by + 4)), t, font=f, fill=(0, 0, 0, 170), anchor='ms')
    cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5 * K)))
    d = ImageDraw.Draw(cv)
    for t, a, f, by in put:
        d.text((WK / 2, S(by)), t, font=f, fill=(st.THEME['accent'] if a else (255, 255, 255)) + (255,), anchor='ms')
    mark = st.logo_mark(); mh = 70
    mark = mark.resize((S(round(mark.width * mh / mark.height)), S(mh)), Image.LANCZOS)
    brand = CFG.get('brand', 'THẢO NGỌC'); fb = st.open_font(st.FB, S(46))
    pw = int(mark.width + (S(16) + fb.getlength(brand) if brand else 0) + S(80)); ph = S(PILL_H)
    px = (WK - pw) // 2; py = S(10)
    pill = Image.new('RGBA', cv.size, (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle((px, py, px + pw, py + ph), radius=ph // 2, fill=(255, 255, 255, 255))
    cv.alpha_composite(Image.eval(pill.filter(ImageFilter.GaussianBlur(6 * K)), lambda v: v // 4)); cv.alpha_composite(pill)
    bx = px + S(40); cv.alpha_composite(mark, (bx, py + (ph - mark.height) // 2))
    if brand:
        ImageDraw.Draw(cv).text((bx + mark.width + S(16), py + ph / 2 + K), brand, font=fb, fill=st.THEME['brand'] + (255,), anchor='lm')
    out = cv.convert('RGB').resize((OUT, OUT), Image.LANCZOS)
    path = os.path.join(CFG.get('outdir', '.'), job['out'])
    out.save(path, quality=92, subsampling=0, optimize=True)
    print(job['out'], out.size)


if __name__ == '__main__':
    for j in CFG['jobs']:
        build(j)
