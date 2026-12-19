#!/usr/bin/env python3
"""Dựng draft CapCut reel thời trang "gu 01" từ một file config JSON.

Dùng: build.py <config.json> [--drafts-dir <thư mục draft CapCut>]
Project cùng tên phải đang đóng trong CapCut trước khi chạy.
"""
import argparse, copy, glob, json, os, shutil, subprocess, time, uuid
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS, W, H = 24, 1080, 1920
MARKER = 'made_by_video_gu_01.txt'
FONT_DIR = '/System/Library/Fonts/Supplemental/'
BODY, SERIF, SCRIPT = FONT_DIR + 'Georgia.ttf', FONT_DIR + 'Baskerville.ttc', FONT_DIR + 'SnellRoundhand.ttc'
TITLE_FONT, HOOK_SUB_FONT = FONT_DIR + 'STIXTwoText-Italic.ttf', FONT_DIR + 'STIXTwoMath.otf'
BORDER_RGB, BORDER_HEX, BORDER_W = [0.34117648, 0.19215687, 0.19215687], '#573131', 0.055
WHITE, CREAM, INK = [1, 1, 1], [1.0, 0.91, 0.82], [0.36, 0.07, 0.14]
LIGHT_BLUR = '4385631'
GRADE = 'eq=contrast=1.06:saturation=1.10:gamma=0.98,colorbalance=rm=0.025:bm=-0.025:rh=0.01:bh=-0.01'
ENC = ['-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-r', str(FPS), '-an']
uid = lambda: str(uuid.uuid4()).upper()
ex = os.path.expanduser

ap = argparse.ArgumentParser()
ap.add_argument('config')
ap.add_argument('--drafts-dir', default=ex('~/Movies/CapCut/User Data/Projects/com.lveditor.draft'))
args = ap.parse_args()
C = json.load(open(args.config))
if not C.get('grade', True):                            # clip đã chỉnh màu sẵn, giữ nguyên
    GRADE = 'null'
BASE_DIR = os.path.dirname(os.path.abspath(args.config))
path = lambda p: os.path.normpath(os.path.join(BASE_DIR, ex(p)))
ROOT, NAME = args.drafts_dir, C['name']
BASE, DST = f"{ROOT}/{C['template_draft']}", f'{ROOT}/{NAME}'
OUT = path(C['assets_dir']); os.makedirs(OUT, exist_ok=True)
SPEED = C.get('speed', 0.75)
if os.path.exists(DST) and not os.path.exists(f'{DST}/{MARKER}'):
    raise SystemExit(f'Draft "{NAME}" đã tồn tại và không do skill tạo, đổi "name" trong config')

def probe(p):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', p]))

def ffmpeg(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

# ---------- hệ màu ----------
# Clip Flow/Gemini ghi BT.601, còn CapCut đọc file 1080x1920 theo BT.709: phải đổi ma trận và gắn nhãn,
# nếu không màu áo trong draft lệch so với clip gốc. Clip không có nhãn được coi là BT.709.
TAG709 = 'setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709'
def matrix(p):
    v = next(x for x in probe(p)['streams'] if x['codec_type'] == 'video')
    return 'bt601' if v.get('color_space') in ('smpte170m', 'bt470bg') else 'bt709'
def recolor(src, dst):
    # dùng colormatrix: scale bỏ qua in/out_color_matrix khi đầu vào và đầu ra đều là YUV
    conv = '' if src == dst else f'format=yuv420p,colormatrix=src={src}:dst={dst},'
    return conv + 'format=yuv420p'

# ---------- lưới nhịp ----------
M = C['music']
BEATS = json.load(open(path(M['beats'])))
STEP = M.get('step', 2)
DROP = C['drop_beat']
drop_i = int(np.argmin(np.abs(np.array(BEATS) - M['drop_time'])))
FIRST = drop_i - DROP * STEP
assert FIRST >= 0, 'drop_time quá gần đầu bài'
MUSIC_START = BEATS[FIRST]

def T(beat):
    i = int(beat); t = BEATS[FIRST + STEP * i]
    if beat != i:
        t += (beat - i) * (BEATS[FIRST + STEP * (i + 1)] - t)
    return int(round(round((t - MUSIC_START) * FPS) * 1e6 / FPS))

SHOTS, END = C['shots'], C['end_card']
END_FROM, END_TO = END['beats']
assert SHOTS[0]['beats'][0] == 0 and SHOTS[-1]['beats'][1] == END_FROM, 'các cảnh phải nối liền từ nhịp 0 tới khung kết'
assert all(a['beats'][1] == b['beats'][0] for a, b in zip(SHOTS, SHOTS[1:])), 'cảnh bị hở hoặc chồng'
TOTAL = T(END_TO)

# ---------- clip ----------
clips = {k: path(v) for k, v in C['clips'].items()}
cuts = {}
def scene_cuts(p):
    if p not in cuts:
        r = subprocess.run(['ffmpeg', '-i', p, '-vf', "select='gt(scene,0.2)',showinfo", '-an', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        cuts[p] = [float(x.split('pts_time:')[1].split()[0]) for x in r.splitlines() if 'pts_time:' in x]
    return cuts[p]

def source_span(clip, start, out_us):
    p = clips[clip]; need = out_us / 1e6 * SPEED; end = start + need
    length = float(probe(p)['format']['duration'])
    assert end <= length + 0.05, f'{clip}: cần {start:.2f}-{end:.2f}s nhưng clip chỉ dài {length:.2f}s'
    bad = [c for c in scene_cuts(p) if start + 0.05 < c < end - 0.1]
    assert not bad, f'{clip}: đoạn {start:.2f}-{end:.2f}s lẹm qua điểm cắt {bad}, đổi "in"'
    return end

SLOW = (f'setpts=(PTS-STARTPTS)/{SPEED},'
        f'minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff')

def render_shots():
    jobs, files = [], []
    for i, s in enumerate(SHOTS):
        d = T(s['beats'][1]) - T(s['beats'][0]); end = source_span(s['clip'], s['in'], d)
        out = f'{OUT}/shot{i:02d}.mp4'
        vf = (f"trim={s['in']}:{end + 0.05},setpts=PTS-STARTPTS,{GRADE},{SLOW},"
              f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5,tpad=stop_mode=clone:stop_duration=0.6,'
              f"{recolor(matrix(clips[s['clip']]), 'bt709')},{TAG709}")
        jobs.append(subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', clips[s['clip']], '-vf', vf, *ENC, out]))
        files.append(out)
    for j in jobs:
        assert j.wait() == 0, 'ffmpeg lỗi khi làm chậm cảnh'
    return files

def end_layout():
    """Vị trí các khung vòm: 2 màu đặt cạnh nhau, 4 màu xếp lưới 2x2. Trả về [(x, y, PW, PH)] và vị trí nhãn."""
    n = len(END['sides'])
    if n == 2:
        PW, PH, PY = 468, 990, 318
        return [(54, PY, PW, PH), (W - 54 - PW, PY, PW, PH)], [(-0.47, -0.432)] * 2, 1
    if n == 3:
        PW, PH, PY, GAP = 300, 800, 360, 28
        X0 = (W - (PW * 3 + GAP * 2)) // 2
        boxes = [(X0 + k * (PW + GAP), PY, PW, PH) for k in range(3)]
        labels = [(round((x + PW / 2 - W / 2) / (W / 2), 3), round((H / 2 - (PY + PH + 38)) / (H / 2), 3)) for x, _, _, _ in boxes]
        return boxes, labels, 0
    assert n == 4, 'khung kết chỉ hỗ trợ 2, 3 hoặc 4 màu'
    PW, PH, X, Y = 420, 480, (80, W - 80 - 420), (300, 880)
    boxes = [(x, y, PW, PH) for y in Y for x in X]
    labels = [(round((x + PW / 2 - W / 2) / (W / 2), 3), round((H / 2 - (y + PH + 38)) / (H / 2), 3)) for x, y, _, _ in boxes]
    return boxes, labels, 0

def render_end_card():
    boxes, _, _ = end_layout(); n = len(boxes)
    dur_us = T(END_TO) - T(END_FROM); dur = dur_us / 1e6 + 0.3
    PW, PH = boxes[0][2], boxes[0][3]
    mask = Image.new('L', (PW * 3, PH * 3), 0); d = ImageDraw.Draw(mask)
    d.ellipse((0, 0, PW * 3 - 1, PW * 3 - 1), fill=255); d.rectangle((0, PW * 3 // 2, PW * 3 - 1, PH * 3 - 1), fill=255)
    mask.resize((PW, PH), Image.LANCZOS).save(f'{OUT}/arch.png')
    if n == 2: crop = f'crop=908:{H}:86:0'
    elif n == 3: crop = f'crop={PW * H // PH}:{H}:{(W - PW * H // PH) // 2}:0'
    else: crop = f'crop={W}:{round(W * PH / PW)}:0:60'
    inputs, parts = [], []
    for k, side in enumerate(END['sides']):
        end = source_span(side['clip'], side['in'], dur_us)
        inputs += ['-i', clips[side['clip']]]
        parts.append(f"[{k}:v]trim={side['in']}:{end + 0.05},setpts=PTS-STARTPTS,{GRADE},{SLOW},"
                     f"tpad=stop_mode=clone:stop_duration=1,{recolor(matrix(clips[side['clip']]), 'bt601')},"
                     f'setparams=colorspace=smpte170m,scale={W}:{H}:flags=lanczos,{crop},'
                     f'scale={PW}:{PH}:flags=lanczos,format=rgba[v{k}];[v{k}][m{k}]alphamerge[p{k}]')
    ms = ''.join(f'[m{k}]' for k in range(n))
    chain = '[bg]'
    for k, (x, y, _, _) in enumerate(boxes):
        last = k == n - 1
        chain += f'[p{k}]overlay={x}:{y}' + (f",format=yuv420p,{recolor('bt601', 'bt709')},{TAG709}" if last else f'[o{k}];[o{k}]')
    fc = (f'color=c=0xF6F0EA:s={W}x{H}:r={FPS}:d={dur}[bg];[{n}:v]format=gray,split={n}{ms};' + ';'.join(parts) + ';' + chain)
    out = f'{OUT}/end-card.mp4'
    ffmpeg(*inputs, '-loop', '1', '-r', str(FPS), '-i', f'{OUT}/arch.png', '-filter_complex', fc, '-t', f'{dur}', *ENC, out)
    return out

def render_stack_card():
    """Khung kết "stack": hai tấm ảnh in viền trắng, nghiêng, trượt vào lần lượt trên nền mờ."""
    dur_us = T(END_TO) - T(END_FROM); frames = round(dur_us * FPS / 1e6) + int(FPS * 0.6)
    vids = []
    for n, side in enumerate(END['sides']):
        end = source_span(side['clip'], side['in'], dur_us)
        tmp = f'{OUT}/side{n}.mp4'
        ffmpeg('-i', clips[side['clip']], '-vf',
               f"trim={side['in']}:{end + 0.05},setpts=PTS-STARTPTS,{GRADE},{SLOW},scale={W}:{H}:flags=lanczos,"
               f"{recolor(matrix(clips[side['clip']]), 'bt601')}",
               *ENC, tmp)
        vids.append(cv2.VideoCapture(tmp))
    last = [None, None]
    def grab(n):
        ok, f = vids[n].read()
        if ok:
            last[n] = Image.fromarray(f[:, :, ::-1])
        return last[n]

    font = ImageFont.truetype(SCRIPT, 58)
    # (góc nghiêng, vị trí đích, hướng trượt vào, trễ giây)
    LAYOUT = [(6, (45, 295), (-260, 90), 0.15), (-5, (480, 760), (300, 120), 0.75)]
    def card(photo, label, angle):
        k = Image.new('RGBA', (600, 920), (255, 255, 255, 255))
        k.paste(photo.crop((125, 230, 955, 1423)).resize((552, 794), Image.LANCZOS), (24, 24))
        ImageDraw.Draw(k).text((300, 868), label, font=font, fill=(92, 18, 36), anchor='mm')
        return k.resize((516, 791), Image.LANCZOS).rotate(angle, expand=True, resample=Image.BICUBIC)

    out = f'{OUT}/end-card.mp4'
    pipe = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                             '-r', str(FPS), '-i', '-', '-vf', f'scale=out_color_matrix=bt709,format=yuv420p,{TAG709}', *ENC, out],
                            stdin=subprocess.PIPE)
    bg = None
    for i in range(frames):
        photos = [grab(0), grab(1)]
        if bg is None:
            bg = photos[0].convert('RGBA').filter(ImageFilter.GaussianBlur(28))
            bg.alpha_composite(Image.new('RGBA', (W, H), (246, 240, 234, 165)))
        c = bg.copy()
        for n, (angle, pos, off, delay) in enumerate(LAYOUT):
            t = min(1.0, max(0.0, (i / FPS - delay) / 0.55))
            if t <= 0:
                continue
            ease = 1 - (1 - t) ** 3
            k = card(photos[n], END['sides'][n]['label'], angle)
            x, y = round(pos[0] + off[0] * (1 - ease)), round(pos[1] + off[1] * (1 - ease))
            shade = Image.new('RGBA', k.size, (40, 20, 25, 0))
            shade.putalpha(k.getchannel('A').point(lambda v: int(v * 0.35 * ease)))
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); layer.paste(shade, (x + 8, y + 20))
            c.alpha_composite(layer.filter(ImageFilter.GaussianBlur(18)))
            k.putalpha(k.getchannel('A').point(lambda v: int(v * ease)))
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); layer.paste(k, (x, y))
            c.alpha_composite(layer)
        pipe.stdin.write(c.convert('RGB').tobytes())
    pipe.stdin.close()
    assert pipe.wait() == 0, 'ffmpeg lỗi khi dựng khung kết'
    return out

def render_overlays():
    y = np.arange(H)
    a = np.clip((y - 1000) / (H - 1000), 0, 1) ** 1.1 * 215 + np.clip((300 - y) / 300, 0, 1) * 55
    a = a * C.get('scrim', 1.0)
    im = np.zeros((H, W, 4), np.uint8); im[..., :3] = (20, 12, 14); im[..., 3] = a[:, None]
    Image.fromarray(im).save(f'{OUT}/scrim.png')
    Image.new('RGBA', (W, H), (255, 250, 246, 255)).save(f'{OUT}/flash.png')
    src = np.array(Image.open(path(C['logo'])).convert('RGBA')).astype(np.float32)
    dark = np.clip((200 - src[..., :3].mean(2)) / 170, 0, 1) * (src[..., 3] / 255)
    mx, my = src.shape[1] // 20, src.shape[0] // 20          # bỏ viền thẻ logo
    mask = Image.fromarray((dark[my:-my, mx:-mx] * 255).astype(np.uint8))
    mask = mask.crop(mask.point(lambda v: 255 if v > 60 else 0).getbbox())

    def place(width, cx, top, color, shadow):
        mm = mask.resize((width, round(mask.height * width / mask.width)), Image.LANCZOS)
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); x = cx - width // 2
        if shadow:
            s = Image.new('L', (W, H), 0); s.paste(mm, (x, top + 2))
            s = s.filter(ImageFilter.GaussianBlur(7)).point(lambda v: min(255, int(v * 1.5)))
            sh = Image.new('RGBA', (W, H), (30, 20, 20, 0)); sh.putalpha(s.point(lambda v: int(v * 0.6)))
            c = Image.alpha_composite(c, sh)
        ink = Image.new('RGBA', mm.size, color + (255,)); ink.putalpha(mm); c.alpha_composite(ink, (x, top))
        return c

    place(190, W - 155, 150, (255, 255, 255), True).save(f'{OUT}/logo-corner.png')
    place(198, W // 2, 72, (36, 24, 26), False).save(f'{OUT}/logo-end.png')

shot_files = render_shots()
STACK = END.get('style', 'arch') == 'stack'
end_file = render_stack_card() if STACK else render_end_card()
render_overlays()
music = f'{OUT}/music.m4a'
ffmpeg('-i', path(M['file']), '-vn', '-c:a', 'aac', '-b:a', '192k', music)

# ---------- draft ----------
J = json.load(open(f'{BASE}/draft_info.json'))
old = J['materials']
index = {m['id']: (k, m) for k, v in old.items() if isinstance(v, list) for m in v if isinstance(m, dict) and 'id' in m}
vt = [t for t in J['tracks'] if t['type'] == 'video']
tt = [t for t in J['tracks'] if t['type'] == 'text']
at = [t for t in J['tracks'] if t['type'] == 'audio']
assert len(vt) >= 2 and tt and at, 'template_draft cần 2 track video (chính + ảnh phủ), 1 track chữ, 1 track nhạc'
main, over, ttrack, atrack = vt[0], vt[1], tt[0], at[0]
seg0, oseg0, tseg0, aseg0 = main['segments'][0], over['segments'][0], ttrack['segments'][0], atrack['segments'][0]
mats = {k: ([] if isinstance(v, list) else v) for k, v in old.items()}
# "transitions": mỗi chỗ cắt một mục {"id", "duration"} hoặc null. Bỏ trống thì mờ sáng từ drop.
TRANS = C.get('transitions') or [{'id': LIGHT_BLUR, 'duration': 0.5} if sh['beats'][1] > DROP else None for sh in SHOTS]
assert len(TRANS) == len(SHOTS), '"transitions" cần đúng một mục cho mỗi chỗ cắt (bằng số cảnh)'
library = {}
for p in glob.glob(f'{ROOT}/*/draft_info.json'):
    for t in json.load(open(p))['materials'].get('transitions', []):
        if os.path.exists(t['path']):
            library[t['effect_id']] = t
for eid in sorted({x['id'] for x in TRANS if x} - set(library)):
    print(f'CẢNH BÁO: máy chưa có hiệu ứng chuyển cảnh {eid}, thêm tay một lần trong CapCut rồi chạy lại')

def refs_for(seg):
    out = []
    for ref in seg['extra_material_refs']:
        kind, m = index[ref]
        if kind in ('transitions', 'audio_fades', 'material_animations'):
            continue
        m = copy.deepcopy(m); m['id'] = uid()
        if kind == 'speeds':
            m['speed'] = 1.0
        mats[kind].append(m); out.append(m['id'])
    return out

def KF(prop, points):
    return {'id': uid(), 'material_id': '', 'property_type': prop, 'keyframe_list': [
        {'id': uid(), 'curveType': 'Line', 'time_offset': int(t), 'left_control': {'x': 0.0, 'y': 0.0},
         'right_control': {'x': 0.0, 'y': 0.0}, 'values': [float(v)], 'string_value': '', 'graphID': ''}
        for t, v in points]}

def zoom_kf(points):
    return [KF('KFTypeScaleX', points), KF('KFTypeScaleY', points)]

def clip(s=1.0, x=0.0, y=0.0):
    return {'scale': {'x': s, 'y': s}, 'rotation': 0.0, 'transform': {'x': x, 'y': y},
            'flip': {'vertical': False, 'horizontal': False}, 'alpha': 1.0}

cache = {}
def media(p, photo):
    if p not in cache:
        m = copy.deepcopy(index[(oseg0 if photo else seg0)['material_id']][1])
        st = probe(p)['streams'][0]
        m.update(id=uid(), path=p, material_name=os.path.basename(p), width=st['width'], height=st['height'],
                 unique_id=uuid.uuid4().hex, has_audio=False, type='photo' if photo else 'video')
        if not photo:
            m['duration'] = int(float(st['duration']) * 1e6)
        m['crop'] = dict(zip(['upper_left_x', 'upper_left_y', 'upper_right_x', 'upper_right_y', 'lower_left_x',
                              'lower_left_y', 'lower_right_x', 'lower_right_y'],
                             [0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 1.0, 1.0]))
        mats['videos'].append(m); cache[p] = m['id']
    return cache[p]

def vseg(tmpl, p, start, dur, photo=False, c=None, kf=None):
    s = copy.deepcopy(tmpl)
    s.update(id=uid(), material_id=media(p, photo), extra_material_refs=refs_for(tmpl), speed=1.0, volume=0.0,
             last_nonzero_volume=1.0, source_timerange={'start': 0, 'duration': dur},
             target_timerange={'start': start, 'duration': dur}, clip=c or clip(), keyframe_refs=[],
             common_keyframes=kf or [])
    s['uniform_scale'] = {'on': True, 'value': 1.0}
    return s

vsegs = []
for i, (s, f) in enumerate(zip(SHOTS, shot_files)):
    b0, b1 = s['beats']; d = T(b1) - T(b0)
    z0, z1 = s.get('zoom', [1.0, 1.06])
    pts = [(0, z0), (d, z1)]
    if b0 == DROP:                                   # một cú punch duy nhất lúc nhạc bung
        pts = [(0, z0 * 1.12), (400000, z0 * 1.015), (d, z1)]
    seg = vseg(seg0, f, T(b0), d, c=clip(z0, 0.0, s.get('y', 0.0)), kf=zoom_kf(pts))
    x = TRANS[i]
    if x and x['id'] in library:                     # hiệu ứng gắn vào cảnh đứng trước chỗ cắt
        t = copy.deepcopy(library[x['id']]); t.update(id=uid(), duration=int(x['duration'] * 1e6), is_overlap=True)
        mats['transitions'].append(t); seg['extra_material_refs'].append(t['id'])
    vsegs.append(seg)
vsegs.append(vseg(seg0, end_file, T(END_FROM), TOTAL - T(END_FROM)))

def otrack(segs, render):
    t = copy.deepcopy(over); t.update(id=uid(), segments=segs)
    for s in segs:
        s['render_index'] = s['track_render_index'] = render
    return t

overlays = [
    otrack([vseg(oseg0, f'{OUT}/scrim.png', 0, T(END_FROM), photo=True)], 1),
    otrack([vseg(oseg0, f'{OUT}/logo-corner.png', 0, T(END_FROM), photo=True),
            vseg(oseg0, f'{OUT}/logo-end.png', T(END_FROM), TOTAL - T(END_FROM), photo=True)], 2),
    otrack([vseg(oseg0, f'{OUT}/flash.png', T(DROP), 250000, photo=True,
                 kf=[KF('KFTypeAlpha', [(0, 0.85), (250000, 0.0)])])], 3),
]

def text(content, font, size, y, start, end, color=WHITE, x=0.0, pill=False, fade=True, spacing=0.0, plain=False):
    m = copy.deepcopy(index[tseg0['material_id']][1])
    flat = pill or plain
    style = {'range': [0, len(content)], 'size': size, 'bold': False, 'italic': False, 'underline': False,
             'font': {'path': font, 'id': ''},
             'fill': {'alpha': 1.0, 'content': {'render_type': 'solid', 'solid': {'alpha': 1.0, 'color': color}}}}
    if not flat:
        style['strokes'] = [{'width': BORDER_W, 'mode': 0,
                             'content': {'render_type': 'solid', 'solid': {'color': BORDER_RGB}}}]
        style['shadows'] = [{'alpha': 0.55, 'angle': -45.0, 'distance': 4.0, 'smoothing': 0.6,
                             'content': {'render_type': 'solid', 'solid': {'color': [0.08, 0.04, 0.05]}}}]
    m.update(id=uid(), content=json.dumps({'text': content, 'styles': [style]}, ensure_ascii=False), font_path=font,
             font_size=size, alignment=1, letter_spacing=spacing, line_spacing=0.02, has_shadow=not flat,
             shadow_color='#14090c', shadow_alpha=0.55, shadow_smoothing=0.6, shadow_distance=4.0,
             shadow_angle=-45.0, border_width=BORDER_W if not flat else 0.0,
             border_color=BORDER_HEX if not flat else '', border_alpha=1.0, border_mode=0, line_max_width=0.9)
    if pill:
        m.update(background_style=1, background_color='#5C1224', background_alpha=1.0, background_round_radius=1.0,
                 background_width=0.22, background_height=0.26, check_flag=m.get('check_flag', 7) | 16)
    mats['texts'].append(m)
    s = copy.deepcopy(tseg0)
    kf = [KF('KFTypeAlpha', [(0, 0.0), (300000, 1.0)]), *zoom_kf([(0, 1.06), (375000, 1.0)])] if fade else []
    s.update(id=uid(), material_id=m['id'], extra_material_refs=refs_for(tseg0),
             target_timerange={'start': T(start), 'duration': T(end) - T(start)}, clip=clip(1.0, x, y),
             common_keyframes=kf, keyframe_refs=[])
    return s

hook = C['hook']
ty_top, ty_sub = C.get('text_y', [-0.45, -0.57])
ty_hook = C.get('hook_y', ty_top + 0.02 if 'text_y' not in C else ty_top)
top = [text(hook['title'], TITLE_FONT, hook.get('size', 14), ty_hook, 0, DROP, fade=False, spacing=0.04)]
sub = [text(hook['sub'], HOOK_SUB_FONT, 12, ty_sub, 0, DROP, color=CREAM, fade=False)]
for s in SHOTS:
    if s.get('title'):
        tsize = s.get('title_size', 18 if len(s['title']) > 15 else 20)
        top.append(text(s['title'], TITLE_FONT, tsize, ty_top, *s['beats']))
    if s.get('sub'):
        sub.append(text(s['sub'], BODY, 9, ty_sub, *s['beats'], color=CREAM))
top.append(text(END['cta'], BODY, 11, -0.742 if STACK else -0.575, END_FROM, END_TO, color=WHITE, pill=True))
sub.append(text(END['cta_sub'], BODY, 9, -0.892 if STACK else -0.735, END_FROM + 1, END_TO, color=INK, plain=True))
_, LBL, _ = end_layout() if not STACK else (None, [], 0)
if len(LBL) == 2:
    LBL = [(-0.47, -0.432), (0.47, -0.432)]
labels = [[text(side['label'], BODY, 9, ly, END_FROM + 0.5, END_TO, color=INK, x=lx, plain=True)]
          for side, (lx, ly) in zip(END['sides'], LBL)]
if STACK:                                            # tên màu đã nằm trên tấm ảnh
    labels = []

def ttr(segs, render):
    t = copy.deepcopy(ttrack); t.update(id=uid(), segments=segs)
    for s in segs:
        s['render_index'] = 15000 + render; s['track_render_index'] = render
    return t

am = copy.deepcopy(index[aseg0['material_id']][1])
am.update(id=uid(), path=music, name=os.path.basename(music), duration=int(float(probe(music)['format']['duration']) * 1e6),
          music_id=uid().lower(), local_material_id=uid().lower())
mats['audios'].append(am)
fade = {'id': uid(), 'type': 'audio_fade', 'fade_in_duration': 0, 'fade_out_duration': 900000, 'fade_type': 0}
mats.setdefault('audio_fades', []).append(fade)
a = copy.deepcopy(aseg0)
a.update(id=uid(), material_id=am['id'], extra_material_refs=refs_for(aseg0) + [fade['id']], speed=1.0, volume=1.0,
         source_timerange={'start': int(MUSIC_START * 1e6), 'duration': TOTAL},
         target_timerange={'start': 0, 'duration': TOTAL}, common_keyframes=[], keyframe_refs=[])
mt = copy.deepcopy(main); mt.update(id=uid(), segments=vsegs)
audio = copy.deepcopy(atrack); audio.update(id=uid(), segments=[a])
tl_id, draft_id = uid(), uid()
J.update(id=tl_id, materials=mats, duration=TOTAL, name='', fps=float(FPS),
         tracks=[mt, *overlays, ttr(top, 1), ttr(sub, 2), *[ttr(l, 3 + i) for i, l in enumerate(labels)], audio])
J['canvas_config'] = dict(J['canvas_config'], width=W, height=H, ratio='9:16')
J['keyframes'] = {k: [] for k in J.get('keyframes', {})}
data = json.dumps(J, ensure_ascii=False, separators=(',', ':'))

if os.path.exists(DST):
    shutil.rmtree(DST)                               # chỉ draft có MARKER mới tới được đây
shutil.copytree(BASE, DST)
open(f'{DST}/{MARKER}', 'w').write(os.path.abspath(args.config))
old_tl = json.load(open(f'{DST}/Timelines/project.json'))['main_timeline_id']
os.rename(f'{DST}/Timelines/{old_tl}', f'{DST}/Timelines/{tl_id}')
for rel in ['Timelines/project.json', 'Timelines/project.json.bak', 'timeline_layout.json']:
    p = f'{DST}/{rel}'
    if os.path.exists(p):
        s = open(p).read().replace(old_tl, tl_id); open(p, 'w').write(s)
for d in [DST, f'{DST}/Timelines/{tl_id}']:
    for f in ['draft_info.json', 'draft_info.json.bak', 'template-2.tmp']:
        open(f'{d}/{f}', 'w').write(data)
open(f'{DST}/draft_content.json', 'w').write(data)
cover = f'{DST}/draft_cover.jpg'
ffmpeg('-ss', '0.5', '-i', shot_files[0], '-frames:v', '1', '-vf', 'scale=720:-1', cover)
shutil.copy(cover, f'{DST}/Timelines/{tl_id}/draft_cover.jpg')
now = int(time.time() * 1e6)
meta = json.load(open(f'{DST}/draft_meta_info.json'))
meta.update(draft_id=draft_id, draft_name=NAME, draft_fold_path=DST, tm_duration=TOTAL,
            tm_draft_create=now, tm_draft_modified=now)
for g in meta.get('draft_materials', []):
    g['value'] = []
json.dump(meta, open(f'{DST}/draft_meta_info.json', 'w'), ensure_ascii=False)
rp = f'{ROOT}/root_meta_info.json'
shutil.copy2(rp, f'{OUT}/root_meta_info.backup.json')
r = json.load(open(rp))
entry = copy.deepcopy(next(x for x in r['all_draft_store'] if x['draft_name'] == C['template_draft']))
entry.update(draft_id=draft_id, draft_name=NAME, draft_fold_path=DST, draft_json_file=f'{DST}/draft_info.json',
             draft_cover=cover, tm_duration=TOTAL, tm_draft_create=now, tm_draft_modified=now)
r['all_draft_store'] = [entry] + [x for x in r['all_draft_store'] if x['draft_name'] != NAME]
json.dump(r, open(rp, 'w'), ensure_ascii=False)

# ---------- bảng soát khung hình ----------
tiles = []
for s, f in zip(SHOTS, shot_files):
    ffmpeg('-ss', f"{(T(s['beats'][1]) - T(s['beats'][0])) / 2e6:.3f}", '-i', f, '-frames:v', '1', f'{OUT}/mid.png')
    im = Image.open(f'{OUT}/mid.png').convert('RGB')
    z = s.get('zoom', [1.0, 1.06])[0]
    big = im.resize((int(W * z), int(H * z)))
    c = Image.new('RGB', (W, H)); c.paste(big, ((W - big.width) // 2, int((H - big.height) / 2 - s.get('y', 0.0) * H / 2)))
    tiles.append(c.resize((270, 480)))
ffmpeg('-ss', '2', '-i', end_file, '-frames:v', '1', f'{OUT}/mid.png')
tiles.append(Image.open(f'{OUT}/mid.png').convert('RGB').resize((270, 480)))
sheet = Image.new('RGB', (270 * len(tiles), 480))
for i, t in enumerate(tiles):
    sheet.paste(t, (270 * i, 0))
sheet.save(f'{OUT}/kiem-khung.jpg'); os.remove(f'{OUT}/mid.png')
print(f'xong: draft "{NAME}" dài {TOTAL / 1e6:.2f}s, nhạc từ {MUSIC_START:.2f}s')
print(f'soát khung hình: {OUT}/kiem-khung.jpg')
