"""Build the take sheet for the Lomachenko EP 1 reshoot from scripts.json.

    python -P production/reels/2026-12-05-loma-ep1/sheet_build.py

Writes prompter.html next to this file (static HTML from sheet.tpl.html; the script in the
page only handles text size, "got it" marks and stepping take by take).
"""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "scripts.json").read_text(encoding="utf-8"))
tpl = (HERE / "sheet.tpl.html").read_text(encoding="utf-8")


def line(text):
    assert "—" not in text, f"em dash: {text}"
    return re.sub(r"\*([^*]+)\*", r'<b class="kw">\1</b>', html.escape(text, quote=False))


takes, index = [], []
for t in data["takes"]:
    parts = []
    for i, p in enumerate(t["parts"]):
        if i:
            parts.append('<div class="join">No pause, keep going</div>')
        tag = f'<div class="tag">{html.escape(p["tag"])}</div>' if p.get("tag") else ""
        lines = "".join(f"<p>{line(x)}</p>" for x in p["lines"])
        parts.append(f'<div class="part">{tag}<div class="lines">{lines}</div></div>')
    cue = f'<span class="cue">{html.escape(t["cue"])}</span>' if t.get("cue") else ""
    name = html.escape(t["name"])
    takes.append(
        f'  <section class="take" id="take-{t["n"]}" data-name="{name}">\n'
        f'    <div class="num">{t["n"]}</div>\n'
        f'    <div class="body">\n'
        f'      <div class="head"><span class="name">{name}</span>{cue}</div>\n'
        f'      {"".join(parts)}\n'
        f'      <button type="button" class="got" aria-pressed="false">Got it</button>\n'
        f'    </div>\n'
        f'  </section>'
    )
    index.append(f'<a href="#take-{t["n"]}"><b>{t["n"]}</b>{name}</a>')

out = tpl
for key, val in (
    ("<!--TITLE-->", html.escape(data["title"])),
    ("<!--SUB-->", html.escape(data["sub"])),
    ("<!--RULES-->", "".join(f"<li>{html.escape(r)}</li>" for r in data["rules"])),
    ("<!--INDEX-->", "".join(index)),
    ("<!--TAKES-->", "\n".join(takes)),
):
    assert out.count(key) == 1, key
    out = out.replace(key, val)
(HERE / "prompter.html").write_text(out, encoding="utf-8")
print("built", len(data["takes"]), "takes")
