// Tests sync between the built app and the real receiver, at phone size. Starts both servers itself on spare ports.
//   NODE_PATH=<playwright's node_modules> node tools/sync-test.js        (PYTHON overrides the python command)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), os = require('os'), path = require('path');
const ROOT = path.join(__dirname, '..'), APP = 'http://localhost:8791', PC = 'http://localhost:8792';
const DIR = fs.mkdtempSync(path.join(os.tmpdir(), 'quizsync-')), SH = process.env.SHOTS;
const py = process.env.PYTHON || 'python', KEY = 'com2413-ch7-quiz-v1';
const fails = []; const ok = (c, m) => { console.log((c ? 'ok    ' : 'FAIL  ') + m); if (!c) fails.push(m); };
const up = async u => { for (let i = 0; i < 50; i++) { try { await fetch(u); return; } catch (e) { await new Promise(r => setTimeout(r, 100)); } } throw new Error('no server at ' + u); };
const startPC = async () => { const s = spawn(py, [path.join(ROOT, 'tools/sync/server.py'), '--port', '8792', '--origin', APP], { env: { ...process.env, QUIZ_SYNC_DIR: DIR }, stdio: 'ignore' }); await up(PC); return s; };
const stop = s => new Promise(r => { s.on('exit', r); s.kill(); });

(async () => {
  const site = spawn(py, ['-m', 'http.server', '8791', '--bind', '127.0.0.1', '-d', path.join(ROOT, 'docs')], { stdio: 'ignore' });
  let pc = await startPC(), b;
  try {
    await up(APP); b = await chromium.launch();
    const ctx = await b.newContext({ viewport: { width: 360, height: 740 }, hasTouch: true, isMobile: true });
    const p = await ctx.newPage(), errs = [], sent = [];
    p.on('pageerror', e => errs.push(String(e))); p.on('dialog', d => d.accept());
    p.on('request', r => { if (!r.url().startsWith(APP)) sent.push(r.url()); });
    const msg = t => p.waitForFunction(t => document.getElementById('sync-msg').textContent.includes(t), t, { timeout: 8000 }).then(() => true, () => false);
    const store = () => p.evaluate(k => JSON.parse(localStorage.getItem(k)), KEY);
    const settings = () => p.click('#btn-settings'), close = () => p.click('#btn-close-set');
    const answerOne = async () => { await p.click('#p-ch7'); await p.click('#m-mixed'); await p.locator('.opt').first().click(); await p.click('#btn-quit'); await p.click('#btn-home'); };
    const saved = () => { const d = fs.readdirSync(DIR).filter(x => fs.statSync(path.join(DIR, x)).isDirectory()); return d.length === 1 ? JSON.parse(fs.readFileSync(path.join(DIR, d[0], 'latest.json'), 'utf8')) : { devices: d.length }; };
    const answers = q => Object.values(q || {}).reduce((n, r) => n + r.seen, 0);
    const until = async f => { for (let i = 0; i < 60; i++) { if (f()) return true; await p.waitForTimeout(100); } return false; };

    await p.goto(APP); await answerOne();
    ok(!sent.length, 'nothing leaves the phone before connecting');
    await settings();
    const fit = async tag => { const r = await p.evaluate(() => [document.documentElement.scrollWidth, [...document.querySelectorAll('#sheet button, #sheet input')].filter(e => e.offsetParent && (e.getBoundingClientRect().height < 44 || e.getBoundingClientRect().right > 360)).map(e => e.id)]); ok(r[0] <= 360 && !r[1].length, `${tag}: fits 360 px, buttons at least 44 px ${JSON.stringify(r[1])}`); };
    await fit('settings, not connected'); if (SH) await p.screenshot({ path: path.join(SH, 'sync-off.png') });
    for (const bad of ['', 'hello', 'http://evil.example/quiz#' + 'a'.repeat(24), 'https://evil.example/quiz#' + 'a'.repeat(24)]) {
      await p.fill('#sync-code', bad); await p.click('#sync-go'); ok(await msg("doesn't look like the code") && !(await store()).settings.sync, 'refuses ' + JSON.stringify(bad.slice(0, 28)));
    }
    ok(!sent.length, 'a bad code sends nothing');
    await p.fill('#sync-code', PC + '#' + 'x'.repeat(24)); await p.click('#sync-go'); ok(await msg('refused this code'), 'wrong token is explained'); await p.click('#sync-off');

    const token = fs.readFileSync(path.join(DIR, 'token.txt'), 'utf8').trim();
    await p.fill('#sync-code', ` ${PC}#${token} `); await p.click('#sync-go'); ok(await msg('Last sent'), 'connects and sends at once');
    await fit('settings, connected'); if (SH) await p.screenshot({ path: path.join(SH, 'sync-on.png') });
    let s = await store(), d = saved();
    ok(JSON.stringify(d.progress.q) === JSON.stringify(s.q) && answers(s.q) === 1, 'the PC has exactly the phone\'s records');
    ok(!JSON.stringify(d).includes(token) && !d.progress.settings.sync, 'the code is not stored with the progress');
    await close(); await answerOne(); ok(await until(() => answers(saved().progress.q) === 2), 'a round syncs by itself');

    await stop(pc); await answerOne(); await settings();
    ok(await msg("Can't reach your PC"), 'PC off: says so'); s = await store(); ok(answers(s.q) === 3 && s.settings.sync.n !== s.settings.sync.sent, 'PC off: answer kept and marked as waiting');
    await p.evaluate(() => { navigator.permissions.query = () => Promise.resolve({ state: 'denied' }); }); await p.click('#sync-go');
    ok(await msg('Your browser is blocking this'), 'permission refused: says so'); if (SH) await p.screenshot({ path: path.join(SH, 'sync-blocked.png') });
    pc = await startPC(); await fit('settings, send by hand offered');
    await p.click('#sync-hand'); await p.waitForURL(PC + '/send', { timeout: 5000 }); ok(!p.url().includes(token), 'by hand: the code leaves the address at once');
    await p.waitForFunction(() => document.getElementById('ver') && !location.hash, null, { timeout: 8000 });
    s = await store(); ok(answers(saved().progress.q) === 3 && JSON.stringify(saved().progress.q) === JSON.stringify(s.q), 'by hand: saved exactly');
    ok(p.url().startsWith(APP) && s.settings.sync.sent === s.settings.sync.n, 'by hand: back in the app, marked as sent');
    await p.goto(PC + '/send#' + new URLSearchParams({ t: token, n: 1, r: 'https://evil.example/', b: 'eA==' })); await p.waitForTimeout(300);
    ok(await p.textContent('#h') === 'Not saved' && !(await p.getAttribute('#a', 'href')), 'by hand: refuses to return to another site');
    await p.goto(APP); await stop(pc); await answerOne(); await settings(); await msg("Can't reach your PC"); pc = await startPC(); await p.reload(); ok(await until(() => answers(saved().progress.q) === 4), 'PC back: sent when the app opens');
    await p.waitForTimeout(300); const before = sent.length; await p.reload(); await p.waitForTimeout(500); ok(sent.length === before, 'nothing new: nothing sent');

    await settings(); await p.click('#btn-reset'); ok(await until(() => answers(saved().progress.q) === 0), 'a reset syncs');
    const dev = path.join(DIR, fs.readdirSync(DIR).find(x => fs.statSync(path.join(DIR, x)).isDirectory()));
    const kept = fs.readdirSync(dev).filter(x => x.startsWith('before-reset')); ok(kept.length === 1 && answers(JSON.parse(fs.readFileSync(path.join(dev, kept[0]), 'utf8')).progress.q) === 4, 'the PC keeps the copy from before the reset');
    ok(!!(await store()).settings.sync, 'a reset keeps the connection');
    await p.waitForTimeout(300); await settings(); await p.click('#sync-off'); ok(!(await store()).settings.sync, 'disconnect forgets the code'); await close();
    const n = sent.length; await answerOne(); await p.waitForTimeout(400); ok(sent.length === n, 'nothing sent after disconnecting');
    ok(!errs.length, 'no page errors ' + errs.join(' | '));
  } finally { if (b) await b.close(); site.kill(); await stop(pc); fs.rmSync(DIR, { recursive: true, force: true }); }
  console.log(fails.length ? `FAILED (${fails.length})` : 'ALL SYNC CHECKS PASSED'); process.exitCode = fails.length ? 1 : 0;
})();
