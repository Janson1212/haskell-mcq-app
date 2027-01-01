// The Knowledge page: a keyword flowchart per module, and a detail sheet per keyword. Serve docs/ first, then:
//   APP_URL=http://localhost:8777/ node tools/knowledge-test.js
// ONLY=db, sd, sec or ui runs one part; run the four side by side to save time.
// It reads the payload out of docs/index.html and checks, at 360x740 touch:
// - the page opens from the bottom bar, and the phone's Back button closes the detail first, then the page;
// - every keyword of every module is on its flowchart exactly once, readable, and not overlapping another;
// - every arrow in the data is drawn, starts at its parent and ends at its child;
// - tapping EVERY keyword shows its own meaning, pros, cons, tags and source, and every tag opens its keyword;
// - search, "Show in the flowchart", dark theme, and that saved progress is never touched.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const SH = (process.env.SHOTS || './shots') + '/'; fs.mkdirSync(SH, { recursive: true });
const URL = process.env.APP_URL || 'http://localhost:8765/';
const ONLY = process.env.ONLY || '';   // db, sd, sec: that module's keywords; ui: everything else
const fails = []; const ok = (c, m) => { if (!c) fails.push(m); };

const html = fs.readFileSync(path.join(__dirname, '..', 'docs', 'index.html'), 'utf8');
const K = /var K="([^"]+)", P="([^"]+)"/.exec(html);
const raw = Buffer.from(K[2], 'base64'), kb = Buffer.from(K[1]);
const DATA = JSON.parse(Buffer.from(raw.map((b, i) => b ^ kb[i % kb.length])).toString('utf8'));
const KW = DATA.kw || { mods: [], words: {} };
const plain = s => String(s).replace(/[`*]/g, '').replace(/\\/g, '').replace(/_\{([^}]*)\}/g, '$1').replace(/\s+/g, ' ').trim();

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 360, height: 740 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(URL); await p.waitForTimeout(300);
  const on = id => p.evaluate(i => { const e = document.getElementById(i); return !!e && e.classList.contains('on'); }, id);
  const shown = id => p.evaluate(i => { const e = document.getElementById(i); return !!e && !e.hidden && !!e.getClientRects().length; }, id);
  const wide = async tag => { const w = await p.evaluate(() => [innerWidth, document.documentElement.scrollWidth]); ok(w[0] === 360 && w[1] <= 360, `${tag}: page is wider than the phone ${w}`); };

  ok(KW.mods.map(m => m.id).join() === 'db,sd,sec', 'three modules: ' + KW.mods.map(m => m.id));
  ok(await shown('nav-know') && await shown('nav-quiz'), 'bottom bar on home');
  if (!KW.mods.length || !(await shown('nav-know'))) { console.log('FAIL\n- ' + fails.join('\n- ')); await b.close(); process.exit(1); }

  // answer one question first, so there is saved progress to protect
  await p.click('#m-mixed'); ok(!(await shown('nav-know')), 'no bottom bar during a round');
  await p.locator('.opt').first().click(); if (await p.locator('#btn-next:has-text("Check answer")').count()) await p.click('#btn-next');
  await p.click('#btn-quit'); await p.click('#btn-home');
  const saved = () => p.evaluate(() => { const s = JSON.parse(localStorage.getItem('com2413-ch7-quiz-v1')); return JSON.stringify([s.q, s.days, s.exams]); });
  const before = await saved();
  await p.screenshot({ path: SH + 'k0-home.png' });

  await p.click('#nav-know'); ok(await on('s-know') && !(await on('s-home')), 'Knowledge opens');
  await p.waitForTimeout(150); await p.screenshot({ path: SH + 'k1-first.png' });
  let nEdges = 0, nWords = 0, nTags = 0;

  for (const m of KW.mods.filter(m => !ONLY || m.id === ONLY)) {
    await p.click('#k-m-' + m.id);
    ok(await p.locator('#k-m-' + m.id + '[aria-selected=true]').count() === 1, m.id + ': module tab selected');
    const heads = await p.locator('#k-map .kt').count(); ok(heads === m.topics.length, `${m.id}: ${heads} topic boxes, want ${m.topics.length}`);
    await p.click('#k-all'); await p.waitForTimeout(250); await wide(m.id);
    await p.screenshot({ path: SH + `k2-${m.id}-all.png`, fullPage: true });

    // ---- every keyword once, inside the screen, text not cut, no two boxes overlapping
    const want = Object.keys(KW.words).filter(id => KW.words[id].m === m.id); nWords += want.length;
    const geo = await p.evaluate(() => [...document.querySelectorAll('#k-map .kn')].map(e => { const r = e.getBoundingClientRect();
      const s = e.querySelector('.knt') || e, t = document.createRange(); t.selectNodeContents(s); const tr = t.getBoundingClientRect();
      return { id: e.dataset.kw, x: r.left, y: r.top + scrollY, w: r.width, h: r.height, cut: tr.width > r.width + 0.5 || tr.left < r.left - 0.5 || tr.height > r.height + 0.5, txt: s.textContent }; }));
    ok(geo.map(g => g.id).sort().join() === want.slice().sort().join(), `${m.id}: keywords on the chart differ from the data`);
    geo.forEach(g => {
      ok(!g.cut, `${g.id}: name is cut off (${g.txt})`); ok(g.h >= 44 && g.w >= 44, `${g.id}: tap target ${Math.round(g.w)}x${Math.round(g.h)}`);
      ok(g.x >= 0 && g.x + g.w <= 360, `${g.id}: sticks out of the screen`); ok(plain(g.txt) === plain(KW.words[g.id].n), `${g.id}: shows "${g.txt}"`);
    });
    for (let i = 0; i < geo.length; i++) for (let j = i + 1; j < Math.min(geo.length, i + 14); j++) {
      const a = geo[i], c = geo[j]; ok(a.x + a.w <= c.x + .5 || c.x + c.w <= a.x + .5 || a.y + a.h <= c.y + .5 || c.y + c.h <= a.y + .5, `${a.id} overlaps ${c.id}`);
    }
    // a word broken in the middle shows as more lines than its words can explain
    const broken = await p.evaluate(() => { const out = []; document.querySelectorAll('#k-map .knt').forEach(e => { const t = e.firstChild; if (!t || t.nodeType !== 3) return;
      const s = t.data; let k = 0; s.split(/(\s+)/).forEach(w => { if (w.trim()) { const r = document.createRange(); r.setStart(t, k); r.setEnd(t, k + w.length); const tops = new Set([...r.getClientRects()].map(x => Math.round(x.top))); if (tops.size > 1 && !w.includes('-')) out.push(s); } k += w.length; }); }); return out; });
    ok(!broken.length, `${m.id}: words split across lines: ${broken.slice(0, 8)}`);
    const lab = await p.evaluate(() => [...document.querySelectorAll('#k-map .krel')].filter(e => { const r = e.getBoundingClientRect(); return e.scrollWidth > e.clientWidth + 1 || r.left < 0 || r.right > 360; }).map(e => e.textContent));
    ok(!lab.length, `${m.id}: arrow labels cut: ${lab.slice(0, 6)}`);

    // ---- every arrow drawn, from its parent's bottom edge to its child's top edge
    const edges = await p.evaluate(() => { const out = []; document.querySelectorAll('#k-map .kpart').forEach(part => { const o = part.getBoundingClientRect();
      part.querySelectorAll('path.ke').forEach(e => { const L = e.getTotalLength(), a = e.getPointAtLength(0), z = e.getPointAtLength(L); out.push({ f: e.dataset.f, t: e.dataset.t, ax: a.x + o.left, ay: a.y + o.top + scrollY, zx: z.x + o.left, zy: z.y + o.top + scrollY }); }); }); return out; });
    const boxes = await p.evaluate(() => Object.fromEntries([...document.querySelectorAll('#k-map [data-node]')].map(e => { const r = e.getBoundingClientRect(); return [e.dataset.node, { l: r.left, r: r.right, t: r.top + scrollY, b: r.bottom + scrollY }]; })));
    const wantE = []; m.topics.forEach(t => t.parts.forEach((pt, pi) => pt.edges.forEach(([r, i, j]) => { const nm = (row, k) => k < 0 ? `${t.id}/${pi}/${row}` : pt.rows[row].n[k]; wantE.push(nm(r - 1, i) + '>' + nm(r, j)); })));
    ok(edges.map(e => e.f + '>' + e.t).sort().join() === wantE.sort().join(), `${m.id}: arrows drawn differ from the data (${edges.length} / ${wantE.length})`);
    edges.forEach(e => { const f = boxes[e.f], t = boxes[e.t]; nEdges++;
      ok(f && t && Math.abs(e.ay - f.b) < 2 && e.ax >= f.l && e.ax <= f.r, `arrow ${e.f}>${e.t} does not start at its parent`);
      ok(f && t && e.zy <= t.t + 1 && t.t - e.zy < 8 && e.zx >= t.l && e.zx <= t.r, `arrow ${e.f}>${e.t} does not end at its child`); });

    // ---- arrows from different parents never touch: a merged line would claim a link that isn't there
    const touch = await p.evaluate(() => { const out = []; document.querySelectorAll('#k-map .kpart').forEach(part => {
      const L = [...part.querySelectorAll('path.ke')].map(e => { const n = e.getTotalLength(), pts = []; for (let d = 0; d <= n; d += 2) { const q = e.getPointAtLength(d); pts.push([q.x, q.y]); } return { f: e.dataset.f, t: e.dataset.t, pts }; });
      for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) if (L[i].f !== L[j].f && L[i].pts.some(a => L[j].pts.some(b => Math.abs(a[0] - b[0]) < 3 && Math.abs(a[1] - b[1]) < 3))) out.push(L[i].f + '>' + L[i].t + ' and ' + L[j].f + '>' + L[j].t); }); return out; });
    ok(!touch.length, `${m.id}: arrows touch: ${touch.join('; ')}`);

    // ---- tap every keyword; follow every tag
    for (const id of want) {
      const w = KW.words[id];
      const read = () => p.evaluate(() => { const v = i => { const e = document.getElementById(i); return e && !e.hidden ? e : null; }, li = i => { const e = v(i); return e ? [...e.querySelectorAll('li')].map(x => x.textContent.trim()) : []; };
        return { open: !document.getElementById('k-sheet').hidden, name: v('kd-name').textContent, what: v('kd-what').textContent, steps: li('kd-steps'), rows: v('kd-rows') ? [...v('kd-rows').querySelectorAll('dt,dd')].map(x => x.textContent.trim()) : [], pros: li('kd-pros'), cons: li('kd-cons'), like: v('kd-like') ? v('kd-like').textContent : '',
          tags: [...document.querySelectorAll('#kd-tags button')].map(x => x.dataset.kw), src: v('kd-src').textContent, small: [...document.querySelectorAll('#k-sheet button, #k-sheet a')].filter(x => x.offsetParent && x.getBoundingClientRect().height < 44).length, over: document.querySelector('#k-sheet .in').scrollWidth > 361 }; });
      await p.evaluate(i => document.querySelector(`#k-map [data-kw="${i}"]`).click(), id);
      const d = await read();
      ok(d.open && plain(d.name) === plain(w.n), `${id}: detail shows "${d.name}"`); ok(plain(d.what) === plain(w.w), `${id}: meaning differs`);
      ok(JSON.stringify(d.pros.map(plain)) === JSON.stringify((w.p || []).map(plain)), `${id}: pros differ`); ok(JSON.stringify(d.cons.map(plain)) === JSON.stringify((w.c || []).map(plain)), `${id}: cons differ`);
      ok(JSON.stringify(d.steps.map(plain)) === JSON.stringify((w.o || []).map(plain)), `${id}: steps differ`); ok(JSON.stringify(d.rows.map(plain)) === JSON.stringify((w.b || []).flat().map(plain)), `${id}: table differs`);
      ok(/^Exam method/.test(d.src) === !!(w.o || w.b), `${id}: method entries, and only they, say they are not slide text`);
      if (w.o || w.b) await p.locator('#k-sheet .in').evaluate(e => { e.style.maxHeight = 'none'; }).then(() => p.locator('#k-sheet .in').screenshot({ path: SH + `k8-${id.replace(/\W/g, '-')}.png` })).then(() => p.locator('#k-sheet .in').evaluate(e => { e.style.maxHeight = ''; }));
      ok(d.tags.join() === w.r.join() && d.tags.length > 0, `${id}: tags differ or none`); ok(d.src.includes(w.s), `${id}: no source`); ok(!!w.l === !!d.like, `${id}: analogy`);
      const cut = await p.evaluate(() => [...document.querySelectorAll('#k-sheet .in code')].filter(c => c.scrollWidth > c.clientWidth + 1 && getComputedStyle(c).display !== 'inline' || c.getBoundingClientRect().right > 360).map(c => c.textContent));
      ok(!cut.length, `${id}: code is cut off at the edge: ${cut}`);
      ok(!d.small && !d.over, `${id}: small taps or too wide in the detail`);
      nTags += d.tags.length;
      const t = d.tags[0]; await p.evaluate(() => document.querySelector('#kd-tags button').click());
      const e = await read(); ok(plain(e.name) === plain(KW.words[t].n), `${id}: tag ${t} opened "${e.name}"`);
      await p.evaluate(() => document.getElementById('kd-back').click()); const f = await read(); ok(plain(f.name) === plain(w.n), `${id}: Back returned to "${f.name}"`);
      await p.evaluate(() => document.getElementById('kd-close').click()); await p.waitForFunction(() => document.getElementById('k-sheet').hidden);
    }
    await p.click('#k-all'); ok(await p.locator('#k-map .kn').count() === 0, m.id + ': Close all closes every topic');
  }

  // ---- one topic at a time, with real taps, and screenshots to look at
  for (const m of KW.mods.filter(m => !ONLY || m.id === ONLY)) {
    await p.evaluate(() => scrollTo(0, 0)); await p.click('#k-m-' + m.id);
    for (const t of m.topics) {
      const h = p.locator(`#k-map .kt[data-topic="${t.id}"]`);
      if (await h.getAttribute('aria-expanded') !== 'true') await h.click();
      ok(await h.getAttribute('aria-expanded') === 'true', t.id + ': opens'); await p.waitForTimeout(60);
      await p.locator(`#k-map .ktopic[data-topic="${t.id}"]`).screenshot({ path: SH + `k3-${t.id.replace(/\W/g, '-')}.png` });
      await h.click(); ok(await h.getAttribute('aria-expanded') === 'false', t.id + ': closes');
    }
  }

  if (!ONLY || ONLY === 'ui') {
  // ---- the phone's Back button: detail first, then the page, then home stays
  await p.evaluate(() => scrollTo(0, 0)); await p.click('#k-m-db');
  const kt = p.locator('#k-map .kt').first(); if (await kt.getAttribute('aria-expanded') !== 'true') await kt.click();
  await p.click('#k-m-sec'); ok(await p.locator('#k-map .kt').count() === KW.mods[2].topics.length, 'module switch with a topic open'); await p.click('#k-m-db');
  const first = p.locator('#k-map .kn').first(); await first.click(); ok(await shown('k-sheet'), 'detail opens by a real tap');
  await p.screenshot({ path: SH + 'k4-detail.png' });
  await p.goBack(); await p.waitForTimeout(150); ok(!(await shown('k-sheet')) && await on('s-know'), 'Back closes the detail and stays on Knowledge');
  await p.goBack(); await p.waitForTimeout(150); ok(await on('s-home'), 'Back again goes home');
  await p.click('#nav-know'); await p.click('#nav-quiz'); await p.waitForTimeout(150); ok(await on('s-home'), 'Quiz in the bottom bar goes home');

  // ---- search
  await p.click('#nav-know'); await p.fill('#k-search', 'deadlock'); await p.waitForTimeout(100);
  const hits = await p.locator('#k-hits [data-kw]').evaluateAll(a => a.map(x => x.dataset.kw));
  ok(hits.length >= 3 && !(await shown('k-map')), 'search lists hits and hides the chart: ' + hits.length);
  ok(new Set(hits.map(h => KW.words[h].m)).size >= 2, 'search looks in every module'); ok(/deadlock/i.test(KW.words[hits[0]].n), 'names come before mentions');
  await p.screenshot({ path: SH + 'k5-search.png' });
  await p.locator('#k-hits [data-kw]').first().click(); ok(await p.textContent('#kd-name') === plain(KW.words[hits[0]].n), 'a hit opens its detail');
  await p.click('#kd-show'); await p.waitForTimeout(500);
  const at = await p.evaluate(i => { const e = document.querySelector(`#k-map [data-kw="${i}"]`); if (!e) return null; const r = e.getBoundingClientRect(); return [r.top, r.bottom, e.classList.contains('hit')]; }, hits[0]);
  ok(at && at[0] > 50 && at[1] < 690 && at[2], 'Show in the flowchart scrolls to the keyword and marks it: ' + at); await p.screenshot({ path: SH + 'k6-show.png' });
  await p.fill('#k-search', 'union select'); ok(await p.locator('#k-hits [data-kw="sec.xattack"]').count() === 1, 'search looks inside tables'); await p.fill('#k-search', 'minus sign'); ok(await p.locator('#k-hits [data-kw="sec.xvuln"]').count() === 1, 'search looks inside steps');
  await p.fill('#k-search', 'zzzz'); ok(/No keyword/.test(await p.textContent('#k-hits')), 'empty search says so'); await p.fill('#k-search', ''); ok(await shown('k-map'), 'clearing the search brings the chart back');

  // ---- dark theme, readable text
  await p.click('#nav-quiz'); await p.waitForTimeout(150);
  for (const th of ['light', 'dark']) {
    await p.click('#btn-settings'); await p.click(`[data-theme-v=${th}]`); await p.click('#btn-close-set'); await p.click('#nav-know'); await p.waitForTimeout(100);
    if (!(await p.locator('#k-map .kn').count())) await p.locator('#k-map .kt').first().click();
    const low = await p.evaluate(() => { const L = c => { const v = c.match(/[\d.]+/g).slice(0, 3).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
      const bg = e => { while (e) { const c = getComputedStyle(e).backgroundColor; if (!/rgba\(.*, 0\)|transparent/.test(c)) return c; e = e.parentElement; } return 'rgb(255,255,255)'; };
      return [...document.querySelectorAll('#k-map .kn, #k-map .krel, #k-map .kt b, #k-map .kt small, #nav button')].filter(e => e.offsetParent).map(e => { const a = L(getComputedStyle(e).color), z = L(bg(e)); return [e.className, (Math.max(a, z) + .05) / (Math.min(a, z) + .05)]; }).filter(x => x[1] < 4.5); });
    ok(!low.length, `${th}: low contrast ${JSON.stringify(low.slice(0, 4))}`);
    await p.locator('#k-map .kn').first().click(); await p.screenshot({ path: SH + `k7-${th}.png` }); await p.click('#kd-close'); await p.waitForTimeout(120); await p.click('#nav-quiz'); await p.waitForTimeout(150);
  }

  }
  if (await on('s-know')) { await p.evaluate(() => scrollTo(0, 0)); await p.click('#nav-quiz'); await p.waitForTimeout(150); }
  ok(await saved() === before, 'progress is untouched by the Knowledge page');
  await p.click('#m-mixed'); ok(await on('s-quiz') && await p.locator('.opt, .fcard').count() > 0, 'a round still starts afterwards');
  ok(!errs.length, 'console errors: ' + errs.slice(0, 3));
  await b.close();
  console.log(`${nWords} keywords opened, ${nEdges} arrows measured, ${nTags} tags`);
  console.log(fails.length ? `FAIL (${fails.length})\n- ` + fails.slice(0, 60).join('\n- ') : 'ALL OK'); process.exit(fails.length ? 1 : 0);
})();
