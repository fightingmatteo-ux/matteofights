"""Plan reads: crop each notes screenshot to its text and a small black box, at the size it is shown on the reel.

    python -P crop_notes.py <dir with notes-<plan>-dayN.png from tools/planreel/notes_png.cjs>

Writes assets/notes/<same name>. The screenshot is 900 px wide with the text at 40 px; on the reel the box is only as
wide as its longest line and sits over the top of the frame for the second he says the day ("just crop the text plan
and overlay it ... it just shouldn't take up half the whole screen").
"""
import sys
from pathlib import Path
from PIL import Image

SCALE, PAD = 0.76, 30
out = Path(__file__).resolve().parent / "assets/notes"
out.mkdir(parents=True, exist_ok=True)
for f in sorted(Path(sys.argv[1]).glob("notes-*-day*.png")):
    im = Image.open(f).convert("RGB")
    box = im.point(lambda p: 255 if p > 60 else 0).convert("L").getbbox()      # the text
    l, t, r, b = box
    crop = Image.new("RGB", (r - l + 2 * PAD, b - t + 2 * PAD), "black")
    crop.paste(im.crop(box), (PAD, PAD))
    crop = crop.resize((round(crop.width * SCALE), round(crop.height * SCALE)), Image.LANCZOS)
    crop.save(out / f.name)
    print(f.name, crop.size)
