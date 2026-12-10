#!/usr/bin/env python3
"""Dò nhịp bài nhạc và gợi ý các điểm "nhạc bung" để đặt drop_time.

Dùng: beats.py <nhạc> <beats.json>
"""
import json, sys
import librosa, numpy as np

y, sr = librosa.load(sys.argv[1], sr=22050)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units='time', trim=False)
S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512))
f = librosa.fft_frequencies(sr=sr)
t = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=512)
low, full = S[f < 150].sum(0), S.sum(0)
L = np.array([low[(t >= b - 0.03) & (t < b + 0.12)].mean() for b in beats]); L = np.nan_to_num(L / np.nanmax(L))
F = np.array([full[(t >= b) & (t < b + 0.6)].mean() for b in beats]); F = np.nan_to_num(F / np.nanmax(F))
jumps = sorted(((F[i:i+8].mean() - F[i-8:i].mean() + L[i:i+8].mean() - L[i-8:i].mean(), i)
                for i in range(8, len(beats) - 24)), reverse=True)
json.dump([float(b) for b in beats], open(sys.argv[2], 'w'))
pulse = float(np.median(np.diff(beats)))
print(f'pulse {pulse:.3f}s -> step nên là {2 if pulse < 0.5 else 1} (một nhịp dựng khoảng 0,6-0,8s)')
shown = []
for score, i in jumps:
    k = max(range(i, i + 3), key=lambda n: L[n])  # kick mạnh nhất ngay tại chỗ nhảy năng lượng
    if all(abs(beats[k] - beats[s]) > 5 for s in shown):
        shown.append(k)
        print(f'gợi ý drop_time {beats[k]:.2f}  (điểm {score:.2f})')
    if len(shown) == 4:
        break
