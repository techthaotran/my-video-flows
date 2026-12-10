#!/usr/bin/env python3
"""Xoá watermark mờ đứng yên (dấu sao Gemini) bằng cách đảo phép trộn alpha.

Dùng: dewatermark.py <thư_mục_ra> clip1.mp4 clip2.mp4 ... [--center 600,1160] [--size 80]
Càng nhiều clip có cùng watermark thì mặt nạ alpha càng chính xác.
"""
import argparse, os, subprocess
import cv2, numpy as np

p = argparse.ArgumentParser()
p.add_argument('out'); p.add_argument('clips', nargs='+')
p.add_argument('--center', default='600,1160', help='tâm watermark trên khung 720x1280')
p.add_argument('--size', type=int, default=80)
a = p.parse_args()
os.makedirs(a.out, exist_ok=True)
cx, cy = map(int, a.center.split(','))
S, x0, y0 = a.size, cx - a.size // 2, cy - a.size // 2

def color_tags(path):
    # giữ nhãn hệ màu của clip gốc, mất nhãn là CapCut đọc sai màu
    keys = {'color_range': '-color_range', 'color_space': '-colorspace', 'color_primaries': '-color_primaries',
            'color_transfer': '-color_trc'}
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=' + ','.join(keys), '-of', 'default=nw=1', path], text=True)
    pairs = dict(line.split('=', 1) for line in out.split())
    return [x for k, flag in keys.items() if pairs.get(k, 'unknown') != 'unknown' for x in (flag, pairs[k])]

def frames(path):
    c = cv2.VideoCapture(path)
    while True:
        ok, f = c.read()
        if not ok:
            return
        yield f

rois = [f[y0:y0+S, x0:x0+S].astype(np.float32) for c in a.clips for f in frames(c)]
hp = np.median(np.stack([r.mean(2) - cv2.medianBlur(r.astype(np.uint8), 41).mean(2) for r in rois[::3]]), 0)
rough = (hp > 12).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(rough)
if n < 2:
    raise SystemExit('Không thấy watermark ở vị trí này, kiểm tra lại --center')
rough = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
hole = cv2.dilate(rough, np.ones((7, 7), np.uint8))
ring = cv2.dilate(hole, np.ones((9, 9), np.uint8)) - hole
est = []
for r in rois[::2]:
    if r.mean(2)[ring > 0].std() > 14:
        continue
    bg = cv2.inpaint(r.astype(np.uint8), hole, 5, cv2.INPAINT_NS).astype(np.float32)
    est.append(((r - bg) / np.maximum(255 - bg, 20)).mean(2))
if not est:
    raise SystemExit('Không có khung nền phẳng để ước lượng alpha, thêm clip khác')
alpha = np.where(hole > 0, np.clip(np.median(np.stack(est), 0), 0, 0.9), 0).astype(np.float32)
alpha[alpha < 0.02] = 0
edge = cv2.morphologyEx(rough, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
soft = cv2.GaussianBlur(edge.astype(np.float32), (3, 3), 0.8)[..., None]

sheet = []
for src in a.clips:
    cap = cv2.VideoCapture(src)
    fps, w, h = cap.get(5), int(cap.get(3)), int(cap.get(4))
    cap.release()
    dst = os.path.join(a.out, os.path.basename(src))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}',
                            '-r', str(fps), '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264',
                            '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', *color_tags(src), '-c:a', 'copy', dst],
                           stdin=subprocess.PIPE)
    for i, f in enumerate(frames(src)):
        before = f[y0:y0+S, x0:x0+S].copy()
        r = before.astype(np.float32)
        b = np.clip((r - alpha[..., None] * 255) / (1 - alpha[..., None]), 0, 255).astype(np.uint8)
        ip = cv2.inpaint(b, edge, 3, cv2.INPAINT_TELEA)
        f[y0:y0+S, x0:x0+S] = (b * (1 - soft) + ip * soft).astype(np.uint8)
        enc.stdin.write(f.tobytes())
        if i == 12:
            sheet.append(np.vstack([before, f[y0:y0+S, x0:x0+S]]))
    enc.stdin.close()
    if enc.wait():
        raise SystemExit(f'ffmpeg lỗi với {src}')
if sheet:
    cv2.imwrite(os.path.join(a.out, 'kiem-watermark.png'),
                cv2.resize(np.hstack(sheet), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
print('xong, xem kiem-watermark.png (hàng trên: trước, hàng dưới: sau)')
