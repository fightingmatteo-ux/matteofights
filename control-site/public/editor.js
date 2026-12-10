/* Cockpit editor: pick lines and keywords on a transcript + timeline. Runs entirely in the browser on a small
   preview (tools/editor/prep.py). Nothing is uploaded; the output is a small edit.json that apply_edit.py turns
   into the real cut on the PC, from the full-size original. */
(() => {
  const $ = (id) => document.getElementById(id);
  const vid = $("vid");
  let words = [], meta = null, clipKey = "", pps = 22;
  let S = fresh();
  let sel = null, cur = null, drag = null, pv = null, stopAt = null;

  function fresh() {
    return { takes: [], variants: { A: [], B: [], C: [] }, keys: {}, hooks: { A: { lead: "", word: "" }, B: { lead: "", word: "" }, C: { lead: "", word: "" } },
             card: { word: "", from: "" }, n: 1 };
  }
  const fmt = (t) => { t = Math.max(0, t || 0); return `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, "0")}`; };
  const tok = (s) => s.toUpperCase().replace(/[^A-Z0-9']/g, "");
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const stem = () => (meta && meta.name ? meta.name.replace(/\.[^.]+$/, "") : "clip");

  // ---------------------------------------------------------------- loading
  async function takeFiles(files) {
    const st = $("loadState"); st.textContent = "";
    let restored = null;
    for (const f of files) {
      const n = f.name.toLowerCase();
      try {
        if (/\.(mp4|mov|webm|m4v)$/.test(n)) { vid.src = URL.createObjectURL(f); vid.dataset.name = f.name; }
        else if (n.endsWith("words.json") || (n.endsWith(".json") && !n.includes("meta") && !n.includes("edit"))) words = normWords(JSON.parse(await f.text()));
        else if (n.includes("meta")) meta = JSON.parse(await f.text());
        else if (n.includes("edit")) restored = JSON.parse(await f.text());
      } catch (e) { st.textContent = `Could not read ${f.name}: ${e.message}`; }
    }
    if (restored) { window.__restore = restored; }
    maybeStart();
  }
  function normWords(j) {
    const arr = Array.isArray(j) ? j : j.words || [];
    return arr.map((w, i) => ({ i, text: String(w.text ?? w.word ?? "").trim(), start: +w.start, end: +w.end })).filter((w) => w.text);
  }
  function maybeStart() {
    if (!words.length || !vid.src) { $("loadState").textContent = [!vid.src && "needs proxy.mp4", !words.length && "needs words.json"].filter(Boolean).join(" and "); return; }
    if (!meta) meta = { name: vid.dataset.name || "clip.mp4", duration: words[words.length - 1].end + 1 };
    clipKey = `editor:${meta.name}:${words.length}`;
    S = fresh();
    try { const saved = localStorage.getItem(clipKey); if (saved) S = { ...fresh(), ...JSON.parse(saved) }; } catch (_) {}
    if (window.__restore && window.__restore.state) S = { ...fresh(), ...window.__restore.state };
    $("loadBox").hidden = true; $("edMain").hidden = false;
    $("clipName").textContent = `${meta.name}${meta.bits ? ` · ${meta.bits}-bit` : ""}${meta.bytes ? ` · original ${(meta.bytes / 1e9).toFixed(1)} GB stays on this PC` : ""}`;
    $("btnExport").disabled = $("btnCopy").disabled = false;
    buildTranscript(); renderAll();
  }
  $("pick").addEventListener("change", (e) => takeFiles([...e.target.files]));
  ["dragover", "drop"].forEach((ev) => document.body.addEventListener(ev, (e) => { e.preventDefault(); if (ev === "drop") takeFiles([...e.dataTransfer.files]); $("loadBox").classList.toggle("drag", ev === "dragover"); }));
  document.body.addEventListener("dragleave", () => $("loadBox").classList.remove("drag"));
  const q = new URLSearchParams(location.search);   // dev / R2: ?video=URL&words=URL&meta=URL
  if (q.get("video") && q.get("words")) {
    (async () => {
      try {
        words = normWords(await (await fetch(q.get("words"))).json());
        if (q.get("meta")) meta = await (await fetch(q.get("meta"))).json();
        vid.src = q.get("video"); vid.dataset.name = (meta && meta.name) || "clip.mp4"; maybeStart();
      } catch (e) { $("loadState").textContent = "Could not load: " + e.message; }
    })();
  }

  // ---------------------------------------------------------------- model
  const takeById = (id) => S.takes.find((t) => t.id === id);
  const rangeTime = (r) => [words[r[0]].start, words[r[1]].end];
  const takeDur = (t) => t.ranges.reduce((s, r) => { const [a, b] = rangeTime(r); return s + (b - a); }, 0);
  const takeText = (t) => t.ranges.map((r) => words.slice(r[0], r[1] + 1).map((w) => w.text).join(" ")).join(" … ");
  function keptSet() { const k = new Set(); S.takes.forEach((t) => t.ranges.forEach(([a, b]) => { for (let i = a; i <= b; i++) k.add(i); })); return k; }
  function save() { try { localStorage.setItem(clipKey, JSON.stringify(S)); } catch (_) {} }

  function makeTake() {
    if (!sel) return;
    const t = { id: "t" + Date.now() + Math.random().toString(36).slice(2, 5), name: "T" + S.n++, ranges: [[sel.a, sel.b]] };
    S.takes.push(t); cur = t.id; changed();
  }
  function addRange(t) {
    if (!sel) return;
    const rs = t.ranges.concat([[sel.a, sel.b]]).sort((x, y) => x[0] - y[0]);
    const out = [];
    for (const r of rs) { const l = out[out.length - 1]; if (l && r[0] <= l[1] + 1) l[1] = Math.max(l[1], r[1]); else out.push([r[0], r[1]]); }
    t.ranges = out; cur = t.id; changed();
  }
  function cutOut() {
    if (!sel) return;
    for (const t of S.takes) {
      const out = [];
      for (const [a, b] of t.ranges) {
        if (sel.b < a || sel.a > b) { out.push([a, b]); continue; }
        if (a < sel.a) out.push([a, sel.a - 1]);
        if (b > sel.b) out.push([sel.b + 1, b]);
      }
      t.ranges = out;
    }
    const gone = new Set(S.takes.filter((t) => !t.ranges.length).map((t) => t.id));
    S.takes = S.takes.filter((t) => !gone.has(t.id));
    for (const v of Object.keys(S.variants)) S.variants[v] = S.variants[v].filter((id) => !gone.has(id));
    changed();
  }
  function toggleKey() {
    if (!sel) return;
    const idx = []; for (let i = sel.a; i <= sel.b; i++) idx.push(i);
    const all = idx.every((i) => S.keys[i]);
    idx.forEach((i) => { if (all) delete S.keys[i]; else S.keys[i] = true; });
    changed();
  }
  function changed() { save(); renderAll(); }

  // ---------------------------------------------------------------- transcript
  let wordEls = [];
  function buildTranscript() {
    const root = $("transcript"); root.textContent = ""; wordEls = [];
    let p = null, prev = null;
    words.forEach((w) => {
      const gap = prev ? w.start - prev.end : 99;
      if (!p || gap > 0.55 || (/[.?!]$/.test(prev.text) && gap > 0.3)) {
        const row = el("div", "ed-p"); const ts = el("span", "ed-ts", fmt(w.start)); ts.onclick = () => seek(w.start - 0.05);
        p = el("div", "ed-words"); row.append(ts, p); root.append(row);
      }
      const b = el("button", "w", w.text); b.dataset.i = w.i; b.type = "button"; p.append(b, document.createTextNode(" ")); wordEls[w.i] = b; prev = w;
    });
  }
  const wi = (e) => { const b = e.target.closest && e.target.closest(".w"); return b ? +b.dataset.i : null; };
  $("transcript").addEventListener("pointerdown", (e) => {
    const i = wi(e); if (i == null) return;
    if (e.shiftKey && sel) { sel = { a: Math.min(sel.a, i), b: Math.max(sel.b, i) }; paintSel(); return; }
    drag = { from: i, moved: false }; sel = { a: i, b: i }; paintSel();
  });
  $("transcript").addEventListener("pointerover", (e) => {
    if (!drag) return; const i = wi(e); if (i == null || i === drag.from && !drag.moved) return;
    drag.moved = true; sel = { a: Math.min(drag.from, i), b: Math.max(drag.from, i) }; paintSel();
  });
  window.addEventListener("pointerup", () => { if (drag && !drag.moved) seek(words[drag.from].start - 0.05); drag = null; });

  function paintSel() {
    wordEls.forEach((b, i) => b.classList.toggle("sel", !!sel && i >= sel.a && i <= sel.b));
    const has = !!sel;
    ["btnTake", "btnAddTo", "btnKey", "btnCut"].forEach((id) => ($(id).disabled = !has));
    $("selText").textContent = has ? `${sel.b - sel.a + 1} word${sel.b > sel.a ? "s" : ""} · ${fmt(words[sel.a].start)} to ${fmt(words[sel.b].end)} · "${words.slice(sel.a, Math.min(sel.b, sel.a + 9) + 1).map((w) => w.text).join(" ")}${sel.b - sel.a > 9 ? " …" : ""}"`
      : "Click a word to jump there. Drag or shift-click to select a line.";
    drawTimeline(true);
  }
  function paintWords() {
    const k = keptSet();
    wordEls.forEach((b, i) => { b.classList.toggle("kept", k.has(i)); b.classList.toggle("key", !!S.keys[i]); });
  }

  // ---------------------------------------------------------------- timeline
  function drawTimeline(selOnly) {
    const dur = meta.duration || vid.duration || words[words.length - 1].end;
    const tl = $("tl"); const W = Math.ceil(dur * pps) + 20;
    if (selOnly) {
      let s = tl.querySelector(".tl-sel");
      if (!sel) { if (s) s.remove(); return; }
      if (!s) { s = el("div", "tl-sel"); tl.append(s); }
      s.style.left = words[sel.a].start * pps + "px"; s.style.width = Math.max(2, (words[sel.b].end - words[sel.a].start) * pps) + "px"; return;
    }
    tl.textContent = ""; tl.style.width = W + "px";
    const step = pps >= 40 ? 1 : pps >= 14 ? 5 : 10;
    for (let t = 0; t <= dur; t += step) { const k = el("div", "tl-tick"); k.style.left = t * pps + "px"; k.append(el("span", null, fmt(t))); tl.append(k); }
    words.forEach((w, i) => { const d = el("div", "tl-word" + (S.keys[i] ? " key" : "")); d.style.left = w.start * pps + "px"; d.style.width = Math.max(2, (w.end - w.start) * pps - 1) + "px"; d.title = w.text; tl.append(d); });
    S.takes.forEach((t) => t.ranges.forEach((r) => {
      const [a, b] = rangeTime(r); const d = el("div", "tl-take" + (cur === t.id ? " sel" : ""), t.name);
      d.style.left = a * pps + "px"; d.style.width = Math.max(10, (b - a) * pps) + "px";
      d.onclick = (e) => { e.stopPropagation(); cur = t.id; seek(a); renderAll(); }; tl.append(d);
    }));
    const h = el("div", "tl-head"); h.id = "tlHead"; tl.append(h); drawTimeline(true);
  }
  $("tl").addEventListener("click", (e) => { const r = $("tl").getBoundingClientRect(); seek((e.clientX - r.left) / pps); });
  $("zoom").addEventListener("input", (e) => { pps = +e.target.value; drawTimeline(); });

  // ---------------------------------------------------------------- takes / variants / hooks
  function renderTakes() {
    const box = $("takeList"); box.textContent = "";
    if (!S.takes.length) box.append(el("p", "ed-hint", "Nothing kept yet. Select a line in the transcript and press Enter."));
    S.takes.forEach((t) => {
      const c = el("div", "take" + (cur === t.id ? " sel" : ""));
      const top = el("div", "take-top");
      const nm = el("input"); nm.type = "text"; nm.value = t.name; nm.onchange = () => { t.name = nm.value.trim() || t.name; changed(); }; nm.spellcheck = false;
      top.append(nm, el("span", "dur", takeDur(t).toFixed(1) + "s"));
      const txt = el("div", "take-text", takeText(t));
      const btns = el("div", "take-btns");
      ["A", "B", "C"].forEach((v) => { const on = S.variants[v].includes(t.id); const ch = el("button", "chip" + (on ? " on" : ""), v);
        ch.title = on ? `Remove from ${v}` : `Add to ${v}`; ch.onclick = () => { S.variants[v] = on ? S.variants[v].filter((x) => x !== t.id) : S.variants[v].concat(t.id); changed(); }; btns.append(ch); });
      const go = el("button", "chip", "show"); go.onclick = () => { cur = t.id; const [r0] = t.ranges; sel = { a: r0[0], b: t.ranges[t.ranges.length - 1][1] }; seek(words[r0[0]].start - 0.05); renderAll(); paintSel(); wordEls[r0[0]].scrollIntoView({ block: "center" }); };
      const pl = el("button", "chip", "play"); pl.onclick = () => playSegs([{ name: t.name, segs: segsOf(t) }]);
      const del = el("button", "chip", "delete"); del.onclick = () => { S.takes = S.takes.filter((x) => x !== t); for (const v of Object.keys(S.variants)) S.variants[v] = S.variants[v].filter((id) => id !== t.id); changed(); };
      btns.append(go, pl, del);
      c.append(top, txt, btns); c.onclick = (e) => { if (e.target === c || e.target === txt) { cur = t.id; renderAll(); } }; box.append(c);
    });
  }
  function renderVariants() {
    const box = $("variantList"); box.textContent = "";
    ["A", "B", "C"].forEach((v) => {
      const row = el("div", "vrow"); const h = el("h3", null, "Variant " + v);
      const total = S.variants[v].reduce((s, id) => s + (takeById(id) ? takeDur(takeById(id)) : 0), 0);
      h.append(el("span", "est", total ? total.toFixed(1) + "s" : "empty")); row.append(h);
      S.variants[v].forEach((id, k) => {
        const t = takeById(id); if (!t) return;
        const it = el("div", "vitem"); it.append(el("span", null, `${k + 1}. ${t.name} · ${takeDur(t).toFixed(1)}s`));
        const ctl = el("span", "ctl");
        const mv = (d) => () => { const a = S.variants[v]; const j = k + d; if (j < 0 || j >= a.length) return; [a[k], a[j]] = [a[j], a[k]]; changed(); };
        const up = el("button", null, "▲"), dn = el("button", null, "▼"), rm = el("button", null, "✕");
        up.onclick = mv(-1); dn.onclick = mv(1); rm.onclick = () => { S.variants[v].splice(k, 1); changed(); }; up.title = "Earlier"; dn.title = "Later"; rm.title = "Remove";
        ctl.append(up, dn, rm); it.append(ctl); row.append(it);
      });
      box.append(row);
    });
  }
  function renderHooks() {
    const box = $("hookList"); box.textContent = "";
    ["A", "B", "C"].forEach((v) => {
      const h = el("div", "hook"); h.append(el("h3", null, "Hook " + v + " on screen"));
      const lead = el("input"); lead.type = "text"; lead.placeholder = "small lines, split with |   e.g. NOT TRAINING|TO"; lead.value = S.hooks[v].lead; lead.spellcheck = false;
      const word = el("input"); word.type = "text"; word.placeholder = "big word behind your head   e.g. FIGHT."; word.value = S.hooks[v].word; word.spellcheck = false;
      lead.onchange = () => { S.hooks[v].lead = lead.value; save(); }; word.onchange = () => { S.hooks[v].word = word.value; save(); };
      h.append(lead, word); box.append(h);
    });
    $("cardWord").value = S.card.word; $("cardFrom").value = S.card.from;
  }
  $("cardWord").onchange = (e) => { S.card.word = e.target.value; save(); };
  $("cardFrom").onchange = (e) => { S.card.from = e.target.value; save(); };

  function renderAll() { paintWords(); renderTakes(); renderVariants(); renderHooks(); drawTimeline(); paintSel(); }

  // ---------------------------------------------------------------- playback
  function seek(t) { vid.currentTime = Math.max(0, t); }
  function segsOf(t) { return t.ranges.map(([a, b]) => ({ s: Math.max(0, words[a].start - 0.06), e: words[b].end + 0.16 })); }
  function playSegs(items) {   // [{name, segs}]: plays the cut straight from the preview, skipping the gaps
    const segs = items.flatMap((x) => x.segs); if (!segs.length) return;
    pv = { segs, i: 0, label: items.length === 1 ? items[0].name : "" }; stopAt = null; seek(segs[0].s); vid.play();
  }
  document.querySelectorAll("[data-pv]").forEach((b) => b.addEventListener("click", () => {
    const v = b.dataset.pv; const ts = S.variants[v].map(takeById).filter(Boolean);
    if (!ts.length) { $("pvState").textContent = `Variant ${v} is empty`; return; }
    playSegs(ts.map((t) => ({ name: v, segs: segsOf(t) }))); pv.label = v;
  }));
  $("pvStop").onclick = () => { pv = null; vid.pause(); $("pvState").textContent = ""; };
  $("btnPlay").onclick = togglePlay;
  function togglePlay() {
    if (!vid.paused) { vid.pause(); return; }
    pv = null; if (sel && !drag) { seek(words[sel.a].start - 0.05); stopAt = words[sel.b].end + 0.2; } else stopAt = null; vid.play();
  }
  $("rate").onchange = (e) => (vid.playbackRate = +e.target.value);
  $("scrub").addEventListener("input", (e) => seek((+e.target.value / 1000) * (vid.duration || meta.duration)));
  vid.addEventListener("play", () => ($("btnPlay").textContent = "Pause")); vid.addEventListener("pause", () => ($("btnPlay").textContent = "Play"));

  let lastI = -1;
  function nowWord(t) { let lo = 0, hi = words.length - 1, r = -1; while (lo <= hi) { const m = (lo + hi) >> 1; if (words[m].start <= t) { r = m; lo = m + 1; } else hi = m - 1; } return r; }
  function frame() {
    if (words.length && !$("edMain").hidden) {
      const t = vid.currentTime, d = vid.duration || meta.duration;
      if (pv) {
        const s = pv.segs[pv.i];
        if (s && t >= s.e - 0.02) { pv.i++; if (pv.i >= pv.segs.length) { pv = null; vid.pause(); $("pvState").textContent = "done"; } else seek(pv.segs[pv.i].s); }
        else if (s && t < s.s - 0.3) seek(s.s);
        if (pv) $("pvState").textContent = `${pv.label || "take"} · ${pv.i + 1}/${pv.segs.length}`;
      } else if (stopAt != null && t >= stopAt) { vid.pause(); stopAt = null; }
      $("timeNow").textContent = fmt(t); $("scrub").value = Math.round((t / d) * 1000);
      const h = $("tlHead"); if (h) { h.style.left = t * pps + "px"; const sc = $("tlScroll"); if (!vid.paused && (t * pps < sc.scrollLeft || t * pps > sc.scrollLeft + sc.clientWidth - 40)) sc.scrollLeft = t * pps - 40; }
      const i = nowWord(t);
      if (i !== lastI) { if (wordEls[lastI]) wordEls[lastI].classList.remove("now"); if (wordEls[i]) wordEls[i].classList.add("now"); lastI = i; }
      const kf = $("keyflash"); const on = i >= 0 && S.keys[i] && t <= words[i].end + 0.25 && !vid.paused;
      kf.classList.toggle("on", !!on); if (on) kf.textContent = tok(words[i].text);
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);

  // ---------------------------------------------------------------- toolbar, keys, popup
  $("btnTake").onclick = makeTake; $("btnKey").onclick = toggleKey; $("btnCut").onclick = cutOut;
  $("btnAddTo").onclick = (e) => {
    const pop = $("pop"); pop.textContent = "";
    if (!S.takes.length) { pop.append(el("button", null, "No takes yet")); }
    S.takes.forEach((t) => { const b = el("button", null, `${t.name} · ${takeText(t).slice(0, 28)}`); b.onclick = () => { addRange(t); pop.hidden = true; }; pop.append(b); });
    const r = e.target.getBoundingClientRect(); pop.style.left = Math.min(r.left, innerWidth - 200) + "px"; pop.style.top = r.bottom + 6 + "px"; pop.hidden = false; e.stopPropagation();
  };
  document.addEventListener("click", () => ($("pop").hidden = true));
  document.addEventListener("keydown", (e) => {
    if ((e.target.matches && e.target.matches("input,select,textarea")) || $("edMain").hidden) return;
    if (e.code === "Space") { e.preventDefault(); togglePlay(); }
    else if (e.key === "Enter") { e.preventDefault(); makeTake(); }
    else if (e.key.toLowerCase() === "k") toggleKey();
    else if (e.key === "Delete" || e.key === "Backspace") { e.preventDefault(); cutOut(); }
    else if (e.key === "ArrowLeft") seek(vid.currentTime - (e.shiftKey ? 3 : 0.5));
    else if (e.key === "ArrowRight") seek(vid.currentTime + (e.shiftKey ? 3 : 0.5));
    else if (e.key === "Escape") { sel = null; paintSel(); }
  });

  // ---------------------------------------------------------------- export
  function exportJson() {
    const name = (id) => takeById(id).name;
    const names = S.takes.map((t) => t.name);
    if (new Set(names).size !== names.length) { alert("Two takes have the same name. Rename one."); return null; }
    return {
      version: 1, tool: "cockpit-editor",
      source: { name: meta.name, duration: meta.duration, fps: meta.fps || null, bits: meta.bits || null, bytes: meta.bytes || null, path: meta.source || null },
      takes: S.takes.map((t) => ({ name: t.name, ranges: t.ranges.map(([a, b]) => ({ a, b, start: words[a].start, end: words[b].end, text: words.slice(a, b + 1).map((w) => w.text).join(" ") })) })),
      variants: Object.fromEntries(Object.entries(S.variants).filter(([, ids]) => ids.length).map(([v, ids]) => [v, ids.filter(takeById).map(name)])),
      keys: Object.keys(S.keys).map(Number).sort((x, y) => x - y).map((i) => ({ i, w: tok(words[i].text), t: words[i].start })),
      hooks: Object.fromEntries(Object.entries(S.hooks).filter(([, h]) => h.lead || h.word).map(([v, h]) => [v, { lead: h.lead.split("|").map((x) => x.trim()).filter(Boolean), word: h.word.trim() }])),
      card: S.card.word ? { word: tok(S.card.word), from: tok(S.card.from) } : null,
      state: S,
    };
  }
  $("btnExport").onclick = () => {
    const j = exportJson(); if (!j) return;
    const a = el("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify(j, null, 1)], { type: "application/json" })); a.download = stem() + ".edit.json"; a.click();
  };
  $("btnCopy").onclick = async () => { const j = exportJson(); if (!j) return; await navigator.clipboard.writeText(JSON.stringify(j, null, 1)); $("btnCopy").textContent = "Copied"; setTimeout(() => ($("btnCopy").textContent = "Copy"), 1400); };
})();
