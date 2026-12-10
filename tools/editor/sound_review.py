"""Sound review of a finished reel variant, in numbers and a picture, for reviewers who cannot listen.

    ~/.venvs/okuma-audio/Scripts/python.exe -P tools/editor/sound_review.py production/reels/<slug> A B C

Needs the mix from reel-kit/editorial/sound_design.py (assets/mix_<V>.wav, work/sound_<V>.json) and the voice (assets/media/aroll_<V>.mp4).
Writes production/reels/<slug>/review/<V>_sound.md and <V>_sound.png:
  - loudness of the final mix (integrated LUFS, true peak) and of the voice alone
  - voice vs everything else (music + SFX + cutaway sound), second by second, in the speech band (300-4000 Hz):
    every second where he is talking and the rest comes within MASK_DB of his voice is flagged
  - every sound cue: how loud it really is against the voice at that moment (speech band), flagged if it could cover a word
  - a machine-listening check: the final mix is transcribed again (Whisper) and compared with the caption words; words the
    machine can no longer hear are words a phone listener may lose too
  - repetition: how often each sample plays and how regular the gaps are (a new "beep" is a sound on a fixed rhythm)
  - music: level under speech, level in the pauses, and whether it is audible at all
  - PNG: spectrogram of the mix (0-8 kHz) with a voice-activity strip, cue markers (red) and flagged seconds (yellow)
It measures; it does not judge taste. Timbre, "does this whoosh sound cheap", and musical fit still need ears: say so.
"""
import argparse, difflib, json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
import librosa
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
SR = 48000
MASK_DB = 8.0      # in the speech band, "everything else" closer than this to the voice while he talks = masking risk
CUE_DB = 4.0       # a single cue closer than this to the voice at its peak = could cover a word


def ffaudio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, "<f4").astype(np.float64)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=I=-14:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r, re.S)
    j = json.loads(m.group(0)) if m else {}
    return float(j.get("input_i", "nan")), float(j.get("input_tp", "nan")), float(j.get("input_lra", "nan"))


def band_db(y, lo=300, hi=4000, hop=4800):
    S = np.abs(librosa.stft(y, n_fft=4096, hop_length=hop)) ** 2
    f = librosa.fft_frequencies(sr=SR, n_fft=4096)
    return 10 * np.log10(S[(f >= lo) & (f <= hi)].sum(0) + 1e-12)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("reel"); ap.add_argument("variants", nargs="+")
    a = ap.parse_args(); reel = Path(a.reel).resolve(); out = reel / "review"; out.mkdir(exist_ok=True)
    tok = lambda s: re.sub(r"[^A-Z0-9']", "", s.upper())
    for V in a.variants:
        mixp = reel / f"assets/mix_{V}.wav"
        mix, _ = sf.read(mixp); mix = mix.mean(1) if mix.ndim > 1 else mix
        voice = ffaudio(reel / f"assets/media/aroll_{V}.mp4"); n = min(len(mix), len(voice)); mix, voice = mix[:n], voice[:n]
        other = mix - voice                                   # music + SFX + cutaway sound (the limiter's effect is small)
        dur = n / SR; cues = json.load(open(reel / f"work/sound_{V}.json")); edl = json.load(open(reel / f"work/edl_{V}.json", encoding="utf-8"))
        hop = int(0.1 * SR); vb, ob = band_db(voice, hop=hop), band_db(other, hop=hop); t = np.arange(len(vb)) * 0.1
        talk = vb > (np.percentile(vb, 90) - 22)               # he is speaking in this 100 ms
        I, TP, LRA = lufs(mixp); vtmp = out / f"_{V}_voice.wav"; sf.write(vtmp, voice, SR); VI, _, _ = lufs(vtmp)
        md = [f"# Sound review: {reel.name} variant {V} ({dur:.1f} s)", "",
              f"- Final mix: **{I:.1f} LUFS** integrated, true peak {TP:.1f} dBTP, loudness range {LRA:.1f} LU (Instagram plays about -14 LUFS; peaks above -1 dBTP can distort).",
              f"- Voice alone: {VI:.1f} LUFS. Everything else, whole reel, speech band: {np.mean(vb[talk]) - 10 * np.log10(np.mean(10 ** (ob[talk] / 10))):.1f} dB under the voice while he talks.", ""]
        # ---- second by second
        flagged = []
        md += ["## Voice vs everything else, per second (speech band 300-4000 Hz)", "", "| s | voice dB | rest dB | margin | |", "|---|---|---|---|---|"]
        for s in range(int(dur) + 1):
            m = (t >= s) & (t < s + 1)
            if not m.any(): continue
            tk = talk & m
            v = 10 * np.log10(np.mean(10 ** (vb[tk] / 10))) if tk.any() else float("nan"); o = 10 * np.log10(np.mean(10 ** (ob[m] / 10)))
            flag = ""
            if tk.sum() >= 3 and v - o < MASK_DB: flag = "**MASKING RISK**"; flagged.append(s)
            md.append(f"| {s} | {v:.0f} | {o:.0f} | {'' if np.isnan(v) else f'{v - o:.0f}'} | {flag if flag else ('pause' if tk.sum() < 3 else '')} |")
        # ---- cues
        md += ["", "## Every sound cue, measured where it lands", "", "| t | sound | set level | rest vs voice at its peak (speech band) | |", "|---|---|---|---|---|"]
        counts = {}
        for c in cues:
            if c["sound"] == "voice": continue
            nm = c["sound"].split(" ")[0] if not c["sound"].startswith(("music", "cutaway")) else c["sound"].split(":")[0].split(" ")[0]
            counts.setdefault(nm, []).append(c["t"])
            if c["sound"].startswith("music"): md.append(f"| {c['t']:.2f} | {c['sound']} | {c['gain_db']:.0f} dB | whole reel | |"); continue
            m = (t >= c["t"]) & (t < c["t"] + min(c["len"], 1.2))
            if not m.any(): continue
            k = np.argmax(ob[m]); ov = ob[m][k]; tk_ = t[m][k]
            near = talk & (np.abs(t - tk_) <= 0.4)            # his speech level around that moment, not one 100 ms gap between syllables
            sp = near.sum() >= 3; vv = 10 * np.log10(np.mean(10 ** (vb[near] / 10))) if sp else float("nan")
            flag = "**COULD COVER A WORD**" if sp and vv - ov < CUE_DB else ("in a pause" if not sp else "")
            md.append(f"| {c['t']:.2f} | {c['sound']} | {c['gain_db']:.0f} dB | {'pause' if not sp else f'voice {vv - ov:+.0f} dB above it'} | {flag} |")
        # ---- repetition
        md += ["", "## Repetition (a sound on a fixed rhythm reads as a tic)", ""]
        for nm, ts in sorted(counts.items(), key=lambda kv: -len(kv[1])):
            if nm in ("music",): continue
            gaps = np.diff(sorted(ts)); reg = (f", gaps {', '.join(f'{g:.1f}' for g in gaps)} s" + (" **REGULAR**" if len(gaps) >= 3 and np.std(gaps) < 0.25 * np.mean(gaps) else "")) if len(gaps) else ""
            md.append(f"- {nm}: {len(ts)}x{reg}")
        ct = sorted(c["t"] for c in cues if not c["sound"].startswith(("music", "voice")))
        longest = max(np.diff([0] + ct + [dur])) if ct else dur
        md.append(f"- Longest stretch with no sound event: {longest:.1f} s.")
        # ---- music
        mus_talk = 10 * np.log10(np.mean(10 ** (ob[talk] / 10))); mus_pause = 10 * np.log10(np.mean(10 ** (ob[~talk] / 10))) if (~talk).any() else float("nan")
        md += ["", "## Music and bed", "", f"- Rest-of-mix level while he talks: {mus_talk:.0f} dB; in his pauses: {mus_pause:.0f} dB (speech band). Voice while talking: {np.mean(vb[talk]):.0f} dB.",
               f"- Low end (under 150 Hz) share of the rest of the mix: {100 * (np.abs(librosa.stft(other, n_fft=4096))[:13] ** 2).sum() / ((np.abs(librosa.stft(other, n_fft=4096)) ** 2).sum() + 1e-12):.0f} % (phone speakers play almost none of it)."]
        # ---- machine listening
        md += ["", "## Machine-listening check (Whisper on the final mix vs the caption words)", ""]
        try:
            tmp = out / f"_{V}_mix16.wav"; sf.write(tmp, librosa.resample(mix, orig_sr=SR, target_sr=16000), 16000)
            js = out / f"_{V}_mix.json"
            subprocess.run(["python", "-P", str(ROOT / "production/editing/reel-kit/scripts/transcribe.py"), str(tmp), str(js), "medium.en"], capture_output=True, env={**os.environ, "HF_HUB_OFFLINE": "1"})
            heard = [tok(w["text"]) for w in json.load(open(js)) if tok(w["text"])]
            segspan = {s["i"]: (s["start"], s["end"]) for s in edl["segments"]}
            cap = [w["w"] for w in edl["words"] if w["e"] - segspan[w["seg"]][0] > 0.09 and segspan[w["seg"]][1] - w["s"] > 0.06]
            sm = difflib.SequenceMatcher(None, cap, heard, autojunk=False)
            md.append(f"- {sm.ratio() * 100:.1f} % of the caption words are heard in the same order ({len(cap)} caption words, {len(heard)} heard).")
            for op, a0, a1, b0, b1 in sm.get_opcodes():
                if op != "equal": md.append(f"  - {op}: captions say \"{' '.join(cap[a0:a1]).lower() or '-'}\", machine heard \"{' '.join(heard[b0:b1]).lower() or '-'}\" (around {edl['words'][min(a0, len(edl['words']) - 1)]['s']:.1f} s)")
            for f_ in (tmp, js): f_.unlink(missing_ok=True)
        except Exception as e:
            md.append(f"- could not run ({type(e).__name__}: {e}). Not checked.")
        vtmp.unlink(missing_ok=True)
        md += ["", "## Not measurable here", "", "Whether each sound is pleasant or cheap, whether the music fits the reel's tone, and how it feels on a phone speaker. A person has to listen for those."]
        (out / f"{V}_sound.md").write_text("\n".join(md), encoding="utf-8")
        # ---- picture
        S = librosa.amplitude_to_db(np.abs(librosa.stft(mix, n_fft=2048, hop_length=960)), ref=np.max)
        f = librosa.fft_frequencies(sr=SR, n_fft=2048); S = S[f <= 8000][::-1]
        npz = out / f"_{V}_spec.npz"     # drawn by the system python (Pillow lives there, librosa lives in this venv)
        np.savez_compressed(npz, S=np.uint8(np.clip((S + 80) / 80, 0, 1) * 255), talk=talk, t=t, flagged=np.array(flagged), dur=dur,
                            cue_t=np.array([c["t"] for c in cues if not c["sound"].startswith(("music", "voice"))]),
                            cue_n=np.array([c["sound"][:12] for c in cues if not c["sound"].startswith(("music", "voice"))]))
        subprocess.run(["python", "-P", str(Path(__file__).with_name("_draw_sound.py")), str(npz), str(out / f"{V}_sound.png")], check=False)
        npz.unlink(missing_ok=True)
        print(f"{V}: {I:.1f} LUFS, TP {TP:.1f}, {len(flagged)} flagged seconds -> {out / (V + '_sound.md')}")


if __name__ == "__main__":
    main()
