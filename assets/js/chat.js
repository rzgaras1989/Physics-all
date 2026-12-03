// In-app chat between students and the teacher (admin). Text + images, polling based.
import { icon } from './icons.js';
import { rpc } from './api.js';
import { $, h, esc, modal, toast, compressImage, fmtTime, lightbox, confirmBox } from './ui.js';
import { session, deviceId, mediaUrl } from './store.js';
import { setUnread } from './app.js';

function chatView({ me, load, upload, send, del, emptyText }) {
  const el = h(`<div class="chat">
    <div class="chat-list"><div class="chat-empty muted">${esc(emptyText)}</div></div>
    <div class="chat-prev" hidden></div>
    <form class="chat-in">
      <label class="ibtn att" title="ناردنی وێنە">${icon('image')}<input type="file" accept="image/*" hidden></label>
      <textarea rows="1" placeholder="نامەکەت بنووسە…" enterkeyhint="send"></textarea>
      <button class="ibtn on snd" type="submit" title="ناردن">${icon('send')}</button>
    </form>
  </div>`);
  const list = $('.chat-list', el), ta = $('textarea', el), prev = $('.chat-prev', el), file = $('input[type=file]', el), form = $('form', el);
  const seen = new Set();
  let last = 0, pending = null, timer = 0, alive = true, busy = false;
  const atEnd = () => list.scrollHeight - list.scrollTop - list.clientHeight < 80;
  const scrollEnd = () => { list.scrollTop = list.scrollHeight; };

  function add(m) {
    if (seen.has(m.id)) return;
    seen.add(m.id);
    last = Math.max(last, m.id);
    $('.chat-empty', list)?.remove();
    const b = h(`<div class="msg ${m.sender === me ? 'me' : 'them'}"></div>`);
    if (m.media_id) {
      const img = document.createElement('img');
      img.alt = '';
      img.style.minHeight = '80px';
      b.appendChild(img);
      const stick = atEnd();
      mediaUrl('db:' + m.media_id).then((u) => { img.src = u; img.style.minHeight = ''; img.onload = () => { if (stick) scrollEnd(); }; })
        .catch(() => { img.replaceWith(document.createTextNode('📷')); });
      img.onclick = () => img.src && lightbox(img.src);
    }
    if (m.body) { const t = document.createElement('div'); t.textContent = m.body; b.appendChild(t); }
    const tm = document.createElement('time');
    tm.textContent = fmtTime(m.created_at);
    b.appendChild(tm);
    if (del) {
      b.addEventListener('contextmenu', async (e) => {
        e.preventDefault();
        if (await confirmBox('ئەم نامەیە بسڕدرێتەوە؟', { ok: 'سڕینەوە', danger: true })) {
          try { await del(m.id); b.remove(); } catch { toast('نەسڕایەوە'); }
        }
      });
    }
    list.appendChild(b);
  }
  async function refresh() {
    try {
      const stick = atEnd();
      const arr = (await load(last)) || [];
      arr.forEach(add);
      if (arr.length && stick) scrollEnd();
    } catch {}
  }
  async function loop() {
    if (!alive) return;
    if (!document.hidden) await refresh();
    timer = setTimeout(loop, 4000);
  }
  file.onchange = async () => {
    const f = file.files[0];
    file.value = '';
    if (!f) return;
    try {
      pending = await compressImage(f, 1600, 0.8);
      prev.hidden = false;
      prev.innerHTML = `<img src="${pending.url}" alt=""><button type="button" class="ibtn rm" title="لابردن">${icon('close')}</button>`;
      $('.rm', prev).onclick = () => { pending = null; prev.hidden = true; prev.innerHTML = ''; };
    } catch { toast('ئەم وێنەیە ناخوێنرێتەوە'); }
  };
  const grow = () => { ta.style.height = '44px'; ta.style.height = Math.min(120, ta.scrollHeight + 2) + 'px'; };
  ta.addEventListener('input', grow);
  ta.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey && matchMedia('(pointer:fine)').matches) { e.preventDefault(); form.requestSubmit(); } });
  form.onsubmit = async (e) => {
    e.preventDefault();
    const body = ta.value.trim();
    if ((!body && !pending) || busy) return;
    busy = true;
    $('.snd', el).style.opacity = '.5';
    try {
      let mid = null;
      if (pending) mid = await upload(pending);
      const m = await send(body, mid);
      ta.value = ''; grow();
      pending = null; prev.hidden = true; prev.innerHTML = '';
      if (m) add(m);
      scrollEnd();
    } catch (ex) {
      toast(String(ex.message).includes('slow') ? 'نامەی زۆرت نارد؛ کەمێک چاوەڕێ بکە' : 'نامەکە نەنێردرا؛ ئینتەرنێتەکەت بپشکنە');
    } finally { busy = false; $('.snd', el).style.opacity = ''; }
  };
  const start = async () => { await refresh(); scrollEnd(); timer = setTimeout(loop, 4000); };
  const stop = () => { alive = false; clearTimeout(timer); };
  return { el, start, stop, focus: () => ta.focus() };
}

// ---------------------------------------------------------------- student side
export function openChat() {
  const s = session.get();
  const args = { p_code: s.code, p_device: deviceId() };
  const v = chatView({
    me: 'u',
    emptyText: 'هێشتا هیچ نامەیەک نییە. پرسیار یان تێبینییەکەت بنووسە؛ دەتوانیت وێنەی پرسیارەکەش بنێریت. مامۆستا لێرە وەڵامت دەداتەوە.',
    load: async (after) => { const r = await rpc('pa_my_messages', { ...args, p_after: after }); setUnread(0); return r; },
    upload: (p) => rpc('pa_media_put', { ...args, p_mime: p.mime, p_data: p.b64 }),
    send: (body, mid) => rpc('pa_send', { ...args, p_body: body, p_media: mid }),
  });
  const m = modal({ title: 'نامە بۆ مامۆستا', body: v.el, onClose: v.stop });
  m.el.querySelector('.sheet').classList.add('chat-sheet');
  v.start();
}

// ---------------------------------------------------------------- teacher side
export function openAdminChat(code) {
  const tok = () => session.get().token;
  const wrap = h('<div class="adm-chat"></div>');
  const m = modal({ title: 'نامەکانی قوتابیان', body: wrap, wide: true, onClose: () => { cur?.stop(); clearTimeout(tt); } });
  m.el.querySelector('.sheet').classList.add('chat-sheet');
  const title = m.el.querySelector('.sheet-h h3');
  let cur = null, tt = 0;

  async function threads() {
    cur?.stop(); cur = null;
    title.textContent = 'نامەکانی قوتابیان';
    wrap.innerHTML = `<div class="row" style="margin-bottom:10px"><button class="btn sm soft nw">${icon('plus')} نامەی نوێ</button><span class="spacer"></span><button class="ibtn rf" title="نوێکردنەوە">${icon('refresh')}</button></div><div class="threads"><p class="muted">…</p></div>`;
    $('.nw', wrap).onclick = pickCode;
    $('.rf', wrap).onclick = fill;
    await fill();
  }
  async function fill() {
    clearTimeout(tt);
    const box = $('.threads', wrap);
    if (!box) return;
    try {
      const arr = await rpc('pa_admin_threads', { p_token: tok() });
      setUnread(arr.reduce((a, t) => a + (+t.unread || 0), 0));
      box.innerHTML = arr.length ? '' : '<p class="muted" style="text-align:center;padding:30px 0">هێشتا هیچ قوتابییەک نامەی نەناردووە.</p>';
      for (const t of arr) {
        const it = h(`<button class="thread"><span class="av">${esc((t.name || t.code).trim().charAt(0))}</span><span class="tx"><b>${esc(t.name || '—')} <small class="code-txt muted">${esc(t.code)}</small></b><span>${esc(t.last_body || '')}</span></span><small class="muted" style="direction:ltr">${fmtTime(t.last_at)}</small>${+t.unread ? `<span class="unread">${t.unread}</span>` : ''}</button>`);
        it.onclick = () => thread(t.code, t.name);
        box.appendChild(it);
      }
    } catch { box.innerHTML = '<p class="err">نەتوانرا نامەکان بهێنرێن</p>'; }
    tt = setTimeout(() => { if (!cur && wrap.isConnected) fill(); }, 8000);
  }
  async function pickCode() {
    const codes = await rpc('pa_admin_codes', { p_token: tok() }).catch(() => []);
    const body = h(`<div><div class="field"><input class="inp" placeholder="گەڕان بە ناو یان کۆد…"></div><div class="threads" style="max-height:50vh;overflow:auto"></div></div>`);
    const mm = modal({ title: 'نامە بۆ کێ؟', body });
    const draw = (q = '') => {
      const box = $('.threads', body);
      box.innerHTML = '';
      codes.filter((c) => !q || (c.name + ' ' + c.code).toLowerCase().includes(q.toLowerCase())).forEach((c) => {
        const it = h(`<button class="thread"><span class="av">${esc((c.name || c.code).charAt(0))}</span><span class="tx"><b>${esc(c.name || '—')}</b><span class="code-txt">${esc(c.code)}</span></span></button>`);
        it.onclick = () => { mm.close(); thread(c.code, c.name); };
        box.appendChild(it);
      });
    };
    $('input', body).oninput = (e) => draw(e.target.value);
    draw();
  }
  function thread(c, name) {
    clearTimeout(tt);
    cur?.stop();
    title.innerHTML = `${esc(name || '')} <small class="code-txt muted">${esc(c)}</small>`;
    wrap.innerHTML = '';
    const back = h(`<button class="btn sm ghost" style="margin-bottom:8px">${icon('back')} هەموو نامەکان</button>`);
    back.onclick = threads;
    cur = chatView({
      me: 'a',
      emptyText: 'هیچ نامەیەک نییە. دەتوانیت یەکەم نامە بنێریت.',
      load: (after) => rpc('pa_admin_thread', { p_token: tok(), p_code: c, p_after: after }),
      upload: (p) => rpc('pa_admin_media_put', { p_token: tok(), p_kind: 'chat', p_mime: p.mime, p_data: p.b64, p_code: c }),
      send: (body, mid) => rpc('pa_admin_reply', { p_token: tok(), p_code: c, p_body: body, p_media: mid }),
      del: (id) => rpc('pa_admin_msg_delete', { p_token: tok(), p_id: id }),
    });
    wrap.append(back, cur.el);
    cur.start();
    setTimeout(() => cur?.focus(), 300);
  }
  if (code) thread(code, ''); else threads();
}
