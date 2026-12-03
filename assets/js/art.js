// Hand-made SVG illustrations (logo + grade cards). Animated with SMIL so they work offline everywhere.
export const LOGO = `<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="lg1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#19d39a"/><stop offset="1" stop-color="#6d5dfc"/></linearGradient>
<radialGradient id="lg2" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#ffe08a"/></radialGradient></defs>
<rect x="4" y="4" width="112" height="112" rx="30" fill="url(#lg1)"/>
<g fill="none" stroke="#fff" stroke-width="4" opacity=".95">
<ellipse cx="60" cy="60" rx="40" ry="15"/>
<ellipse cx="60" cy="60" rx="40" ry="15" transform="rotate(60 60 60)"/>
<ellipse cx="60" cy="60" rx="40" ry="15" transform="rotate(-60 60 60)"/></g>
<circle cx="60" cy="60" r="9" fill="url(#lg2)"/>
<circle r="5" fill="#fff"><animateMotion dur="3s" repeatCount="indefinite" path="M20,60 a40,15 0 1,0 80,0 a40,15 0 1,0 -80,0"/></circle>
</svg>`;

export const ART = {
  10: `<svg viewBox="0 0 200 170" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="g10a" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".95"/><stop offset="1" stop-color="#bff7e4" stop-opacity=".55"/></linearGradient>
<linearGradient id="g10b" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
<radialGradient id="g10c"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#9ff3d4"/><stop offset="1" stop-color="#2ee6a6" stop-opacity="0"/></radialGradient>
</defs>
<g transform="translate(58 92)">
<circle r="34" fill="url(#g10c)" opacity=".55"/>
<g fill="none" stroke="#e8fff6" stroke-width="2.2" opacity=".9">
<ellipse rx="44" ry="15"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="18s" repeatCount="indefinite"/></ellipse>
<ellipse rx="44" ry="15" transform="rotate(60)"><animateTransform attributeName="transform" type="rotate" from="60" to="420" dur="22s" repeatCount="indefinite"/></ellipse>
<ellipse rx="44" ry="15" transform="rotate(-60)"><animateTransform attributeName="transform" type="rotate" from="-60" to="300" dur="26s" repeatCount="indefinite"/></ellipse></g>
<circle r="8" fill="#fff"/>
<circle r="4" fill="#fff"><animateMotion dur="2.6s" repeatCount="indefinite" path="M-44,0 a44,15 0 1,0 88,0 a44,15 0 1,0 -88,0"/></circle>
</g>
<path d="M118 120 L150 52 L182 120 Z" fill="url(#g10a)" stroke="#fff" stroke-width="2"/>
<path d="M96 70 L138 88" stroke="url(#g10b)" stroke-width="5" stroke-linecap="round"/>
<g stroke-width="4" stroke-linecap="round" opacity=".95">
<path d="M162 92 L198 80" stroke="#ff5d5d"/><path d="M162 94 L198 90" stroke="#ffb347"/><path d="M163 96 L198 100" stroke="#ffe66d"/>
<path d="M163 98 L198 110" stroke="#5dff9b"/><path d="M164 100 L198 120" stroke="#5db8ff"/><path d="M164 102 L196 130" stroke="#b06dff"/></g>
<g fill="#fff"><circle cx="30" cy="30" r="1.6"><animate attributeName="opacity" values="1;.2;1" dur="2.4s" repeatCount="indefinite"/></circle><circle cx="178" cy="26" r="1.3"><animate attributeName="opacity" values=".3;1;.3" dur="3s" repeatCount="indefinite"/></circle><circle cx="110" cy="18" r="1.1"/></g>
</svg>`,
  11: `<svg viewBox="0 0 200 170" xmlns="http://www.w3.org/2000/svg">
<defs>
<radialGradient id="g11a" cx=".35" cy=".35"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#cfc8ff"/><stop offset="1" stop-color="#6d5dfc"/></radialGradient>
<linearGradient id="g11b" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".1"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity=".1"/></linearGradient>
</defs>
<ellipse cx="100" cy="88" rx="84" ry="26" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2" stroke-dasharray="4 6"/>
<circle cx="100" cy="88" r="34" fill="url(#g11a)"/>
<path d="M50 96 Q100 70 150 80" fill="none" stroke="url(#g11b)" stroke-width="7" stroke-linecap="round" opacity=".85"/>
<g><circle r="7" fill="#ffe08a" stroke="#fff" stroke-width="2"/><animateMotion dur="5s" repeatCount="indefinite" path="M16,88 a84,26 0 1,0 168,0 a84,26 0 1,0 -168,0"/></g>
<path d="M14 150 Q40 118 66 150 T118 150 T170 150" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".8">
<animate attributeName="d" dur="2.4s" repeatCount="indefinite" values="M14 150 Q40 118 66 150 T118 150 T170 150;M14 150 Q40 182 66 150 T118 150 T170 150;M14 150 Q40 118 66 150 T118 150 T170 150"/></path>
<g fill="#fff"><circle cx="24" cy="24" r="1.5"><animate attributeName="opacity" values="1;.2;1" dur="2s" repeatCount="indefinite"/></circle><circle cx="176" cy="34" r="1.8"/><circle cx="150" cy="14" r="1.1"><animate attributeName="opacity" values=".2;1;.2" dur="2.8s" repeatCount="indefinite"/></circle></g>
</svg>`,
  12: `<svg viewBox="0 0 200 170" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="g12a" x1="0" x2="1"><stop offset="0" stop-color="#ff5a5a"/><stop offset="1" stop-color="#ff9a5a"/></linearGradient>
<linearGradient id="g12b" x1="0" x2="1"><stop offset="0" stop-color="#5ab0ff"/><stop offset="1" stop-color="#9ad0ff"/></linearGradient>
<linearGradient id="g12c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3c4"/><stop offset="1" stop-color="#ffb547"/></linearGradient>
</defs>
<g fill="none" stroke="#fff" stroke-width="1.6" opacity=".55" stroke-dasharray="5 5">
<path d="M48 72 C48 20 132 20 132 72"><animate attributeName="stroke-dashoffset" from="0" to="-20" dur="1.2s" repeatCount="indefinite"/></path>
<path d="M60 72 C60 34 120 34 120 72"><animate attributeName="stroke-dashoffset" from="0" to="-20" dur="1.2s" repeatCount="indefinite"/></path>
<path d="M36 72 C36 4 144 4 144 72"><animate attributeName="stroke-dashoffset" from="0" to="-20" dur="1.2s" repeatCount="indefinite"/></path></g>
<path d="M40 150 L40 100 A50 50 0 0 1 140 100 L140 150 L114 150 L114 100 A24 24 0 0 0 66 100 L66 150 Z" fill="#e9eef7" stroke="#fff" stroke-width="2"/>
<rect x="40" y="126" width="26" height="24" fill="url(#g12a)"/><rect x="114" y="126" width="26" height="24" fill="url(#g12b)"/>
<text x="53" y="144" font-family="Vazirmatn,sans-serif" font-weight="900" font-size="14" fill="#fff" text-anchor="middle">N</text>
<text x="127" y="144" font-family="Vazirmatn,sans-serif" font-weight="900" font-size="14" fill="#fff" text-anchor="middle">S</text>
<path d="M150 18 L132 62 L148 62 L136 100 L170 50 L153 50 L166 18 Z" fill="url(#g12c)" stroke="#fff" stroke-width="1.5">
<animate attributeName="opacity" values="1;.45;1;1" dur="1.8s" repeatCount="indefinite"/></path>
<g fill="none" stroke="#ffe08a" stroke-width="2.4">
<ellipse cx="90" cy="104" rx="7" ry="13"/><ellipse cx="98" cy="104" rx="7" ry="13"/><ellipse cx="106" cy="104" rx="7" ry="13"/></g>
</svg>`,
};

export const GRADE_NAMES = { 10: 'پۆلی دەیەم', 11: 'پۆلی یانزەیەم', 12: 'پۆلی دوانزەیەم' };
