"""Build the SFX library with librosa: sort every sound into a category, trim it, find its hit point, write index.json.

    ~/.venvs/okuma-audio/Scripts/python.exe -P content-bank/sfx/build_library.py [--hits "media/.../pads chaiya.MOV" ...]

Sources:  raw/*.wav|mp3  (split_sfx.py output, or any pack dropped in raw/)   +   --hits VIDEO: real pad/bag impacts cut
out of Matteo's own training footage (the strongest onsets in its audio).
Output:   whooshes/ impacts/ drops/ risers/ clicks/ ambience/ as 48 kHz mono wav, trimmed, peak -3 dBFS, and index.json:
  {"name","file","category","dur","peak_at" (s, where the transient/loudest point is: align THIS to the picture),
   "centroid" (Hz), "low" (share of energy under 150 Hz), "source"}
Categories come from the sound's shape, not its name:
  click   < 0.25 s                      riser   loudest point in the last 40 %, mostly low end at the hit
  impact  loudest point in the first 25 %, under 1.2 s        drop   impact-shaped but long, bass-heavy tail
  whoosh  loudest point mid-way, 0.4-1.6 s                     ambience   anything longer than 3 s
reel-kit/editorial/sound_design.py picks sounds from index.json by category. Drop new packs into raw/ and re-run.
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np
import librosa
import soundfile as sf

HERE = Path(__file__).resolve().parent
SR = 48000
NAMES = {"whooshes": "whoosh", "impacts": "hit", "drops": "drop", "risers": "riser", "clicks": "click", "ambience": "ambience"}


def shape(y):
    rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0]
    peak_at = float(rms.argmax()) * 256 / SR
    S = np.abs(librosa.stft(y, n_fft=2048)) ** 2
    fr = librosa.fft_frequencies(sr=SR, n_fft=2048)
    cen = float(np.median(librosa.feature.spectral_centroid(y=y, sr=SR, n_fft=2048, hop_length=256)[0]))
    return peak_at, cen, float(S[fr < 150].sum() / (S.sum() + 1e-12))


def classify(dur, rel, low):
    if dur > 3.0: return "ambience"
    if dur < 0.25: return "clicks"
    if rel > 0.6: return "risers"
    if rel < 0.25: return "drops" if (dur > 1.2 or low > 0.5) else "impacts"
    return "whooshes"


def norm(y, peak_db=-3.0):
    y = y - y.mean()
    return y * (10 ** (peak_db / 20) / (np.abs(y).max() + 1e-9))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--hits", nargs="*", default=[]); ap.add_argument("--n-hits", type=int, default=8)
    a = ap.parse_args()
    index, counts = [], {}
    def add(y, cat, source):
        counts[cat] = counts.get(cat, 0) + 1
        name = f"{NAMES[cat]}_{counts[cat]:02d}"
        (HERE / cat).mkdir(exist_ok=True)
        y = norm(y); sf.write(HERE / cat / f"{name}.wav", y, SR, subtype="PCM_16")
        peak_at, cen, low = shape(y)
        index.append({"name": name, "file": f"{cat}/{name}.wav", "category": cat, "dur": round(len(y) / SR, 3), "peak_at": round(peak_at, 3),
                      "centroid": round(cen), "low": round(low, 3), "source": source})
    for cat in ("whooshes", "impacts", "drops", "risers", "clicks", "ambience"):
        for f in (HERE / cat).glob("*.wav"): f.unlink()
    for f in sorted(list((HERE / "raw").glob("*.wav")) + list((HERE / "raw").glob("*.mp3"))):
        y, _ = librosa.load(f, sr=SR, mono=True)
        y, _ = librosa.effects.trim(y, top_db=40)
        if len(y) < SR * 0.03: continue
        peak_at, cen, low = shape(y)
        add(y, classify(len(y) / SR, peak_at / (len(y) / SR), low), f"raw/{f.name}")
    for v in a.hits:   # real impacts from his own footage: the strongest, well separated onsets
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        y = np.frombuffer(raw, "<f4").astype(np.float32)
        env = librosa.onset.onset_strength(y=y, sr=SR, hop_length=256)
        peaks = librosa.util.peak_pick(env, pre_max=20, post_max=20, pre_avg=60, post_avg=60, delta=float(env.std()) * 1.5, wait=int(0.5 * SR / 256))
        best = sorted(peaks, key=lambda p: -env[p])[: a.n_hits]
        for p in sorted(best):
            t = p * 256 / SR
            seg = y[max(0, int((t - 0.015) * SR)): int((t + 0.33) * SR)].copy()
            n = len(seg); fade = int(0.12 * SR); seg[-fade:] *= np.linspace(1, 0, fade) ** 2; seg[: int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
            add(seg, "impacts", f"{Path(v).name}@{t:.2f}s (own footage)")
    json.dump({"_how": "Built by build_library.py (librosa). peak_at = where the hit is: align it to the picture.", "sr": SR, "sounds": index},
              open(HERE / "index.json", "w"), indent=1)
    for s in index: print(f"{s['category']:9} {s['name']:12} {s['dur']:5.2f}s  hit@{s['peak_at']:.2f}  {s['centroid']:5d} Hz  low {s['low']:.2f}  <- {s['source']}")


if __name__ == "__main__":
    main()
