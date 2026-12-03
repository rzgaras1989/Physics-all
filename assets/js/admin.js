// Teacher (admin) dashboard: stats, access codes, devices, messages, content sections, security.
import { icon } from './icons.js';
import { rpc } from './api.js';
import { $, $$, h, esc, modal, toast, confirmBox, fmtTime } from './ui.js';
import { session, contentIndex, cachedEdits, fetchEdits } from './store.js';
import { GRADE_NAMES } from './art.js';

const tok = () => session.get().token;
const A = (fn, args = {}) => rpc(fn, { p_token: tok(), ...args });
let ctx = null;

const TABS = [
  ['dash', 'stats', 'داشبۆرد'],
  ['codes', 'key', 'کۆدەکان'],
  ['chat', 'chat', 'نامەکان'],
  ['content', 'layers', 'ناوەڕۆک'],
  ['sec', 'lock', 'ئاسایش'],
];

export function buildAdmin(c) {
  ctx = c;
  const el = h(`<section>
    <header class="topbar">
      <button class="ibtn back" title="گەڕانەوە">${icon('back')}</button>
      <div class="title">${icon('shield')}<div>بەڕێوەبردن<small>تەنها مامۆستا دەیبینێت</small></div></div>
      <span class="spacer"></span>
      <button class="ibtn chatb" title="نامەکان">${icon('chat')}<span class="badge-dot"></span></button>
      <button class="ibtn setb" title="ڕێکخستنەکان">${icon('gear')}</button>
    </header>
    <nav class="adm-tabs">${TABS.map(([k, ic, l]) => `<button data-t="${k}">${icon(ic)}${l}</button>`).join('')}</nav>
    <div class="scroll" style="flex:1"><div class="adm-body"></div></div>
  </section>`);
  $('.back', el).onclick = c.back;
  $('.setb', el).onclick = c.openSettings;
  $('.chatb', el).onclick = () => import('./chat.js').then((m) => m.openAdminChat());
  $('.adm-tabs', el).addEventListener('click', (e) => {
    const t = e.target.closest('[data-t]')?.dataset.t;
    if (t === 'chat') { import('./chat.js').then((m) => m.openAdminChat()); return; }
    if (t) tab(el, t);
  });
  return el;
}
export function showAdmin(el) { tab(el, el.dataset.tab || 'dash'); }

function tab(el, t) {
  el.dataset.tab = t;
  $$('.adm-tabs button', el).forEach((b) => b.classList.toggle('on', b.dataset.t === t));
  const body = $('.adm-body', el);
  body.innerHTML = '<div class="empty-note"><div class="spin"></div></div>';
  ({ dash, codes, content, sec })[t](body).catch((ex) => {
    console.error(ex);
    body.innerHTML = `<div class="empty-note">${icon('refresh')}<p>نەتوانرا زانیارییەکان بهێنرێن. ئینتەرنێتەکەت بپشکنە.</p></div>`;
  });
}

// ---------------------------------------------------------------- dashboard
async function dash(body) {
  const [s, idx] = await Promise.all([A('pa_admin_stats'), contentIndex()]);
  const names = Object.fromEntries(idx.sections.map((x) => [x.id, `${x.kicker} — ${x.title}`]));
  for (const x of cachedEdits().sections || []) names[x.id] = names[x.id] || x.title;
  ctx.setUnread(+s.unread || 0);
  const card = (n, l, ic) => `<div class="stat">${icon(ic)}<b>${n ?? 0}</b><span>${l}</span></div>`;
  const views = Object.entries(s.views || {}).sort((a, b) => b[1] - a[1]);
  const maxV = Math.max(1, ...views.map((v) => v[1]));
  body.innerHTML = `
    <div class="cards">
      ${card(s.codes, 'هەموو کۆدەکان', 'key')}${card(s.active, 'کۆدی چالاک', 'check')}
      ${card(s.devices, 'ئامێری تۆمارکراو', 'device')}${card(s.online7, 'چالاک لە 7 ڕۆژدا', 'spark')}
      ${card(s.today, 'قوتابیی ئەمڕۆ', 'users')}${card(s.unread, 'نامەی نەخوێندراو', 'chat')}
      ${card(s.messages, 'هەموو نامەکان', 'send')}${card(s.edits, 'دەستکاریی ناوەڕۆک', 'edit')}
    </div>
    <div class="card"><h4>${icon('refresh')} بەئاگاهێشتنی سێرڤەر</h4><p class="muted" style="margin:0;line-height:1.9">هەر 3 ڕۆژ جارێک GitHub بە شێوەی خۆکار نامەیەک بۆ Supabase دەنێرێت تا داتابەیسەکە نەخەوێت.<br>دوایین نامە: <b dir="ltr">${s.heartbeat ? fmtTime(s.heartbeat) : '—'}</b></p></div>
    <div class="card"><h4>${icon('book')} بینینی بەشەکان</h4>${views.length ? views.map(([k, n]) => `<div class="bar-row"><span>${esc(names[k] || k)}</span><i style="--p:${(n / maxV) * 100}%"></i><b>${n}</b></div>`).join('') : '<p class="muted">هێشتا هیچ بینینێک نییە</p>'}</div>
    <div class="card"><h4>${icon('users')} دوایین چالاکییەکان</h4><div class="recent">${(s.recent || []).slice(0, 40).map((r) => `<div class="rec"><b>${esc(r.name || r.code)}</b><span>${r.kind === 'open' ? 'کردنەوەی ' + esc(names[r.detail] || r.detail) : esc(r.kind)}</span><time dir="ltr">${fmtTime(r.at)}</time></div>`).join('') || '<p class="muted">—</p>'}</div></div>`;
}

// ---------------------------------------------------------------- codes
const ALPH = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
function genCode() {
  const r = crypto.getRandomValues(new Uint32Array(6));
  return 'PH-' + [...r].map((x) => ALPH[x % ALPH.length]).join('');
}
async function codes(body) {
  const list = await A('pa_admin_codes');
  body.innerHTML = `
    <div class="card"><div class="row" style="flex-wrap:wrap">
      <h4 style="margin:0">${icon('key')} کۆدەکانی چوونەژوورەوە <span class="chip">${list.length}</span></h4><span class="spacer"></span>
      <button class="btn sm add">${icon('plus')} کۆدی نوێ</button>
      <button class="btn sm soft bulk">${icon('users')} کۆد بۆ پۆلێک</button>
      <button class="btn sm ghost cp">${icon('copy')} لەبەرگرتنەوەی لیست</button></div>
      <p class="muted" style="margin:8px 0 0;font-size:.85em;line-height:1.8">تەنها ئەو کەسانەی کۆدیان هەیە دەتوانن بچنە ژوورەوە. هەر کۆدێک تەنها لەسەر ژمارەی دیاریکراوی ئامێر کار دەکات؛ ئەگەر قوتابییەک مۆبایلەکەی گۆڕی، ئامێرە کۆنەکەی لابەرە.</p>
      <div class="field"><input class="inp q" placeholder="گەڕان بە ناو یان کۆد…"></div>
    </div>
    <div style="overflow-x:auto"><table class="tbl"><thead><tr><th>ناو</th><th>کۆد</th><th>دۆخ</th><th>ئامێر</th><th>کردنەوە</th><th>دوایین بینین</th><th></th></tr></thead><tbody></tbody></table></div>`;
  const tb = $('tbody', body);
  const draw = (q = '') => {
    tb.innerHTML = '';
    const rows = list.filter((c) => !q || (c.name + ' ' + c.code + ' ' + c.note).toLowerCase().includes(q.toLowerCase()));
    if (!rows.length) tb.innerHTML = '<tr><td colspan="7" class="muted" style="text-align:center">هیچ کۆدێک نییە</td></tr>';
    for (const c of rows) {
      const tr = h(`<table><tr>
        <td><b>${esc(c.name || '—')}</b>${c.note ? `<br><small class="muted">${esc(c.note)}</small>` : ''}</td>
        <td><span class="code-txt">${esc(c.code)}</span></td>
        <td><span class="pill ${c.active ? 'ok' : 'off'}">${c.active ? 'چالاک' : 'ڕاگیراو'}</span></td>
        <td dir="ltr" style="text-align:end">${c.devices} / ${c.max_devices || '∞'}</td>
        <td>${c.opens}</td>
        <td dir="ltr" style="text-align:end"><small>${c.last_seen ? fmtTime(c.last_seen) : '—'}</small></td>
        <td><div class="row" style="gap:2px;flex-wrap:nowrap">
          <button class="ibtn" data-k="msg" title="نامە">${icon('chat')}${+c.unread ? `<span class="badge-dot show">${c.unread}</span>` : ''}</button>
          <button class="ibtn" data-k="dev" title="ئامێرەکان">${icon('device')}</button>
          <button class="ibtn" data-k="edit" title="دەستکاری">${icon('edit')}</button>
          <button class="ibtn" data-k="copy" title="لەبەرگرتنەوە">${icon('copy')}</button>
          <button class="ibtn" data-k="del" title="سڕینەوە">${icon('trash')}</button></div></td></tr></table>`).querySelector('tr');
      tr.addEventListener('click', async (e) => {
        const k = e.target.closest('[data-k]')?.dataset.k;
        if (k === 'msg') import('./chat.js').then((m) => m.openAdminChat(c.code));
        if (k === 'dev') devices(c);
        if (k === 'edit') editCode(c, () => codes(body));
        if (k === 'copy') { copy(`${c.name ? c.name + ': ' : ''}${c.code}`); }
        if (k === 'del' && await confirmBox(`کۆدی ${c.code} (${c.name || ''}) و نامەکانی بسڕدرێتەوە؟`, { ok: 'سڕینەوە', danger: true })) {
          await A('pa_admin_code_delete', { p_code: c.code }); toast('سڕایەوە'); codes(body);
        }
      });
      tb.appendChild(tr);
    }
  };
  $('.q', body).oninput = (e) => draw(e.target.value);
  $('.add', body).onclick = () => editCode(null, () => codes(body));
  $('.bulk', body).onclick = () => bulk(() => codes(body));
  $('.cp', body).onclick = () => copy(list.filter((c) => c.active).map((c) => `${c.name || '—'}: ${c.code}`).join('\n'));
  draw();
}
function copy(t) {
  navigator.clipboard?.writeText(t).then(() => toast('لەبەرگیرایەوە ✓'), () => toast(t, 6000));
}
function editCode(c, done) {
  const body = h(`<form>
    <div class="field"><label>ناوی قوتابی</label><input class="inp nm" placeholder="بۆ نموونە: ئاری ئەحمەد" value="${esc(c?.name || '')}"></div>
    <div class="field"><label>کۆد</label><div class="row"><input class="inp code-inp cd" dir="ltr" style="flex:1;font-size:1.1em;height:46px" value="${esc(c?.code || genCode())}"><button type="button" class="ibtn gen" title="کۆدی هەڕەمەکی">${icon('refresh')}</button></div></div>
    <div class="row"><div class="field" style="flex:1"><label>ژمارەی ئامێر (0 = بێسنوور)</label><input class="inp mx" type="number" min="0" max="20" value="${c?.max_devices ?? 2}" dir="ltr"></div>
    <div class="field" style="flex:1"><label>دۆخ</label><div class="seg st"><button type="button" data-v="1" class="${c?.active !== false ? 'on' : ''}">چالاک</button><button type="button" data-v="0" class="${c?.active === false ? 'on' : ''}">ڕاگیراو</button></div></div></div>
    <div class="field"><label>تێبینی</label><input class="inp nt" placeholder="پۆل، قوتابخانە…" value="${esc(c?.note || '')}"></div>
    <div class="err"></div>
    <button class="btn" style="width:100%">${icon('check')} پاشەکەوتکردن</button></form>`);
  const m = modal({ title: c ? 'دەستکاریی کۆد' : 'کۆدی نوێ', body });
  $('.gen', body).onclick = () => { $('.cd', body).value = genCode(); };
  $('.st', body).onclick = (e) => { const b = e.target.closest('button'); if (b) $$('.st button', body).forEach((x) => x.classList.toggle('on', x === b)); };
  body.onsubmit = async (e) => {
    e.preventDefault();
    const r = await A('pa_admin_code_save', {
      p_code: $('.cd', body).value, p_name: $('.nm', body).value.trim(), p_note: $('.nt', body).value.trim(),
      p_active: $('.st .on', body)?.dataset.v !== '0', p_max: +$('.mx', body).value || 0, p_old: c?.code || null,
    }).catch(() => null);
    if (!r?.ok) { $('.err', body).textContent = r?.err === 'exists' ? 'ئەم کۆدە پێشتر هەیە' : r?.err === 'short' ? 'کۆد دەبێت لانیکەم 3 پیت بێت' : 'هەڵە ڕوویدا'; return; }
    toast('پاشەکەوت کرا ✓'); m.close(); done();
  };
}
function bulk(done) {
  const body = h(`<form>
    <p class="muted" style="margin:0 0 6px;line-height:1.8">ناوی قوتابیان بنووسە، هەر ناوێک لە دێڕێک. بۆ هەر یەکێکیان کۆدێکی تایبەت دروست دەکرێت.</p>
    <textarea class="inp nms" rows="8" placeholder="ئاری ئەحمەد&#10;شیلان کەریم&#10;…"></textarea>
    <div class="row"><div class="field" style="flex:1"><label>ژمارەی ئامێر بۆ هەر کۆدێک</label><input class="inp mx" type="number" min="0" value="2" dir="ltr"></div><div class="field" style="flex:1"><label>تێبینی (پۆل)</label><input class="inp nt" placeholder="پۆلی 10 — ئامادەیی…"></div></div>
    <button class="btn" style="width:100%">${icon('spark')} دروستکردن</button><pre class="out" hidden></pre></form>`);
  modal({ title: 'کۆد بۆ پۆلێک', body, onClose: done });
  body.onsubmit = async (e) => {
    e.preventDefault();
    const names = $('.nms', body).value.split('\n').map((x) => x.trim()).filter(Boolean);
    if (!names.length) return;
    const out = [];
    for (const n of names) {
      const code = genCode();
      const r = await A('pa_admin_code_save', { p_code: code, p_name: n, p_note: $('.nt', body).value.trim(), p_active: true, p_max: +$('.mx', body).value || 0, p_old: null }).catch(() => null);
      if (r?.ok) out.push(`${n}: ${r.code}`);
    }
    const pre = $('.out', body);
    pre.hidden = false; pre.textContent = out.join('\n');
    copy(out.join('\n'));
    toast(`${out.length} کۆد دروست کرا و لەبەرگیرایەوە ✓`, 4000);
  };
}
async function devices(c) {
  const body = h('<div><p class="muted">…</p></div>');
  modal({ title: `ئامێرەکانی ${c.name || c.code}`, body });
  const draw = async () => {
    const arr = await A('pa_admin_devices', { p_code: c.code });
    body.innerHTML = arr.length ? '' : '<p class="muted">هیچ ئامێرێک تۆمار نەکراوە</p>';
    for (const d of arr) {
      const ua = d.ua || '';
      const kind = /iphone|ipad/i.test(ua) ? 'iPhone / iPad' : /android/i.test(ua) ? 'Android' : /windows/i.test(ua) ? 'Windows' : /mac/i.test(ua) ? 'Mac' : 'ئامێر';
      const it = h(`<div class="thread"><span class="av">${icon('device')}</span><span class="tx"><b dir="ltr" style="text-align:end">${kind}</b><span dir="ltr" style="text-align:end">${esc(ua.slice(0, 90))}</span><span>یەکەم جار: <b dir="ltr">${fmtTime(d.first_seen)}</b> · دوایین: <b dir="ltr">${fmtTime(d.last_seen)}</b></span></span><button class="btn sm danger">${icon('trash')} لابردن</button></div>`);
      $('button', it).onclick = async () => { await A('pa_admin_device_delete', { p_id: d.id }); toast('لابرا'); draw(); };
      body.appendChild(it);
    }
  };
  draw().catch(() => { body.innerHTML = '<p class="err">هەڵە</p>'; });
}

// ---------------------------------------------------------------- content
async function content(body) {
  const [idx, ed] = await Promise.all([contentIndex(), fetchEdits(true)]);
  const over = new Map((ed.sections || []).map((s) => [s.id, s]));
  const secs = [
    ...idx.sections.map((s) => ({ ...s, ...(over.get(s.id) ? { title: over.get(s.id).title || s.title, hidden: over.get(s.id).hidden } : {}) })),
    ...(ed.sections || []).filter((s) => s.id.startsWith('c')).map((s) => ({ ...s, kicker: s.num ? 'بەشی ' + s.num : '', custom: true })),
  ];
  const editsBy = {};
  for (const e of ed.edits || []) (editsBy[e.section] ||= []).push(e);
  body.innerHTML = `
    <div class="card"><h4>${icon('edit')} چۆن ناوەڕۆک زیاد بکەم؟</h4><ol style="margin:0;padding-inline-start:20px;line-height:2.1">
      <li>بەشێک بکەرەوە و لە شریتی لای ڕاست دوگمەی دەستکاری ${icon('edit')} دابگرە.</li>
      <li>لەسەر هەر پەرەگرافێک، دوگمەی ${icon('plus')} بۆ زیادکردن لە دوای ئەو، ${icon('edit')} بۆ گۆڕین و ${icon('eyeoff')} بۆ شاردنەوە بەکاربهێنە.</li>
      <li>دەتوانیت دەق، سەردێڕ، پرسیار لەگەڵ شیکار، تێبینی، وێنە و هاوکێشەی بیرکاری زیاد بکەیت. هەموو گۆڕانکارییەکان یەکسەر لای قوتابیان دەردەکەون.</li></ol></div>
    ${[10, 11, 12].map((g) => `<div class="card"><div class="row"><h4 style="margin:0">${esc(GRADE_NAMES[g])}</h4><span class="spacer"></span><button class="btn sm soft ns" data-g="${g}">${icon('plus')} بەشی نوێ</button></div>
      <div class="threads" style="margin-top:10px">${secs.filter((s) => s.grade === g).map((s) => `<div class="thread ${s.hidden ? 'ed-hidden' : ''}"><span class="av">${esc(s.num || '•')}</span><span class="tx"><b>${esc(s.title)}</b><span>${esc(s.kicker || '')} · ${(editsBy[s.id] || []).length} دەستکاری${s.hidden ? ' · شاراوە' : ''}</span></span><a class="btn sm ghost" href="#/r/${s.id}">${icon('book')} کردنەوە</a></div>`).join('') || '<p class="muted">هیچ بەشێک نییە</p>'}</div></div>`).join('')}
    <div class="card"><h4>${icon('layers')} دوایین دەستکارییەکان</h4><div class="threads">${(ed.edits || []).slice(-30).reverse().map((e) => `<div class="thread"><span class="av">${{ ins: icon('plus'), rep: icon('edit'), del: icon('eyeoff') }[e.op] || ''}</span><span class="tx"><b>${{ ins: 'زیادکردن', rep: 'گۆڕین', del: 'شاردنەوە' }[e.op] || e.op} · ${esc(e.section)}</b><span>${esc(previewOf(e))}</span></span><button class="btn sm ghost undo" data-id="${e.id}">${icon('reset')} گەڕاندنەوە</button></div>`).join('') || '<p class="muted">هیچ دەستکارییەک نییە</p>'}</div></div>`;
  $$('.ns', body).forEach((b) => (b.onclick = async () => {
    const m = await import('./editor.js');
    m.editSection({ grade: +b.dataset.g }, () => content(body));
  }));
  $$('.undo', body).forEach((b) => (b.onclick = async () => {
    if (!(await confirmBox('ئەم دەستکارییە هەڵبوەشێنرێتەوە؟', { ok: 'بەڵێ' }))) return;
    await A('pa_admin_edit_delete', { p_id: +b.dataset.id });
    await fetchEdits(true);
    toast('گەڕێندرایەوە ✓');
    content(body);
  }));
}
function previewOf(e) {
  const b = e.data?.block;
  if (!b) return e.target || '';
  const txt = (x) => (x.h || '').replace(/<[^>]+>/g, ' ') + ' ' + (x.kids || []).map(txt).join(' ');
  return (txt(b).replace(/\s+/g, ' ').trim() || ({ img: 'وێنە', eq: 'هاوکێشە', hr: 'هێڵ' })[b.t] || b.t).slice(0, 90);
}

// ---------------------------------------------------------------- security
async function sec(body) {
  body.innerHTML = `
    <div class="card"><h4>${icon('lock')} گۆڕینی وشەی نهێنیی ئەدمین</h4>
      <form class="pf">
        <div class="field"><label>وشەی نهێنیی ئێستا</label><input class="inp o" type="password" autocomplete="current-password"></div>
        <div class="field"><label>وشەی نهێنیی نوێ (لانیکەم 6 پیت)</label><input class="inp n" type="password" autocomplete="new-password"></div>
        <div class="field"><label>دووبارەکردنەوەی وشەی نوێ</label><input class="inp n2" type="password" autocomplete="new-password"></div>
        <div class="err"></div><button class="btn">${icon('check')} گۆڕین</button>
      </form>
      <p class="muted" style="font-size:.85em;line-height:1.8">دوای گۆڕین، هەموو ئامێرەکانی تری ئەدمین دەردەکرێن.</p></div>
    <div class="card"><h4>${icon('shield')} پاراستنی ناوەڕۆک</h4><p class="muted" style="margin:0;line-height:1.9">هەموو بەشەکان و وێنەکان بە AES-256 شیفرە کراون. کلیلی کردنەوەیان تەنها دوای چوونەژوورەوە بە کۆدێکی دروست لە Supabase وەردەگیرێت، بۆیە کەسێک بێ کۆد ناتوانێت ناوەڕۆکەکە بخوێنێتەوە تەنانەت ئەگەر فایلەکانیشی دابەزاندبێت.</p></div>`;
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
