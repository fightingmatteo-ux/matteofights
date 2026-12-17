// The layered look: motion for the plan that layered.py writes.
//   Layered.animate(tl, PLAN, TRACK)
// Two kinds of motion. Timed motion (words coming in, pages, camera) goes on the GSAP timeline. Motion that depends on
// where he is in THIS frame (anchors on his face and hair, the glow on the dark wall, orbiting words, ribbons) is worked
// out from the frame's time in frame(t), so any frame can be drawn on its own and renders repeat exactly.
window.Layered = {
  animate(tl, P, T) {
    const $ = (s) => document.querySelector(s);
    const $$ = (s) => Array.from(document.querySelectorAll(s));
    const q = (id) => "#" + id;
    const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
    const ease = (p) => 1 - Math.pow(1 - clamp(p), 3);
    const at = (t) => Math.max(0, Math.min(T.n - 1, Math.round(t * T.fps)));

    // ---- words
    const IN = 0.3;
    const WFX = {
      none(id, t) { tl.set(q(id), { opacity: 1 }, t); },   // a set, so a word that is up at 0 s is already there on frame 0 (the thumbnail)
      focus(id, t) { tl.fromTo(q(id), { opacity: 0, filter: "blur(14px)", scale: 1.04 }, { opacity: 1, filter: "blur(0px)", scale: 1, duration: IN, ease: "power2.out" }, Math.max(0, t - 0.05)); },
      deep(id, t) { tl.fromTo(q(id), { opacity: 0, filter: "blur(22px)", scale: 1.14 }, { opacity: 1, filter: "blur(0px)", scale: 1, duration: 0.38, ease: "power2.out" }, Math.max(0, t - 0.05)); },
      rise(id, t) { tl.fromTo(q(id), { opacity: 0, y: 46, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.34, ease: "expo.out" }, Math.max(0, t - 0.05)); },
      // lands fast, but never shows an oversized half-visible frame on the way in (read frame by frame, 2026-12-17: at 30 fps a
      // 1.9x start gave exactly one giant smeared frame, which reads as a glitch, not a hit)
      slam(id, t) { tl.fromTo(q(id), { opacity: 0, scale: 1.22, filter: "blur(5px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.13, ease: "power3.out" }, Math.max(0, t - 0.05)); },
      drop(id, t) { tl.fromTo(q(id), { opacity: 0, y: -260, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.16, ease: "power3.in" }, Math.max(0, t - 0.16)); },
      jab(id, t) {
        tl.fromTo(q(id), { opacity: 0, x: -520, skewX: -30, scaleX: 1.35, filter: "blur(16px)" }, { opacity: 1, x: 26, skewX: 0, scaleX: 1, filter: "blur(0px)", duration: 0.18, ease: "power3.out" }, Math.max(0, t - 0.16));
        tl.to(q(id), { x: 0, duration: 0.18, ease: "power2.out" }, t + 0.02);
      },
      shrink(id, t) {   // the word says "smaller": it arrives big and settles small
        tl.fromTo(q(id), { opacity: 0, scale: 1.45, filter: "blur(12px)", transformOrigin: "50% 0%" }, { opacity: 1, scale: 1.45, filter: "blur(0px)", duration: 0.12, ease: "power2.out" }, Math.max(0, t - 0.05));
        tl.to(q(id), { scale: 0.6, duration: 0.5, ease: "expo.inOut" }, t + 0.12);
      },
      through(id, t) {  // flies forward at the camera (the punch-through hook word)
        tl.fromTo(q(id), { opacity: 1, scale: 0.92, y: 0, filter: "blur(8px)" }, { scale: 1.26, y: 70, filter: "blur(0px)", duration: 0.16, ease: "power3.out" }, t);
        tl.to(q(id), { scale: 1.14, y: 56, duration: 0.3, ease: "power2.out" }, t + 0.16);
      },
      type(id, t) {
        tl.fromTo(q(id), { opacity: 0 }, { opacity: 1, duration: 0.01 }, Math.max(0, t - 0.02));
        $$(q(id) + " .ly-c").forEach((c, i) => tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: 0.01 }, Math.max(0, t - 0.02) + i * 0.028));
      },
    };
    P.items.forEach((it) => {
      tl.set(q(it.id), { autoAlpha: 1 }, it.t0);
      it.words.forEach((w) => (WFX[w.fx] || WFX.focus)(w.id, Math.max(it.t0, w.s)));
      if (it.out === "blur") tl.to(q(it.id), { opacity: 0, filter: "blur(16px)", scale: 1.03, duration: 0.18, ease: "power1.in" }, Math.max(it.t0 + 0.2, it.t1 - 0.18));
      if (it.out === "drop") tl.to(q(it.id), { opacity: 0, y: 120, filter: "blur(10px)", duration: 0.2, ease: "power2.in" }, Math.max(it.t0 + 0.2, it.t1 - 0.2));
      tl.set(q(it.id), { autoAlpha: 0 }, it.t1);
    });

    // ---- the wall: dark world (a glow that follows him), pages (flat colour, optional silhouette)
    P.worlds.forEach((w) => {
      tl.set("#ly-dark", { opacity: w.mode === "dark" ? 1 : 0 }, w.t);
      tl.set("#ly-vig", { opacity: w.mode === "dark" ? 1 : 0 }, w.t);
    });
    P.pages.forEach((p) => {
      tl.set("#ly-page", { opacity: 1, backgroundColor: p.bg }, p.t0);
      tl.set("#ly-page", { opacity: 0 }, p.t1);
      if (p.sil) { tl.set("#fg-wrap", { filter: "brightness(0)" }, p.t0); tl.set("#fg-wrap", { filter: "none" }, p.t1); }
      if (p.hide) { tl.set("#fg-wrap", { autoAlpha: 0 }, p.t0); tl.set("#fg-wrap", { autoAlpha: 1 }, p.t1); }
      tl.set("#ly-vig", { opacity: 0 }, p.t0);
      if (p.whip) {
        tl.fromTo("#cam-inner", { filter: "blur(22px)" }, { filter: "blur(0px)", duration: 0.14, ease: "power3.out", immediateRender: false }, p.t0);
        if (p.t1 < P.dur - 0.05) tl.fromTo("#cam-inner", { filter: "blur(18px)" }, { filter: "blur(0px)", duration: 0.16, ease: "power2.out", immediateRender: false }, p.t1);
      }
    });
    // after a page the vignette returns if the wall is dark again
    P.pages.forEach((p) => { const w = P.worlds.filter((x) => x.t <= p.t1 + 1e-3).pop(); tl.set("#ly-vig", { opacity: w && w.mode === "dark" ? 1 : 0 }, p.t1); });

    // ---- camera: a slow push on every stretch, punches and flashes on hits
    P.cams.forEach((c, k) => tl.fromTo("#cam-inner", { scale: c.z0 }, { scale: c.z1, duration: c.t1 - c.t0, ease: "none", immediateRender: k === 0 }, c.t0));
    P.punch.forEach((p) => {
      tl.fromTo("#cam", { scale: 1 }, { scale: 1 + p.a, duration: 0.06, ease: "power2.out", immediateRender: false }, p.t);
      tl.to("#cam", { scale: 1, duration: 0.22, ease: "power2.out" }, p.t + 0.06);
    });
    P.flash.forEach((f) => tl.fromTo("#ly-flash", { opacity: f.a }, { opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, f.t));

    // ---- free tweens and sets written by the reel's build.py
    P.sets.forEach((s) => tl.set(s.sel, s.vars, s.t));
    P.tweens.forEach((w) => tl.fromTo(w.sel, w.from, { ...w.to, duration: w.dur, ease: w.ease, immediateRender: w.t === 0 }, w.t));

    // ---- per-frame: anchors, glow, orbits, ribbons
    const aFace = $$(".ly-a-face"), aHair = $$(".ly-a-hair"), dark = $("#ly-dark");
    const orbs = P.orbits.map((o) => ({ ...o, els: o.words.map((w) => ({ ...w, f: $(q(w.id + "f")), b: $(q(w.id + "b")) })) }));
    const ribs = P.ribbons.map((r) => {
      const parts = ["a", "b", "c"].map((s) => ({ k: $(q(r.id + "k" + s)), f: $(q(r.id + "f" + s)) }));
      return { ...r, parts, len: parts[0].k.getTotalLength() };
    });
    const frame = (t) => {
      const f = at(t), x = T.x[f], y = T.y[f], top = T.top[f];
      aFace.forEach((el) => { el.style.transform = `translate(${x}px,${y}px)`; });
      aHair.forEach((el) => { el.style.transform = `translate(${x}px,${top}px)`; });
      // a soft pool of light on the wall behind him, falling to black: neutral, so his own colour stays as filmed
      if (dark) dark.style.background = `radial-gradient(ellipse 760px 900px at ${x}px ${y + 90}px, #f2f2f2 0%, #d2d2d4 22%, #86868a 40%, #3b3b40 58%, #17171a 76%, #0b0b0d 100%)`;
      orbs.forEach((o) => {
        o.els.forEach((w) => {
          const age = t - w.s, gone = t - o.t1;
          if (age < 0 || gone > 0.25) { w.f.style.opacity = 0; w.b.style.opacity = 0; return; }
          const ph = (o.start - w.off + o.speed * (t - o.t0)) * Math.PI / 180;
          const z = Math.sin(ph), px = o.rx * Math.cos(ph), py = o.cy + o.ry * z + o.slope * px;
          // words fade out through the far turn, where the ring's perspective would stack them on top of each other
          const a = clamp(age / 0.14) * (1 - clamp(gone / 0.25)) * clamp((px / o.rx + 0.97) / 0.3);
          const sc = 0.8 + 0.28 * (z + 1) / 2;
          const blur = (1 - clamp(age / 0.22)) * 12 + (z < 0 ? 1.2 : 0) + clamp(gone / 0.25) * 10;
          const tr = `translate(${px.toFixed(1)}px,${py.toFixed(1)}px) translate(-50%,-50%) scale(${sc.toFixed(3)})`;
          const front = z >= 0;
          w.f.style.transform = tr; w.b.style.transform = tr;
          w.f.style.filter = w.b.style.filter = `blur(${blur.toFixed(1)}px)`;
          w.f.style.opacity = front ? a : 0;
          w.b.style.opacity = front ? 0 : a * 0.92;
        });
      });
      ribs.forEach((r) => {
        const L = r.len;
        const head = ease((t - r.t0) / r.draw) * L, tail = ease((t - (r.t1 - r.erase)) / r.erase) * L;
        const on = t >= r.t0 && t < r.t1 && head > tail + 0.5;
        r.parts.forEach((p) => {
          p.k.style.strokeDasharray = on ? `0 ${tail.toFixed(1)} ${(head - tail).toFixed(1)} ${L + 10}` : `0 ${L + 10}`;
          // the front copy shows only the stretches that pass in front of him
          const d = [0]; let pos = 0;   // dash, gap, dash, gap ...
          if (on) r.front.forEach(([a, b]) => {
            const s = Math.max(a * L, tail), e = Math.min(b * L, head);
            if (e > s) { d.push((s - pos).toFixed(1), (e - s).toFixed(1)); pos = e; }
          });
          d.push(L + 10);
          p.f.style.strokeDasharray = d.join(" ");
        });
      });
    };
    const st = { t: 0 };
    tl.to(st, { t: P.dur, duration: P.dur, ease: "none", onUpdate: () => frame(tl.time()) }, 0);
    frame(0);
    window.__layeredFrame = frame;
  },
};
