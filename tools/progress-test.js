// Progress bars on the home screen (2026-12-31). Serve docs/ first, then:
//   APP_URL=http://localhost:8777/ node tools/progress-test.js
// It seeds a known progress state, then checks:
// - an overall bar for all courses sits at the top of home, above the course tabs;
// - every course tab carries its own two-tone bar;
// - the paper's bar sits right under the title, above the My-weeks picker, never near the bottom;
// - each bar has two fills: seen (bright) and mastered (dark), with the right widths;
// - the bars are thick enough to see (>= 10 px for the big ones).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const SH = (process.env.SHOTS || './shots') + '/'; fs.mkdirSync(SH, { recursive: true });
const URL = process.env.APP_URL || 'http://localhost:8765/';
const fails = []; const ok = (c, m) => { if (!c) fails.push(m); };

const html = fs.readFileSync(path.join(__dirname, '..', 'docs', 'index.html'), 'utf8');
const K = /var K="([^"]+)", P="([^"]+)"/.exec(html);
const raw = Buffer.from(K[2], 'base64'), kb = Buffer.from(K[1]);
const DATA = JSON.parse(Buffer.from(raw.map((b, i) => b ^ kb[i % kb.length])).toString('utf8'));

// every item of a course: all its papers except My weeks (which only reuses the others)
const itemsOf = c => DATA.papers.filter(p => p.course === c && p.kind !== 'set').flatMap(p => p.questions.map(q => q.id));
// seed: in each course, every 3rd item seen once (wrong), every 7th mastered (right twice)
const q = {}, want = {}; let allN = 0, allS = 0, allM = 0;
for (const c of DATA.courses) {
  const ids = itemsOf(c.id); let s = 0, m = 0;
  ids.forEach((id, i) => {
    if (i % 7 === 0) { q[id] = { seen: 2, right: 2, wrong: 0, run: 2, pending: false, lastWrong: 0, lastSeen: 1 }; s++; m++; }
    else if (i % 3 === 0) { q[id] = { seen: 1, right: 0, wrong: 1, run: 0, pending: true, lastWrong: 1, lastSeen: 1 }; s++; }
  });
  want[c.id] = { n: ids.length, s, m }; allN += ids.length; allS += s; allM += m;
}
const store = { q, settings: { tone: true, timer: false, theme: 'light', paper: 'ch7' }, days: { last: null, streak: 0 }, exams: {} };
const pct = (a, b) => b ? a / b * 100 : 0;
const near = (w, v) => Math.abs(parseFloat(w) - v) < 0.05;

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 360, height: 740 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(URL);
  await p.evaluate(s => localStorage.setItem('com2413-ch7-quiz-v1', s), JSON.stringify(store));
  await p.reload(); await p.waitForTimeout(400);

  const box = sel => p.evaluate(s => { const e = document.querySelector(s); if (!e || !e.offsetParent) return null; const r = e.getBoundingClientRect(); return { top: r.top + scrollY, h: r.height, w: r.width }; }, sel);
  const width = sel => p.evaluate(s => { const e = document.querySelector(s); return e ? e.style.width : null; }, sel);
  const lum = sel => p.evaluate(s => { const e = document.querySelector(s); if (!e) return -1;
    const m = getComputedStyle(e).backgroundColor.match(/[\d.]+/g); if (!m) return -1;
    const L = m.slice(0, 3).map(v => { v = v / 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); });
    return .2126 * L[0] + .7152 * L[1] + .0722 * L[2]; }, sel);
  // hue in degrees (0-360) of an element's background colour
  const hue = sel => p.evaluate(s => { const e = document.querySelector(s); if (!e) return -1;
    const m = getComputedStyle(e).backgroundColor.match(/[\d.]+/g); if (!m) return -1;
    const [r, g, b] = m.slice(0, 3).map(v => v / 255), mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
    if (!d) return -1;
    const h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return (h * 60 + 360) % 360; }, sel);
  const hueGap = (a, b) => { const d = Math.abs(a - b) % 360; return Math.min(d, 360 - d); };

  // ---- overall bar, at the top
  const ov = await box('#ov'), courses = await box('#courses');
  ok(ov && courses && ov.top < courses.top, 'overall bar is above the course tabs: ' + JSON.stringify([ov, courses]));
  ok(ov && ov.top < 200, 'overall bar is near the top of home');
  const ovBar = await box('#ov .pbar'); ok(ovBar && ovBar.h >= 10, 'overall bar is at least 10px tall: ' + JSON.stringify(ovBar));
  ok(near(await width('#ov-seen'), pct(allS, allN)), `overall seen width ${await width('#ov-seen')} != ${pct(allS, allN)}`);
  ok(near(await width('#ov-mast'), pct(allM, allN)), `overall mastered width ${await width('#ov-mast')} != ${pct(allM, allN)}`);
  const ovTxt = await p.evaluate(() => { const e = document.getElementById('ov'); return e ? e.textContent : ''; });
  const sw = await box('#ov .pbleg .pbsw');   // the legend swatch once borrowed the Settings switch's .sw class (64x48 knob)
  ok(sw && sw.w <= 12 && sw.h <= 12, 'legend swatch is a small square: ' + JSON.stringify(sw));
  const f = n => n.toLocaleString('en-GB');
  ok(ovTxt.includes('Seen ' + f(allS)) && ovTxt.includes('Mastered ' + f(allM)) && ovTxt.includes('of ' + f(allN)), 'overall numbers shown: ' + ovTxt);

  // ---- light theme: seen is brighter than mastered, both differ from the track
  const ls = await lum('#ov-seen'), lm = await lum('#ov-mast'), lt = await lum('#ov .pbar');
  ok(ls > lm * 2.5, `light: seen (${ls.toFixed(3)}) should be much brighter than mastered (${lm.toFixed(3)})`);
  ok(Math.abs(lt - ls) > 0.1 && Math.abs(lt - lm) > 0.3, `light: fills stand out from the track (${lt.toFixed(3)})`);
  // 2026-12-31: dark-blue on light-blue was still hard to tell apart, so mastered is a different colour family
  const lhs = await hue('#ov-seen'), lhm = await hue('#ov-mast');
  ok(lhm >= 0 && hueGap(lhs, lhm) >= 60, `light: mastered hue (${lhm.toFixed(0)}) should differ from seen hue (${lhs.toFixed(0)}) by 60+ degrees`);

  // ---- each course tab has its own bar
  for (const c of DATA.courses) {
    const w = want[c.id];
    const tb = await box(`#c-${c.id} .pbar`); ok(tb && tb.h >= 5, `${c.id}: tab bar visible and >= 5px: ` + JSON.stringify(tb));
    ok(near(await width(`#c-${c.id} .pbar .s`), pct(w.s, w.n)), `${c.id}: tab seen width ${await width(`#c-${c.id} .pbar .s`)} != ${pct(w.s, w.n)}`);
    ok(near(await width(`#c-${c.id} .pbar .m`), pct(w.m, w.n)), `${c.id}: tab mastered width ${await width(`#c-${c.id} .pbar .m`)} != ${pct(w.m, w.n)}`);
  }

  // ---- the paper bar, on a chapter paper: right under the title, before the round buttons
  await p.click('#c-hs'); await p.click('#p-ch7'); await p.waitForTimeout(150);
  const ch7 = DATA.papers.find(x => x.id === 'ch7').questions.map(x => x.id);
  const s7 = ch7.filter(id => q[id]).length, m7 = ch7.filter(id => q[id] && q[id].run >= 2).length;
  const pb = await box('#pb .pbar'), tabs = await box('#papers'), hero = await box('.hero');
  ok(pb && pb.h >= 10, 'paper bar >= 10px: ' + JSON.stringify(pb));
  ok(pb && tabs && hero && pb.top > tabs.top + tabs.h && pb.top < hero.top, 'paper bar right under the paper tabs, above the title');
  ok(near(await width('#pb-seen'), pct(s7, ch7.length)) && near(await width('#pb-mast'), pct(m7, ch7.length)), 'ch7 paper bar widths');
  await p.screenshot({ path: SH + 'p1-home-light.png' });
  await p.screenshot({ path: SH + 'p1b-home-light-full.png', fullPage: true });

  // ---- My weeks: the bar must sit above the picker, not below it
  for (const c of DATA.courses) {
    const sp = DATA.papers.find(x => x.course === c.id && x.kind === 'set'); if (!sp) continue;
    await p.click('#c-' + c.id); await p.click('#p-' + sp.id); await p.waitForTimeout(150);
    await p.click('#set-all'); await p.waitForTimeout(100);
    const a = await box('#pb .pbar'), s = await box('#set-box');
    ok(a && s && a.top < s.top, `${sp.id}: paper bar above the weeks picker ` + JSON.stringify([a, s]));
    ok(a && a.top < 740, `${sp.id}: paper bar on the first screen (top ${a && a.top})`);
    if (c.id === 'db') { await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(600); await p.screenshot({ path: SH + 'p2-myweeks.png' }); }
  }

  // ---- an exam paper: a single score bar (best score) in the dark colour, no seen fill
  const ex = DATA.papers.find(x => x.kind === 'exam');
  await p.click('#c-' + ex.course); await p.click('#p-' + ex.id); await p.waitForTimeout(150);
  ok(await box('#pb .pbar'), ex.id + ': exam shows a bar');
  ok(near(await width('#pb-seen'), 0), ex.id + ': exam has no seen fill');

  // ---- dark theme
  await p.evaluate(() => { const s = JSON.parse(localStorage.getItem('com2413-ch7-quiz-v1')); s.settings.theme = 'dark'; localStorage.setItem('com2413-ch7-quiz-v1', JSON.stringify(s)); });
  await p.reload(); await p.waitForTimeout(400);
  await p.click('#c-hs'); await p.click('#p-ch7'); await p.waitForTimeout(150);
  const ds = await lum('#ov-seen'), dm = await lum('#ov-mast'), dt = await lum('#ov .pbar');
  ok(ds > dm * 2, `dark: seen (${ds.toFixed(3)}) should be much brighter than mastered (${dm.toFixed(3)})`);
  ok(dm > dt * 2, `dark: mastered (${dm.toFixed(3)}) should still stand out from the track (${dt.toFixed(3)})`);
  const dhs = await hue('#ov-seen'), dhm = await hue('#ov-mast');
  ok(dhm >= 0 && hueGap(dhs, dhm) >= 60, `dark: mastered hue (${dhm.toFixed(0)}) should differ from seen hue (${dhs.toFixed(0)}) by 60+ degrees`);
  // a mini bar's empty track must show against the tab strip behind it
  const tt = await lum('#c-db .pbar'), strip = await lum('#courses');
  ok(tt > strip * 1.5, `dark: tab track (${tt.toFixed(3)}) visible on the tab strip (${strip.toFixed(3)})`);
  await p.waitForTimeout(600); await p.screenshot({ path: SH + 'p3-home-dark.png' });

  // ---- an empty store: bars at 0, no errors
  await p.evaluate(() => localStorage.removeItem('com2413-ch7-quiz-v1')); await p.reload(); await p.waitForTimeout(300);
  ok(near(await width('#ov-seen'), 0) && near(await width('#ov-mast'), 0), 'fresh start: overall bar empty');

  ok(!errs.length, 'console errors: ' + errs.join(' | '));
  await b.close();
  console.log(fails.length ? 'FAIL\n- ' + fails.join('\n- ') : 'PASS: progress bars (' + allN + ' items, ' + DATA.courses.length + ' courses)');
  process.exit(fails.length ? 1 : 0);
})();
