"""The layered look: Matteo cut out of his own footage, so the edit happens in the space around him.

A reel's build.py makes one Reel, describes the edit in calls (world, text, page, orbit, ribbon, captions ...) and
writes index.html for HyperFrames. Everything is placed against his face and hair, frame by frame (track.py), and sits
either BEHIND him (under the cut-out) or IN FRONT of him. Worked example: production/reels/2026-12-17-layered-look/.
README.md in this folder explains the look and each building block.

    L = layered.Reel(edl, track, "A")
    L.world(0, "light"); L.world(3.45, "dark")
    L.text([[("why", 17.27), ("would", 17.51)]], t0=17.2, t1=19, layer="back", anchor="hair", y=-120, px=90)
    L.page(10.56, 12.92, bg="paper", silhouette=True)
    open("index.html", "w").write(L.render(template, extra))

Layers: "back" (behind him), "front" (in front of him), "top" (over the cutaways too), "over" (outside the camera: it
does not move with the push; for tags that stay put).
Anchors: "hair" = (centre of his face, top of his hair), "face" = (centre of his face, eye line), "frame" = (0, 0).
x / y are pixels from the anchor (A-roll pixels, 1080 x 1920). Times are seconds on the cut.
"""
import html
import json
import shutil
from pathlib import Path

KIT = Path(__file__).resolve().parent
ED = KIT.parent / "editorial"
INK, WHITE, RED, PAPER = "#0B0B0D", "#FFFFFF", "#E8112D", "#F2EEE6"
FONTS = {"sans": "'Geist', sans-serif", "serif": "'Instrument Serif', serif", "mono": "'Geist Mono', monospace"}   # single quotes: these go inside style="..."
WEIGHT = {"sans": 800, "serif": 400, "mono": 500}
SFX_DUR = {"tick": 0.07, "key": 0.45, "whoom": 0.6, "shimmer": 0.35, "sub": 1.4, "rewind": 0.63, "punch": 0.34,
           "impact": 0.9, "exhale": 1.0, "data": 0.484}


class Reel:
    def __init__(self, edl, track, variant="A"):
        self.d, self.trk, self.V = edl, track, variant
        self.dur = edl["duration"]
        self.layers = {l: {a: [] for a in ("frame", "face", "hair")} for l in ("back", "front", "top", "over")}
        self.world_html, self.over_html, self.audio = [], [], []
        self.P = {"dur": self.dur, "items": [], "orbits": [], "ribbons": [], "tweens": [], "sets": [], "cams": [], "worlds": [],
                  "pages": [], "punch": [], "flash": []}
        self._worlds, self._n, self._sfx = [], 0, []
        self.cut_html, self.cuts = [], []

    # ---- helpers
    def _id(self, p="t"):
        self._n += 1
        return f"{p}{self._n}"

    def at(self, t, key):
        """Tracked value (x, y, top, chin, w, l, r) at time t."""
        f = max(0, min(self.trk["n"] - 1, round(t * self.trk["fps"])))
        return self.trk[key][f]

    def span(self, key, t0, t1, fn=min):
        f0, f1 = max(0, round(t0 * self.trk["fps"])), min(self.trk["n"], round(t1 * self.trk["fps"]) + 1)
        return fn(self.trk[key][f0:f1])

    def world_at(self, t):
        m = "light"
        for wt, wm in self._worlds:
            if wt <= t + 1e-6:
                m = wm
        return m

    def ink(self, t):
        """Type colour that reads on the wall at time t."""
        return INK if self.world_at(t) == "light" else WHITE

    def sfx(self, name, t, vol=0.3):
        self._sfx.append((name, max(0.0, t), vol))

    def tween(self, sel, frm, to, t, dur, ease="power2.out"):
        self.P["tweens"].append({"sel": sel, "from": frm, "to": to, "t": round(max(0, t), 3), "dur": round(dur, 3), "ease": ease})

    def set(self, sel, vars_, t):
        self.P["sets"].append({"sel": sel, "vars": vars_, "t": round(max(0, t), 3)})

    def raw(self, markup, layer="front", anchor="frame"):
        self.layers[layer][anchor].append(markup)

    # ---- the wall behind him
    def world(self, t, mode):
        """"light" = the wall as filmed. "dark" = the wall falls to black with a glow that follows him (he keeps his own colour)."""
        self._worlds.append((t, mode))
        self._worlds.sort()
        self.P["worlds"].append({"t": round(t, 3), "mode": mode})

    def page(self, t0, t1, bg="paper", silhouette=True, whip=False, sound=True, him=None):
        """The wall becomes a flat page (paper / ink / red). him: "silhouette" = he is a black cut-out shape on it,
        "colour" = he stays as filmed, "none" = he is not there at all (a pure type page: use it over any stretch
        where he is reading). silhouette=True/False is the short form of the first two.
        whip=True blurs the cut in and out; off by default: frame by frame it leaves smeared frames, some of them his face."""
        color = {"paper": PAPER, "ink": INK, "red": RED, "white": WHITE}.get(bg, bg)
        him = him or ("silhouette" if silhouette else "colour")
        self.P["pages"].append({"t0": round(t0, 3), "t1": round(t1, 3), "bg": color, "sil": him == "silhouette", "hide": him == "none", "whip": whip})
        if sound:
            self.sfx("whoom", t0 - 0.18, 0.3)

    def cutaway(self, name, start, dur, whip=False):
        """A clip at assets/broll/b_<name>.mp4 (SDR bt709, 1080x1920) over everything inside the camera. Type that runs
        over it goes in layer="top". Returns its (start, end)."""
        cid = f"br-{name}-{len(self.cut_html)}"
        self.cut_html.append(f'<video id="{cid}" class="clip full ly-broll" src="assets/broll/b_{name}.mp4" data-start="{start:.3f}" '
                             f'data-duration="{dur:.3f}" data-track-index="{4 + len(self.cut_html) % 2}" muted playsinline></video>')
        if whip and start > 0.05:
            self.tween(f"#{cid}", {"filter": "blur(18px)", "scale": 1.08}, {"filter": "blur(0px)", "scale": 1}, start, 0.14, "power3.out")
        self.cuts.append((round(start, 3), round(start + dur, 3), name))
        return start, start + dur

    def face_spans(self):
        """Stretches where his face is on screen: not under a cutaway and not on a page that hides or blackens him."""
        hidden = sorted([(a, b) for a, b, _ in self.cuts] + [(p["t0"], p["t1"]) for p in self.P["pages"] if p["sil"] or p["hide"]])
        out, t = [], 0.0
        for a, b in hidden:
            if a > t + 1e-3: out.append((round(t, 3), round(a, 3)))
            t = max(t, b)
        if t < self.dur - 1e-3: out.append((round(t, 3), round(self.dur, 3)))
        return out

    # ---- type
    def text(self, lines, t0, t1, layer="front", anchor="hair", x=0, y=0, px=78, font="sans", color=None, weight=None,
             align="center", valign="center", rot=(0, 0, 0), fx="focus", out="blur", lh=1.0, ls=None, shadow=None, cls="", gap=None):
        """lines: a list of lines, each a list of words (display, time[, {font, px, color, weight, fx, dy}]). A word
        comes in at its time with its effect: focus (blur to sharp), deep (slow focus pull), slam, rise, drop, jab,
        shrink, type (letter by letter), through (flies forward at the camera), none. out: blur | cut | drop."""
        tid = self._id()
        color = color or self.ink(t0)
        words, rows = [], []
        for li, line in enumerate(lines):
            if isinstance(line, str):
                line = [(line, t0)]
            spans = []
            for wi, wd in enumerate(line):
                disp, ts, st = wd[0], wd[1], (wd[2] if len(wd) > 2 else {})
                wid = f"{tid}w{len(words)}"
                wfx = st.get("fx", fx)
                style = ""
                if st.get("font"): style += f"font-family:{FONTS[st['font']]};font-weight:{st.get('weight', WEIGHT[st['font']])};"
                elif st.get("weight"): style += f"font-weight:{st['weight']};"
                if st.get("font") == "serif": style += "font-style:italic;letter-spacing:-0.02em;"
                if st.get("font") == "mono": style += "letter-spacing:0.02em;"
                if st.get("px"): style += f"font-size:{st['px']}px;"
                if st.get("color"): style += f"color:{st['color']};"
                if st.get("dy"): style += f"top:{st['dy']}px;"
                inner = ("".join(f'<span class="ly-c">{"&nbsp;" if c == " " else html.escape(c)}</span>' for c in disp) if wfx == "type" else html.escape(disp))   # a plain space collapses in an inline-block
                spans.append(f'<span id="{wid}" class="ly-w" style="{style}">{inner}</span>')
                words.append({"id": wid, "s": round(ts, 3), "fx": wfx})
            rows.append(f'<div class="ly-ln">{" ".join(spans)}</div>')
        fam = FONTS[font]
        st = (f"font-family:{fam};font-size:{px}px;color:{color};font-weight:{weight or WEIGHT[font]};line-height:{lh};"
              + ("font-style:italic;letter-spacing:-0.02em;" if font == "serif" else "")
              + ("letter-spacing:0.02em;" if font == "mono" else "")
              + (f"letter-spacing:{ls};" if ls else "") + (f"text-shadow:{shadow};" if shadow else "") + (f"row-gap:{gap}px;" if gap else ""))
        tx = {"center": "-50%", "left": "0%", "right": "-100%"}[align]
        ty = {"center": "-50%", "top": "0%", "bottom": "-100%"}[valign]
        rx, ry, rz = rot
        self.layers[layer][anchor].append(
            f'<div class="ly-pos" style="left:{x}px;top:{y}px"><div class="ly-al" style="transform:translate({tx},{ty}) rotateX({rx}deg) rotateY({ry}deg) rotateZ({rz}deg);'
            f'transform-origin:{ {"center": "50%", "left": "0%", "right": "100%"}[align]} 50%"><div id="{tid}" class="ly-it ly-{align} {cls}" style="{st}">{"".join(rows)}</div></div></div>')
        self.P["items"].append({"id": tid, "t0": round(max(0, t0), 3), "t1": round(t1, 3), "out": out, "words": words})
        return tid

    def captions(self, words, keys=(), show=None, broll=(), until=None, y=-150, px=74, key_px=170, key_font="serif", maxw=4, tilt=12):
        """The transcription, word for word, as short phrases pinned above his hair. Phrases alternate a slight 3D
        turn left / right; a keyword gets its own line (serif italic, red). Over a cutaway they sit on the frame, white.
        until: the last phrase is gone by then (when authored type takes over)."""
        import sys
        sys.path.insert(0, str(ED))
        import plan as edplan
        show = show or {}
        in_br = lambda t: any(a <= t < b for a, b in broll)
        for w in words:
            w["br"] = in_br(w["s"])
        phs = edplan.phrases(words, set(keys), maxw=maxw)
        for i, ph in enumerate(phs):
            nxt = phs[i + 1][0]["s"] if i + 1 < len(phs) else self.dur
            t0, t1 = ph[0]["s"] - 0.06, min(nxt + 0.03, ph[-1]["e"] + 0.7)
            if until: t1 = min(t1, until)
            disp = lambda w: show.get(w["w"], edplan.KEEP.get(w["w"], w["w"].lower()))
            lead, key, tail = [], None, []
            for w in ph:
                if w["w"] in keys and key is None: key = w
                elif key is None: lead.append(w)
                else: tail.append(w)
            lines = []
            if lead: lines.append([(disp(w), w["s"]) for w in lead])
            if key:
                kpx = min(key_px, int(900 / (0.42 * max(1, len(disp(key))))))
                lines.append([(disp(key), key["s"], {"font": key_font, "px": kpx, "color": RED, "fx": "deep"})])
                self.sfx("key", key["s"] - 0.04, 0.3)
            if tail: lines.append([(disp(w), w["s"]) for w in tail])
            self.sfx("tick", ph[0]["s"] - 0.05, 0.2)
            if ph[0]["br"]:
                for b0, b1 in broll:
                    if b0 <= ph[0]["s"] < b1: t1 = min(t1, b1 - 0.02)
                self.text(lines, t0, t1, layer="top", anchor="frame", x=540, y=400, px=px, weight=700, color=WHITE, lh=1.0,
                          ls="-0.035em", shadow="0 2px 6px rgba(0,0,0,.9), 0 0 24px rgba(0,0,0,.75)")
                continue
            for b0, b1 in broll:
                if t0 < b0 < t1: t1 = b0 - 0.02
            side = -1 if i % 2 == 0 else 1
            top = self.span("top", t0, t1) - self.at(t0, "top")      # the highest his hair gets while the phrase is up
            self.text(lines, t0, t1, layer="front", anchor="hair", x=side * 70, y=y + top, px=px, weight=700, valign="bottom", lh=0.98,
                      ls="-0.035em", rot=(0, side * tilt, -side * 1.5), color=self.ink(t0),
                      shadow=("0 0 18px rgba(255,255,255,.7)" if self.world_at(t0) == "light" else "0 2px 18px rgba(0,0,0,.6)"))

    # ---- words that circle his head: behind his hair on the far side, in front of it on the near side
    def orbit(self, words, t1, cy=-30, rx=400, ry=90, px=64, font="sans", color=None, speed=120, start=35, slope=0.0, gap=44, weight=700):
        """words: (display, time). The ring turns at `speed` deg/s; each word shows from its time, starting near the
        front right and passing behind him on the left. cy = ring centre below the top of his hair (px)."""
        oid = self._id("o")
        color = color or self.ink(words[0][1])
        st = (f"font-family:{FONTS[font]};font-size:{px}px;font-weight:{weight};color:{color};"
              + ("font-style:italic;" if font == "serif" else "letter-spacing:-0.035em;"))
        ws, off = [], 0.0
        for i, (disp, ts) in enumerate(words):
            width = (0.5 if font == "serif" else 0.56) * px * len(disp)
            off += (width / 2) / rx * 57.3
            for lay in ("back", "front"):
                self.layers[lay]["hair"].append(f'<span id="{oid}w{i}{lay[0]}" class="ly-orb" style="{st}">{html.escape(disp)}</span>')
            ws.append({"id": f"{oid}w{i}", "s": round(ts, 3), "off": round(off, 2)})
            off += (width / 2 + gap) / rx * 57.3
        self.P["orbits"].append({"t0": round(words[0][1], 3), "t1": round(t1, 3), "cy": cy, "rx": rx, "ry": ry, "speed": speed, "start": start,
                                 "slope": slope, "words": ws})

    # ---- a ribbon that passes behind him and in front of him
    def ribbon(self, t0, t1, path, front=(), draw=0.9, erase=0.35, color=RED, width=46, anchor="face"):
        """path: an SVG path in anchor pixels. front: [(a, b)] stretches of it (0..1) that pass in FRONT of him; the
        rest runs behind. It draws itself on from t0 and wipes off before t1."""
        rid = self._id("r")
        def svg(suffix, shadow):
            return (f'<svg class="ly-rib" width="10" height="10" style="overflow:visible;position:absolute;left:0;top:0;{shadow}">'
                    f'<path id="{rid}{suffix}a" d="{path}" fill="none" stroke="#7d0718" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
                    f'<path id="{rid}{suffix}b" d="{path}" fill="none" stroke="{color}" stroke-width="{width - 8}" stroke-linecap="round" stroke-linejoin="round"/>'
                    f'<path id="{rid}{suffix}c" d="{path}" fill="none" stroke="#ff5a70" stroke-opacity="0.45" stroke-width="{max(3, width // 4)}" stroke-linecap="round" '
                    f'transform="translate(0,-{width // 6})"/></svg>')
        self.layers["back"][anchor].append(svg("k", ""))
        self.layers["front"][anchor].append(svg("f", "filter:drop-shadow(0 14px 18px rgba(0,0,0,.45));"))
        self.P["ribbons"].append({"id": rid, "t0": round(t0, 3), "t1": round(t1, 3), "draw": draw, "erase": erase, "front": [list(f) for f in front]})

    # ---- camera
    def cam(self, t0, t1, z0=1.0, z1=1.04):
        self.P["cams"].append({"t0": round(t0, 3), "t1": round(t1, 3), "z0": z0, "z1": z1})

    def punch(self, t, amount=0.035):
        self.P["punch"].append({"t": round(t, 3), "a": amount})

    def flash(self, t, amount=0.3):
        self.P["flash"].append({"t": round(t, 3), "a": amount})

    # ---- output
    def install(self, reel="."):
        """Fonts + the editorial kit's sounds into the reel's assets. Returns (css, js) to inline."""
        reel = Path(reel)
        (reel / "assets/fonts").mkdir(parents=True, exist_ok=True)
        (reel / "assets/sfx/ed").mkdir(parents=True, exist_ok=True)
        for f in (KIT / "fonts").glob("*.woff2"):
            shutil.copy(f, reel / "assets/fonts" / f.name)
        shutil.copy(ED / "fonts/Geist-latin.woff2", reel / "assets/fonts/Geist-latin.woff2")
        for f in (ED / "sfx").glob("*.wav"):
            shutil.copy(f, reel / "assets/sfx/ed" / f.name)
        return (KIT / "layered.css").read_text(encoding="utf-8"), (KIT / "layered.js").read_text(encoding="utf-8")

    def audio_html(self, track0=20):
        out = []
        for n, (f, t, v) in enumerate(sorted(self._sfx, key=lambda x: x[1])):
            if t >= self.dur - 0.05: continue
            out.append(f'<audio id="ly-sfx{n}" src="assets/sfx/ed/{f}.wav" data-start="{t:.3f}" data-duration="{min(SFX_DUR[f], self.dur - t):.3f}" '
                       f'data-track-index="{track0 + n % 6}" data-volume="{v}"></audio>')
        return "\n      ".join(out)

    def fill(self):
        lay = lambda l: "\n".join(f'<div class="ly-anc ly-a-{a}">{"".join(self.layers[l][a])}</div>' for a in ("frame", "face", "hair"))
        t = self.trk
        trk = {k: t[k] for k in ("fps", "n", "x", "y", "top", "chin", "w", "l", "r")}
        return {"LY_BACK": lay("back"), "LY_FRONT": lay("front"), "LY_TOP": lay("top"), "LY_OVER": lay("over"), "LY_PLAN": json.dumps(self.P, separators=(",", ":")),
                "LY_TRACK": json.dumps(trk, separators=(",", ":")), "LY_AUDIO": self.audio_html(), "DUR": f"{self.dur:.3f}",
                "BROLL": "\n        ".join(self.cut_html)}
