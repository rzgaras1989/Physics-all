// Physics-all — main application (router, screens, reader).
// Portrait layout in the style of «بانکی پرسیار»: sticky blue header, grade pills, card lists,
// one settings sheet. Teaching tools: a movable pointer and a resizable whiteboard.
import { icon } from './icons.js';
import { rpc } from './api.js';
import { LOGO, GRADE_NAMES } from './art.js';
import { $, $$, esc, h, toast, modal, confirmBox, lightbox } from './ui.js';
import {
  session, settings, applySettings, deviceId, authArgs, contentIndex, sectionData, loadImage,
  fetchEdits, cachedEdits, applyEdits, progress, BASE, LS, localEv,
} from './store.js';
import { renderBlocks, toggleSol } from './render.js';
import { Pointer, PTR_COLORS, arrowSVG } from './pointer.js';
import { Board } from './board.js';

const app = document.getElementById('app');
const screens = {};
let current = null;
const isAdmin = () => session.isAdmin();
const GRADES = [10, 11, 12];
const GRADE_NUM = { 10: 'دەیەم', 11: 'یانزەیەم', 12: 'دوانزەیەم' };
const KU = (n) => String(n);

applySettings();

// ------------------------------------------------------------------ screens
function screen(name, build) {
  if (!screens[name]) {
    const el = build();
    el.classList.add('screen', 'sc-' + name);
    app.appendChild(el);
    screens[name] = el;
    const top = $('.top', el);
    if (top) new ResizeObserver(() => el.style.setProperty('--toph', top.offsetHeight + 'px')).observe(top);
  }
  return screens[name];
}
function show(name) {
  if (current === 'reader' && name !== 'reader') closeReader();
  if (current !== name) closeBoard();
  for (const [k, el] of Object.entries(screens)) el.classList.toggle('on', k === name);
  current = name;
  document.body.dataset.screen = name;
  refreshInstallBtns();
  updateBadges();
}
// The header hides while reading downwards and comes back when scrolling up (like «بانکی پرسیار»).
function autoHide(el, sc) {
  const top = $('.top', el);
  let last = 0;
  sc.addEventListener('scroll', () => {
    const y = sc.scrollTop, d = y - last;
    last = y;
    if (y < 80 || board?.open || el.classList.contains('menu-on')) top.classList.remove('away');
    else if (d > 7) top.classList.add('away');
    else if (d < -7) top.classList.remove('away');
  }, { passive: true });
}

// ------------------------------------------------------------------ install (PWA)
let deferredPrompt = null;
const isStandalone = () => matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches || navigator.standalone === true;
const isIOS = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); deferredPrompt = e; refreshInstallBtns(); });
addEventListener('appinstalled', () => { deferredPrompt = null; toast('ئەپەکە دابەزی ✓'); refreshInstallBtns(); });
function refreshInstallBtns() { $$('[data-install]').forEach((b) => { b.hidden = isStandalone(); }); }

export function showInstall() {
  settings.set('seenInstall', true);
  const body = h(`<div>
    <div class="install-art"><img src="${BASE}icons/icon-192.png" alt=""><div><b style="font-size:1.1em">ئەپی فیزیا دابەزێنە</b>
    <p class="muted" style="margin:4px 0 0;line-height:1.9">وەک ئەپێکی ڕاستەقینە لەسەر شاشەی مۆبایلەکەت دادەنرێت، بە شاشەی پڕ کار دەکات و بەشە کراوەکان بێ ئینتەرنێتیش دەخوێنرێنەوە.</p></div></div>
    <div class="ins-act" style="margin-top:14px"></div></div>`);
  const act = body.querySelector('.ins-act');
  const m = modal({ title: 'دابەزاندن', body });
  if (isStandalone()) {
    act.innerHTML = `<p class="chip">${icon('check')} ئەپەکە پێشتر دابەزێنراوە</p>`;
  } else if (deferredPrompt) {
    const b = h(`<button class="btn primary" style="width:100%">${icon('install')}<span>دابەزاندنی ئێستا</span></button>`);
    b.onclick = async () => {
      deferredPrompt.prompt();
      try { await deferredPrompt.userChoice; } catch {}
      deferredPrompt = null; m.close(); refreshInstallBtns();
    };
    act.appendChild(b);
  } else if (isIOS) {
    act.innerHTML = `<b>بۆ ئایفۆن و ئایپاد:</b><ol class="ios-steps">
      <li>لە <b dir="ltr">Safari</b> دوگمەی بەشکردن ${icon('share')} دابگرە (لە خوارەوە یان سەرەوە).</li>
      <li>بچۆ خوارەوە و <b dir="ltr">Add to Home Screen</b> ${icon('plus')} هەڵبژێرە.</li>
      <li>لە سەرەوە <b dir="ltr">Add</b> دابگرە؛ ئایکۆنی فیزیا لەسەر شاشەکەت دەردەکەوێت.</li></ol>`;
  } else {
    act.innerHTML = `<b>بۆ ئەندرۆید:</b><ol class="ios-steps">
      <li>لە <b dir="ltr">Chrome</b> مێنیوی ⋮ (سەرەوەی شاشە) بکەرەوە.</li>
      <li><b dir="ltr">Install app</b> یان <b dir="ltr">Add to Home screen</b> هەڵبژێرە.</li>
      <li>دوگمەی <b dir="ltr">Install</b> دابگرە.</li></ol>`;
  }
}

const SEC_COLORS = [['#2457d6', '#102a6b'], ['#0f9d6b', '#06674a'], ['#e0592b', '#a63a12'], ['#7c3aed', '#4c1d95'], ['#0891b2', '#0e5a74'], ['#c2185b', '#7f0f3b'], ['#b7791f', '#7a4f0c'], ['#4f46e5', '#312e81']];

// Kurdish / Persian digits → Latin, no spaces
const normDigits = (v) => String(v || '').replace(/[٠-٩]/g, (d) => '٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[۰-۹]/g, (d) => '۰۱۲۳۴۵۶۷۸۹'.indexOf(d));

// ------------------------------------------------------------------ admin login (password) — shared by login screen + settings
async function adminLogin(pass) {
  const r = await rpc('pa_admin_login', { p_pass: pass, p_ua: navigator.userAgent.slice(0, 250) });
  if (!r?.ok) throw new Error(r?.err || 'bad');
  session.set({ role: 'admin', token: r.token, key: r.key, name: 'مامۆستا' });
}
function adminPrompt() {
  return new Promise((res) => {
    const body = h(`<form autocomplete="off">
      <p class="muted" style="margin:0 0 10px;line-height:1.9">وشەی نهێنیی مامۆستا بنووسە بۆ کردنەوەی بەڕێوەبردن: کۆدی قوتابیان، دەستکاریی ناوەڕۆک، نامەکان و پشتگیری.</p>
      <div class="field"><input class="inp pw" type="password" placeholder="••••••••" autocomplete="current-password" enterkeyhint="go"></div>
      <div class="err"></div>
      <button class="btn primary" style="width:100%">${icon('lock')} کردنەوە</button></form>`);
    let ok = false;
    const m = modal({ title: '🔒 ئەدمین', body, onClose: () => res(ok) });
    setTimeout(() => $('.pw', body).focus(), 250);
    body.onsubmit = async (e) => {
      e.preventDefault();
      const v = $('.pw', body).value;
      if (!v) return;
      const b = $('button', body); b.disabled = true;
      try { await adminLogin(v); ok = true; m.close(); }
      catch (ex) { $('.err', body).textContent = ex.message === 'bad' ? 'وشەی نهێنی هەڵەیە' : ex.message === 'busy' ? 'هەوڵی زۆر درا؛ چەند خولەکێک چاوەڕێ بکە' : 'پەیوەندی نییە'; }
      finally { b.disabled = false; }
    };
  });
}

// ------------------------------------------------------------------ login
function buildLogin() {
  const el = h(`<section class="login">
    <header class="lg-head"><div class="wrap">
      <div class="lg-brand"><span class="brand-logo">${LOGO}</span><div><h1>فیزیا</h1><small>پۆلەکانی 10 · 11 · 12 — م. ڕزگار سعید</small></div></div>
    </div></header>
    <div class="wrap lg-body">
      <form class="card lg-card" autocomplete="off">
        <div class="lg-ic">${icon('key')}</div>
        <h2 class="lg-t">کۆدی چوونەژوورەوە</h2>
        <p class="lg-s">ئەو کۆدە <b>6 ژمارەییەی</b> مامۆستا پێی داویت بنووسە</p>
        <input class="inp code-inp" name="code" inputmode="numeric" autocomplete="one-time-code" spellcheck="false" placeholder="••••••" dir="ltr" maxlength="24" enterkeyhint="go" aria-label="کۆد">
        <div class="err" role="alert"></div>
        <button class="btn primary go" type="submit">${icon('key')}<span>چوونەژوورەوە</span></button>
        <p class="lg-note">هەر کۆدێک تەنها لەسەر یەک مۆبایل کار دەکات.</p>
      </form>
      <div class="lg-links"><button class="lockbtn adm" type="button">🔒 <span>ئەدمین</span></button><button class="link" data-install type="button">${icon('install')} دابەزاندنی ئەپ</button></div>
    </div>
    <div class="credit">Rawen Group © 2026 · م. ڕزگار سعید</div>
  </section>`);
  const form = $('.lg-card', el), inp = $('.code-inp', el), err = $('.err', el), go = $('.go', el);
  let adminMode = false, busy = false;
  const setMode = (v) => {
    adminMode = v;
    inp.value = ''; err.textContent = '';
    inp.type = v ? 'password' : 'text';
    inp.inputMode = v ? 'text' : 'numeric';
    inp.placeholder = v ? 'وشەی نهێنی' : '••••••';
    inp.classList.toggle('pw', v);
    $('.lg-t', el).textContent = v ? 'چوونەژوورەوەی مامۆستا' : 'کۆدی چوونەژوورەوە';
    $('.lg-s', el).innerHTML = v ? 'وشەی نهێنیی ئەدمین بنووسە' : 'ئەو کۆدە <b>6 ژمارەییەی</b> مامۆستا پێی داویت بنووسە';
    $('.adm span', el).textContent = v ? 'قوتابی' : 'ئەدمین';
    $('.adm', el).firstChild.textContent = v ? '👤 ' : '🔒 ';
    $('.lg-ic', el).innerHTML = icon(v ? 'shield' : 'key');
    inp.focus();
  };
  $('.adm', el).onclick = () => setMode(!adminMode);
  $('[data-install]', el).onclick = showInstall;
  inp.addEventListener('input', () => {
    err.textContent = '';
    if (adminMode) return;
    const v = normDigits(inp.value).replace(/\s+/g, '');
    if (v !== inp.value) inp.value = v;
    if (/^\d{6}$/.test(v)) form.requestSubmit();
  });
  form.onsubmit = async (e) => {
    e.preventDefault();
    if (busy) return;
    const v = adminMode ? inp.value : normDigits(inp.value).trim();
    if (!v) { err.textContent = adminMode ? 'وشەی نهێنی بنووسە' : 'کۆدەکەت بنووسە'; inp.focus(); return; }
    busy = true; go.disabled = true; err.textContent = '';
    try {
      if (adminMode) await adminLogin(v);
      else {
        const r = await rpc('pa_login', { p_code: v, p_device: deviceId(), p_ua: navigator.userAgent.slice(0, 250) });
        if (!r?.ok) throw new Error(r?.err || 'bad');
        session.set({ role: 'user', code: r.code, name: r.name || '', key: r.key });
      }
      inp.value = '';
      await afterLogin();
      location.hash = '#/';
      route();
    } catch (ex) {
      err.textContent = {
        bad: adminMode ? 'وشەی نهێنی هەڵەیە' : 'ئەم کۆدە دروست نییە',
        inactive: 'ئەم کۆدە ڕاگیراوە؛ پەیوەندی بە مامۆستاوە بکە',
        devices: 'ئەم کۆدە لەسەر مۆبایلێکی تر بەکارهاتووە؛ بۆ گۆڕینی مۆبایل پەیوەندی بە مامۆستاوە بکە',
        busy: 'هەوڵی زۆر درا؛ چەند خولەکێک چاوەڕێ بکە',
      }[ex.message] || 'پەیوەندی نییە؛ ئینتەرنێتەکەت بپشکنە';
      form.animate([{ transform: 'translateX(0)' }, { transform: 'translateX(-10px)' }, { transform: 'translateX(10px)' }, { transform: 'translateX(0)' }], { duration: 300 });
      inp.select?.();
    } finally { busy = false; go.disabled = false; }
  };
  return el;
}
function showLogin() {
  screen('login', buildLogin);
  show('login');
  if (!isStandalone() && !settings.get('seenInstall')) setTimeout(() => { if (current === 'login') showInstall(); }, 1200);
}

async function afterLogin() {
  await fetchEdits(true).catch(() => {});
  startPolling();
  for (const k of ['home', 'reader']) if (screens[k]) { screens[k].remove(); delete screens[k]; }
}

// ------------------------------------------------------------------ sections model
async function allSections() {
  const idx = await contentIndex();
  const ed = cachedEdits();
  const over = new Map((ed.sections || []).map((s) => [s.id, s]));
  const list = idx.sections.map((s) => {
    const o = over.get(s.id);
    return o ? { ...s, title: o.title || s.title, num: o.num || s.num, ord: o.ord ?? s.ord, hidden: !!o.hidden, grade: o.grade || s.grade } : { ...s };
  });
  for (const s of ed.sections || []) {
    if (!s.id.startsWith('c')) continue;
    list.push({ id: s.id, grade: s.grade, num: s.num, title: s.title, ord: s.ord, hidden: !!s.hidden, kicker: s.num ? 'بەشی ' + s.num : '', lessons: [], custom: true });
  }
  return list.filter((s) => isAdmin() || !s.hidden).sort((a, b) => a.grade - b.grade || a.ord - b.ord);
}
async function findSection(id) { return (await allSections()).find((s) => s.id === id); }

// ------------------------------------------------------------------ header pieces
function topRow(extra) {
  return `<div class="row">
    <span class="brand-logo">${LOGO}</span>
    <div class="brand"><h1>فیزیا</h1><small class="who"></small></div>
    ${extra}
  </div>`;
}
function whoText() {
  const s = session.get();
  if (isAdmin()) return `<span class="adm">🔓 مامۆستا</span> ${icon('cloud')}`;
  return esc(s?.name ? `${s.name} · ${s.code}` : (s?.code || 'م. ڕزگار سعید'));
}

// ------------------------------------------------------------------ home (grades + sections)
let curGrade = +LS.get('pa.grade', 10) || 10;
function buildHome() {
  const el = h(`<section>
    <header class="top"><div class="wrap">
      ${topRow(`
        <button class="iconbtn" data-install title="دابەزاندن">${icon('install')}</button>
        <button class="iconbtn boardb" title="بۆرد">${icon('board')}</button>
        <button class="iconbtn chatb" title="نامەکان">${icon('chat')}<span class="badge-dot"></span></button>
        <button class="iconbtn setb" title="ڕێکخستنەکان">${icon('dots')}</button>`)}
      <div class="nav"><div class="parts"></div></div>
    </div></header>
    <div class="scroll body"><div class="wrap">
      <div class="count"></div>
      <main class="list"></main>
      <div class="credit">Rawen Group · م. ڕزگار سعید</div>
    </div></div>
    <button class="fab" title="بەشی نوێ" hidden>${icon('plus')}</button>
  </section>`);
  $('[data-install]', el).onclick = showInstall;
  $('.chatb', el).onclick = openChatUI;
  $('.setb', el).onclick = openSettings;
  $('.boardb', el).onclick = () => toggleBoard();
  $('.parts', el).addEventListener('click', (e) => {
    const g = e.target.closest('[data-g]')?.dataset.g;
    if (g) location.hash = '#/g/' + g;
  });
  $('.fab', el).onclick = async () => {
    const ed = await import('./editor.js');
    await ed.editSection({ grade: curGrade }, () => openHome(curGrade));
  };
  autoHide(el, $('.scroll', el));
  return el;
}
async function openHome(g) {
  if (g && GRADES.includes(g)) { curGrade = g; LS.set('pa.grade', g); }
  const el = screen('home', buildHome);
  $('.who', el).innerHTML = whoText();
  $('.fab', el).hidden = !isAdmin();
  show('home');
  const secs = await allSections().catch(() => []);
  $('.parts', el).innerHTML = GRADES.map((x) => {
    const n = secs.filter((s) => s.grade === x).length;
    return `<button class="gbox ${x === curGrade ? 'on' : ''}" data-g="${x}"><small>پۆلی</small><b>${GRADE_NUM[x]}</b><i>${n ? KU(n) + ' بەش' : 'بەم زووانە'}</i></button>`;
  }).join('');
  const list = secs.filter((s) => s.grade === curGrade);
  $('.count', el).innerHTML = list.length
    ? `${esc(GRADE_NAMES[curGrade])} · <b>${KU(list.length)}</b> بەش${isAdmin() ? ' · دەستت لەسەر ✎ دابنێ بۆ دەستکاری' : ''}`
    : '';
  const box = $('.list', el);
  box.innerHTML = list.length ? '' : `<div class="empty-note">${icon('book')}<p>${esc(GRADE_NAMES[curGrade])} بەم زووانە زیاد دەکرێت.${isAdmin() ? '<br>بە دوگمەی + بەشی نوێ زیاد بکە.' : ''}</p></div>`;
  list.forEach((s, i) => {
    const [c1, c2] = SEC_COLORS[i % SEC_COLORS.length];
    const pos = progress.get(s.id);
    const pct = pos?.f ? Math.round(Math.min(1, pos.f) * 100) : 0;
    const lessons = (s.lessons || []).map((l) => `<li>${esc(l.replace(/\s+/g, ' '))}</li>`).join('');
    const card = h(`<div class="scard card ${s.hidden ? 'ed-hidden' : ''}" role="button" tabindex="0" style="--c1:${c1};--c2:${c2}">
      <div class="sc-main">
        <span class="snum">${esc(s.num || i + 1)}</span>
        <div class="stx"><small>${esc(s.kicker || '')}${s.hidden ? ' · شاراوە' : ''}</small><b>${esc(s.title)}</b></div>
        <span class="chev">${icon('fwd')}</span>
      </div>
      ${lessons ? `<ul class="lessons">${lessons}</ul>` : ''}
      ${pct ? `<div class="sprog"><i style="--p:${pct}%"></i><span>${KU(pct)}٪ خوێندراوە</span></div>` : ''}
      ${isAdmin() ? `<div class="sec-tools"><button class="btn sm" data-k="edit">${icon('edit')} ناو</button><button class="btn sm" data-k="hide">${icon(s.hidden ? 'eye' : 'eyeoff')} ${s.hidden ? 'پیشاندان' : 'شاردنەوە'}</button>${s.custom ? `<button class="btn sm danger" data-k="del">${icon('trash')} سڕینەوە</button>` : ''}</div>` : ''}
    </div>`);
    card.addEventListener('click', async (e) => {
      const k = e.target.closest('[data-k]')?.dataset.k;
      if (!k) { location.hash = '#/r/' + s.id; return; }
      e.stopPropagation();
      const ed = await import('./editor.js');
      if (k === 'edit') await ed.editSection(s, () => openHome(curGrade));
      if (k === 'hide') { await ed.saveSection({ ...s, hidden: !s.hidden }); toast(s.hidden ? 'پیشاندرا ✓' : 'شاردرایەوە ✓'); openHome(curGrade); }
      if (k === 'del' && await confirmBox('ئەم بەشە و هەموو ناوەڕۆکەکەی بسڕدرێتەوە؟', { danger: true, ok: 'سڕینەوە' })) {
        await rpc('pa_admin_section_delete', { p_token: session.get().token, p_id: s.id });
        await fetchEdits(true); toast('سڕایەوە ✓'); openHome(curGrade);
      }
    });
    card.addEventListener('keydown', (e) => { if (e.key === 'Enter') card.click(); });
    box.appendChild(card);
  });
}

// ------------------------------------------------------------------ whiteboard (one for the whole app)
let board = null;
function toggleBoard(v) {
  if (!board) {
    board = new Board(null);
    board.onToggle = (on) => {
      $$('.boardb, [data-a=board]').forEach((b) => b.classList.toggle('on', on));
      if (on) $$('.top.away').forEach((t) => t.classList.remove('away'));
    };
  }
  board.anchor = screens[current] ? $('.top', screens[current]) : null;
  board.anchor?.classList.remove('away');
  board.toggle(v);
}
function closeBoard() { if (board?.open) board.toggle(false); }

// ------------------------------------------------------------------ reader
const R = { id: null, sec: null, ptr: null, saveT: 0, blocks: null, heads: [], raf: 0 };
function buildReader() {
  const el = h(`<section class="reader">
    <header class="top"><div class="wrap">
      <div class="row">
        <button class="iconbtn" data-a="back" title="گەڕانەوە">${icon('back')}</button>
        <div class="brand rd-brand"><small class="k"></small><h1 class="t"></h1></div>
        <button class="iconbtn" data-a="ptr" title="ماوس (P)">${icon('pointer')}</button>
        <button class="iconbtn" data-a="board" title="بۆرد (B)">${icon('board')}</button>
        <button class="iconbtn" data-a="menu" title="زیاتر">${icon('dots')}<span class="badge-dot"></span></button>
      </div>
      <div class="secrow"><div class="secs"></div><button class="pill" data-a="toc">${icon('toc')}<span>ناوەڕۆک</span></button></div>
    </div><div class="rd-prog"><i></i></div></header>
    <div class="rd-scroll scroll"><div class="rd-doc">
      <header class="rd-head card"><small class="k2"></small><h2></h2><div class="by"></div></header>
      <article class="paper"></article>
    </div></div>
    <aside class="drawer"><h3>${icon('toc')} ناوەڕۆکی بەش<button class="ibtn dr-x" aria-label="داخستن">${icon('close')}</button></h3><div class="toc-list scroll"></div></aside>
    <div class="scrim"></div>
    <div class="rd-menu" hidden></div>
    <div class="ed-bar">${icon('edit')}<span>دۆخی دەستکاری · خۆکار پاشەکەوت دەبێت</span><button class="btn sm primary">${icon('check')} تەواو</button></div>
  </section>`);
  const scroller = $('.rd-scroll', el), paper = $('.paper', el);
  $('.top', el).addEventListener('click', (e) => {
    const a = e.target.closest('[data-a]')?.dataset.a;
    if (a) readerAction(a);
    const s = e.target.closest('[data-h]');
    if (s) scrollToBlock(s.dataset.h);
  });
  $('.scrim', el).onclick = () => { toggleDrawer(false); toggleMenu(false); };
  $('.dr-x', el).onclick = () => toggleDrawer(false);
  $('.ed-bar button', el).onclick = () => import('./editor.js').then((m) => m.toggleEdit(readerApi, false));
  paper.addEventListener('click', (e) => {
    if (document.body.classList.contains('editing') || R.ptr?.on) return;
    const img = e.target.closest('.b-img img');
    if (img?.src) { lightbox(img.src); return; }
    const sv = e.target.closest('.b-svg');
    if (sv) {
      const fig = sv.cloneNode(true);
      const m = modal({ title: '', body: fig, wide: true });
      m.el.querySelector('.sheet').classList.add('svg-zoom');
      fig.addEventListener('click', () => fig.classList.toggle('big'));
    }
  });
  scroller.addEventListener('scroll', () => {
    cancelAnimationFrame(R.raf);
    R.raf = requestAnimationFrame(() => {
      const max = scroller.scrollHeight - scroller.clientHeight;
      const f = max > 0 ? scroller.scrollTop / max : 0;
      $('.rd-prog i', el).style.transform = `scaleX(${f})`;
      markCurrentLesson();
      clearTimeout(R.saveT);
      R.saveT = setTimeout(() => { if (R.id) progress.set(R.id, { y: scroller.scrollTop, f: Math.max(f, progress.get(R.id)?.f || 0) }); }, 350);
    });
  }, { passive: true });
  autoHide(el, scroller);
  document.addEventListener('keydown', (e) => {
    if (current !== 'reader' || e.target.closest('input,textarea,[contenteditable],math-field')) return;
    if (e.key === '+' || e.key === '=') readerAction('fplus');
    else if (e.key === '-') readerAction('fminus');
    else if (e.key === 'p' || e.key === 'P') readerAction('ptr');
    else if (e.key === 'b' || e.key === 'B') readerAction('board');
    else if (e.key === 'Escape') { toggleDrawer(false); toggleMenu(false); }
  });
  return el;
}
function scrollToBlock(id) {
  const el = screens.reader, sc = $('.rd-scroll', el);
  const t = $(`.paper [data-id="${CSS.escape(id)}"]`, el);
  if (!t) return;
  const top = $('.top', el);
  top.classList.remove('away');
  sc.scrollTo({ top: t.getBoundingClientRect().top - sc.getBoundingClientRect().top + sc.scrollTop - top.offsetHeight - 10, behavior: 'smooth' });
}
function markCurrentLesson() {
  const el = screens.reader;
  if (!el || !R.heads.length) return;
  const line = $('.rd-scroll', el).getBoundingClientRect().top + $('.top', el).offsetHeight + 30;
  let cur = R.heads[0].id;
  for (const hd of R.heads) { if (hd.el.getBoundingClientRect().top <= line) cur = hd.id; else break; }
  const pills = $$('.secs [data-h]', el);
  let on = null;
  pills.forEach((p) => { const v = p.dataset.h === cur; p.classList.toggle('on', v); if (v) on = p; });
  if (on && on !== R.onPill) { R.onPill = on; on.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' }); }
}
function toggleDrawer(v) {
  const el = screens.reader;
  if (!el) return;
  const d = $('.drawer', el);
  const on = v ?? !d.classList.contains('on');
  d.classList.toggle('on', on);
  $('.scrim', el).classList.toggle('on', on || el.classList.contains('menu-on'));
  if (on) {
    toggleMenu(false);
    const sr = $('.rd-scroll', el).getBoundingClientRect();
    let active = null;
    for (const it of $$('.toc-it', d)) {
      const t = $(`.paper [data-id="${CSS.escape(it.dataset.t)}"]`, el);
      if (t && t.getBoundingClientRect().top < sr.top + 160) active = it;
    }
    $$('.toc-it', d).forEach((x) => x.classList.toggle('cur', x === active));
    active?.scrollIntoView({ block: 'center' });
  }
}

// ⋮ menu of the reader: font size, solutions, contents, theme, chat, edit, settings
function toggleMenu(v) {
  const el = screens.reader;
  if (!el) return;
  const m = $('.rd-menu', el);
  const on = v ?? m.hidden;
  if (on) {
    const dark = settings.get('theme') === 'dark';
    const solsOpen = $$('.paper .b-sol', el).length && $$('.paper .b-sol', el).every((s) => s.classList.contains('open'));
    m.innerHTML = `
      <div class="mn-fs"><button data-a="fminus" title="بچووککردنی نووسین">${icon('fminus')}</button><span><small>قەبارەی نووسین</small><b class="fsv">${settings.get('fs')}</b></span><button data-a="fplus" title="گەورەکردنی نووسین">${icon('fplus')}</button></div>
      <button class="mn-it" data-a="sols">${icon(solsOpen ? 'eyeoff' : 'eye')}<span>${solsOpen ? 'داخستنی هەموو شیکارەکان' : 'کردنەوەی هەموو شیکارەکان'}</span></button>
      <button class="mn-it" data-a="toc">${icon('toc')}<span>ناوەڕۆکی بەش</span></button>
      <button class="mn-it" data-a="theme">${icon(dark ? 'sun' : 'moon')}<span>${dark ? 'ڕووکاری ڕووناک' : 'ڕووکاری تاریک'}</span></button>
      <button class="mn-it" data-a="chat">${icon('chat')}<span>${isAdmin() ? 'نامەکانی قوتابیان' : 'نامە بۆ مامۆستا'}</span><span class="badge-dot"></span></button>
      ${isAdmin() ? `<button class="mn-it ${document.body.classList.contains('editing') ? 'on' : ''}" data-a="edit">${icon('edit')}<span>دۆخی دەستکاری</span></button>` : ''}
      ${isAdmin() ? `<button class="mn-it" data-a="skpick">${icon('pen')}<span>تەختەی شیکار (دەستنووس)</span></button>` : ''}
      <button class="mn-it" data-a="set">${icon('gear')}<span>ڕێکخستنەکان</span></button>`;
    m.onclick = (e) => {
      const a = e.target.closest('[data-a]')?.dataset.a;
      if (!a) return;
      if (a === 'fplus' || a === 'fminus') { readerAction(a); $('.fsv', m).textContent = settings.get('fs'); return; }
      toggleMenu(false);
      readerAction(a);
    };
    updateBadges();
  }
  m.hidden = !on;
  el.classList.toggle('menu-on', on);
  $('[data-a=menu]', el).classList.toggle('on', on);
  $('.scrim', el).classList.toggle('on', on || $('.drawer', el).classList.contains('on'));
  if (on) $('.top', el).classList.remove('away');
}

function readerAction(a) {
  const el = screens.reader;
  const fs = settings.get('fs');
  switch (a) {
    case 'back': location.hash = R.sec ? '#/g/' + R.sec.grade : '#/'; break;
    case 'toc': toggleDrawer(); break;
    case 'menu': toggleMenu(); break;
    case 'ptr': {
      if (!R.ptr) {
        R.ptr = new Pointer($('.rd-doc', el), $('.rd-scroll', el));
        R.ptr.onClose = () => $('[data-a=ptr]', el).classList.remove('on');
      }
      const on = R.ptr.enable();
      $('[data-a=ptr]', el).classList.toggle('on', on);
      if (on && !LS.get('pa.ptrTip')) { LS.set('pa.ptrTip', 1); toast('ماوسەکە ڕابکێشە یان لەسەر وشەیەک دابگرە', 3000); }
      break;
    }
    case 'board': toggleBoard(); break;
    case 'sols': {
      const sols = $$('.paper .b-sol', el);
      const open = !sols.every((s) => s.classList.contains('open'));
      sols.forEach((s) => toggleSol(s, open, { instant: true }));
      toast(open ? 'هەموو شیکارەکان کرانەوە' : 'هەموو شیکارەکان داخران');
      break;
    }
    case 'fplus': settings.set('fs', Math.min(34, fs + 1)); break;
    case 'fminus': settings.set('fs', Math.max(13, fs - 1)); break;
    case 'theme': settings.set('theme', settings.get('theme') === 'dark' ? 'light' : 'dark'); break;
    case 'chat': openChatUI(); break;
    case 'edit': import('./editor.js').then((m) => m.toggleEdit(readerApi)); break;
    case 'skpick': import('./shikar-ui.js').then((m) => m.startPick(readerApi)); break;
    case 'set': openSettings(); break;
  }
}

const imgCtx = { loadImage };
const cleanText = (t) => t.replace(/\s+/g, ' ').replace(/ـ+/g, '').trim();
async function renderSection(keepScroll = true) {
  const el = screens.reader;
  const paper = $('.paper', el), scroller = $('.rd-scroll', el);
  const y = scroller.scrollTop;
  const data = await sectionData(R.id);
  const edits = (cachedEdits().edits || []).filter((e) => e.section === R.id);
  R.blocks = applyEdits(data.blocks, edits, { admin: isAdmin() });
  const openSols = new Set($$('.b-sol.open', paper).map((s) => s.dataset.id));
  paper.replaceChildren(...renderBlocks(R.blocks, imgCtx));
  if (openSols.size) $$('.b-sol', paper).forEach((s) => { if (openSols.has(s.dataset.id)) toggleSol(s, true, { instant: true }); });
  if (!R.blocks.length) paper.innerHTML = `<div class="empty-note">${icon('note')}<p>ئەم بەشە هێشتا بەتاڵە.${isAdmin() ? ` لە ⋮ ← دۆخی دەستکاری ${icon('edit')} ناوەڕۆک زیاد بکە.` : ''}</p></div>`;
  buildToc();
  if (keepScroll) scroller.scrollTop = y;
  if (document.body.classList.contains('editing')) (await import('./editor.js')).decorate(readerApi);
  if (isAdmin()) import('./shikar-ui.js').then((m) => { m.stopPick(); m.decorateQuestions(readerApi); });
  markCurrentLesson();
}
function buildToc() {
  const el = screens.reader;
  const list = $('.toc-list', el), secs = $('.secs', el);
  list.innerHTML = '';
  const heads = $$('.paper .b-h', el).filter((hd) => !hd.closest('.sol-in') && hd.dataset.id);
  for (const hd of heads) {
    const lv = +(hd.className.match(/lv(\d)/)?.[1] || 2);
    const it = h(`<button class="toc-it lv${lv}" data-t="${esc(hd.dataset.id)}"></button>`);
    it.textContent = cleanText(hd.textContent);
    it.onclick = () => { scrollToBlock(hd.dataset.id); toggleDrawer(false); };
    list.appendChild(it);
  }
  if (!list.children.length) list.innerHTML = '<p class="muted" style="padding:10px">هیچ سەردێڕێک نییە</p>';
  // lesson pills (بەند) in the header: top-level headings; fall back to level 2
  let top = heads.filter((hd) => hd.classList.contains('lv1'));
  if (!top.length) top = heads.filter((hd) => hd.classList.contains('lv2')).slice(0, 14);
  R.heads = top.map((hd) => ({ id: hd.dataset.id, el: hd }));
  R.onPill = null;
  secs.innerHTML = top.map((hd, i) => {
    const t = cleanText(hd.textContent);
    const m = t.match(/^بەندی\s*\(?\s*([0-9]+\s*[−\-–]\s*[0-9]+)\s*\)?\s*(.*)$/);
    const num = m ? m[1].replace(/\s+/g, '') : String(i + 1);
    const rest = (m ? m[2] : t) || '';
    return `<button class="sbox" data-h="${esc(hd.dataset.id)}" title="${esc(t)}"><small>${m ? 'بەندی' : 'بەش'}</small><b dir="ltr">${esc(m ? num.replace(/[−–]/, '-') : num)}</b><i>${esc(rest.length > 22 ? rest.slice(0, 21) + '…' : rest || ' ')}</i></button>`;
  }).join('');
  secs.parentElement.classList.toggle('no-secs', !top.length);
}
async function openReader(id) {
  const el = screen('reader', buildReader);
  const sec = await findSection(id);
  if (!sec) { toast('ئەم بەشە نەدۆزرایەوە'); location.hash = '#/'; return; }
  const same = R.id === id && current === 'reader';
  R.id = id; R.sec = sec;
  const kick = `${GRADE_NAMES[sec.grade] || ''}${sec.kicker ? ' · ' + sec.kicker : ''}`;
  $('.k', el).textContent = kick;
  $('.top .t', el).textContent = sec.title;
  $('.k2', el).textContent = kick;
  $('.rd-head h2', el).textContent = sec.title;
  $('.by', el).textContent = (sec.lessons || []).length ? `${KU(sec.lessons.length)} بەند · م. ڕزگار سعید` : 'م. ڕزگار سعید';
  show('reader');
  if (same) return;
  $('.top', el).classList.remove('away');
  const paper = $('.paper', el);
  paper.innerHTML = `<div class="empty-note"><div class="spin"></div><p>ئامادەکردنی بەش…</p></div>`;
  $('.secs', el).innerHTML = '';
  try {
    await renderSection(false);
  } catch (ex) {
    console.error(ex);
    paper.innerHTML = `<div class="empty-note">${icon('refresh')}<p>نەتوانرا بەشەکە بکرێتەوە. ئینتەرنێتەکەت بپشکنە و دووبارە هەوڵ بدەوە.</p><button class="btn sm" onclick="location.reload()">دووبارە</button></div>`;
    return;
  }
  const pos = progress.get(id);
  $('.rd-scroll', el).scrollTop = pos?.y || 0;
  markCurrentLesson();
  if (!isAdmin()) rpc('pa_event', { ...authArgs(), p_kind: 'open', p_detail: id }).catch(() => {});
}
function closeReader() {
  if (isAdmin()) import('./shikar-ui.js').then((m) => m.stopPick()).catch(() => {});
  R.ptr?.destroy(); R.ptr = null;
  const el = screens.reader;
  if (el) { $('[data-a=ptr]', el).classList.remove('on'); toggleDrawer(false); toggleMenu(false); }
  if (document.body.classList.contains('editing')) import('./editor.js').then((m) => m.toggleEdit(readerApi, false));
  R.id = null;
}
export const readerApi = {
  get id() { return R.id; },
  get sec() { return R.sec; },
  get blocks() { return R.blocks; },
  el: () => screens.reader,
  rerender: () => renderSection(true),
};

// ------------------------------------------------------------------ settings (one sheet, like «بانکی پرسیار»)
function openSettings() {
  const s = settings.all();
  const seg = (k, opts) => `<div class="seg" data-k="${k}">${opts.map(([v, l]) => `<button data-v="${v}" class="${s[k] === v ? 'on' : ''}">${l}</button>`).join('')}</div>`;
  const adm = isAdmin();
  const sess = session.get();
  const body = h(`<div class="settings">
    ${adm ? `
    <div class="set-grp adm-grp">
      <div class="sg-h">${icon('shield')} بەڕێوەبردن <span class="chip ok">${icon('cloud')} هەموو گۆڕانکارییەک خۆکار پاشەکەوت دەکرێت</span></div>
      <div class="tiles">
        <button class="tile big" data-p="codes">${icon('key')}<b>کۆدی قوتابیان</b><small>دروستکردن، ڕاگرتن، گۆڕینی مۆبایل</small></button>
        <button class="tile" data-p="chat">${icon('chat')}<b>نامەکان</b><small class="t-unread">نامەی قوتابیان</small><span class="badge-dot"></span></button>
        <button class="tile" data-p="stats">${icon('stats')}<b>ئامار</b><small>کێ چی خوێندووە</small></button>
        <button class="tile" data-p="content">${icon('layers')}<b>بەش و دەستکاری</b><small>زیادکردن، گەڕاندنەوە</small></button>
        <button class="tile" data-p="sync">${icon('github')}<b>Supabase و GitHub</b><small>هاوکاتکردن و پشتگیری</small></button>
        <button class="tile" data-p="sec">${icon('lock')}<b>وشەی نهێنی</b><small>گۆڕینی وشەی ئەدمین</small></button>
      </div>
      ${current === 'reader' ? `<button class="btn soft edt" style="width:100%;margin-top:8px">${icon('edit')} ${document.body.classList.contains('editing') ? 'داخستنی دۆخی دەستکاری' : 'دۆخی دەستکاری لەم بەشە'}</button>` : ''}
    </div>` : ''}
    <div class="set-grp">
      <div class="sg-h">${icon('palette')} ڕووکار</div>
      <div class="set-row"><div class="lbl">ڕەنگی ئەپ</div>${seg('theme', [['light', icon('sun') + ' ڕووناک'], ['dark', icon('moon') + ' تاریک']])}</div>
      <div class="set-row col"><div class="lbl">قەبارەی نووسین <b class="fsl" dir="ltr">${s.fs}</b><small class="fs-sample">نموونە: هێز = بارستە × تاودان</small></div><input type="range" min="13" max="34" step="1" value="${s.fs}"></div>
      <div class="set-row"><div class="lbl">جۆری فۆنت</div>${seg('font', [['vazir', 'ڤەزیر'], ['naskh', '<span style="font-family:Naskh">نەسخ</span>'], ['kufi', '<span style="font-family:Kufi">کوفی</span>']])}</div>
    </div>
    ${adm ? `<div class="set-grp">
      <div class="sg-h">${icon('pen')} تەختەی شیکار</div>
      <div class="set-row col"><div class="lbl">وەستانی خۆکار<small>نووسین خۆی دەوەستێت و بە پەنجەنان لەسەر تەختە بەردەوام دەبێت. لە کاتی تۆمارکردندا تۆمارەکە بەردەوام دەبێت و تەنها نووسین دەوەستێت، بۆ ئەوەی قسە بکەیت. لەناو تەختەکەش دوگمەی خێرای هەیە.</small></div>${seg('skPause', [['off', 'ناچالاک'], ['note', 'دوای تێبینی'], ['block', 'دوای هەنگاو'], ['line', 'دوای دێڕ']])}</div>
    </div>` : ''}
    <div class="set-grp">
      <div class="sg-h">${icon('pointer')} ماوس</div>
      <div class="ptr-prev"><span class="pv w"></span><span class="pv b"></span></div>
      <div class="set-row col"><div class="lbl">ڕەنگی ماوس<small>بۆ تەختەی ڕەش ڕەنگی ڕوون و بۆ تەختەی سپی ڕەنگی تۆخ هەڵبژێرە</small></div>
        <div class="swatches">${PTR_COLORS.map((c) => `<button data-c="${c}" style="--c:${c}" class="${c === s.ptrColor ? 'on' : ''}" title="${c}"></button>`).join('')}<label class="sw-custom" title="ڕەنگی تر">${icon('palette')}<input type="color" value="${/^#[0-9a-f]{6}$/i.test(s.ptrColor) ? s.ptrColor : '#e11d48'}"></label></div></div>
      <div class="set-row"><div class="lbl">قەبارەی ماوس</div>${seg('ptrSize', [['s', 'بچووک'], ['m', 'مامناوەند'], ['l', 'گەورە']])}</div>
    </div>
    <div class="set-grp">
      <div class="sg-h">${icon('install')} ئەپ</div>
      <div class="set-row" data-install><div class="lbl">دابەزاندنی ئەپ<small>ئایکۆن لەسەر شاشەی سەرەکی</small></div><button class="btn sm soft ins">${icon('install')} دابەزاندن</button></div>
      <div class="set-row"><div class="lbl">شاشەی پڕ</div><button class="btn sm soft fsb">${icon('fullscreen')} شاشەی پڕ</button></div>
      ${adm ? '' : `<div class="set-row"><div class="lbl">مامۆستا<small>چوونە ناو بەڕێوەبردن بە وشەی نهێنی</small></div><button class="btn sm soft lockbtn2">🔒 ئەدمین</button></div>`}
      <div class="set-row"><div class="lbl">چوونەدەرەوە<small dir="auto">${esc(adm ? 'مامۆستا' : `${sess?.name || ''} ${sess?.code || ''}`)}</small></div><button class="btn sm danger out">${icon('logout')} دەرچوون</button></div>
    </div>
    <p class="credit">فیزیا · وەشانی 2.0 · Rawen Group · م. ڕزگار سعید</p>
  </div>`);
  const m = modal({ title: 'ڕێکخستنەکان', body, wide: true });
  m.el.querySelector('.sheet').classList.add('set-sheet');
  const paintPrev = () => {
    const c = settings.get('ptrColor');
    $$('.ptr-prev .pv', body).forEach((p) => { p.innerHTML = arrowSVG(c); p.dataset.sz = settings.get('ptrSize'); });
    $$('.swatches [data-c]', body).forEach((b) => b.classList.toggle('on', b.dataset.c.toLowerCase() === c.toLowerCase()));
    R.ptr?.style();
  };
  paintPrev();
  body.querySelectorAll('.seg').forEach((sg) => sg.addEventListener('click', (e) => {
    const b = e.target.closest('button[data-v]');
    if (!b) return;
    sg.querySelectorAll('button').forEach((x) => x.classList.toggle('on', x === b));
    settings.set(sg.dataset.k, b.dataset.v);
    if (sg.dataset.k === 'ptrSize') paintPrev();
  }));
  $('.swatches', body).addEventListener('click', (e) => {
    const c = e.target.closest('[data-c]')?.dataset.c;
    if (c) { settings.set('ptrColor', c); paintPrev(); }
  });
  $('.sw-custom input', body).addEventListener('input', (e) => { settings.set('ptrColor', e.target.value); paintPrev(); });
  const rng = body.querySelector('input[type=range]');
  rng.oninput = () => { settings.set('fs', +rng.value); body.querySelector('.fsl').textContent = rng.value; };
  body.querySelector('.ins').onclick = () => { m.close(); showInstall(); };
  body.querySelector('[data-install]').hidden = isStandalone();
  body.querySelector('.fsb').onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else { await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); try { await window.screen.orientation.lock('portrait'); } catch {} }
    } catch { toast('ئەم وێبگەڕە شاشەی پڕ پشتگیری ناکات'); }
  };
  body.querySelector('.lockbtn2')?.addEventListener('click', async () => {
    if (await adminPrompt()) {
      m.close();
      await afterLogin();
      toast('بەخێربێیت مامۆستا ✓');
      route();
      openSettings();
    }
  });
  body.querySelector('.edt')?.addEventListener('click', () => { m.close(); import('./editor.js').then((x) => x.toggleEdit(readerApi)); });
  $$('.tile', body).forEach((t) => t.addEventListener('click', async () => {
    const p = t.dataset.p;
    if (p === 'chat') { openChatUI(); return; }
    const a = await import('./admin.js');
    a.openPanel(p, { setUnread, refresh: refreshContent, close: () => m.close() });
  }));
  body.querySelector('.out').onclick = async () => {
    if (!(await confirmBox('دەتەوێت لە ئەپەکە بچیتە دەرەوە؟', { ok: 'دەرچوون', danger: true }))) return;
    if (isAdmin()) rpc('pa_admin_logout', { p_token: session.get().token }).catch(() => {});
    session.clear();
    m.close();
    stopPolling();
    for (const k of Object.keys(screens)) if (k !== 'login') { screens[k].remove(); delete screens[k]; }
    current = null;
    location.hash = '#/';
    route();
  };
  updateBadges();
}

// ------------------------------------------------------------------ chat + unread + auto-sync polling
function openChatUI() {
  import('./chat.js').then((m) => (isAdmin() ? m.openAdminChat() : m.openChat()));
}
let unread = 0, pollT = 0;
function updateBadges() {
  $$('.chatb .badge-dot, [data-a=chat] .badge-dot, [data-a=menu] .badge-dot, .tile[data-p=chat] .badge-dot').forEach((b) => { b.textContent = unread > 9 ? '9+' : unread; b.classList.toggle('show', unread > 0); });
}
export function setUnread(n) { unread = n; updateBadges(); }

// When the teacher changes anything, the server's `ev` number moves; every phone refetches and re-renders.
let refreshing = false;
export async function refreshContent() {
  if (refreshing) return;
  refreshing = true;
  try {
    await fetchEdits(true);
    if (current === 'home') await openHome(curGrade);
    else if (current === 'reader' && R.id) {
      const sec = await findSection(R.id);
      if (!sec) { location.hash = '#/'; return; }
      R.sec = sec;
      $('.top .t', screens.reader).textContent = sec.title;
      $('.rd-head h2', screens.reader).textContent = sec.title;
      await renderSection(true);
    }
  } catch (ex) { console.warn(ex); } finally { refreshing = false; }
}
async function poll() {
  const s = session.get();
  if (!s) return;
  try {
    let r;
    if (s.role === 'admin') {
      r = await rpc('pa_admin_check', { p_token: s.token });
      if (r && r.ok === false) return forceLogout('ماوەی چوونەژوورەوەی مامۆستا تەواو بووە؛ دووبارە بچۆ ژوورەوە');
      if (r?.key && r.key !== s.key) session.set({ ...s, key: r.key });
    } else {
      r = await rpc('pa_ping', { p_code: s.code, p_device: deviceId() });
      if (r && r.ok === false) return forceLogout('کۆدەکەت ڕاگیراوە یان ئەم مۆبایلە لابراوە');
      if (r?.name !== undefined && r.name !== s.name) session.set({ ...s, name: r.name });
    }
    setUnread(+r?.unread || 0);
    if (r?.ev != null && +r.ev !== localEv() && !document.body.classList.contains('editing')) refreshContent();
  } catch { /* offline: keep going */ }
}
function startPolling() { stopPolling(); poll(); pollT = setInterval(() => { if (!document.hidden) poll(); }, 25000); }
function stopPolling() { clearInterval(pollT); }
function forceLogout(msg) {
  session.clear(); stopPolling();
  for (const k of Object.keys(screens)) if (k !== 'login') { screens[k].remove(); delete screens[k]; }
  current = null;
  toast(msg, 4500);
  location.hash = '#/';
  route();
}
document.addEventListener('visibilitychange', () => { if (!document.hidden && session.get()) poll(); });
addEventListener('online', () => { if (session.get()) poll(); });

// ------------------------------------------------------------------ router
async function route() {
  const hash = location.hash.slice(1) || '/';
  if (!session.get()) { showLogin(); return; }
  const [, a, b] = hash.split('/');
  try {
    if (a === 'r' && b) await openReader(b);
    else if (a === 'g' && b) await openHome(+b);
    else if (a === 'admin') { await openHome(); if (isAdmin()) openSettings(); history.replaceState(null, '', '#/'); }
    else await openHome();
  } catch (ex) {
    console.error(ex);
    if (String(ex.message).includes('nokey') || ex.name === 'OperationError') forceLogout('تکایە دووبارە بچۆ ژوورەوە');
    else toast('هەڵەیەک ڕوویدا؛ ئینتەرنێتەکەت بپشکنە');
  }
}
addEventListener('hashchange', route);

// ------------------------------------------------------------------ boot
(async function boot() {
  if ('serviceWorker' in navigator && location.protocol === 'https:') {
    navigator.serviceWorker.register(BASE + 'sw.js').catch(() => {});
  }
  try { await window.screen.orientation?.lock?.('portrait'); } catch {}
  if (session.get()) {
    startPolling();
    fetchEdits(true).then(() => { if (current === 'home' || current === 'reader') refreshContent(); }).catch(() => {});
  }
  await route();
  document.getElementById('boot')?.remove();
})();
