"""Draws the spectrogram sheet for sound_review.py (needs Pillow; run by the system python)."""
import sys
import numpy as np
from PIL import Image, ImageDraw

z = np.load(sys.argv[1]); dur = float(z["dur"]); Wd, Hd = 1800, 420
img = Image.fromarray(z["S"]).resize((Wd, Hd)).convert("RGB")
cv = Image.new("RGB", (Wd, Hd + 70), (12, 12, 12)); cv.paste(img, (0, 40)); d = ImageDraw.Draw(cv)
x = lambda s: int(s / dur * Wd)
for ti, tk in zip(z["t"], z["talk"]):
    if tk: d.line([x(ti), 30, x(ti + 0.1), 30], fill=(120, 255, 160), width=8)
for s in z["flagged"]: d.rectangle([x(s), 40, x(s + 1), Hd + 40], outline=(255, 220, 0), width=2)
for i, (ct, cn) in enumerate(zip(z["cue_t"], z["cue_n"])):
    d.line([x(ct), 40, x(ct), Hd + 40], fill=(255, 60, 60), width=1); d.text((x(ct) + 2, Hd + 44 + (i % 2) * 11), str(cn), fill=(255, 140, 140))
for s in range(0, int(dur) + 1, 2): d.text((x(s) + 1, 2), f"{s}s", fill=(200, 200, 200))
d.text((Wd - 330, 14), "green = he is talking, red = cue, yellow = masking risk", fill=(200, 200, 200))
cv.save(sys.argv[2])
