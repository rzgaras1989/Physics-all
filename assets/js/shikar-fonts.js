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
