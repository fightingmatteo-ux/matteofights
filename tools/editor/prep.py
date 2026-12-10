"""Step 1 of the cockpit editor: make a small preview + transcript from a big original, on this PC.

    python -P tools/editor/prep.py "C:/path/DJI_xxx.MP4" [--out DIR] [--lut grade.cube] [--model medium.en]

The original (a 4 GB Osmo file is normal) never leaves this machine. Writes DIR (default: next to the original,
<stem>.edit/):
    proxy.mp4    540 px wide, ~1-2 MB per 10 s: what the cockpit editor plays (open it at control.matteofights.me/editor.html)
    words.json   word-level transcript [{text,start,end}] on the ORIGINAL's timeline
    voice.wav    the untouched voice, mono 48 kHz (assemble.py voice, cut snapping)
    meta.json    source path, size, duration, fps, pixel format, colour tags (so a 10-bit/D-Log file is recognised)
Then in the editor: pick lines/keywords, export edit.json, and run apply_edit.py (cuts + grades only what you kept).
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd[:4]))} ...\n{r.stderr[-1200:]}")
    return r.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out")
    ap.add_argument("--lut", help="optional .cube applied to the PREVIEW only (D-Log looks flat; the editor needs to judge faces)")
    ap.add_argument("--gamma", type=float, default=1.0, help="preview brightness lift after the LUT (D-Log 2 clips shot dark: 0.65)")
    ap.add_argument("--model", default="medium.en")
    a = ap.parse_args()
    src = Path(a.video).resolve()
    out = (Path(a.out) if a.out else src.with_suffix("").parent / (src.stem + ".edit")).resolve()
    out.mkdir(parents=True, exist_ok=True)

    j = json.loads(run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(src)]))
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    fps = eval(v.get("avg_frame_rate", "30/1") or "30/1") if "/" in v.get("avg_frame_rate", "") else 30
    pix = v.get("pix_fmt", "")
    meta = dict(source=str(src), name=src.name, bytes=src.stat().st_size, duration=float(j["format"]["duration"]),
                width=v["width"], height=v["height"], fps=round(fps, 3), codec=v.get("codec_name"), pix_fmt=pix,
                bits=10 if "10" in pix or "12" in pix else 8, transfer=v.get("color_transfer"),
                tags={k: x for k, x in {**j["format"].get("tags", {}), **v.get("tags", {})}.items()
                      if "gamma" in k.lower() or "color" in k.lower() or "lens" in k.lower()})
    json.dump(meta, open(out / "meta.json", "w"), indent=1)
    print(f"{src.name}: {meta['width']}x{meta['height']} {meta['bits']}-bit {meta['codec']} {meta['duration']:.1f}s {meta['bytes'] / 1e6:.0f} MB")

    scale = "scale='if(gt(iw,ih),-2,540)':'if(gt(iw,ih),540,-2)':flags=bicubic"
    if a.lut:   # D-Log looks flat and dark: apply the DJI LUT (+ a gamma lift) to the PREVIEW only, so faces can be judged
        shutil.copy(a.lut, out / "preview.cube")      # relative name: a drive-letter colon breaks ffmpeg's filter parser
        vf = ["scale=in_range=tv:in_color_matrix=bt709:out_range=pc,format=gbrp16le", "lut3d=file=preview.cube:interp=tetrahedral",
              "scale=out_color_matrix=bt709:out_range=tv", scale, "format=yuv420p", f"eq=gamma={a.gamma}"]
    else:
        vf = [scale, "format=yuv420p"]
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(out / "voice.wav")])
    env = {**os.environ, "HF_HUB_OFFLINE": "1"}   # cached whisper; the Hub lookup crashes on this PC (see memory)
    print(run([sys.executable, "-P", str(ROOT / "production/editing/reel-kit/scripts/transcribe.py"), str(out / "voice.wav"),
               str(out / "words.json"), a.model], env=env)[-600:])
    print(f"preview {(out / 'proxy.mp4').stat().st_size / 1e6:.1f} MB -> {out}")


if __name__ == "__main__":
    main()
