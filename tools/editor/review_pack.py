"""Review pack for a rendered reel variant, so reviewers (people or agents, who cannot play video) can judge it.

    python -P tools/editor/review_pack.py production/reels/<slug> A B C [--suffix -final]

Writes production/reels/<slug>/review/:  <V>_open.jpg   the first 3 s, 8 frames (0, .25, .5, 1, 1.5, 2, 2.5, 3 s): the hook
                                         <V>_body.jpg   one frame every 2 s to the end, time burned in
                                         <V>_end.jpg    the last 2 s, 6 frames (the loop back to frame 0)
                                         <V>.md         spoken words with times, cuts, cutaways, cards, keywords, every sound cue
"""
import argparse, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]


def sheet(vid, times, cols, out, w=270):
    """One decode pass: pick the frames nearest the wanted times, burn the time in, tile."""
    sel = "+".join(f"eq(n,{max(0, int(round(t * 30)))})" for t in times)
    h = int(w * 1920 / 1080 / 2) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(vid), "-vf", f"select='{sel}',scale={w}:{h},format=rgb24", "-vsync", "0", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    n = len(raw) // (w * h * 3); rows = (n + cols - 1) // cols
    sh = Image.new("RGB", (w * cols, h * rows))
    for i in range(n):
        im = Image.frombytes("RGB", (w, h), raw[i * w * h * 3: (i + 1) * w * h * 3]); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 62, 13], fill=(0, 0, 0)); d.text((3, 1), f"{sorted(times)[i]:.2f}s", fill=(255, 255, 0))
        sh.paste(im, ((i % cols) * w, (i // cols) * h))
    sh.save(out, quality=86)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("reel"); ap.add_argument("variants", nargs="+"); ap.add_argument("--suffix", default="-final")
    a = ap.parse_args(); reel = Path(a.reel).resolve(); slug = reel.name; out = reel / "review"; out.mkdir(exist_ok=True)
    for V in a.variants:
        vid = ROOT / f"media/{slug}/{slug}-{V}{a.suffix}.mp4"
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(vid)], capture_output=True, text=True).stdout)
        sheet(vid, [0, .25, .5, 1, 1.5, 2, 2.5, 3], 8, out / f"{V}_open.jpg")
        sheet(vid, [t for t in range(4, int(dur), 2)], 8, out / f"{V}_body.jpg")
        sheet(vid, [dur - 2.0, dur - 1.5, dur - 1.0, dur - 0.6, dur - 0.3, dur - 0.07], 6, out / f"{V}_end.jpg")
        edl = json.load(open(reel / f"work/edl_{V}.json", encoding="utf-8")); ev = json.load(open(reel / f"work/events_{V}.json", encoding="utf-8"))
        cues = json.load(open(reel / f"work/sound_{V}.json")) if (reel / f"work/sound_{V}.json").exists() else []
        md = [f"# {slug} variant {V}: {dur:.1f} s, 1080x1920", "", "## Spoken (as transcribed; captions show these words)", ""]
        for s in edl["segments"]:
            ws = [w for w in edl["words"] if w["seg"] == s["i"]]
            md.append(f"- {s['start']:5.2f}-{s['end']:5.2f}  [{s['name']}]  " + " ".join(w["w"].lower() for w in ws))
        md += ["", f"Speech rate: {len(edl['words']) / dur:.2f} words/s. Cuts (jump cuts on the same framing) at: " + ", ".join(f"{j:.1f}" for j in edl.get("joins", [])), "",
               "## Picture events", "", f"- Opening type: {ev['open']}. Hook word punches forward at {ev['hook_punch']} s; hook title clears at {ev['title_end']} s."]
        for n, b in sorted(ev["broll"].items(), key=lambda kv: kv[1]["start"]): md.append(f"- Cutaway '{n}': {b['start']:.2f}-{b['start'] + b['dur']:.2f} s")
        for c in ev["cards"]: md.append(f"- White card {c['t0']:.2f}-{c['t1']:.2f} s, big word {c['word']}" + (" (slam)" if c.get("slam") else ""))
        md.append("- Big red keywords at: " + ", ".join(f"{k['t']:.1f}s ({k['fx']})" for k in ev["keys"]))
        md += ["", "## Sound cues (t, level relative to voice, sound)", ""] + [f"- {c['t']:6.2f}s  {c['gain_db']:6.1f} dB  {c['sound']}" for c in cues]
        (out / f"{V}.md").write_text("\n".join(md), encoding="utf-8"); print(out / f"{V}.md")


if __name__ == "__main__":
    main()
