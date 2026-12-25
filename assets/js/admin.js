// Teacher panels opened from Settings: student codes, stats, sections/edits, Supabase+GitHub sync & backup, password.
// Every action is sent to Supabase at once — there is no "save" step. Each change bumps the server version,
// so all phones refresh by themselves, and GitHub keeps an hourly encrypted copy (branch "backup").
import { icon } from './icons.js';
import { rpc } from './api.js';
import { $, $$, h, esc, modal, toast, confirmBox, promptBox, fmtTime } from './ui.js';
import { session, contentIndex, cachedEdits, fetchEdits, localEv, downloadsIndex, downloadBlob } from './store.js';
import { GRADE_NAMES } from './art.js';

const tok = () => session.get().token;
const A = (fn, args = {}) => rpc(fn, { p_token: tok(), ...args });
const REPO = 'rzgaras1989/Physics-all';
const RAW_BACKUP = `https://raw.githubusercontent.com/${REPO}/backup/physics-all-backup.b64`;
let ctx = null;

const PANELS = { codes, stats, content, sync, sec, dl };
const TITLES = { codes: 'کۆدی قوتابیان', stats: 'ئامار', content: 'بەش و دەستکارییەکان', sync: 'Supabase و GitHub', sec: 'وشەی نهێنی', dl: 'داگرتنی PDF و Word' };

export function openPanel(name, c) {
  ctx = c;
  const body = h('<div class="panel"><div class="empty-note"><div class="spin"></div></div></div>');
  const m = modal({ title: TITLES[name], body, wide: true });
  m.el.querySelector('.sheet').classList.add('panel-sheet');
  const run = () => PANELS[name](body, m).catch((ex) => {
    console.error(ex);
    body.innerHTML = `<div class="empty-note">${icon('refresh')}<p>نەتوانرا زانیارییەکان بهێنرێن. ئینتەرنێتەکەت بپشکنە.</p><button class="btn sm again">دووبارە</button></div>`;
    $('.again', body).onclick = run;
  });
  run();
  return m;
}

function copy(t) {
  if (navigator.clipboard?.writeText) navigator.clipboard.writeText(t).then(() => toast('لەبەرگیرایەوە ✓'), () => fallbackCopy(t));
  else fallbackCopy(t);
}
function fallbackCopy(t) {
  const ta = h('<textarea style="position:fixed;opacity:0"></textarea>');
  ta.value = t; document.body.appendChild(ta); ta.select();
  try { document.execCommand('copy'); toast('لەبەرگیرایەوە ✓'); } catch { toast(t, 8000); }
  ta.remove();
}
async function shareText(title, t) {
  if (navigator.share) { try { await navigator.share({ title, text: t }); return; } catch (e) { if (e?.name === 'AbortError') return; } }
  copy(t);
}
const saved = () => toast('پاشەکەوت کرا ✓ (Supabase)');

// ---------------------------------------------------------------- student codes
const FILTERS = [['all', 'هەموو'], ['new', 'بەکارنەهاتوو'], ['used', 'بەکارهاتوو'], ['off', 'ڕاگیراو']];
async function codes(body) {
  let list = await A('pa_admin_codes');
  let filter = 'all', q = '', mode = 'n';
  body.innerHTML = `
    <div class="card pad cd-sum"></div>
    <div class="card pad gen">
      <h4>${icon('plus')} دروستکردنی کۆدی نوێ</h4>
      <div class="seg gm"><button data-m="n" class="on">بە ژمارە</button><button data-m="names">بە ناوی قوتابیان</button></div>
      <div class="g-n"><div class="row"><input class="inp n" type="number" min="1" max="300" value="1" dir="ltr" inputmode="numeric" style="max-width:110px;text-align:center"><span class="muted">کۆد</span><span class="spacer"></span><button class="btn primary go">${icon('spark')} دروستکردن</button></div></div>
      <div class="g-names" hidden><textarea class="inp nms" rows="5" placeholder="ئاری ئەحمەد&#10;شیلان کەریم&#10;…"></textarea>
        <p class="muted small">هەر ناوێک لە دێڕێک؛ بۆ هەر قوتابییەک کۆدێکی 6 ژمارەیی دروست دەبێت.</p>
        <button class="btn primary go2" style="width:100%">${icon('spark')} دروستکردن بۆ هەموو ناوەکان</button></div>
      <div class="newcodes" hidden></div>
      <p class="muted small" style="margin:8px 0 0">هەر کۆدێک لەسەر یەکەم مۆبایل کە پێی دەچێتە ژوورەوە قوفڵ دەبێت. ئەگەر قوتابی مۆبایلەکەی گۆڕی، «گۆڕینی مۆبایل» دابگرە.</p>
    </div>
    <div class="cd-tools">
      <input class="inp q" type="search" placeholder="گەڕان بە ناو یان کۆد…">
      <div class="seg flt">${FILTERS.map(([k, l]) => `<button data-f="${k}" class="${k === 'all' ? 'on' : ''}">${l}</button>`).join('')}</div>
      <div class="row" style="gap:6px"><button class="btn sm soft cpall">${icon('copy')} لەبەرگرتنەوەی لیست</button><button class="btn sm soft shall">${icon('share')} ناردن</button><span class="spacer"></span><button class="btn sm ghost rf" title="نوێکردنەوە">${icon('refresh')}</button></div>
    </div>
    <div class="codes"></div>`;
  const reload = async () => { list = await A('pa_admin_codes'); draw(); };
  const visible = () => list.filter((c) => {
    if (filter === 'new' && (c.devices > 0 || !c.active)) return false;
    if (filter === 'used' && !(c.devices > 0)) return false;
    if (filter === 'off' && c.active) return false;
    return !q || `${c.name} ${c.code} ${c.note || ''}`.toLowerCase().includes(q.toLowerCase());
  });
  const line = (c) => `${c.name ? c.name + ': ' : ''}${c.code}`;
  const draw = () => {
    const used = list.filter((c) => c.devices > 0).length, off = list.filter((c) => !c.active).length;
    $('.cd-sum', body).innerHTML = `<div class="stats4">
      <div class="stat"><b>${list.length}</b><span>هەموو</span></div>
      <div class="stat"><b>${list.length - off}</b><span>چالاک</span></div>
      <div class="stat"><b>${used}</b><span>بەکارهاتوو</span></div>
      <div class="stat"><b>${off}</b><span>ڕاگیراو</span></div></div>`;
    const box = $('.codes', body);
    const rows = visible();
    box.innerHTML = rows.length ? '' : `<p class="muted" style="text-align:center;padding:16px">هیچ کۆدێک نییە</p>`;
    for (const c of rows) {
      const st = !c.active ? ['off', 'ڕاگیراو'] : c.devices > 0 ? ['used', `بەکارهاتووە · ${c.devices}/${c.max_devices || '∞'} مۆبایل`] : ['new', 'بەکارنەهاتووە'];
      const card = h(`<div class="code-card ${c.active ? '' : 'is-off'}">
        <div class="cc-top">
          <span class="cc-code" dir="ltr">${esc(c.code)}</span>
          <div class="cc-who"><b>${esc(c.name || 'بێ ناو')}</b><small><span class="chip ${st[0]}">${st[1]}</span>${+c.opens ? ` · ${c.opens} جار کردنەوە` : ''}${c.last_seen ? ` · <span dir="ltr">${fmtTime(c.last_seen)}</span>` : ''}</small></div>
          ${+c.unread ? `<span class="badge-dot show">${c.unread}</span>` : ''}
        </div>
        <div class="cc-act">
          <button data-k="copy">${icon('copy')}<span>کۆپی</span></button>
          <button data-k="label">${icon('edit')}<span>ناو</span></button>
          <button data-k="toggle">${icon(c.active ? 'lock' : 'check')}<span>${c.active ? 'ڕاگرتن' : 'چالاککردن'}</span></button>
          <button data-k="reset" ${c.devices > 0 ? '' : 'disabled'}>${icon('device')}<span>گۆڕینی مۆبایل</span></button>
          <button data-k="msg">${icon('chat')}<span>نامە</span></button>
          <button data-k="more">${icon('dots')}</button>
        </div></div>`);
      card.addEventListener('click', async (e) => {
        const k = e.target.closest('[data-k]')?.dataset.k;
        if (!k) return;
        try {
          if (k === 'copy') return copy(line(c));
          if (k === 'msg') return import('./chat.js').then((m) => m.openAdminChat(c.code));
          if (k === 'label') {
            const v = await promptBox('ناوی قوتابی', c.name || '', { placeholder: 'بۆ نموونە: ئاری ئەحمەد' });
            if (v == null) return;
            await set(c.code, 'label', v.trim()); c.name = v.trim(); saved(); draw(); return;
          }
          if (k === 'toggle') {
            if (c.active && !(await confirmBox(`کۆدی ${c.code}${c.name ? ' (' + c.name + ')' : ''} ڕابگیرێت؟ قوتابییەکە ناتوانێت بچێتە ژوورەوە.`, { ok: 'ڕاگرتن', danger: true }))) return;
            await set(c.code, c.active ? 'off' : 'on'); c.active = !c.active; saved(); draw(); return;
          }
          if (k === 'reset') {
            if (!(await confirmBox(`مۆبایلی تۆمارکراوی ${c.name || c.code} لادەبرێت و کۆدەکە لەسەر مۆبایلی نوێ کار دەکات. بەردەوام بیت؟`, { ok: 'گۆڕینی مۆبایل' }))) return;
            await set(c.code, 'reset'); c.devices = 0; toast('مۆبایل لابرا ✓ — ئێستا دەتوانێت لە مۆبایلی نوێ بچێتە ژوورەوە'); draw(); return;
          }
          if (k === 'more') return more(c, () => reload());
        } catch (ex) { console.error(ex); toast('هەڵە ڕوویدا؛ ئینتەرنێت بپشکنە'); }
      });
      box.appendChild(card);
    }
  };
  const set = async (code, action, label = null) => {
    const r = await A('pa_admin_code_set', { p_code: code, p_action: action, p_label: label });
    if (!r?.ok) throw new Error(r?.err || 'err');
  };
  const showNew = (arr) => {
    const nb = $('.newcodes', body);
    nb.hidden = false;
    const txt = arr.map((c) => `${c.name ? c.name + ': ' : ''}${c.code}`).join('\n');
    nb.innerHTML = `<div class="nc-h">${icon('check')} ${arr.length} کۆدی نوێ دروست کرا و پاشەکەوت کرا</div>
      <div class="nc-list">${arr.map((c) => `<div><span dir="ltr">${esc(c.code)}</span><b>${esc(c.name || '')}</b></div>`).join('')}</div>
      <div class="row" style="gap:6px"><button class="btn sm primary c1">${icon('copy')} لەبەرگرتنەوە</button><button class="btn sm soft s1">${icon('share')} ناردن</button></div>`;
    $('.c1', nb).onclick = () => copy(txt);
    $('.s1', nb).onclick = () => shareText('کۆدی فیزیا', txt);
  };
  const gen = async (n, names) => {
    const r = await A('pa_admin_code_gen', { p_n: n, p_names: names });
    if (!r?.ok) { toast(r?.err === 'bad' ? 'ژمارە دەبێت لە نێوان 1 و 300 بێت' : 'هەڵە ڕوویدا'); return; }
    showNew(r.codes);
    await reload();
  };
  $('.gm', body).onclick = (e) => {
    const b = e.target.closest('[data-m]');
    if (!b) return;
    mode = b.dataset.m;
    $$('.gm button', body).forEach((x) => x.classList.toggle('on', x === b));
    $('.g-n', body).hidden = mode !== 'n';
    $('.g-names', body).hidden = mode === 'n';
  };
  $('.go', body).onclick = async (e) => {
    const n = Math.max(1, Math.min(300, +$('.n', body).value || 1));
    const btn = e.currentTarget; btn.disabled = true; try { await gen(n, []); } finally { btn.disabled = false; }
  };
  $('.go2', body).onclick = async (e) => {
    const names = $('.nms', body).value.split('\n').map((x) => x.trim()).filter(Boolean).slice(0, 300);
    if (!names.length) { toast('ناوەکان بنووسە'); return; }
    const btn = e.currentTarget; btn.disabled = true; try { await gen(names.length, names); $('.nms', body).value = ''; } finally { btn.disabled = false; }
  };
  $('.q', body).oninput = (e) => { q = e.target.value.trim(); draw(); };
  $('.flt', body).onclick = (e) => {
    const b = e.target.closest('[data-f]');
    if (!b) return;
    filter = b.dataset.f;
    $$('.flt button', body).forEach((x) => x.classList.toggle('on', x === b));
    draw();
  };
  $('.cpall', body).onclick = () => copy(visible().filter((c) => c.active).map(line).join('\n'));
  $('.shall', body).onclick = () => shareText('کۆدی فیزیا', visible().filter((c) => c.active).map(line).join('\n'));
  $('.rf', body).onclick = () => reload().then(() => toast('نوێ کرایەوە'));
  draw();
}
function more(c, done) {
  const body = h(`<div class="more">
    <div class="set-row"><div class="lbl">ژمارەی مۆبایل<small>چەند مۆبایل دەتوانن ئەم کۆدە بەکاربهێنن</small></div>
      <div class="seg mx">${[1, 2, 3, 5].map((n) => `<button data-v="${n}" class="${(c.max_devices || 1) === n ? 'on' : ''}">${n}</button>`).join('')}</div></div>
    <div class="set-row"><div class="lbl">مۆبایلە تۆمارکراوەکان</div><button class="btn sm soft dv">${icon('device')} بینین</button></div>
    <div class="set-row"><div class="lbl">سڕینەوەی کۆد<small>کۆد و نامەکانی بە یەکجاری دەسڕێنەوە</small></div><button class="btn sm danger del">${icon('trash')} سڕینەوە</button></div>
  </div>`);
  const m = modal({ title: `کۆدی ${c.code}${c.name ? ' — ' + c.name : ''}`, body });
  $('.mx', body).onclick = async (e) => {
    const b = e.target.closest('[data-v]');
    if (!b) return;
    const r = await A('pa_admin_code_set', { p_code: c.code, p_action: 'max', p_label: b.dataset.v }).catch(() => null);
    if (!r?.ok) { toast('هەڵە ڕوویدا'); return; }
    $$('.mx button', body).forEach((x) => x.classList.toggle('on', x === b));
    saved(); done();
  };
  $('.dv', body).onclick = () => devices(c, done);
  $('.del', body).onclick = async () => {
    if (!(await confirmBox(`کۆدی ${c.code}${c.name ? ' (' + c.name + ')' : ''} و نامەکانی بە یەکجاری بسڕدرێتەوە؟`, { ok: 'سڕینەوە', danger: true }))) return;
    const r = await A('pa_admin_code_set', { p_code: c.code, p_action: 'del' }).catch(() => null);
    if (!r?.ok) { toast('هەڵە ڕوویدا'); return; }
    toast('سڕایەوە ✓'); m.close(); done();
  };
}
async function devices(c, done) {
  const body = h('<div><p class="muted">…</p></div>');
  modal({ title: `مۆبایلەکانی ${c.name || c.code}`, body, onClose: done });
  const draw = async () => {
    const arr = await A('pa_admin_devices', { p_code: c.code });
    body.innerHTML = arr.length ? '' : '<p class="muted">هیچ مۆبایلێک تۆمار نەکراوە</p>';
    for (const d of arr) {
      const ua = d.ua || '';
      const kind = /iphone|ipad/i.test(ua) ? 'iPhone / iPad' : /android/i.test(ua) ? 'Android' : /windows/i.test(ua) ? 'Windows' : /mac/i.test(ua) ? 'Mac' : 'ئامێر';
      const it = h(`<div class="thread"><span class="av">${icon('device')}</span><span class="tx"><b dir="ltr" style="text-align:end">${kind}</b><span>یەکەم جار: <b dir="ltr">${fmtTime(d.first_seen)}</b> · دوایین: <b dir="ltr">${fmtTime(d.last_seen)}</b></span></span><button class="btn sm danger">${icon('trash')} لابردن</button></div>`);
      $('button', it).onclick = async () => { await A('pa_admin_device_delete', { p_id: d.id }); toast('لابرا ✓'); draw(); };
      body.appendChild(it);
    }
  };
  draw().catch(() => { body.innerHTML = '<p class="err">هەڵە</p>'; });
}

// ---------------------------------------------------------------- stats
async function sectionNames() {
  const idx = await contentIndex();
  const names = Object.fromEntries(idx.sections.map((x) => [x.id, `${x.kicker} — ${x.title}`]));
  for (const x of cachedEdits().sections || []) names[x.id] = names[x.id] || x.title;
  return names;
}
async function stats(body) {
  const [s, names] = await Promise.all([A('pa_admin_stats'), sectionNames()]);
  ctx?.setUnread?.(+s.unread || 0);
  const card = (n, l, ic) => `<div class="stat big">${icon(ic)}<b>${n ?? 0}</b><span>${l}</span></div>`;
  const views = Object.entries(s.views || {}).sort((a, b) => b[1] - a[1]);
  const maxV = Math.max(1, ...views.map((v) => v[1]));
  body.innerHTML = `
    <div class="cards">
      ${card(s.codes, 'هەموو کۆدەکان', 'key')}${card(s.active, 'کۆدی چالاک', 'check')}
      ${card(s.devices, 'مۆبایلی تۆمارکراو', 'device')}${card(s.online7, 'چالاک لە 7 ڕۆژدا', 'spark')}
      ${card(s.today, 'قوتابیی ئەمڕۆ', 'users')}${card(s.unread, 'نامەی نەخوێندراو', 'chat')}
      ${card(s.messages, 'هەموو نامەکان', 'send')}${card(s.edits, 'دەستکاریی ناوەڕۆک', 'edit')}
    </div>
    <div class="card pad"><h4>${icon('book')} بینینی بەشەکان</h4>${views.length ? views.map(([k, n]) => `<div class="bar-row"><span>${esc(names[k] || k)}</span><i style="--p:${(n / maxV) * 100}%"></i><b>${n}</b></div>`).join('') : '<p class="muted">هێشتا هیچ بینینێک نییە</p>'}</div>
    <div class="card pad"><h4>${icon('users')} دوایین چالاکییەکان</h4><div class="recent">${(s.recent || []).slice(0, 40).map((r) => `<div class="rec"><b>${esc(r.name || r.code)}</b><span>${r.kind === 'open' ? 'کردنەوەی ' + esc(names[r.detail] || r.detail) : esc(r.kind)}</span><time dir="ltr">${fmtTime(r.at)}</time></div>`).join('') || '<p class="muted">—</p>'}</div></div>`;
}

// ---------------------------------------------------------------- sections + edits
async function content(body, m) {
  const [idx, ed] = await Promise.all([contentIndex(), fetchEdits(true)]);
  const over = new Map((ed.sections || []).map((s) => [s.id, s]));
  const secs = [
    ...idx.sections.map((s) => ({ ...s, ...(over.get(s.id) ? { title: over.get(s.id).title || s.title, hidden: over.get(s.id).hidden } : {}) })),
    ...(ed.sections || []).filter((s) => s.id.startsWith('c')).map((s) => ({ ...s, kicker: s.num ? 'بەشی ' + s.num : '', custom: true })),
  ];
  const editsBy = {};
  for (const e of ed.edits || []) (editsBy[e.section] ||= []).push(e);
  const names = Object.fromEntries(secs.map((s) => [s.id, s.title]));
  body.innerHTML = `
    <div class="card pad"><h4>${icon('edit')} چۆن ناوەڕۆک زیاد بکەم؟</h4><ol class="howto">
      <li>بەشێک بکەرەوە، لە سەرەوە ⋮ دابگرە و <b>دۆخی دەستکاری</b> هەڵبژێرە.</li>
      <li>لەسەر هەر پەرەگرافێک: ${icon('plus')} زیادکردن لە دوای ئەو، ${icon('edit')} گۆڕین، ${icon('eyeoff')} شاردنەوە.</li>
      <li>هەر گۆڕانکارییەک یەکسەر لە Supabase پاشەکەوت دەبێت و لای هەموو قوتابیان نوێ دەبێتەوە؛ GitHub ـیش هەر کاتژمێرێک پشتگیری دەگرێت.</li></ol></div>
    ${[10, 11, 12].map((g) => `<div class="card pad"><div class="row"><h4 style="margin:0">${esc(GRADE_NAMES[g])}</h4><span class="spacer"></span><button class="btn sm soft ns" data-g="${g}">${icon('plus')} بەشی نوێ</button></div>
      <div class="threads" style="margin-top:10px">${secs.filter((s) => s.grade === g).map((s) => `<div class="thread ${s.hidden ? 'ed-hidden' : ''}"><span class="av">${esc(s.num || '•')}</span><span class="tx"><b>${esc(s.title)}</b><span>${esc(s.kicker || '')} · ${(editsBy[s.id] || []).length} دەستکاری${s.hidden ? ' · شاراوە' : ''}</span></span><a class="btn sm ghost open" href="#/r/${s.id}">${icon('book')} کردنەوە</a></div>`).join('') || '<p class="muted">هیچ بەشێک نییە</p>'}</div></div>`).join('')}
    <div class="card pad"><h4>${icon('layers')} دوایین دەستکارییەکان</h4><div class="threads">${(ed.edits || []).slice(-40).reverse().map((e) => `<div class="thread"><span class="av">${{ ins: icon('plus'), rep: icon('edit'), del: icon('eyeoff') }[e.op] || ''}</span><span class="tx"><b>${{ ins: 'زیادکردن', rep: 'گۆڕین', del: 'شاردنەوە' }[e.op] || e.op} · ${esc(names[e.section] || e.section)}</b><span>${esc(previewOf(e))}</span></span><button class="btn sm ghost undo" data-id="${e.id}">${icon('reset')} گەڕاندنەوە</button></div>`).join('') || '<p class="muted">هیچ دەستکارییەک نییە</p>'}</div></div>`;
  $$('.open', body).forEach((a) => a.addEventListener('click', () => { m.close(); ctx?.close?.(); }));
  $$('.ns', body).forEach((b) => (b.onclick = async () => {
    const ed2 = await import('./editor.js');
    ed2.editSection({ grade: +b.dataset.g }, () => { content(body, m); ctx?.refresh?.(); });
  }));
  $$('.undo', body).forEach((b) => (b.onclick = async () => {
    if (!(await confirmBox('ئەم دەستکارییە هەڵبوەشێنرێتەوە؟', { ok: 'بەڵێ' }))) return;
    await A('pa_admin_edit_delete', { p_id: +b.dataset.id });
    await fetchEdits(true);
    toast('گەڕێندرایەوە ✓');
    ctx?.refresh?.();
    content(body, m);
  }));
}
function previewOf(e) {
  const b = e.data?.block;
  if (!b) return e.target || '';
  const txt = (x) => (x.h || '').replace(/<[^>]+>/g, ' ') + ' ' + (x.kids || []).map(txt).join(' ');
  return (txt(b).replace(/\s+/g, ' ').trim() || ({ img: 'وێنە', eq: 'هاوکێشە', hr: 'هێڵ' })[b.t] || b.t).slice(0, 90);
}

// ---------------------------------------------------------------- Supabase + GitHub: sync & encrypted backup
async function sync(body) {
  const s = await A('pa_admin_stats');
  const bAt = s.backup_at ? fmtTime(s.backup_at) : '—';
  body.innerHTML = `
    <div class="card pad sync-ok">
      <div class="sy-row"><span class="sy-ic ok">${icon('cloud')}</span><div><b>Supabase — پەیوەستە ✓</b><small>هەر گۆڕانکارییەک (کۆد، دەستکاری، بەش، وێنە) لە هەمان چرکەدا پاشەکەوت دەکرێت. پێویست بە دوگمەی پاشەکەوت نییە.</small></div></div>
      <div class="sy-row"><span class="sy-ic">${icon('refresh')}</span><div><b>هاوکاتکردنی خۆکار</b><small>هەموو مۆبایلەکان لە ماوەی نزیکەی 25 چرکەدا خۆیان نوێ دەکەنەوە. وەشانی ئێستا: <b dir="ltr">${s.ev}</b> · لێرە: <b dir="ltr">${localEv()}</b></small></div></div>
      <div class="sy-row"><span class="sy-ic">${icon('github')}</span><div><b>GitHub — پشتگیری هەر کاتژمێرێک</b><small>کۆپییەکی نهێنیکراو (AES-256) لە لقی <a href="https://github.com/${REPO}/tree/backup" target="_blank" rel="noopener" dir="ltr">backup</a> هەڵدەگیرێت. دوایین پشتگیری: <b dir="ltr">${bAt}</b></small></div></div>
      <div class="sy-row"><span class="sy-ic">${icon('spark')}</span><div><b>بەئاگاهێشتنی Supabase</b><small>هەر 3 ڕۆژ جارێک GitHub داتابەیسەکە بەئاگا دەکاتەوە. دوایین جار: <b dir="ltr">${s.heartbeat ? fmtTime(s.heartbeat) : '—'}</b></small></div></div>
      <button class="btn primary now" style="width:100%;margin-top:6px">${icon('refresh')} هاوکاتکردنی ئێستا</button>
    </div>
    <div class="card pad">
      <h4>${icon('download')} پشتگیری و گەڕاندنەوە</h4>
      <p class="muted small">پشتگیری هەموو دەستکارییەکان، بەشە نوێیەکان، کۆدی قوتابیان و وێنەکانی ناوەڕۆک لەخۆ دەگرێت.</p>
      <div class="btn-col">
        <button class="btn soft dl">${icon('download')} دابەزاندنی پشتگیری لەسەر ئەم مۆبایلە</button>
        <button class="btn soft fromgh">${icon('github')} گەڕاندنەوە لە دوایین پشتگیریی GitHub</button>
        <label class="btn soft fromfile">${icon('upload')} گەڕاندنەوە لە فایل<input type="file" accept=".b64,.json,.txt,application/json,text/plain" hidden></label>
      </div>
    </div>
    <div class="card pad">
      <h4>${icon('key')} کلیلی پشتگیری</h4>
      <p class="muted small">فایلەکانی پشتگیری بەم کلیلە نهێنی کراون. لە شوێنێکی پارێزراو بینووسەوە؛ تەنها ئەگەر پڕۆژەی Supabase نەما پێویستت پێی دەبێت.</p>
      <div class="keybox"><code dir="ltr" class="kv">••••••••••••••••••••••</code><button class="btn sm soft show">${icon('eye')} پیشاندان</button><button class="btn sm soft cpk">${icon('copy')}</button></div>
    </div>`;
  let key = null;
  const getKey = async () => {
    if (key) return key;
    const r = await A('pa_admin_backup');
    if (!r?.ok) throw new Error('auth');
    key = r.key; return key;
  };
  $('.now', body).onclick = async (e) => {
    const btn = e.currentTarget; btn.disabled = true;
    try { await ctx?.refresh?.(); toast('هاوکات کرا ✓'); await sync(body); } finally { btn.disabled = false; }
  };
  $('.show', body).onclick = async () => { try { $('.kv', body).textContent = await getKey(); } catch { toast('هەڵە ڕوویدا'); } };
  $('.cpk', body).onclick = async () => { try { copy(await getKey()); } catch { toast('هەڵە ڕوویدا'); } };
  $('.dl', body).onclick = async (e) => {
    const btn = e.currentTarget; btn.disabled = true;
    try {
      const r = await A('pa_admin_backup');
      if (!r?.ok) throw new Error('x');
      key = r.key;
      const d = new Date();
      const stamp = `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, '0')}${String(d.getDate()).padStart(2, '0')}-${String(d.getHours()).padStart(2, '0')}${String(d.getMinutes()).padStart(2, '0')}`;
      const file = JSON.stringify({ app: 'physics-all', at: r.at, hash: r.hash, edits: r.edits, sections: r.sections, codes: r.codes, media: r.media, data: r.data }, null, 1);
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([file], { type: 'application/json' }));
      a.download = `physics-all-backup-${stamp}.json`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
      toast(`پشتگیری دابەزی ✓ (${r.edits} دەستکاری، ${r.codes} کۆد)`, 3500);
    } catch { toast('هەڵە ڕوویدا'); } finally { btn.disabled = false; }
  };
  const restore = async (data, from) => {
    data = String(data || '').trim();
    if (data.startsWith('{')) { try { data = JSON.parse(data).data || ''; } catch { data = ''; } }
    if (!/^[A-Za-z0-9+/=\s]{40,}$/.test(data)) { toast('ئەم فایلە پشتگیریی فیزیا نییە'); return; }
    if (!(await confirmBox(`هەموو دەستکاری و بەشەکانی ئێستا بە پشتگیرییەکەی ${from} دەگۆڕدرێن (کۆدەکانیش زیاد/نوێ دەکرێنەوە). بەردەوام بیت؟`, { ok: 'گەڕاندنەوە', danger: true }))) return;
    let r = await A('pa_admin_restore', { p_data: data.replace(/\s+/g, '') }).catch(() => null);
    if (r?.err === 'key') {
      const k = await promptBox('کلیلی پشتگیری', '', { placeholder: 'کلیلی ئەو پشتگیرییە بنووسە' });
      if (!k) return;
      r = await A('pa_admin_restore', { p_data: data.replace(/\s+/g, ''), p_key: k.trim() }).catch(() => null);
    }
    if (!r?.ok) { toast(r?.err === 'key' ? 'کلیل هەڵەیە' : r?.err === 'file' ? 'ئەم فایلە پشتگیریی فیزیا نییە' : 'هەڵە ڕوویدا', 4000); return; }
    toast('گەڕێندرایەوە ✓', 3500);
    await ctx?.refresh?.();
    await sync(body);
  };
  $('.fromgh', body).onclick = async (e) => {
    const btn = e.currentTarget; btn.disabled = true;
    try {
      const res = await fetch(RAW_BACKUP + '?t=' + Date.now(), { cache: 'no-store' });
      if (!res.ok) { toast('هێشتا هیچ پشتگیرییەک لە GitHub نییە'); return; }
      await restore(await res.text(), 'GitHub');
    } catch { toast('نەتوانرا پەیوەندی بە GitHub بکرێت'); } finally { btn.disabled = false; }
  };
  $('.fromfile input', body).onchange = async (e) => {
    const f = e.target.files?.[0];
    e.target.value = '';
    if (f) await restore(await f.text(), 'فایلەکە');
  };
}

// ---------------------------------------------------------------- password
async function sec(body) {
  body.innerHTML = `
    <div class="card pad"><h4>${icon('lock')} گۆڕینی وشەی نهێنیی مامۆستا</h4>
      <form class="pf">
        <div class="field"><label>وشەی نهێنیی ئێستا</label><input class="inp o" type="password" autocomplete="current-password"></div>
        <div class="field"><label>وشەی نهێنیی نوێ (لانیکەم 6 پیت)</label><input class="inp n" type="password" autocomplete="new-password"></div>
        <div class="field"><label>دووبارەکردنەوەی وشەی نوێ</label><input class="inp n2" type="password" autocomplete="new-password"></div>
        <div class="err"></div><button class="btn primary">${icon('check')} گۆڕین</button>
      </form>
      <p class="muted small">دوای گۆڕین، هەموو ئامێرەکانی تری مامۆستا دەردەکرێن.</p></div>
    <div class="card pad"><h4>${icon('shield')} پاراستنی ناوەڕۆک</h4><p class="muted small" style="margin:0">هەموو بەشەکان و وێنەکان بە AES-256 شیفرە کراون. کلیلی کردنەوەیان تەنها دوای چوونەژوورەوە بە کۆدێکی دروست لە Supabase وەردەگیرێت؛ بۆیە کەسێک بێ کۆد ناتوانێت ناوەڕۆکەکە بخوێنێتەوە، تەنانەت ئەگەر فایلەکانیشی دابەزاندبێت.</p></div>`;
  $('.pf', body).onsubmit = async (e) => {
    e.preventDefault();
    const o = $('.o', body).value, n = $('.n', body).value, n2 = $('.n2', body).value, err = $('.err', body);
    if (n !== n2) { err.textContent = 'دوو وشە نوێیەکە وەک یەک نین'; return; }
    const r = await A('pa_admin_pass', { p_old: o, p_new: n }).catch(() => null);
    if (!r?.ok) { err.textContent = r?.err === 'old' ? 'وشەی نهێنیی ئێستا هەڵەیە' : r?.err === 'short' ? 'وشەی نوێ کورتە' : 'هەڵە ڕوویدا'; return; }
    err.textContent = '';
    $$('input', body).forEach((i) => (i.value = ''));
    toast('وشەی نهێنی گۆڕدرا ✓');
  };
}


// ---------------------------------------------------------------- PDF / Word downloads of the whole book, every part and every lesson
const MB = (n) => (n / 1048576 >= 10 ? Math.round(n / 1048576) : (n / 1048576).toFixed(1)) + ' MB';
const MIME = { pdf: 'application/pdf', docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' };
async function dl(body) {
  const idx = await downloadsIndex();
  const grades = Object.keys(idx.grades).sort();
  let g = grades[0];
  const row = (e, cls = '') => `<div class="dl-row ${cls}" data-f="${esc(e.file)}">
      <div class="dl-t"><b>${esc(e.title)}</b></div>
      <div class="dl-b">${['pdf', 'docx'].filter((x) => e[x]).map((x) => `<button class="btn sm ${x === 'pdf' ? 'soft' : 'ghost'}" data-x="${x}">${icon('download')} ${x === 'pdf' ? 'PDF' : 'Word'} <small dir="ltr">${MB(e[x])}</small></button>`).join('')}</div>
    </div>`;
  const draw = () => {
    const I = idx.grades[g];
    body.innerHTML = `
      <div class="seg gsel">${grades.map((x) => `<button data-g="${x}" class="${x === g ? 'on' : ''}">پۆلی ${x}</button>`).join('')}</div>
      <p class="muted small" style="margin:6px 0 10px">هەموو فایلەکان بە فۆنتی Sarchia Jihad و دیزاینی ڕەنگاوڕەنگن؛ هەر بەش و هەر بەندێک لە پەڕەیەکی نوێ دەست پێ دەکات. Word هاوکێشەی ڕاستەقینەی تێدایە. بۆ ئەوەی فۆنتەکە لە Word دەربکەوێت، دەبێت لەسەر کۆمپیوتەرەکەت دایبمەزرێنیت.</p>
      <div class="card pad dl-whole">${row(I.whole, 'whole')}</div>
      ${I.sections.map((s) => `<details class="card pad dl-sec"><summary>${esc(s.title)}</summary>
        ${row({ ...s, title: 'هەموو ئەم بەشە' }, 'sec')}${s.parts.map((p) => row(p, 'part')).join('')}</details>`).join('')}`;
  };
  draw();
  body.addEventListener('click', async (e) => {
    const gb = e.target.closest('[data-g]');
    if (gb) { g = gb.dataset.g; draw(); return; }
    const b = e.target.closest('[data-x]');
    if (!b) return;
    const file = b.closest('[data-f]').dataset.f, ext = b.dataset.x;
    const find = (I) => [I.whole, ...I.sections, ...I.sections.flatMap((s) => s.parts)].find((x) => x.file === file);
    const ent = find(idx.grades[g]);
    if (b.dataset.busy) return;
    b.dataset.busy = 1;
    const old = b.innerHTML;
    b.innerHTML = '<span class="spin" style="width:14px;height:14px"></span> ...';
    try {
      const blob = await downloadBlob(file, ext, MIME[ext]);
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob); a.download = `${ent.name}.${ext}`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 60000);
      toast('دابەزێنرا ✓');
    } catch (ex) { console.error(ex); toast('نەتوانرا دابگیرێت؛ ئینتەرنێتەکەت بپشکنە'); }
    b.innerHTML = old; delete b.dataset.busy;
  });
}
