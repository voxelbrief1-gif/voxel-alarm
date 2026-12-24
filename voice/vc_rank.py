"""Turn the measured numbers into 'which lines to redo and why'. H = {metric: [p5, p10, p25, p50, p75, p90, p95]} of real men (voice_human.json)."""
import json, os, statistics as st
P = [5, 10, 25, 50, 75, 90, 95]
RULE = [("pitch_sd", "low", "flat pitch, no ups and downs", 1.3), ("pitch_sd", "high", "pitch jumps around too much (sing-song or a voice crack)", .8), ("loud_sd", "low", "same loudness on every word", .7),
        ("speed", "high", "too fast", 1), ("speed", "low", "too slow, dragging", 1), ("pause_share", "high", "too much silence inside the line", .8), ("pauses_10s", "high", "chopped into small pieces", .8),
        ("pause_var", "low", "all pauses the same length", 1), ("rhythm_var", "low", "syllables evenly spaced, like a machine", 1), ("rhythm_var", "high", "uneven, stumbling rhythm", .6)]
def human():
    return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice_human.json")))["pct"]
def weak(m, H=None):
    """(weakness, reasons). 0 = every number inside the range of 8 in 10 real lines"""
    H = H or human(); w, r = 0, []
    for k, side, why, f in RULE:
        v = m.get(k)
        if v is None or (k in ("pauses_10s", "pause_share", "pause_var", "rhythm_var") and m["dur"] < 3): continue   # too few syllables to say
        p5, p10, p25, p50, p75, p90, p95 = H[k]; sp = max((p90 - p10) / 2, 1e-6); d = (p10 - v) / sp if side == "low" else (v - p90) / sp
        if k == "pitch_sd" and side == "high": d -= 1   # our lines act more than audiobook readers do; only flag the extreme ones
        if d > 0: w += f * min(d, 2.5) + .15; r.append((f * d, why, v))
    r.sort(reverse=True); return round(w, 2), [(a[1], round(a[2], 2)) for a in r]
