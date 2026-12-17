"""Sound for a layered reel: his voice, one music track, and real sounds on the cuts and hits build.py asked for.

    .venv/bin/python ../../editing/reel-kit/layered/mix.py . R [--mux]

Reads  work/cues_<V>.json (written by the reel's build.py: every sound, its time and level; where the music drops out;
       where it may lift) and assets/media/aroll_<V>.mp4 (the voice, already at -14 LUFS from assemble.py).
Writes assets/mix_<V>.wav, work/sound_<V>.json (the cue sheet: what actually went in, at what time and level) and
       work/sound_<V>_left_out.json (cues dropped by the whoosh rule).
--mux puts the mix on media/<slug>/<slug>-<V>.mp4 (+ -phone) as ...-<V>-final*.mp4, video untouched.
Rules, the same as editorial/sound_design.py (Matteo 2026-12-11): real sounds only (content-bank/sfx/index.json), no
sound per caption, each sound's loudest point on the frame it belongs to, a whoosh never runs up over a word (the short
one is tried, else it is left out and the cue sheet says so), music about 19 dB under the voice and ducking on words.
New here: `music_out` spans, where the track drops to nothing for the quiet line and comes back on the hit after it.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "editorial"))
import librosa  # noqa: E402
import soundfile as sf  # noqa: E402
from sound_design import LIB, ROOT, SR, Mix, db, ffaudio  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel"); ap.add_argument("variant"); ap.add_argument("--mux", action="store_true")
    ap.add_argument("--lufs", type=float, default=-14.0, help="integrated loudness of the finished stereo mix (Instagram plays about -14)")
    a = ap.parse_args()
    reel = Path(a.reel).resolve(); slug, V = reel.name, a.variant
    C = json.load(open(reel / f"work/cues_{V}.json", encoding="utf-8"))
    dur = C["duration"]
    idx = {s["name"]: s for s in json.load(open(LIB / "index.json"))["sounds"]}
    snd = {n: sf.read(LIB / s["file"])[0] for n, s in idx.items()}
    voice = ffaudio(reel / f"assets/media/aroll_{V}.mp4")[: int(dur * SR)]
    mix = Mix(dur); mix.add(voice, 0, 0.0, "voice", fade=0.002)
    v_rms = float(np.sqrt((voice[np.abs(voice) > 0.01] ** 2).mean()))
    t = np.arange(mix.n) / SR
    env = np.sqrt(np.convolve(voice ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")); env = np.clip(env / (v_rms + 1e-9), 0, 1)
    if len(env) < mix.n: env = np.pad(env, (0, mix.n - len(env)))
    talk = np.convolve((env[: mix.n] > 0.25).astype(float), np.ones(int(0.06 * SR)) / int(0.06 * SR), "same") > 0.5

    def speaking(t0, t1):
        i, j = max(0, int(t0 * SR)), min(mix.n, int(t1 * SR)); return float(talk[i:j].mean()) if j > i else 0.0

    # ---- music: its biggest lift lands on the end of the hook
    mpath = ROOT / C["music"]
    my, _ = librosa.load(mpath, sr=22050, mono=True)
    _, beats = librosa.beat.beat_track(y=my, sr=22050, units="time")
    rms = librosa.feature.rms(y=my, frame_length=2048, hop_length=512)[0]; rt = librosa.frames_to_time(np.arange(len(rms)), sr=22050, hop_length=512)
    brms = np.array([rms[(rt >= b0) & (rt < b1)].mean() if ((rt >= b0) & (rt < b1)).any() else 0 for b0, b1 in zip(beats[:-1], beats[1:])])
    jump = np.array([brms[i: i + 8].mean() - brms[max(0, i - 8): i].mean() if 8 <= i < len(brms) - 8 else -1 for i in range(len(brms))])
    cand = [i for i in range(len(jump)) if C["hook_end"] + 1 < beats[i] < len(my) / 22050 - dur - 2]
    lift = float(beats[max(cand, key=lambda i: jump[i])]) if cand else 8.0
    start = max(0.0, lift - C["hook_end"])
    music = ffaudio(mpath, 2)
    m = music[int(start * SR): int(start * SR) + mix.n]
    if len(m) < mix.n: m = np.concatenate([m, np.zeros((mix.n - len(m), 2))])
    m_rms = float(np.sqrt((m ** 2).mean())) + 1e-9
    lvl = np.full(mix.n, float(C["music_db"]))
    for s0, s1 in C.get("lift", []): lvl[(t >= s0) & (t < s1)] = C["music_db"] + 3.5       # up a little where he is not on screen
    k = int(0.12 * SR); lvl = np.convolve(np.pad(lvl, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")[: mix.n]
    duck = 1 - 0.3 * np.convolve(env[: mix.n], np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
    g = db(lvl) * (v_rms / m_rms) * duck
    for s0, s1 in C.get("music_out", []):            # out over 0.35 s before the quiet line, back in 30 ms on the hit after it
        g *= np.clip(1 - (t - (s0 - 0.35)) / 0.35, 0, 1) + np.clip((t - s1) / 0.03, 0, 1)
    g[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR)); tail = int(0.35 * SR); g[-tail:] *= np.linspace(1, 0, tail) ** 1.5
    mix.bus += m * g[:, None]
    mix.cues.append({"t": 0, "sound": f"music {mpath.name} from {start:.2f}s (its lift at {lift:.2f}s lands on {C['hook_end']:.2f}s)", "gain_db": C["music_db"], "len": round(dur, 2)})

    # ---- the sounds build.py asked for
    skipped = []
    for c in C["cues"]:
        name, tt, gdb = c["sound"], c["t"], c["db"]
        if name.startswith("whoosh"):                # a whoosh's run-up must not sit on the word before the cut
            for alt, off in ((name, 0), ("whoosh_02" if name == "whoosh_01" else "whoosh_01", 0)):
                if speaking(tt - idx[alt]["peak_at"], tt - 0.08) < 0.35: name = alt; break
            else:
                skipped.append({"t": tt, "sound": c["sound"], "why": "its run-up would sit on a word"}); continue
        y, pk = snd[name], idx[name]["peak_at"]
        lm = c.get("lead_max")
        if lm is not None and pk > lm: y = y[int((pk - lm) * SR):]; pk = lm
        mix.add(y, tt - pk, gdb, name)
    for cs in C.get("cutaway_sound", []):            # a cutaway's own sound, under his words
        y = sf.read(reel / cs["file"])[0]; y = y if y.ndim == 1 else y.mean(1)
        y = y * (v_rms / (np.sqrt((y ** 2).mean()) + 1e-9))
        i0 = int(cs["t"] * SR); y = y[: max(0, mix.n - i0)]
        y = y * (1 - 0.5 * np.clip(env[i0: i0 + len(y)] * 2, 0, 1))
        mix.add(y, cs["t"], cs["db"], f"cutaway sound: {Path(cs['file']).name}", fade=0.04)

    y = mix.bus; thr = db(-1.5)
    if np.abs(y).max() > thr: y = np.where(np.abs(y) > thr * 0.8, np.sign(y) * (thr * 0.8 + (thr * 0.2) * np.tanh((np.abs(y) - thr * 0.8) / (thr * 0.2))), y)
    out = reel / f"assets/mix_{V}.wav"; sf.write(out, y, SR, subtype="PCM_16")
    # the voice is -14 LUFS as a mono track; the same voice on both channels plus music reads about 3 LU hotter. Measure the
    # finished stereo mix and bring the whole thing to the target (one gain, nothing squeezed), peaks under -1.5 dBFS.
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(out), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float([l for l in meas.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    gain = min(a.lufs - I, 20 * np.log10(db(-1.5) / (np.abs(y).max() + 1e-9)))
    y = y * db(gain); sf.write(out, y, SR, subtype="PCM_16")
    print(f"  master: mix measured {I:.1f} LUFS, gain {gain:+.1f} dB -> {I + gain:.1f} LUFS, peak {20 * np.log10(np.abs(y).max()):.1f} dBFS")
    json.dump(sorted(mix.cues, key=lambda c: c["t"]), open(reel / f"work/sound_{V}.json", "w"), indent=1)      # same shape as sound_design.py: the review tools read it
    json.dump(skipped, open(reel / f"work/sound_{V}_left_out.json", "w"), indent=1)
    no_voice = y[:, 0] - np.pad(voice, (0, max(0, mix.n - len(voice))))[: mix.n]
    print(f"{V}: {dur:.1f}s, {len(mix.cues) - 2} sounds + music ({len(skipped)} left out); voice rms {20 * np.log10(v_rms):.1f} dBFS, everything else "
          f"{20 * np.log10(np.sqrt((no_voice ** 2).mean()) + 1e-9):.1f} dBFS, peak {20 * np.log10(np.abs(y).max()):.1f}")
    if a.mux:
        for suffix in ("", "-phone"):
            vid = ROOT / f"media/{slug}/{slug}-{V}{suffix}.mp4"
            if vid.exists():
                dst = ROOT / f"media/{slug}/{slug}-{V}-final{suffix}.mp4"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(vid), "-i", str(out), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                                "-shortest", "-movflags", "+faststart", str(dst)], check=True)
                print("  ->", dst.name)


if __name__ == "__main__":
    main()
