// Physics-all — main application (router, screens, reader).
import { icon } from './icons.js';
import { rpc } from './api.js';
import { LOGO, ART, GRADE_NAMES } from './art.js';
import { $, $$, esc, h, toast, modal, confirmBox, lightbox } from './ui.js';
import {
  session, settings, applySettings, deviceId, authArgs, contentIndex, sectionData, loadImage,
  fetchEdits, cachedEdits, applyEdits, progress, BASE,
} from './store.js';
import { renderBlocks, toggleSol } from './render.js';
import { Reveal } from './reveal.js';

const app = document.getElementById('app');
const screens = {};
let current = null;
const isAdmin = () => session.isAdmin();

applySettings();

// ------------------------------------------------------------------ background particles
const fx = (() => {
  const c = document.getElementById('fx');
  const g = c.getContext('2d');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let on = false, raf = 0, pts = [], W = 0, H = 0;
  function size() {
    const dpr = Math.min(2, devicePixelRatio || 1);
    W = innerWidth; H = innerHeight;
    c.width = W * dpr; c.height = H * dpr;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const n = Math.round(Math.min(64, (W * H) / 15000));
    pts = Array.from({ length: n }, () => ({
      x: Math.random() * W, y: Math.random() * H,
      vx: (Math.random() - 0.5) * 0.3, vy: (Math.random() - 0.5) * 0.3, r: Math.random() * 1.7 + 0.5,
    }));
  }
  function frame() {
    const dark = document.documentElement.dataset.theme === 'dark';
    const col = dark ? '52,211,153' : '12,159,118';
    g.clearRect(0, 0, W, H);
    for (const p of pts) {
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0 || p.x > W) p.vx *= -1;
      if (p.y < 0 || p.y > H) p.vy *= -1;
    }
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i];
      for (let j = i + 1; j < pts.length; j++) {
        const b = pts[j];
        const d = Math.hypot(a.x - b.x, a.y - b.y);
        if (d < 130) {
          g.strokeStyle = `rgba(${col},${(1 - d / 130) * (dark ? 0.22 : 0.16)})`;
          g.lineWidth = 1;
          g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke();
        }
      }
      g.fillStyle = `rgba(${col},${dark ? 0.6 : 0.45})`;
      g.beginPath(); g.arc(a.x, a.y, a.r, 0, 7); g.fill();
    }
    raf = requestAnimationFrame(frame);
  }
  addEventListener('resize', () => { if (on) size(); });
  return {
    toggle(v) {
      if (v === on) return;
      on = v;
      c.style.opacity = v ? '1' : '0';
      cancelAnimationFrame(raf);
      if (v && !reduce) { size(); raf = requestAnimationFrame(frame); }
    },
  };
})();

// ------------------------------------------------------------------ screens
function screen(name, build) {
  if (!screens[name]) {
    const el = build();
    el.classList.add('screen', 'sc-' + name);
    app.appendChild(el);
    screens[name] = el;
  }
  return screens[name];
}
function show(name) {
  if (current === 'reader' && name !== 'reader') closeReader();
  for (const [k, el] of Object.entries(screens)) el.classList.toggle('on', k === name);
  current = name;
  fx.toggle(name === 'login' || name === 'home' || name === 'grade');
  refreshInstallBtns();
  updateBadges();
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
    const b = h(`<button class="btn" style="width:100%">${icon('install')}<span>دابەزاندنی ئێستا</span></button>`);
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

// ------------------------------------------------------------------ shared art
const HERO = `<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
<defs><radialGradient id="hg1"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="#9ff3d4"/><stop offset="1" stop-color="#34d399" stop-opacity="0"/></radialGradient>
<linearGradient id="hg2" x1="0" x2="1"><stop offset="0" stop-color="#34d399"/><stop offset="1" stop-color="#8b7bff"/></linearGradient></defs>
<circle cx="200" cy="200" r="120" fill="url(#hg1)" opacity=".5"><animate attributeName="r" values="110;128;110" dur="5s" repeatCount="indefinite"/></circle>
<g fill="none" stroke="url(#hg2)" stroke-width="3">
<ellipse cx="200" cy="200" rx="160" ry="56"><animateTransform attributeName="transform" type="rotate" from="0 200 200" to="360 200 200" dur="30s" repeatCount="indefinite"/></ellipse>
<ellipse cx="200" cy="200" rx="160" ry="56" transform="rotate(60 200 200)"><animateTransform attributeName="transform" type="rotate" from="60 200 200" to="420 200 200" dur="36s" repeatCount="indefinite"/></ellipse>
<ellipse cx="200" cy="200" rx="160" ry="56" transform="rotate(-60 200 200)"><animateTransform attributeName="transform" type="rotate" from="-60 200 200" to="300 200 200" dur="42s" repeatCount="indefinite"/></ellipse></g>
<circle cx="200" cy="200" r="22" fill="#fff"/><circle cx="200" cy="200" r="22" fill="url(#hg2)" opacity=".55"/>
<circle r="9" fill="#fff"><animateMotion dur="4s" repeatCount="indefinite" path="M40,200 a160,56 0 1,0 320,0 a160,56 0 1,0 -320,0"/></circle>
<g font-family="STIX Two Math,serif" font-style="italic" fill="currentColor" opacity=".75">
<text x="24" y="64" font-size="30">F = ma<animate attributeName="opacity" values=".2;.9;.2" dur="6s" repeatCount="indefinite"/></text>
<text x="268" y="70" font-size="28">E = mc²<animate attributeName="opacity" values=".9;.2;.9" dur="7s" repeatCount="indefinite"/></text>
<text x="30" y="360" font-size="26">P = F/A<animate attributeName="opacity" values=".3;.9;.3" dur="5s" repeatCount="indefinite"/></text>
<text x="262" y="356" font-size="26">n = c/v<animate attributeName="opacity" values=".8;.2;.8" dur="8s" repeatCount="indefinite"/></text></g></svg>`;

const SEC_COLORS = [['#19c592', '#0b7d63'], ['#7c6cff', '#4b3fc9'], ['#ff9f43', '#e0592b'], ['#ff5d8f', '#c2185b'], ['#33b5ff', '#1466c4'], ['#f5c03a', '#c77d0a'], ['#b06dff', '#6d28d9'], ['#2dd4bf', '#0f766e']];

// ------------------------------------------------------------------ login
function buildLogin() {
  const el = h(`<section>
    <div class="login-wrap">
      <div class="login-hero">${HERO}</div>
      <div class="login-card glass">
        <div class="brand"><div class="brand-logo">${LOGO}</div><div><h1>فیزیا</h1><p>پۆلەکانی 10 · 11 · 12 — م. ڕزگار سعید</p></div></div>
        <form class="lf" autocomplete="off">
          <div class="field"><label class="lab">کۆدی چوونەژوورەوە</label>
          <input class="inp code-inp" name="code" autocapitalize="characters" spellcheck="false" placeholder="XXXX-XXXX" dir="ltr" maxlength="40" enterkeyhint="go"></div>
          <div class="err"></div>
          <button class="btn go" style="width:100%" type="submit">${icon('key')}<span>چوونەژوورەوە</span></button>
        </form>
        <div class="row" style="margin-top:10px;flex-wrap:wrap"><button class="link adm" type="button">${icon('shield')} <span>ئەدمین</span></button><span class="spacer"></span><button class="link" data-install type="button">${icon('install')} دابەزاندنی ئەپ</button></div>
      </div>
    </div>
    <div class="credit" style="padding-bottom:max(8px,env(safe-area-inset-bottom))">Rawen Group © 2026</div>
  </section>`);
  const form = $('.lf', el), inp = $('.code-inp', el), err = $('.err', el), lab = $('.lab', el), go = $('.go', el);
  let adminMode = false;
  $('.adm', el).onclick = () => {
    adminMode = !adminMode;
    inp.value = ''; err.textContent = '';
    inp.type = adminMode ? 'password' : 'text';
    inp.placeholder = adminMode ? '••••••••' : 'XXXX-XXXX';
    lab.textContent = adminMode ? 'وشەی نهێنیی ئەدمین' : 'کۆدی چوونەژوورەوە';
    $('.adm span', el).textContent = adminMode ? 'قوتابی' : 'ئەدمین';
    inp.focus();
  };
  $('[data-install]', el).onclick = showInstall;
  form.onsubmit = async (e) => {
    e.preventDefault();
    const v = inp.value.trim();
    if (!v) { err.textContent = adminMode ? 'وشەی نهێنی بنووسە' : 'کۆدەکەت بنووسە'; inp.focus(); return; }
    go.disabled = true; go.style.opacity = '.6'; err.textContent = '';
    try {
      if (adminMode) {
        const r = await rpc('pa_admin_login', { p_pass: v, p_ua: navigator.userAgent.slice(0, 250) });
        if (!r?.ok) throw new Error(r?.err || 'bad');
        session.set({ role: 'admin', token: r.token, key: r.key, name: 'ئەدمین' });
      } else {
        const r = await rpc('pa_login', { p_code: v, p_device: deviceId(), p_ua: navigator.userAgent.slice(0, 250) });
        if (!r?.ok) throw new Error(r?.err || 'bad');
        session.set({ role: 'user', code: r.code, name: r.name || '', key: r.key });
      }
      inp.value = '';
      await afterLogin();
      location.hash = '#/';
      route();
    } catch (ex) {
      const m = {
        bad: adminMode ? 'وشەی نهێنی هەڵەیە' : 'ئەم کۆدە بوونی نییە',
        inactive: 'ئەم کۆدە ڕاگیراوە؛ پەیوەندی بە مامۆستاوە بکە',
        devices: 'ئەم کۆدە لەسەر ژمارەی ڕێگەپێدراوی ئامێر بەکارهاتووە',
        busy: 'هەوڵی زۆر درا؛ چەند خولەکێک چاوەڕێ بکە',
      }[ex.message] || 'پەیوەندی نییە؛ ئینتەرنێتەکەت بپشکنە';
      err.textContent = m;
      el.querySelector('.login-card').animate([{ transform: 'translateX(0)' }, { transform: 'translateX(-10px)' }, { transform: 'translateX(10px)' }, { transform: 'translateX(0)' }], { duration: 300 });
    } finally { go.disabled = false; go.style.opacity = ''; }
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
  for (const k of ['home', 'grade']) if (screens[k]) { screens[k].remove(); delete screens[k]; }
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

// ------------------------------------------------------------------ home
function buildHome() {
  const el = h(`<section>
    <header class="topbar">
      <div class="title"><span class="brand-logo" style="width:40px;height:40px">${LOGO}</span><div>فیزیا<small class="who"></small></div></div>
      <span class="spacer"></span>
      <button class="ibtn" data-install title="دابەزاندن">${icon('install')}</button>
      <button class="ibtn chatb" title="نامەکان">${icon('chat')}<span class="badge-dot"></span></button>
      <button class="ibtn admb" title="بەڕێوەبردن" ${isAdmin() ? '' : 'hidden'}>${icon('shield')}</button>
      <button class="ibtn setb" title="ڕێکخستنەکان">${icon('gear')}</button>
    </header>
    <div class="home-body scroll">
      <div class="home-hello"><h2></h2><p>پۆلەکەت هەڵبژێرە و دەست بە خوێندن بکە</p></div>
      <div class="grades"></div>
    </div>
    <div class="credit" style="padding-bottom:max(6px,env(safe-area-inset-bottom))">Rawen Group · م. ڕزگار سعید</div>
  </section>`);
  $('[data-install]', el).onclick = showInstall;
  $('.chatb', el).onclick = openChatUI;
  $('.admb', el).onclick = () => { location.hash = '#/admin'; };
  $('.setb', el).onclick = openSettings;
  return el;
}
async function openHome() {
  const el = screen('home', buildHome);
  const s = session.get();
  $('.home-hello h2', el).textContent = isAdmin() ? 'بەخێربێیت مامۆستا' : `بەخێربێیت${s?.name ? '، ' + s.name : ''}`;
  $('.who', el).textContent = isAdmin() ? 'بەڕێوەبەر' : (s?.code || '');
  show('home');
  const secs = await allSections().catch(() => []);
  const grid = $('.grades', el);
  grid.innerHTML = '';
  [10, 11, 12].forEach((g, i) => {
    const n = secs.filter((x) => x.grade === g).length;
    const card = h(`<button class="gcard g${g}" style="animation-delay:${i * 90}ms">
      <div class="gbg"></div><div class="gart">${ART[g]}</div><div class="gnum">${g}</div>
      <div class="glab">${GRADE_NAMES[g]}${n ? ` · ${n} بەش` : ''}</div><div class="shine"></div>
      ${n ? '' : '<span class="gsoon">بەم زووانە</span>'}</button>`);
    card.addEventListener('pointermove', (e) => {
      if (e.pointerType !== 'mouse') return;
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      card.style.transform = `rotateY(${(x - 0.5) * 18}deg) rotateX(${(0.5 - y) * 14}deg)`;
      card.style.setProperty('--mx', x * 100 + '%');
      card.style.setProperty('--my', y * 100 + '%');
    });
    card.addEventListener('pointerleave', () => { card.style.transform = ''; });
    card.onclick = () => {
      if (!n && !isAdmin()) { toast(`${GRADE_NAMES[g]} بەم زووانە زیاد دەکرێت`); return; }
      location.hash = '#/g/' + g;
    };
    grid.appendChild(card);
  });
}

// ------------------------------------------------------------------ grade (section list)
function buildGrade() {
  const el = h(`<section>
    <header class="topbar">
      <button class="ibtn back" title="گەڕانەوە">${icon('back')}</button>
      <div class="title"><div class="gt"></div></div>
      <span class="spacer"></span>
      <button class="ibtn addsec" title="بەشی نوێ" ${isAdmin() ? '' : 'hidden'}>${icon('plus')}</button>
      <button class="ibtn chatb" title="نامەکان">${icon('chat')}<span class="badge-dot"></span></button>
      <button class="ibtn setb" title="ڕێکخستنەکان">${icon('gear')}</button>
    </header>
    <div class="scroll" style="flex:1"><div class="sec-grid"></div></div>
  </section>`);
  $('.back', el).onclick = () => { location.hash = '#/'; };
  $('.setb', el).onclick = openSettings;
  $('.chatb', el).onclick = openChatUI;
  $('.addsec', el).onclick = async () => {
    const ed = await import('./editor.js');
    await ed.editSection({ grade: el.dataset.g ? +el.dataset.g : 10 }, () => openGrade(+el.dataset.g));
  };
  return el;
}
async function openGrade(g) {
  const el = screen('grade', buildGrade);
  el.dataset.g = g;
  $('.gt', el).innerHTML = `${esc(GRADE_NAMES[g] || 'پۆل')}<small>بەشەکانی کتێبی فیزیا</small>`;
  show('grade');
  const grid = $('.sec-grid', el);
  const list = (await allSections()).filter((s) => s.grade === g);
  grid.innerHTML = list.length ? '' : `<div class="empty-note">${icon('book')}<p>هێشتا هیچ بەشێک بۆ ئەم پۆلە زیاد نەکراوە.</p></div>`;
  list.forEach((s, i) => {
    const [c1, c2] = SEC_COLORS[i % SEC_COLORS.length];
    const pos = progress.get(s.id);
    const lessons = (s.lessons || []).map((l) => `<li>${esc(l)}</li>`).join('');
    const card = h(`<div class="scard glass ${s.hidden ? 'ed-hidden' : ''}" role="button" tabindex="0" style="--c1:${c1};--c2:${c2};animation-delay:${i * 60}ms">
      <div class="snum">${esc(s.num || i + 1)}</div>
      <div class="stx"><span>${esc(s.kicker || '')}</span><b>${esc(s.title)}</b>${lessons ? `<ul class="lessons">${lessons}</ul>` : ''}</div>
      ${pos?.f ? `<div class="prog" style="width:${Math.round(Math.min(1, pos.f) * 100)}%"></div>` : ''}
      ${isAdmin() ? `<div class="sec-tools"><button class="ibtn sm" data-k="edit" title="دەستکاری">${icon('edit')}</button><button class="ibtn sm" data-k="hide" title="${s.hidden ? 'پیشاندان' : 'شاردنەوە'}">${icon(s.hidden ? 'eye' : 'eyeoff')}</button>${s.custom ? `<button class="ibtn sm" data-k="del" title="سڕینەوە">${icon('trash')}</button>` : ''}</div>` : ''}
    </div>`);
    card.addEventListener('click', async (e) => {
      const k = e.target.closest('[data-k]')?.dataset.k;
      if (!k) { location.hash = '#/r/' + s.id; return; }
      e.stopPropagation();
      const ed = await import('./editor.js');
      if (k === 'edit') await ed.editSection(s, () => openGrade(g));
      if (k === 'hide') { await ed.saveSection({ ...s, hidden: !s.hidden }); openGrade(g); }
      if (k === 'del' && await confirmBox('ئەم بەشە و هەموو ناوەڕۆکەکەی بسڕدرێتەوە؟', { danger: true, ok: 'سڕینەوە' })) {
        await rpc('pa_admin_section_delete', { p_token: session.get().token, p_id: s.id });
        await fetchEdits(true); openGrade(g);
      }
    });
    card.addEventListener('keydown', (e) => { if (e.key === 'Enter') card.click(); });
    grid.appendChild(card);
  });
}

// ------------------------------------------------------------------ reader
const R = { id: null, sec: null, reveal: null, saveT: 0, blocks: null };
function buildReader() {
  const el = h(`<section class="reader">
    <nav class="rail glass">
      <button class="ibtn" data-a="back" title="گەڕانەوە">${icon('back')}</button>
      <button class="ibtn" data-a="toc" title="ناوەڕۆکی بەش">${icon('toc')}</button>
      <div class="sep"></div>
      <button class="ibtn" data-a="mouse" title="ماوسی ئاشکراکردن">${icon('mouse')}</button>
      <button class="ibtn" data-a="sols" title="کردنەوەی هەموو شیکارەکان">${icon('eye')}</button>
      <div class="sep"></div>
      <button class="ibtn" data-a="fplus" title="گەورەکردنی نووسین">${icon('fplus')}</button>
      <span class="fsv"></span>
      <button class="ibtn" data-a="fminus" title="بچووککردنی نووسین">${icon('fminus')}</button>
      <div class="sep"></div>
      <button class="ibtn" data-a="theme" title="ڕووناک / تاریک">${icon('moon')}</button>
      <button class="ibtn" data-a="chat" title="نامە بۆ مامۆستا">${icon('chat')}<span class="badge-dot"></span></button>
      <button class="ibtn" data-a="edit" title="دەستکاریکردنی ناوەڕۆک" ${isAdmin() ? '' : 'hidden'}>${icon('edit')}</button>
      <button class="ibtn" data-a="set" title="ڕێکخستنەکان">${icon('gear')}</button>
    </nav>
    <main class="rd-main">
      <div class="rd-scroll scroll"><div class="rd-doc">
        <header class="rd-head"><div class="orb"></div><div class="k"></div><h1></h1><div class="by"></div></header>
        <article class="paper"></article>
      </div></div>
      <div class="rd-prog"><i></i></div>
    </main>
    <aside class="drawer glass"><h3>${icon('toc')} ناوەڕۆکی بەش<button class="ibtn dr-x" aria-label="داخستن">${icon('close')}</button></h3><div class="toc-list scroll"></div></aside>
    <div class="scrim"></div>
  </section>`);
  const scroller = $('.rd-scroll', el), paper = $('.paper', el);
  el.querySelector('.rail').addEventListener('click', (e) => {
    const a = e.target.closest('[data-a]')?.dataset.a;
    if (a) railAction(a);
  });
  $('.scrim', el).onclick = () => toggleDrawer(false);
  paper.addEventListener('click', (e) => {
    if (document.body.classList.contains('editing') || R.reveal?.on) return;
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
    const max = scroller.scrollHeight - scroller.clientHeight;
    const f = max > 0 ? scroller.scrollTop / max : 0;
    $('.rd-prog i', el).style.transform = `scaleX(${f})`;
    clearTimeout(R.saveT);
    R.saveT = setTimeout(() => { if (R.id) progress.set(R.id, { y: scroller.scrollTop, f: Math.max(f, progress.get(R.id)?.f || 0) }); }, 350);
  }, { passive: true });
  document.addEventListener('keydown', (e) => {
    if (current !== 'reader' || e.target.closest('input,textarea,[contenteditable],math-field')) return;
    if (e.key === '+' || e.key === '=') railAction('fplus');
    if (e.key === '-') railAction('fminus');
    if (e.key === 'm' || e.key === 'M') railAction('mouse');
    if (e.key === 'Escape') toggleDrawer(false);
  });
  return el;
}
function toggleDrawer(v) {
  const el = screens.reader;
  const d = $('.drawer', el);
  if (!d.dataset.wired) { d.dataset.wired = 1; $('.dr-x', d).onclick = () => toggleDrawer(false); }
  const on = v ?? !d.classList.contains('on');
  d.classList.toggle('on', on);
  $('.scrim', el).classList.toggle('on', on);
  $('[data-a=toc]', el).classList.toggle('on', on);
  if (on) {
    const sr = $('.rd-scroll', el).getBoundingClientRect();
    let active = null;
    for (const it of $$('.toc-it', d)) {
      const t = document.querySelector(`.paper [data-id="${it.dataset.t}"]`);
      if (t && t.getBoundingClientRect().top < sr.top + 140) active = it;
    }
    $$('.toc-it', d).forEach((x) => x.classList.toggle('cur', x === active));
    active?.scrollIntoView({ block: 'center' });
  }
}
function railAction(a) {
  const el = screens.reader;
  const fs = settings.get('fs');
  switch (a) {
    case 'back': location.hash = R.sec ? '#/g/' + R.sec.grade : '#/'; break;
    case 'toc': toggleDrawer(); break;
    case 'mouse': {
      if (!R.reveal) R.reveal = new Reveal($('.rd-doc', el), $('.rd-scroll', el), { mode: settings.get('rv') });
      const on = R.reveal.enable();
      $('[data-a=mouse]', el).classList.toggle('on', on);
      if (on) toast('ماوسەکە بەسەر دێڕەکاندا ببە، یان ماوسە سەوزەکە ڕابکێشە · ⬆⬇ بۆ دێڕ بە دێڕ', 3800);
      break;
    }
    case 'sols': {
      const sols = $$('.paper .b-sol', el);
      const open = !sols.every((s) => s.classList.contains('open'));
      sols.forEach((s) => toggleSol(s, open));
      $('[data-a=sols]', el).classList.toggle('on', open);
      $('[data-a=sols]', el).innerHTML = icon(open ? 'eyeoff' : 'eye');
      toast(open ? 'هەموو شیکارەکان کرانەوە' : 'هەموو شیکارەکان داخران');
      break;
    }
    case 'fplus': settings.set('fs', Math.min(34, fs + 1)); updateFs(); break;
    case 'fminus': settings.set('fs', Math.max(13, fs - 1)); updateFs(); break;
    case 'theme': toggleTheme(); break;
    case 'chat': openChatUI(); break;
    case 'edit': import('./editor.js').then((m) => m.toggleEdit(readerApi)); break;
    case 'set': openSettings(); break;
  }
}
function updateFs() {
  const el = screens.reader;
  if (el) $('.fsv', el).textContent = settings.get('fs');
}
function toggleTheme() {
  settings.set('theme', settings.get('theme') === 'dark' ? 'light' : 'dark');
  syncThemeIcons();
}
function syncThemeIcons() {
  const dark = settings.get('theme') === 'dark';
  $$('[data-a=theme]').forEach((b) => { b.innerHTML = icon(dark ? 'sun' : 'moon'); });
}

const imgCtx = { loadImage };
async function renderSection(keepScroll = true) {
  const el = screens.reader;
  const paper = $('.paper', el), scroller = $('.rd-scroll', el);
  const y = scroller.scrollTop;
  const data = await sectionData(R.id);
  const edits = (cachedEdits().edits || []).filter((e) => e.section === R.id);
  R.blocks = applyEdits(data.blocks, edits, { admin: isAdmin() });
  const openSols = new Set($$('.b-sol.open', paper).map((s) => s.dataset.id));
  paper.replaceChildren(...renderBlocks(R.blocks, imgCtx));
  if (openSols.size) $$('.b-sol', paper).forEach((s) => { if (openSols.has(s.dataset.id)) toggleSol(s, true); });
  if (!R.blocks.length) paper.innerHTML = `<div class="empty-note">${icon('note')}<p>ئەم بەشە هێشتا بەتاڵە.${isAdmin() ? ` لە دوگمەی دەستکاری ${icon('edit')} ناوەڕۆک زیاد بکە.` : ''}</p></div>`;
  buildToc();
  if (keepScroll) scroller.scrollTop = y;
  if (document.body.classList.contains('editing')) (await import('./editor.js')).decorate(readerApi);
}
function buildToc() {
  const el = screens.reader;
  const list = $('.toc-list', el);
  list.innerHTML = '';
  for (const hd of $$('.paper .b-h', el)) {
    if (hd.closest('.sol-in')) continue;
    const lv = +(hd.className.match(/lv(\d)/)?.[1] || 2);
    const it = h(`<button class="toc-it lv${lv}" data-t="${hd.dataset.id}"></button>`);
    it.textContent = hd.textContent.replace(/\s+/g, ' ').replace(/ـ+/g, '').trim();
    it.onclick = () => {
      const sc = $('.rd-scroll', el);
      sc.scrollTo({ top: hd.getBoundingClientRect().top - sc.getBoundingClientRect().top + sc.scrollTop - 14, behavior: 'smooth' });
      toggleDrawer(false);
    };
    list.appendChild(it);
  }
  if (!list.children.length) list.innerHTML = '<p class="muted" style="padding:10px">هیچ سەردێڕێک نییە</p>';
}
async function openReader(id) {
  const el = screen('reader', buildReader);
  const sec = await findSection(id);
  if (!sec) { toast('ئەم بەشە نەدۆزرایەوە'); location.hash = '#/'; return; }
  const same = R.id === id && current === 'reader';
  R.id = id; R.sec = sec;
  $('.k', el).textContent = `${GRADE_NAMES[sec.grade] || ''}${sec.kicker ? ' · ' + sec.kicker : ''}`;
  $('.rd-head h1', el).textContent = sec.title;
  $('.by', el).textContent = (sec.lessons || []).length ? `${sec.lessons.length} بەند · ` + sec.lessons.map((l) => l.replace(/^بەندی\s*/, '').replace(/\s+/g, ' ')).join(' — ') : '';
  updateFs(); syncThemeIcons();
  $('[data-a=sols]', el).innerHTML = icon('eye');
  $('[data-a=sols]', el).classList.remove('on');
  show('reader');
  if (same) return;
  const paper = $('.paper', el);
  paper.innerHTML = `<div class="empty-note"><div class="spin"></div><p>ئامادەکردنی بەش…</p></div>`;
  try {
    await renderSection(false);
  } catch (ex) {
    console.error(ex);
    paper.innerHTML = `<div class="empty-note">${icon('refresh')}<p>نەتوانرا بەشەکە بکرێتەوە. ئینتەرنێتەکەت بپشکنە و دووبارە هەوڵ بدەوە.</p><button class="btn sm" onclick="location.reload()">دووبارە</button></div>`;
    return;
  }
  const pos = progress.get(id);
  $('.rd-scroll', el).scrollTop = pos?.y || 0;
  if (!isAdmin()) rpc('pa_event', { ...authArgs(), p_kind: 'open', p_detail: id }).catch(() => {});
}
function closeReader() {
  R.reveal?.destroy(); R.reveal = null;
  const el = screens.reader;
  if (el) { $('[data-a=mouse]', el).classList.remove('on'); toggleDrawer(false); }
  if (document.body.classList.contains('editing')) import('./editor.js').then((m) => m.toggleEdit(readerApi, false));
  R.id = null;
}
export const readerApi = {
  get id() { return R.id; },
  get sec() { return R.sec; },
  get blocks() { return R.blocks; },
  el: () => screens.reader,
  rerender: () => renderSection(true),
  rebuildReveal: () => { if (R.reveal?.on) R.reveal.build(); },
};

// ------------------------------------------------------------------ settings
function openSettings() {
  const s = settings.all();
  const seg = (k, opts) => `<div class="seg" data-k="${k}">${opts.map(([v, l]) => `<button data-v="${v}" class="${s[k] === v ? 'on' : ''}">${l}</button>`).join('')}</div>`;
  const body = h(`<div>
    <div class="set-row"><div class="lbl">ڕووکار<small>ڕووناک یان تاریک</small></div>${seg('theme', [['light', icon('sun') + ' ڕووناک'], ['dark', icon('moon') + ' تاریک']])}</div>
    <div class="set-row"><div class="lbl">قەبارەی نووسین<small class="fs-sample">نموونە: هێز = بارستە × خێرایی</small></div><input type="range" min="13" max="34" step="1" value="${s.fs}"><b class="fsl" style="min-width:2ch;direction:ltr">${s.fs}</b></div>
    <div class="set-row"><div class="lbl">جۆری فۆنت</div>${seg('font', [['vazir', 'ڤەزیر'], ['naskh', '<span style="font-family:Naskh">نەسخ</span>'], ['kufi', '<span style="font-family:Kufi">کوفی</span>']])}</div>
    <div class="set-row"><div class="lbl">شێوازی ماوس<small>چۆنیەتی ئاشکرابوونی دێڕەکان</small></div>${seg('rv', [['wipe', 'بە دوای ماوسدا'], ['line', 'دێڕ بە دێڕ']])}</div>
    <div class="set-row" data-install><div class="lbl">دابەزاندنی ئەپ<small>ئایکۆن لەسەر شاشەی سەرەکی</small></div><button class="btn sm soft ins">${icon('install')} دابەزاندن</button></div>
    <div class="set-row"><div class="lbl">شاشەی پڕ</div><button class="btn sm soft fsb">${icon('fullscreen')} شاشەی پڕ</button></div>
    ${isAdmin() ? `<div class="set-row"><div class="lbl">بەڕێوەبردن<small>کۆدەکان، نامەکان، ئامارەکان</small></div><button class="btn sm soft adm">${icon('shield')} کردنەوە</button></div>` : ''}
    <div class="set-row"><div class="lbl">چوونەدەرەوە<small>${esc(isAdmin() ? 'ئەدمین' : (session.get()?.code || ''))}</small></div><button class="btn sm danger out">${icon('logout')} دەرچوون</button></div>
    <p class="credit" style="margin-top:12px">فیزیا · وەشانی 1.0 · Rawen Group</p>
  </div>`);
  const m = modal({ title: 'ڕێکخستنەکان', body });
  body.querySelectorAll('.seg').forEach((sg) => sg.addEventListener('click', (e) => {
    const b = e.target.closest('button[data-v]');
    if (!b) return;
    sg.querySelectorAll('button').forEach((x) => x.classList.toggle('on', x === b));
    settings.set(sg.dataset.k, b.dataset.v);
    if (sg.dataset.k === 'theme') syncThemeIcons();
    if (sg.dataset.k === 'rv' && R.reveal) R.reveal.mode = b.dataset.v;
  }));
  const rng = body.querySelector('input[type=range]');
  rng.oninput = () => { settings.set('fs', +rng.value); body.querySelector('.fsl').textContent = rng.value; updateFs(); };
  body.querySelector('.ins').onclick = () => { m.close(); showInstall(); };
  body.querySelector('[data-install]').hidden = isStandalone();
  body.querySelector('.fsb').onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else { await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); try { await window.screen.orientation.lock('landscape'); } catch {} }
    } catch { toast('ئەم وێبگەڕە شاشەی پڕ پشتگیری ناکات'); }
  };
  body.querySelector('.adm')?.addEventListener('click', () => { m.close(); location.hash = '#/admin'; });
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
}

// ------------------------------------------------------------------ chat + unread polling
function openChatUI() {
  import('./chat.js').then((m) => (isAdmin() ? m.openAdminChat() : m.openChat()));
}
let unread = 0, pollT = 0;
function updateBadges() {
  $$('.chatb .badge-dot, [data-a=chat] .badge-dot').forEach((b) => { b.textContent = unread > 9 ? '9+' : unread; b.classList.toggle('show', unread > 0); });
}
export function setUnread(n) { unread = n; updateBadges(); }
async function poll() {
  const s = session.get();
  if (!s) return;
  try {
    if (s.role === 'admin') {
      const r = await rpc('pa_admin_check', { p_token: s.token });
      if (r && r.ok === false) return forceLogout('ماوەی چوونەژوورەوەی ئەدمین تەواو بووە؛ دووبارە بچۆ ژوورەوە');
      if (r?.key && r.key !== s.key) session.set({ ...s, key: r.key });
      setUnread(+r?.unread || 0);
    } else {
      const r = await rpc('pa_ping', { p_code: s.code, p_device: deviceId() });
      if (r && r.ok === false) return forceLogout('کۆدەکەت ڕاگیراوە یان ئەم ئامێرە لابراوە');
      if (r?.name !== undefined && r.name !== s.name) session.set({ ...s, name: r.name });
      setUnread(+r?.unread || 0);
    }
  } catch { /* offline: keep going */ }
}
function startPolling() { stopPolling(); poll(); pollT = setInterval(() => { if (!document.hidden) poll(); }, 30000); }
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

// ------------------------------------------------------------------ admin screen
async function openAdmin() {
  const m = await import('./admin.js');
  const el = screen('admin', () => m.buildAdmin({ openSettings, setUnread, back: () => { location.hash = '#/'; } }));
  show('admin');
  m.showAdmin(el);
}

// ------------------------------------------------------------------ router
async function route() {
  const hash = location.hash.slice(1) || '/';
  if (!session.get()) { showLogin(); return; }
  const [, a, b] = hash.split('/');
  try {
    if (a === 'g' && b) await openGrade(+b);
    else if (a === 'r' && b) await openReader(b);
    else if (a === 'admin' && isAdmin()) await openAdmin();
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
  syncThemeIcons();
  if (session.get()) {
    startPolling();
    fetchEdits(true).then((ed) => {
      // refresh visible views when content edits changed since last visit
      if (current === 'grade' && screens.grade) openGrade(+screens.grade.dataset.g);
      if (current === 'home') openHome();
      if (current === 'reader' && R.id && ed) renderSection(true);
    }).catch(() => {});
  }
  await route();
  document.getElementById('boot')?.remove();
})();
