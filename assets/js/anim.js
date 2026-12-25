// Live drawings (animations) shared by the booklet and the handwriting board.
// A drawing is a function of time: draw(g, X, Y, w, h, tm, o) paints into the rectangle (X, Y, w, h) of the canvas context g.
// In the booklet a tap starts / stops it; on the board the player calls the same function while the drawing is "live".

const TAU = Math.PI * 2;

// a coil seen from the side: the front half of every turn is dark, the back half light
function coil(g, cx, ya, yb, r, turns, front, back, lw) {
  const N = Math.max(80, turns * 36), tilt = r * 0.32, lead = 9;
  const pt = (k) => {
    const th = (k / N) * turns * TAU;
    return [cx + r * Math.sin(th), ya + lead + (yb - ya - 2 * lead) * (k / N) + tilt * Math.cos(th), Math.cos(th)];
  };
  g.lineCap = g.lineJoin = 'round';
  g.lineWidth = lw;
  g.strokeStyle = front;
  g.beginPath(); g.moveTo(cx, ya); g.lineTo(...pt(0).slice(0, 2)); g.stroke();
  g.beginPath(); g.moveTo(...pt(N).slice(0, 2)); g.lineTo(cx, yb); g.stroke();
  for (const pass of [0, 1]) {                       // back first, then the front
    g.strokeStyle = pass ? front : back;
    g.beginPath();
    let pen = false;
    for (let k = 0; k <= N; k++) {
      const [x, y, c] = pt(k), on = pass ? c >= 0 : c < 0;
      if (on) { if (!pen) { g.moveTo(x, y); pen = true; } else g.lineTo(x, y); }
      else pen = false;
    }
    g.stroke();
  }
}

// two springs one after the other carrying a block of 10 N: the block moves up and down
function drawSpring(g, X, Y, w, h, tm, o) {
  const s = Math.min(w / 300, h / 380);
  g.save();
  g.translate(X + (w - 300 * s) / 2, Y + (h - 380 * s) / 2);
  g.scale(s, s);
  const ink = o.ink || '#1c1e2c', brown = o.brown || '#7a3b2a', light = o.light || '#d8bcb2';
  const T = o.period || 1.6, A = 30;
  const d = A * Math.sin((tm / T) * TAU);
  const top = 28, yb = 210 + d, joint = top + (yb - top) / 2;
  g.lineCap = 'round';
  g.strokeStyle = ink; g.lineWidth = 4;
  g.beginPath(); g.moveTo(70, top); g.lineTo(230, top); g.stroke();
  // where the block rests
  g.save(); g.setLineDash([6, 7]); g.lineWidth = 1.6; g.globalAlpha = .45;
  g.beginPath(); g.moveTo(34, 210 + 14); g.lineTo(266, 210 + 14); g.stroke(); g.restore();
  coil(g, 150, top, joint - 7, 22, 6, brown, light, 3.4);
  coil(g, 150, joint + 7, yb, 22, 6, brown, light, 3.4);
  g.fillStyle = ink;
  g.beginPath(); g.arc(150, joint, 4.6, 0, TAU); g.fill();
  g.lineWidth = 3.4; g.strokeStyle = brown;
  g.beginPath(); g.moveTo(150, joint - 7); g.lineTo(150, joint + 7); g.stroke();
  // the block
  g.fillStyle = o.paper || 'rgba(255,255,255,0)';
  g.strokeStyle = brown; g.lineWidth = 4;
  g.beginPath(); g.rect(110, yb, 80, 58); g.fill(); g.stroke();
  g.fillStyle = ink;
  g.font = '700 30px "Noto Sans", "Segoe UI", Arial, sans-serif';
  g.direction = 'ltr'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText('10 N', 150, yb + 30);
  g.restore();
}

export const ANIMS = {
  spring: { w: 300, h: 380, draw: drawSpring },
};

export function drawAnim(kind, g, X, Y, w, h, tm, o = {}) { ANIMS[kind]?.draw(g, X, Y, w, h, tm, o); }

// the block in the booklet: a canvas that moves while it is "on". `still`: a picture of the first frame (the board draws that one)
export function mountAnim(el, b, ctx) {
  const A = ANIMS[b.k];
  if (!A) return;
  const S = 2;                                             // canvas pixels per unit: sharp on a phone screen
  const cv = document.createElement('canvas');
  cv.width = A.w * S; cv.height = A.h * S;
  const g = cv.getContext('2d');
  const paint = (tm, ink) => { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(S, 0, 0, S, 0, 0); A.draw(g, 0, 0, A.w, A.h, tm, { ink, paper: ctx.still ? '#fff' : undefined }); };
  if (ctx.still) {                                         // the board: a still picture, its pixels are inked by the pen
    paint(0, '#1c1e2c');
    const im = document.createElement('img');
    im.src = cv.toDataURL('image/png');
    im.alt = b.alt || '';
    im.dataset.anim = b.k;
    el.appendChild(im);
    if (b.cap) { const fc = document.createElement('figcaption'); fc.innerHTML = b.cap; el.appendChild(fc); }
    return;
  }
  cv.className = 'anim-cv';
  cv.setAttribute('role', 'img');
  cv.setAttribute('aria-label', b.alt || 'ئەنیمەیشن');
  el.appendChild(cv);
  const hint = document.createElement('span');
  hint.className = 'anim-hint';
  hint.textContent = 'دەست لێبدە بۆ جووڵاندن';
  el.appendChild(hint);
  if (b.cap) { const fc = document.createElement('figcaption'); fc.innerHTML = b.cap; el.appendChild(fc); }
  const ink = () => getComputedStyle(cv).getPropertyValue('--ink').trim() || getComputedStyle(cv).color || '#1c1e2c';
  let tm = 0, on = false, raf = 0, last = 0;
  const frame = (now) => {
    raf = 0;
    if (!on || !cv.isConnected) { on = false; el.classList.remove('on'); return; }
    tm += Math.min(.1, (now - last) / 1000); last = now;
    paint(tm, ink());
    raf = requestAnimationFrame(frame);
  };
  const toggle = () => {
    on = !on;
    el.classList.toggle('on', on);
    el.classList.add('ran');
    if (on) { last = performance.now(); if (!raf) raf = requestAnimationFrame(frame); }
  };
  cv.addEventListener('click', toggle);
  el._anim = { toggle, isOn: () => on, time: () => tm };      // for tests
  paint(0, ink());
}
