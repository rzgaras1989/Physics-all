// Session, settings, encrypted content and admin edits.
import { rpc } from './api.js';

const LS = {
  get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
  del(k) { try { localStorage.removeItem(k); } catch {} },
};
export { LS };

export const BASE = new URL('../../', import.meta.url).href; // site root (works under /physics-all/)

// ---------------------------------------------------------------- device + session
export function deviceId() {
  let d = LS.get('pa.dev');
  if (!d) {
    d = (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(16).slice(2));
    LS.set('pa.dev', d);
  }
  return d;
}
export const session = {
  get() { return LS.get('pa.sess', null); },
  set(s) { LS.set('pa.sess', s); },
  clear() { LS.del('pa.sess'); keyCache = null; },
  isAdmin() { return this.get()?.role === 'admin'; },
};
export function authArgs() {
  const s = session.get() || {};
  return s.role === 'admin' ? { p_token: s.token } : { p_code: s.code, p_device: deviceId() };
}

// ---------------------------------------------------------------- settings
const DEF = { theme: 'light', fs: 14, font: 'vazir', ptrColor: '#e11d48', ptrSize: 'm', seenInstall: false, skPause: 'off' };
export const settings = {
  all() { return { ...DEF, ...LS.get('pa.set', {}) }; },
  get(k) { return this.all()[k]; },
  set(k, v) { const a = this.all(); a[k] = v; LS.set('pa.set', a); applySettings(); },
};
export function applySettings() {
  const s = settings.all();
  const root = document.documentElement;
  root.dataset.theme = s.theme;
  root.style.setProperty('--fs', s.fs + 'px');
  window.dispatchEvent(new Event('pa-settings'));
  const fonts = { vazir: '"Vazirmatn",sans-serif', naskh: '"Naskh","Vazirmatn",serif', kufi: '"Kufi","Vazirmatn",sans-serif' };
  root.style.setProperty('--kfont', fonts[s.font] || fonts.vazir);
  document.querySelector('meta[name=theme-color]')?.setAttribute('content', s.theme === 'dark' ? '#0b1a45' : '#102a6b');
}

// ---------------------------------------------------------------- crypto
let keyCache = null;
async function aesKey() {
  if (keyCache) return keyCache;
  const s = session.get();
  if (!s?.key) throw new Error('nokey');
  const raw = Uint8Array.from(atob(s.key), c => c.charCodeAt(0));
  keyCache = await crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['decrypt']);
  return keyCache;
}
async function decryptBuf(buf) {
  const key = await aesKey();
  const iv = buf.slice(0, 12);
  return crypto.subtle.decrypt({ name: 'AES-GCM', iv }, key, buf.slice(12));
}
async function gunzip(buf) {
  const ds = new DecompressionStream('gzip');
  const stream = new Blob([buf]).stream().pipeThrough(ds);
  return new Response(stream).text();
}
async function fetchBin(path) {
  const r = await fetch(BASE + path, { cache: 'no-cache' });
  if (!r.ok) throw new Error('fetch ' + path);
  return r.arrayBuffer();
}
export async function loadJSON(path) {
  const buf = await fetchBin(path);
  const plain = await decryptBuf(buf);
  return JSON.parse(await gunzip(plain));
}

// ---------------------------------------------------------------- content
let indexCache = null;
const secCache = new Map();
export async function contentIndex() {
  if (!indexCache) indexCache = await loadJSON('c/index.bin');
  return indexCache;
}
export async function sectionData(id) {
  if (secCache.has(id)) return secCache.get(id);
  let d;
  if (id.startsWith('c')) d = { blocks: [], toc: [] }; // custom section created by admin
  else d = await loadJSON(`c/${id}.bin`);
  secCache.set(id, d);
  return d;
}

// ---------------------------------------------------------------- downloads (PDF / Word, encrypted like everything else)
export async function downloadsIndex() { return loadJSON('d/index.bin'); }
export async function downloadBlob(file, ext, mime) {
  const buf = await fetchBin(`d/${file}.${ext}.bin`);
  const plain = await decryptBuf(buf);
  return new Blob([plain], { type: mime });
}

// ---------------------------------------------------------------- media
const mediaUrls = new Map();
export async function mediaUrl(name) {
  if (mediaUrls.has(name)) return mediaUrls.get(name);
  const p = (async () => {
    if (name.startsWith('db:')) {
      const id = +name.slice(3);
      const cacheKey = BASE + '__db_media/' + id;
      let blob = null;
      try {
        const c = await caches.open('pa-dbmedia');
        const hit = await c.match(cacheKey);
        if (hit) blob = await hit.blob();
      } catch {}
      if (!blob) {
        const r = await rpc('pa_media_get', { p_id: id, ...authArgs() });
        if (!r) throw new Error('nomedia');
        const bin = Uint8Array.from(atob(r.data), ch => ch.charCodeAt(0));
        blob = new Blob([bin], { type: r.mime });
        try { const c = await caches.open('pa-dbmedia'); await c.put(cacheKey, new Response(blob)); } catch {}
      }
      return URL.createObjectURL(blob);
    }
    const buf = await fetchBin(`m/${name}.bin`);
    const plain = await decryptBuf(buf);
    return URL.createObjectURL(new Blob([plain], { type: 'image/webp' }));
  })();
  mediaUrls.set(name, p);
  p.catch(() => mediaUrls.delete(name));
  return p;
}
export function loadImage(img, name) {
  const fig = img.closest('figure');
  fig?.classList.add('loading');
  mediaUrl(name).then(u => { img.src = u; }).catch(() => {}).finally(() => fig?.classList.remove('loading'));
}

// ---------------------------------------------------------------- admin edits
// `ev` is a server-side version number bumped on every admin change; when it moves we refetch.
let editsCache = null;
export async function fetchEdits(force = false) {
  if (editsCache && !force) return editsCache;
  try {
    editsCache = await rpc('pa_get_edits', authArgs());
    LS.set('pa.edits', editsCache);
  } catch {
    editsCache = LS.get('pa.edits', { edits: [], sections: [] });
  }
  return editsCache;
}
export function localEv() { return +(cachedEdits().ev || cachedEdits().v || 0); }
export function cachedEdits() { return editsCache || LS.get('pa.edits', { edits: [], sections: [] }); }

// Apply edits (insert / replace / delete) to a cloned block tree.
export function applyEdits(blocks, edits, { admin = false } = {}) {
  const root = structuredClone(blocks);
  const index = new Map();
  const walk = (arr) => {
    arr.forEach((b, i) => {
      index.set(b.id, { arr, b });
      if (b.kids) walk(b.kids);
      if (b.rows) b.rows.forEach(r => r.forEach(c => walk(c.kids || (c.kids = []))));
    });
  };
  walk(root);
  for (const e of edits) {
    const d = e.data || {};
    if (e.op === 'ins') {
      const nb = { ...(d.block || {}), id: 'e' + e.id, _edit: e.id, _new: true };
      if (e.target === '^') { root.unshift(nb); index.set(nb.id, { arr: root, b: nb }); continue; }
      const t = index.get(e.target);
      if (!t) { root.push(nb); index.set(nb.id, { arr: root, b: nb }); continue; }
      const i = t.arr.indexOf(t.b);
      t.arr.splice(i + 1, 0, nb);
      index.set(nb.id, { arr: t.arr, b: nb });
      if (nb.kids) walk(nb.kids);
    } else if (e.op === 'rep') {
      const t = index.get(e.target);
      if (!t) continue;
      const i = t.arr.indexOf(t.b);
      const nb = { ...t.b, ...(d.block || {}), id: t.b.id, _rep: e.id };
      t.arr[i] = nb;
      index.set(nb.id, { arr: t.arr, b: nb });
    } else if (e.op === 'del') {
      const t = index.get(e.target);
      if (!t) continue;
      if (admin) t.b._hidden = e.id;
      else t.arr.splice(t.arr.indexOf(t.b), 1);
    }
  }
  return root;
}

// ---------------------------------------------------------------- progress
export const progress = {
  get(id) { return LS.get('pa.pos', {})[id] || null; },
  set(id, v) { const a = LS.get('pa.pos', {}); a[id] = v; LS.set('pa.pos', a); },
};
