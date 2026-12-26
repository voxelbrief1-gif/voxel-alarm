"""Paragraph takes -> one read. assemble.py DIR(reads: L__pNN_K.wav/.json) OUT_BASE GAP 'p03:1,p07:0' TARGET_WPS   (public log: ids and numbers only)"""
import sys, glob, json, wave, re, numpy as np
D, OUT, GAP, PICK, WPS = sys.argv[1], sys.argv[2], float(sys.argv[3]), dict(x.split(':') for x in sys.argv[4].split(',') if ':' in x), float(sys.argv[5])
def rd(p): w = wave.open(p); sr = w.getframerate(); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32), sr
ids = sorted({re.search(r'([psr]\d\d)_\d', f)[1] for f in glob.glob(D + '/*.wav')}); X, WO, T, sr0 = [], [], 0.0, None
for i in ids:
    C = []
    for f in sorted(glob.glob(f'{D}/*{i}_*.wav')):
        j = json.load(open(f[:-4] + '.json')); x, sr = rd(f); sr0 = sr0 or sr; e = np.sqrt(np.convolve(x ** 2, np.ones(sr // 50) / (sr // 50), 'same')); q = np.flatnonzero(e > 350); a, b = max(0, q[0] - int(.04 * sr)), min(len(x), q[-1] + int(.10 * sr)); y = x[a:b]; n = len(j['words']); d = len(y) / sr; z = np.flatnonzero(np.diff(np.r_[0, (e[a:b] < 350).astype(int), 0])); mp = max([(v - u) / sr for u, v in zip(z[::2], z[1::2])] or [0]); m = j.get('match', 0); C.append((m - .12 * abs(n / d - WPS) - .05 * max(0, mp - .9), f, y, a / sr, j, m, n / d, d, mp, np.sqrt(np.mean(y ** 2))))
    k = int(PICK[i]) if i in PICK else int(np.argmax([c[0] for c in C])); s, f, y, a, j, m, wps, d, mp, rms = C[k]
    print(i, 'take', k, '|', '  '.join(f'match {c[5]:.2f} wps {c[6]:.2f} s {c[7]:.1f} pause {c[8]:.1f}' + ('*' if n == k else '') for n, c in enumerate(C)), flush=True)
    y = y * min(1.8, max(.55, (3000 / rms) ** float(sys.argv[6] if len(sys.argv) > 6 else 1))); X += [np.clip(y, -32000, 32000), np.zeros(int(GAP * sr0), np.float32)]; WO += [[w, round(u - a + T, 3), round(v - a + T, 3)] for w, u, v in j['words']]; T += len(y) / sr0 + int(GAP * sr0) / sr0
w = wave.open(OUT + '.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr0); w.writeframes(np.concatenate(X).astype(np.int16).tobytes()); w.close(); json.dump({'words': WO}, open(OUT + '.json', 'w')); print('READ', len(ids), 'paragraphs', round(T, 1), 's', len(WO), 'words')
