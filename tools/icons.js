const { chromium } = require('playwright');
const out = process.argv[2];
// pad = fraction of canvas kept clear around the motif (maskable needs ~10%+ safe zone)
const svg = (rounded, pad) => `
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <rect width="512" height="512" rx="${rounded?112:0}" fill="#2b4a7e"/>
  <g transform="translate(256 256) scale(${1-pad}) translate(-256 -256)">
    <rect x="96" y="80" width="320" height="352" rx="28" fill="#f6f2e8"/>
    <rect x="96" y="80" width="320" height="64" rx="28" fill="#e3e9f4"/>
    <rect x="96" y="116" width="320" height="28" fill="#e3e9f4"/>
    <text x="256" y="314" text-anchor="middle" font-family="DejaVu Serif, Georgia, serif" font-size="190" font-weight="700" fill="#2b4a7e">λ</text>
    <circle cx="352" cy="372" r="46" fill="#1d6b3a"/>
    <path d="M330 372l15 15 29-31" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="146" y="124" font-family="DejaVu Sans Mono, monospace" font-size="34" font-weight="700" fill="#2b4a7e">Ch 7</text>
  </g>
</svg>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 512, height: 512 }, deviceScaleFactor: 1 });
  const jobs = [["icon-512.png", 512, true, 0], ["icon-192.png", 192, true, 0],
                ["icon-maskable-512.png", 512, false, 0.2], ["apple-touch-icon.png", 180, false, 0.04]];
  for (const [name, size, rounded, pad] of jobs) {
    await p.setViewportSize({ width: size, height: size });
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg(rounded,pad).replace('width="512" height="512"', `width="${size}" height="${size}"`)}</body></html>`);
    await p.screenshot({ path: `${out}/${name}`, omitBackground: true, clip: { x: 0, y: 0, width: size, height: size } });
  }
  await b.close();
})();
