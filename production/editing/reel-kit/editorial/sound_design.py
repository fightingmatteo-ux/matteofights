"""Sound design for an editorial reel: real SFX + music under the voice, mixed here, then put on the cloud render.

    ~/.venvs/okuma-audio/Scripts/python.exe -P production/editing/reel-kit/editorial/sound_design.py <reel dir> A [B C]
        [--music production/listicles/music/epic-bold-drums-alex-morgan.mp3] [--mux]

Why this exists (Matteo 2026-12-11): the generated ticks and key tones read as "a weird beep thing all the time". Now:
  - NO per-caption sounds. A sound only where the picture changes or something lands.
  - Real sounds only, from content-bank/sfx/index.json (build_library.py): whooshes into every cutaway and card, a riser into
    the CTA, a low drop on the opening and on the slam card, and real pad hits (cut from his own pad work) on the hook word
    and on the "hit" keywords. Each sound's peak_at (found with librosa) is lined up with the frame it belongs to.
  - Cutaways play their own sound (pads, the ring) under the voice.
  - Music: one approved track, started so its biggest lift (librosa beat track + energy jump) lands where the hook ends;
    it sits ~19 dB under the voice, comes up under cards and cutaways, and ducks a little on every word.
Reads  <reel>/work/events_<V>.json (written by build.py), <reel>/assets/media/aroll_<V>.mp4 (the voice), <reel>/assets/b_<name>.wav.
Writes <reel>/assets/mix_<V>.wav and work/sound_<V>.json (every sound, its time and level: the cue sheet).
--mux puts the mix on media/<slug>/<slug>-<V>.mp4 and -phone.mp4 (video copied, not re-encoded) as ...-<V>-final*.mp4.
The mix is made on the laptop on purpose: SFX packs and music never go into the public render repo.
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np
import librosa
import soundfile as sf

ROOT = Path(__file__).resolve().parents[4]
LIB = ROOT / "content-bank/sfx"
SR = 48000
db = lambda x: 10 ** (x / 20)


def ffaudio(path, ch=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, "<f4").astype(np.float64)
    return y.reshape(-1, ch) if ch > 1 else y


class Mix:
    def __init__(self, dur):
        self.n = int(round(dur * SR)); self.bus = np.zeros((self.n, 2)); self.cues = []

    def add(self, y, t, gain_db, label, fade=0.004):
        """y mono or stereo, placed so its first sample is at t (s)."""
        y = np.asarray(y, float)
        if y.ndim == 1: y = np.stack([y, y], 1)
        i = int(round(t * SR))
        if i < 0: y = y[-i:]; i = 0
        y = y[: max(0, self.n - i)]
        if len(y) < 8: return
        y = y.copy(); f = min(int(fade * SR), len(y) // 2)
        y[:f] *= np.linspace(0, 1, f)[:, None]; y[-f:] *= np.linspace(1, 0, f)[:, None]
        self.bus[i: i + len(y)] += y * db(gain_db)
        self.cues.append({"t": round(i / SR, 3), "sound": label, "gain_db": gain_db, "len": round(len(y) / SR, 2)})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reel"); ap.add_argument("variants", nargs="+")
    ap.add_argument("--music", default=str(ROOT / "production/listicles/music/epic-bold-drums-alex-morgan.mp3"))
    ap.add_argument("--music-db", type=float, default=-19.0, help="music level under the voice on face stretches")
    ap.add_argument("--mux", action="store_true")
    a = ap.parse_args()
    reel = Path(a.reel).resolve(); slug = reel.name
    idx = {s["name"]: s for s in json.load(open(LIB / "index.json"))["sounds"]}
    snd = {n: sf.read(LIB / s["file"])[0] for n, s in idx.items()}
    hits = sorted(n for n in idx if n.startswith("hit_"))

    def place(mix, name, t, gain, lead_max=None):
        """Line the sound's loudest point up with t. lead_max trims a long run-up (a drop at t=0 can't start before the video)."""
        y, pk = snd[name], idx[name]["peak_at"]
        if lead_max is not None and pk > lead_max:
            y = y[int((pk - lead_max) * SR):]; pk = lead_max
        mix.add(y, t - pk, gain, name)

    # ---- music: where is its biggest lift?
    my, _ = librosa.load(a.music, sr=22050, mono=True)
    _, beats = librosa.beat.beat_track(y=my, sr=22050, units="time")
    rms = librosa.feature.rms(y=my, frame_length=2048, hop_length=512)[0]; rt = librosa.frames_to_time(np.arange(len(rms)), sr=22050, hop_length=512)
    brms = np.array([rms[(rt >= b0) & (rt < b1)].mean() if ((rt >= b0) & (rt < b1)).any() else 0 for b0, b1 in zip(beats[:-1], beats[1:])])
    jump = np.array([brms[i: i + 8].mean() - brms[max(0, i - 8): i].mean() if 8 <= i < len(brms) - 8 else -1 for i in range(len(brms))])
    cand = [i for i in range(len(jump)) if 6.0 < beats[i] < len(my) / 22050 - 70]
    lift = float(beats[max(cand, key=lambda i: jump[i])]) if cand else 8.0
    music = ffaudio(a.music, 2)
    print(f"music {Path(a.music).name}: {len(beats)} beats, biggest lift at {lift:.2f}s")

    for V in a.variants:
        ev = json.load(open(reel / f"work/events_{V}.json", encoding="utf-8")); dur = ev["duration"]
        voice = ffaudio(reel / f"assets/media/aroll_{V}.mp4")[: int(dur * SR)]
        mix = Mix(dur); mix.add(voice, 0, 0.0, "voice", fade=0.002)
        v_rms = float(np.sqrt((voice[np.abs(voice) > 0.01] ** 2).mean()))
        cards, broll = ev["cards"], ev["broll"]

        # ---- music bed: lift lands on the end of the hook; level follows the picture; ducks on words
        start = max(0.0, lift - 0.02)        # in at full from frame 0 (round 2: the pre-lift bars left a 2-3 s hole under the hook)
        m = music[int(start * SR): int(start * SR) + mix.n]
        if len(m) < mix.n: m = np.concatenate([m, np.zeros((mix.n - len(m), 2))])
        m_rms = float(np.sqrt((m ** 2).mean())) + 1e-9
        t = np.arange(mix.n) / SR
        lvl = np.full(mix.n, a.music_db)
        lvl[t < ev["title_end"]] = a.music_db + 3
        for c in cards: lvl[(t >= c["t0"]) & (t < c["t1"] - 0.3)] = a.music_db + 3      # was +6 to the card's last frame: it landed on the SFX and the next word
        for b in broll.values(): lvl[(t >= b["start"]) & (t < b["start"] + b["dur"])] = a.music_db + 4
        k = int(0.12 * SR); lvl = np.convolve(np.pad(lvl, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")[: mix.n]   # no zipper steps
        env = np.sqrt(np.convolve(voice ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")); env = np.clip(env / (v_rms + 1e-9), 0, 1)
        if len(env) < mix.n: env = np.pad(env, (0, mix.n - len(env)))
        duck = 1 - 0.3 * np.convolve(env[: mix.n], np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
        talk = np.convolve((env[: mix.n] > 0.25).astype(float), np.ones(int(0.06 * SR)) / int(0.06 * SR), "same") > 0.5
        def speaking(t0, t1):                # share of [t0, t1] in which he is talking
            i, j = max(0, int(t0 * SR)), min(mix.n, int(t1 * SR)); return float(talk[i:j].mean()) if j > i else 0.0
        def whoosh(t, gain):                 # a whoosh's run-up must not sit on the word before the cut: take the short one, or none
            for name, g_ in (("whoosh_01", gain - 2), ("whoosh_02", gain)):
                if speaking(t - idx[name]["peak_at"], t - 0.08) < 0.35:
                    place(mix, name, t, g_); return name
            return None
        g = db(lvl) * (v_rms / m_rms) * duck
        g[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR)); tail = int(0.35 * SR); g[-tail:] *= np.linspace(1, 0, tail) ** 1.5
        mix.bus += m * g[:, None]
        mix.cues.append({"t": 0, "sound": f"music {Path(a.music).name} from {start:.2f}s", "gain_db": a.music_db, "len": round(dur, 2)})

        # ---- opening
        if ev["open"] == "zoom":
            place(mix, "drop_01", 0.06, -20, lead_max=0.05)       # barely there: it is also what the loop lands on
        elif ev["open"] == "card":
            place(mix, "drop_01", 0.06, -13, lead_max=0.05); place(mix, "whoosh_01", 1.08, -13)
        elif ev["open"] in ("ring", "clip"):
            place(mix, "whoosh_02", 1.0, -12)
        # ---- hook word punches through him: a real pad hit
        if ev["hook_punch"] > 0.2:
            if not (ev["open"] in ("ring", "clip", "card") and abs(ev["hook_punch"] - 1.0) < 0.5):   # the opening cut already has its whoosh
                place(mix, "whoosh_02", ev["hook_punch"] - 0.03, -17)
            place(mix, hits[0], ev["hook_punch"], -10)
        # ---- cutaways: whoosh in, and their own sound underneath
        CUT_DB = {"kick": -17, "pads": -15, "coach": -14}        # impulsive hits peak far above speech: kick was the masker everywhere
        for i, (name, b) in enumerate(sorted(broll.items(), key=lambda kv: kv[1]["start"])):
            if b["start"] > 0.3: whoosh(b["start"] + 0.03, -17)
            wav = reel / f"assets/b_{name}.wav"
            if wav.exists():
                y = sf.read(wav)[0]; y = y if y.ndim == 1 else y.mean(1)
                y = y[: int(b["dur"] * SR)] * (v_rms / (np.sqrt((y ** 2).mean()) + 1e-9))
                i0 = int(b["start"] * SR); y = y[: max(0, mix.n - i0)]
                y = y * (1 - 0.5 * np.clip(env[i0: i0 + len(y)] * 2, 0, 1))        # ducks ~6 dB under his words
                mix.add(y, b["start"], CUT_DB.get(name.replace("open_", ""), -16), f"cutaway sound: {name}", fade=0.04)
        # ---- cards
        for c in cards:
            last = abs(c["t1"] - dur) < 0.05
            if c["slam"] and c["key_t"]:
                whoosh(c["t0"] + 0.02, -19); place(mix, "drop_01", c["key_t"] + 0.02, -13, lead_max=0.08); place(mix, hits[2 % len(hits)], c["key_t"], -14)   # under the words, never over them
            elif last and c["key_t"]:
                place(mix, "riser_01", c["key_t"] + 0.02, -17)          # the riser's hit lands on FOLLOW
            else:
                whoosh(c["t0"] + 0.02, -21)                              # dropped by itself when its run-up would sit on a word
        # ---- keywords that mean a hit get a soft real one; nothing else makes a sound
        hk = 3
        for kx in ev["keys"]:
            if kx.get("fx") in ("impact", "jab"):
                place(mix, hits[hk % len(hits)], kx["t"], -18); hk += 1

        # ---- master: voice stays where assemble.py put it; catch peaks softly
        y = mix.bus; pk = np.abs(y).max()
        thr = db(-1.5)
        if pk > thr: y = np.where(np.abs(y) > thr * 0.8, np.sign(y) * (thr * 0.8 + (thr * 0.2) * np.tanh((np.abs(y) - thr * 0.8) / (thr * 0.2))), y)
        out = reel / f"assets/mix_{V}.wav"; sf.write(out, y, SR, subtype="PCM_16")
        json.dump(sorted(mix.cues, key=lambda c: c["t"]), open(reel / f"work/sound_{V}.json", "w"), indent=1)
        no_voice = y[:, 0] - np.pad(voice, (0, max(0, mix.n - len(voice))))[: mix.n]
        print(f"{V}: {dur:.1f}s, {len(mix.cues) - 2} sounds + music; voice rms {20 * np.log10(v_rms):.1f} dBFS, everything else {20 * np.log10(np.sqrt((no_voice ** 2).mean()) + 1e-9):.1f} dBFS, peak {20 * np.log10(np.abs(y).max()):.1f}")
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
