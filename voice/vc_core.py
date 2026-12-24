"""Shared bits of the voice check: loading, equal treatment of every clip, pitch/pause/speed numbers, one open model.
Detector = Gustking wav2vec2 (Apache-2.0), the only one of 5 free judges that told real men from our voices (test Dec 24 2026)."""
import numpy as np, subprocess, os, io, soundfile as sf
SR = 16000
def load(p, a=None, b=None):
    c = ["ffmpeg", "-v", "error"] + (["-ss", str(a)] if a is not None else []) + (["-to", str(b)] if b is not None else []) + ["-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, check=True, capture_output=True).stdout, "f4").copy()
def frames_db(x, w=400, h=160):
    if len(x) < w: x = np.pad(x, (0, w - len(x)))
    n = 1 + (len(x) - w) // h; e = np.array([np.mean(x[i * h:i * h + w] ** 2) for i in range(n)]); return 10 * np.log10(e + 1e-10)
def tidy(x):
    """cut edges, equal loudness, same 64 kbit/s mp3 pass for every clip (so the tools can't just measure recording format)"""
    d = frames_db(x); ok = np.where(d > np.percentile(d, 95) - 35)[0]
    if len(ok): x = x[max(0, ok[0] * 160 - 800):ok[-1] * 160 + 1200]
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "64k", "-f", "mp3", "-"], input=x.astype("f4").tobytes(), capture_output=True, check=True).stdout
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "mp3", "-i", "-", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"], input=p, capture_output=True, check=True).stdout, "f4").copy()
    d = frames_db(x); v = d > np.percentile(d, 95) - 25; r = np.sqrt(np.mean([10 ** (q / 10) for q in d[v]])); x = x * (10 ** (-23 / 20) / max(r, 1e-6)); m = np.abs(x).max(); return x / m * .97 if m > .97 else x
def noisy(x, snr=30, seed=0):
    n = np.random.default_rng(seed).normal(size=len(x)); f = np.fft.rfft(n); f /= np.sqrt(np.arange(len(f)) + 20.); n = np.fft.irfft(f, len(x)); return (x + n * np.sqrt(np.mean(x ** 2) / np.mean(n ** 2)) * 10 ** (-snr / 20)).astype("f4")
def chunks(x, lo=5, hi=10):
    """split a long read at its pauses into 5-10 s pieces"""
    d = frames_db(x); q = d < np.percentile(d, 95) - 30; out = []; st = 0; cur = []; i = 0; cand = []
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i >= 15: cand.append((i + j) // 2 * 160)
            i = j
        else: i += 1
    cand.append(len(x))
    for k, c in enumerate(cand):
        nxt = cand[k + 1] if k + 1 < len(cand) else None
        if c - st >= lo * SR or nxt is None or nxt - st > hi * SR:
            if c - st >= 2.5 * SR: out.append((st / SR, c / SR))
            st = c
    return out
def acoustic(x):
    import parselmouth
    s = parselmouth.Sound(x.astype("f8"), SR); f = s.to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=380).selected_array["frequency"]; v = f[f > 0]; L = len(x) / SR; m = {"dur": L}
    if len(v) < 20: return m
    st = 12 * np.log2(f[f > 0] / np.median(v)); st = st[np.abs(st) < 14]; m["f0"] = float(np.median(v)); m["pitch_sd"] = float(st.std()); m["pitch_range"] = float(np.percentile(st, 95) - np.percentile(st, 5))
    g = np.where(f > 0, 12 * np.log2(np.maximum(f, 1) / np.median(v)), np.nan); dg = np.abs(np.diff(g)); dg = dg[~np.isnan(dg)]; m["pitch_jump"] = float(np.mean(dg[dg < 3])) * 100
    d = frames_db(x); top = np.percentile(d, 95); m["loud_sd"] = float(d[d > top - 25].std())
    q = d < top - 28; r = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if 12 <= j - i and i > 0 and j < len(q): r.append((j - i) / 100)
            i = j
        else: i += 1
    m["pauses_10s"] = len(r) / L * 10; m["pause_share"] = sum(r) / L; m["pause_var"] = float(np.std(r) / np.mean(r)) if len(r) > 2 else None
    w = np.convolve(d, np.hanning(9) / np.hanning(9).sum(), "same"); pk = [i for i in range(3, len(w) - 3) if w[i] == w[i - 3:i + 4].max() and w[i] > top - 18]; k = []
    for i in pk:
        if not k or (i - k[-1] >= 8 and w[k[-1]:i].min() < min(w[i], w[k[-1]]) - 2): k.append(i)
    iv = np.diff(k) / 100.; iv = iv[iv < .45]; m["speed"] = len(k) / max(.5, L - sum(r)); m["rhythm_var"] = float(iv.std() / iv.mean()) if len(iv) > 3 else None
    h = s.to_harmonicity(time_step=.01).values; h = h[h > -100]; m["hnr"] = float(h.mean()) if len(h) else None
    return m
MODEL, REV = "Gustking/wav2vec2-large-xlsr-deepfake-audio-classification", "f7050b58"  # tested version
_D = None
def detector(x):
    """0-1, high = no trace of a computer voice heard. Mean of 3 listens: clean, with 40 dB and with 30 dB room noise (so a quiet studio is not punished)"""
    global _D
    import torch
    if _D is None:
        from transformers import AutoFeatureExtractor, AutoModelForAudioClassification as A
        from huggingface_hub import model_info
        sha = model_info(MODEL).sha
        if not sha.startswith(REV): print("WARN model changed since the test:", sha[:8], "- run vb-voice-calib again before trusting the mark")
        _D = (AutoFeatureExtractor.from_pretrained(MODEL, revision=sha), A.from_pretrained(MODEL, revision=sha, use_safetensors=True).eval())
    fe, m = _D; ri = next(int(k) for k, v in m.config.id2label.items() if "real" in v.lower())
    with torch.no_grad(): return float(np.mean([float(torch.softmax(m(**fe(y[:8 * SR], sampling_rate=SR, return_tensors="pt")).logits, -1)[0, ri]) for y in (x, noisy(x, 40), noisy(x, 30))]))
