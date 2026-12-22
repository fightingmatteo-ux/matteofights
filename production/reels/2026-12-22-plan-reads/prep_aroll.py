"""Plan reads, step 1 (PC): cut each picked take from the ORIGINAL, grade it lightly, level the voice, time the words.

    python -P prep_aroll.py [read ...]          # default: every read in reads.json that has a `shot`

Reads reads.json (`source`, `prep`, per read `shot: [start, end]` = the hook's first word to the last word, and
`loop: [start, end]` = the loop words he says right before the hook, both in seconds on the original) and the batch file.
Writes assets/media/aroll_<read>.mp4 (1080x1920, 30 fps, graded, voice levelled to -14 LUFS) and
work/words_<read>.json: the words he said, on the reel's timeline, with the script's spelling and punctuation.
The reel OPENS ON THE HOOK and ENDS ON THE LOOP WORDS, so the replay continues the sentence: the loop words are the
only thing moved (Matteo 2026-12-22: "It was supposed to be at the end, so it loops"). Nothing else is cut or trimmed.
Grade: the clip is DJI Normal, not D-Log, so no LUT. Half-way white balance toward a neutral wall and contrast 1.03.
The original is only read. Only these cut, graded clips go to the public render repo.
"""
import difflib, json, re, subprocess, sys, wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPEC = json.loads((HERE / "reads.json").read_text(encoding="utf-8"))
BATCH = json.loads((ROOT / "production/reels/reads" / f"{SPEC['batch']}.json").read_text(encoding="utf-8"))
PREP = ROOT / SPEC["prep"]
GRADE = "colorchannelmixer=rr=0.99:bb=1.02,eq=contrast=1.03"
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd[:6]))}\n{r.stderr[-1500:]}")
    return r.stderr


def envelope():
    w = wave.open(str(PREP / "voice.wav"))
    sr = w.getframerate()
    y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    hop = sr // 100
    n = len(y) // hop
    rms = np.sqrt((y[: n * hop].reshape(n, hop) ** 2).mean(1))
    return 20 * np.log10(rms + 1e-9)      # one value per 10 ms


def onset(env, start, nxt):
    """Whisper stretches a word back over the pause before it. Move the start to the end of the last silence
    (150 ms or more under -45 dB) between Whisper's start and the next word."""
    a, b = int(start * 100), int(nxt * 100)
    quiet = env[a:b] < -45
    run_len, last_end = 0, None
    for i, q in enumerate(quiet):
        if q:
            run_len += 1
        else:
            if run_len >= 15:
                last_end = i
            run_len = 0
    return start if last_end is None else round((a + last_end) / 100, 3)


def spans(read):
    """Whole frames: (first second read from the original, frames of loop words, frames of the read)."""
    s0, s1 = read["shot"]
    lead = round((s0 - read["loop"][0]) * 30)
    return s0 - lead / 30, lead, round((s1 - s0) * 30)


def words_for(read, env):
    """His words on the REEL's timeline: the read first, then the loop words he said just before it."""
    t0, lead, shot = spans(read)
    s0, e = read["shot"][0], read["shot"][0] + shot / 30
    raw = [w for w in json.loads((PREP / "words.json").read_text(encoding="utf-8")) if t0 + 0.05 < w["end"] and w["start"] < e]
    script = next(r for r in BATCH["reads"] if r["id"] == read["id"])
    lines = [script["lines"][-1]] + script["lines"][:-1]          # he SAYS the loop words first, then the read
    toks = [(t, li) for li, line in enumerate(lines) for t in line.split()]
    sm = difflib.SequenceMatcher(None, [norm(t) for t, _ in toks], [norm(w["text"]) for w in raw], autojunk=False)
    text, line = {}, {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            text[b + k], line[b + k] = toks[a + k]
    over = {int(i): t for i, t in (read.get("word_starts") or {}).items()}     # seconds on the original, by hand
    out, prev_line = [], 0
    for i, w in enumerate(raw):
        nxt = raw[i + 1]["start"] if i + 1 < len(raw) else e
        src = over.get(i, onset(env, max(w["start"], t0), nxt))
        prev_line = line.get(i, prev_line)
        loop = prev_line == 0                    # a loop word by the script, not by Whisper's clock (it starts "Nobody" early)
        src = min(src, s0 - 0.05) if loop else max(src, s0)
        out.append({"text": text.get(i, w["text"].strip()), "line": 6 if loop else prev_line, "said": w["text"].strip(), "scripted": i in text,
                    "start": round(shot / 30 + (src - t0) if loop else src - s0, 3)})
    out.sort(key=lambda w: w["start"])                              # the reel: read, then loop words
    dur = (shot + lead) / 30
    for a, b in zip(out, out[1:]):
        a["end"] = b["start"]
    out[-1]["end"] = round(dur, 3)
    off = [w["said"] for w in out if not w["scripted"]]
    if off:
        print(f"  {read['id']}: said off script: {off}")
    return out


def loudness(src, s, d):
    err = run(["ffmpeg", "-hide_banner", "-ss", s, "-t", d, "-i", src, "-vn", "-af",
               "highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    return json.loads(err[err.rindex("{"): err.rindex("}") + 1])


def main():
    env = envelope()
    (HERE / "assets/media").mkdir(parents=True, exist_ok=True)
    (HERE / "work").mkdir(exist_ok=True)
    want = sys.argv[1:]
    for read in SPEC["reads"]:
        if "shot" not in read or (want and read["id"] not in want):
            continue
        t0, lead, shot = spans(read)
        span = (lead + shot) / 30
        m = loudness(SPEC["source"], t0, span)
        a0 = lead / 30                                                # where the read starts inside the stretch we decode
        norm_af = (f"highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                   f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
        fade = lambda d: f"afade=t=in:d=0.006,afade=t=out:st={d - 0.008:.4f}:d=0.008"
        # one decode, two pieces: the read (hook to the last word), then the loop words he said right before the hook.
        # The reel ends on the frame before the one it starts on, so the replay carries on without a seam.
        fc = (f"[0:v]fps=30,scale=1080:1920:flags=lanczos,{GRADE},format=yuv420p,split[va][vb];"
              f"[va]trim=start_frame={lead}:end_frame={lead + shot},setpts=PTS-STARTPTS[v1];"
              f"[vb]trim=start_frame=0:end_frame={lead},setpts=PTS-STARTPTS[v2];"
              f"[0:a]{norm_af},asplit[aa][ab];"
              f"[aa]atrim=start={a0:.5f}:end={span:.5f},asetpts=PTS-STARTPTS,{fade(shot / 30)}[a1];"
              f"[ab]atrim=start=0:end={a0:.5f},asetpts=PTS-STARTPTS,{fade(a0)}[a2];"
              f"[v1][a1][v2][a2]concat=n=2:v=1:a=1[v][a]")
        out = HERE / "assets/media" / f"aroll_{read['id']}.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.5f}", "-t", f"{span + 0.2:.5f}", "-i", SPEC["source"], "-filter_complex", fc,
             "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-g", "30", "-colorspace", "bt709",
             "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-map_metadata", "-1", "-write_tmcd", "0",
             "-movflags", "+faststart", out])
        words = words_for(read, env)
        (HERE / "work" / f"words_{read['id']}.json").write_text(json.dumps(words, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{read['id']}: {span:.3f}s = read {read['shot'][0]}-{read['shot'][0] + shot / 30:.3f} then loop words {t0:.3f}-{read['shot'][0]}, "
              f"voice {m['input_i']} LUFS -> -14, {len(words)} words, {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
