// Handwriting font sets for the board: Arabic-script font + a matching Latin one (digits, units, variables).
// Greek letters and maths symbols come from a shared Playpen set.
export const FONT_SETS = {
  mirza: { name: 'میرزا', hint: 'پێنووسی ڕێک و ئاسایی', fs: 41, ar: 'mirza.woff2', lat: 'phand.woff2', css: 'SKmirza' },
  ruqaa: { name: 'ڕوقعە', hint: 'دەستنووسی خێرا', fs: 42, ar: 'ruqaa.woff2', lat: 'caveat.woff2', css: 'SKruqaa' },
  marhey: { name: 'مارکەر', hint: 'قەڵەمی ئەستوور', fs: 36, ar: 'marhey-ar.woff2', lat: 'marhey-lat.woff2', css: 'SKmarhey' },
};
export const DEFAULT_FONT = 'mirza';
export function getFont() {
  try { const f = localStorage.getItem('pa.skfont'); return FONT_SETS[f] ? f : DEFAULT_FONT; } catch { return DEFAULT_FONT; }
}
export function setFont(k) {
  try { if (FONT_SETS[k]) localStorage.setItem('pa.skfont', k); } catch { /* private mode */ }
}
// <button> chips that show a short sample in each font (the faces are declared in shikar.css)
export const fontChips = (cur = getFont()) => Object.entries(FONT_SETS)
  .map(([k, f]) => `<button type="button" class="fchip${k === cur ? ' on' : ''}" data-font="${k}" aria-label="${f.name}"><span style="font-family:${f.css},sans-serif">${f.name}</span><small>${f.hint}</small></button>`).join('');

// board colours: white / yellow paper keep the dark ink, the dark boards get chalk-coloured ink
export const BOARDS = {
  paper: { name: 'سپی', bg: '#fdfbf4', ln: '#c4d8e8', mg: '#eebebe', dark: false },
  yellow: { name: 'زەرد', bg: '#fff3b0', ln: '#e3d48c', mg: '#e6b3b3', dark: false },
  green: { name: 'سەوز', bg: '#21593f', ln: 'rgba(255,255,255,.13)', mg: 'rgba(255,255,255,.3)', dark: true },
  blue: { name: 'شین', bg: '#1f3c70', ln: 'rgba(255,255,255,.13)', mg: 'rgba(255,255,255,.3)', dark: true },
  red: { name: 'سوور', bg: '#7b2030', ln: 'rgba(255,255,255,.13)', mg: 'rgba(255,255,255,.3)', dark: true },
  black: { name: 'ڕەش', bg: '#181a20', ln: 'rgba(255,255,255,.12)', mg: 'rgba(255,255,255,.26)', dark: true },
};
export function getBoard() {
  try { const b = localStorage.getItem('pa.skboard'); return BOARDS[b] ? b : 'paper'; } catch { return 'paper'; }
}
export function setBoard(k) {
  try { if (BOARDS[k]) localStorage.setItem('pa.skboard', k); } catch { /* private mode */ }
}
