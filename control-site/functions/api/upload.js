// Footage upload from the phone straight into R2 (binding MEDIA), in parts so files of any size work
// (one request body is capped at 100 MB). Flow:
//   POST {op:"create", name, size, type}                    -> {key, uploadId}
//   PUT  /api/upload?key=..&uploadId=..&part=N  <bytes>      -> {partNumber, etag}   (50 MB parts, from 1)
//   POST {op:"complete", key, uploadId, parts, name, size, note, talking_point} -> {id, started}
//   POST {op:"abort", key, uploadId}
// Guards (2026-12-10): Cloudflare cannot compress video, so big files are refused instead. One upload is capped at
// MAX_PARTS x 50 MB (checked on every part, so a wrong declared size cannot slip past) and everything sitting in
// uploads/ at STORE_CAP, well under R2's free 10 GB. Raw Osmo originals (~4 GB) go through tools/editor/prep.py instead.
import { json, isOwner, startWorkflow } from "../../lib/shared.js";
import { put, now, newId } from "../../lib/db.js";

const PART_MAX = 60 * 1024 * 1024;       // a part is 50 MB; anything bigger is not from the page
const MAX_PARTS = 8;                      // 8 x 50 MB = 400 MB per file
const STORE_CAP = 3 * 1024 ** 3;          // 3 GB total in uploads/
const gb = (n) => (n / 1024 ** 3).toFixed(1);

async function stored(env) {
  let total = 0, cursor;
  do {
    const r = await env.MEDIA.list({ prefix: "uploads/", limit: 1000, cursor });
    for (const o of r.objects) total += o.size;
    cursor = r.truncated ? r.cursor : undefined;
  } while (cursor);
  return total;
}

const safe = (s) => String(s || "clip").replace(/[^\w.\-]+/g, "_").slice(-80);

export async function onRequestPost({ request, env }) {
  if (!(await isOwner(request, env))) return json({ error: "not allowed" }, 403);
  const b = await request.json().catch(() => ({}));
  if (b.op === "create") {
    const size = Number(b.size) || 0;
    if (size > MAX_PARTS * 50 * 1024 * 1024) {
      return json({ error: `${gb(size)} GB is too big for the cockpit (limit 0.4 GB). Use the editor: run tools/editor/prep.py on your PC and cut it at /editor.html. The original never needs uploading.` }, 413);
    }
    const used = await stored(env);
    if (used + size > STORE_CAP) {
      return json({ error: `Upload storage is nearly full (${gb(used)} of ${gb(STORE_CAP)} GB). Clear old uploads before adding more.` }, 507);
    }
    const key = `uploads/${now().slice(0, 10)}/${crypto.randomUUID().slice(0, 8)}-${safe(b.name)}`;
    const mp = await env.MEDIA.createMultipartUpload(key, { httpMetadata: { contentType: b.type || "video/mp4" } });
    return json({ key, uploadId: mp.uploadId });
  }
  if (!String(b.key || "").startsWith("uploads/") || !b.uploadId) return json({ error: "bad key" }, 400);
  const mp = env.MEDIA.resumeMultipartUpload(b.key, b.uploadId);
  if (b.op === "abort") {
    await mp.abort();
    return json({ ok: true });
  }
  if (b.op === "complete") {
    await mp.complete(b.parts);
    const id = newId();
    await put(env, "upload", id, {
      status: "uploaded", key: b.key, name: safe(b.name), size: b.size || 0,
      note: String(b.note || "").slice(0, 2000), talking_point: b.talking_point || null, at: now(),
    });
    let started = true;
    try {
      await startWorkflow(env, "edit-worker.yml");
    } catch {
      started = false;
    }
    return json({ id, started });
  }
  return json({ error: "unknown op" }, 400);
}

export async function onRequestPut({ request, env }) {
  if (!(await isOwner(request, env))) return json({ error: "not allowed" }, 403);
  const u = new URL(request.url);
  const key = u.searchParams.get("key"), uploadId = u.searchParams.get("uploadId"), part = Number(u.searchParams.get("part"));
  if (!key?.startsWith("uploads/") || !uploadId || !(part >= 1)) return json({ error: "bad part" }, 400);
  if (part > MAX_PARTS || Number(request.headers.get("content-length") || 0) > PART_MAX) {
    return json({ error: "file too big for the cockpit (limit 0.4 GB), use tools/editor/prep.py" }, 413);
  }
  const p = await env.MEDIA.resumeMultipartUpload(key, uploadId).uploadPart(part, request.body);
  return json({ partNumber: p.partNumber, etag: p.etag });
}
