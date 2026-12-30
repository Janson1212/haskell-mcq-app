// End-to-end test of the built app at 360 x 740 (a phone). Serve docs/ on :8765 first:
//   python -m http.server 8765 -d docs        then        node tools/e2e-test.js
// It decodes the built answer key itself, so it can check the app grades every answer correctly.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const SH = (process.env.SHOTS || './shots') + '/'; fs.mkdirSync(SH, { recursive: true });
const URL = process.env.APP_URL || 'http://localhost:8765/';   // on Jason's PC the Daily Goals coach owns 8765, so set APP_URL
const fails = []; const ok = (c, m) => { if (!c) fails.push(m); };

// ---- the answer key, decoded the same way the page does
const html = fs.readFileSync(path.join(__dirname, '..', 'docs', 'index.html'), 'utf8');
const K = /var K="([^"]+)", P="([^"]+)"/.exec(html);
const raw = Buffer.from(K[2], 'base64'), kb = Buffer.from(K[1]);
const DATA = JSON.parse(Buffer.from(raw.map((b, i) => b ^ kb[i % kb.length])).toString('utf8'));
const PAPERS = Object.fromEntries(DATA.papers.map(p => [p.id, p]));
const plain = s => s.split('`').map((x, i) => i % 2 ? x.replace(/_\{([^}]*)\}/g, '$1') : x.replace(/\\\*/g, '\u0000').replace(/\*/g, '').replace(/\u0000/g, '*')).join('');
const norm = s => s.replace(/\s+/g, '');
// find a question by its prompt text (+ code) as shown on screen
function findQ(paperIds, promptText, codeText) {
  const hits = [];
  for (const pid of paperIds) for (const q of PAPERS[pid].questions) {
    const pt = q.prompt ? norm(plain(q.prompt)) : null;
    if ((pt === null || pt === norm(promptText)) && (q.code || '') === codeText) hits.push(q);
  }
  return hits;
}
const total = DATA.papers.reduce((n, p) => n + p.questions.length, 0);

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 360, height: 740 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true,
    permissions: ['clipboard-read', 'clipboard-write'] });
  const p = await ctx.newPage(); const errs = [];
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); }); p.on('pageerror', e => errs.push(String(e)));
  p.on('dialog', d => d.accept());
  await p.goto(URL); await p.waitForTimeout(500);
  const noHScroll = async (tag) => { const r = await p.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth, [...document.querySelectorAll('body *')].filter(e => e.offsetParent !== null && e.getBoundingClientRect().right > 361 && !e.closest('.dock') && !e.closest('pre.code') && !e.closest('.fc-uml')).map(e => e.tagName + '.' + e.className).slice(0, 3)]); ok(r[0] <= 360 && r[1] <= 360 && r[2].length === 0, `h-scroll on ${tag}: ${JSON.stringify(r)}`); };
  const tapSizes = async (tag) => { const s = await p.evaluate(() => [...document.querySelectorAll('button, a, summary')].filter(b => b.offsetParent).map(b => { const r = b.getBoundingClientRect(); return [b.id || b.className || b.textContent.trim().slice(0, 20), Math.round(r.height), Math.round(r.width)]; }).filter(x => x[1] < 44 || x[2] < 44)); ok(!s.length, `small taps on ${tag}: ${JSON.stringify(s)}`); };
  const shown = async () => p.evaluate(() => ({
    fb: document.getElementById('q-fb').innerHTML.length, marked: document.querySelectorAll('.is-right,.is-wrong').length,
    attrs: [...document.querySelectorAll('.opt')].flatMap(o => [...o.attributes].map(a => a.name)).filter(n => n.startsWith('data-')),
    prompt: document.getElementById('q-prompt').textContent, code: document.getElementById('q-code').textContent,
    codeHidden: document.getElementById('q-code').hidden, hint: document.getElementById('q-hint').hidden ? '' : document.getElementById('q-hint').textContent,
    opts: [...document.querySelectorAll('.opt .opt-text')].map(e => e.textContent) }));
  const optIndex = (q, texts) => texts.map(t => q.options.findIndex(o => norm(plain(o.t)) === norm(t)));

  ok(await p.evaluate(() => document.title) === 'Revision Quiz', 'title');
  await p.screenshot({ path: SH + '01-home-haskell.png', fullPage: true }); await noHScroll('home'); await tapSizes('home');

  // ================= Part A: every Haskell paper (Ch 7, basics, chapters), every question
  const HS = DATA.papers.filter(x => x.course === 'hs' && x.kind !== 'cards' && x.kind !== 'set'); let firstShot = true, seen, rounds;
  for (const hp of HS) {
    await p.click('#c-hs'); await p.click('#p-' + hp.id); await p.waitForTimeout(150);
    ok(await p.locator('#m-topics .mode').count() === hp.topics.length, `${hp.id}: ${hp.topics.length} topic buttons`);
    if (hp.id === 'chapters') { await p.screenshot({ path: SH + '01b-home-chapters.png', fullPage: true }); await noHScroll('chapters home'); await tapSizes('chapters home'); }
    seen = new Set(); rounds = 0;
    while (seen.size < hp.questions.length && rounds < 120) {
      rounds++;
      const t = rounds % (hp.topics.length + 1);
      if (t === 0) await p.click('#m-mixed'); else await p.locator('#m-topics .mode').nth(t - 1).click();
      for (let i = 0; i < 10; i++) {
        if (!(await p.locator('#s-quiz.on').count())) break;
        const pre = await shown();
        ok(pre.fb === 0 && pre.marked === 0 && !pre.attrs.length && !pre.hint, `hint visible before answer: ${pre.prompt}`);
        ok(pre.opts.length === 5, `haskell options ${pre.opts.length}`);
        seen.add(pre.prompt + '|' + pre.code);
        await noHScroll('q ' + pre.prompt); await tapSizes('q ' + pre.prompt);
        if (firstShot) await p.screenshot({ path: SH + '02-hs-question.png' });
        if (hp.id === 'chapters' && seen.size === 3) await p.screenshot({ path: SH + '02b-chapters-question.png' });
        const n = Math.floor(Math.random() * 5);
        await p.locator('.opt').nth(n).click();
        const post = await p.evaluate(() => ({ right: document.querySelectorAll('.opt.is-right').length, dis: [...document.querySelectorAll('.opt')].every(b => b.disabled),
          whys: document.querySelectorAll('.whys li').length, know: document.querySelectorAll('details.know').length, lbl: [...document.querySelectorAll('.lbl')].map(e => e.textContent).join('|') }));
        ok(post.right === 1 && post.dis && post.whys === 4 && post.know === 0 && /Why not the others/.test(post.lbl), `haskell feedback wrong for ${pre.prompt}: ${JSON.stringify(post)}`);
        // a second tap must change nothing (options are locked). Dispatch it on the option itself: a forced
        // coordinate click can land on the fixed dock below a long question and press "See results".
        await p.locator('.opt').nth((n + 1) % 5).dispatchEvent('click').catch(() => {});
        ok(await p.locator('.opt.is-right').count() === 1 && await p.locator('#s-quiz.on').count() === 1, `second tap changed the answer: ${pre.prompt}`);
        await noHScroll('fb ' + pre.prompt);
        if (firstShot) { await p.screenshot({ path: SH + '03-hs-feedback.png', fullPage: true }); firstShot = false; }
        if (hp.id === 'chapters' && seen.size === 3) await p.screenshot({ path: SH + '03b-chapters-feedback.png', fullPage: true });
        await p.locator('#btn-next').click({ timeout: 5000 });
      }
      if (rounds === 1 && hp.id === 'ch7') {
        await p.screenshot({ path: SH + '04-hs-end.png', fullPage: true }); await noHScroll('end'); await tapSizes('end');
        await p.click('#btn-copy'); await p.waitForTimeout(300);
        const clip = (await p.evaluate(() => navigator.clipboard.readText())).replace(/\r\n/g, '\n'); console.log('--- clipboard (Haskell) ---\n' + clip + '\n---');
        ok(/^COM2413 Ch 7 quiz, \d{4}-\d\d-\d\d\nScore: \d+\/10\nMissed:\n/.test(clip), 'haskell copy format');
        if (await p.locator('#btn-retry:visible').count()) { await p.click('#btn-retry'); ok(await p.locator('#s-quiz.on').count() === 1, 'retry starts'); await p.click('#btn-quit'); }
      }
      if (await p.locator('#s-end.on').count()) await p.click('#btn-home');
    }
    console.log(`Haskell ${hp.id}: distinct questions seen: ${seen.size} of ${hp.questions.length} in ${rounds} rounds`);
    ok(seen.size === hp.questions.length, `not all ${hp.id} questions shown: ${seen.size}`);
  }

  // ================= Part B: every practice question of every MCQ course, graded against the decoded key
  const SUB = { db: 'ECM2419 · Database Theory and Design', sd: 'ECM2414 · Software Development', sec: 'ECM2426 · Network and Computer Security' };
  for (const cid of ['db', 'sd', 'sec']) {
    const prac = DATA.papers.filter(x => x.course === cid && x.kind === 'practice')[0], pid = prac.id;
    await p.click('#c-' + cid); await p.waitForTimeout(200);
    ok(await p.textContent('#home-sub') === SUB[cid], cid + ' course header');
    ok(await p.locator(`#p-${pid}[aria-selected=true]`).count() === 1, cid + ': practice paper selected by default');
    const nTopics = prac.topics.length;
    ok(await p.locator('#m-topics .mode').count() === nTopics, `${cid}: ${nTopics} topic buttons`);
    await p.screenshot({ path: SH + `05-home-${cid}.png`, fullPage: true }); await noHScroll(cid + ' home'); await tapSizes(cid + ' home');
    const W = prac.questions.length; seen = new Set(); rounds = 0;
    let shots = { single: false, multi: false, wrong: false }, graded = { right: 0, wrong: 0, partial: 0 };
    while (seen.size < W && rounds < 120) {
      rounds++;
      const t = rounds % (nTopics + 1);
      if (t === 0) await p.click('#m-mixed'); else await p.locator('#m-topics .mode').nth(t - 1).click();
      for (let i = 0; i < 10; i++) {
        if (!(await p.locator('#s-quiz.on').count())) break;
        const pre = await shown();
        const hits = findQ([pid], pre.prompt, pre.code);
        ok(hits.length === 1, `cannot identify ${cid} question "${pre.prompt.slice(0, 60)}" (${hits.length})`);
        const q = hits[0]; if (!q) { await p.click('#btn-quit'); break; }
        seen.add(q.id);
        const nc = q.options.filter(o => o.c).length;
        ok(pre.fb === 0 && pre.marked === 0 && !pre.attrs.length, `hint visible before answer: ${q.id}`);
        ok(pre.opts.length === 4, `${q.id}: ${pre.opts.length} options`);
        ok(pre.codeHidden === !q.code, `${q.id}: code box shown when empty`);
        ok((nc > 1) === !!pre.hint, `${q.id}: multi hint ${pre.hint}`);
        await noHScroll(cid + ' q ' + q.id); await tapSizes(cid + ' q ' + q.id);
        const idx = optIndex(q, pre.opts);
        ok(idx.every(k => k >= 0), `${q.id}: option text on screen differs from the key: ${pre.opts}`);
        if (!idx.every(k => k >= 0)) { await p.click('#btn-quit'); break; }
        const right = idx.map((k, pos) => q.options[k].c ? pos : -1).filter(x => x >= 0);
        // strategy: 1/3 all correct, 1/3 one wrong option, 1/3 (multi) only part of the correct set
        const r = Math.random(); let pickPos, expectOk;
        if (r < 0.34) { pickPos = right; expectOk = true; }
        else if (nc > 1 && r < 0.67) { pickPos = right.slice(0, 1); expectOk = false; graded.partial++; }
        else { pickPos = [[0, 1, 2, 3].find(x => !right.includes(x))]; expectOk = false; }
        if (!shots[nc > 1 ? 'multi' : 'single']) await p.screenshot({ path: SH + `06-${cid}-` + (nc > 1 ? 'multi-question.png' : 'question.png') });
        if (nc > 1) {
          ok(await p.locator('#btn-next').isDisabled(), `${q.id}: Check enabled before choosing`);
          for (const pos of pickPos) await p.locator('.opt').nth(pos).click();
          ok(await p.locator('#q-fb').innerHTML() === '', `${q.id}: feedback before Check`);
          await p.click('#btn-next');
        } else await p.locator('.opt').nth(pickPos[0]).click();
        const post = await p.evaluate(() => ({ verdict: document.querySelector('#s-quiz .verdict b').textContent,
          right: [...document.querySelectorAll('.opt')].map((b, i) => b.classList.contains('is-right') ? i : -1).filter(i => i >= 0),
          dis: [...document.querySelectorAll('.opt')].every(b => b.disabled), whys: document.querySelectorAll('#s-quiz .whys li').length,
          know: document.querySelectorAll('#s-quiz details.know').length, knowOpen: !!document.querySelector('#s-quiz details.know[open]'),
          cards: document.querySelectorAll('#s-quiz .kcard').length, links: [...document.querySelectorAll('#s-quiz .kcard a')].map(a => a.href),
          src: (document.querySelector('#s-quiz .kbody .ksrc') || {}).textContent || '' }));
        ok(post.verdict === (expectOk ? 'Correct' : 'Not this one'), `${q.id}: graded "${post.verdict}" for picks ${pickPos} (correct ${right})`);
        ok(JSON.stringify(post.right) === JSON.stringify(right), `${q.id}: marked ${post.right} as right, key says ${right}`);
        ok(post.dis && post.whys === 4 && post.know === 1 && post.cards === q.know.length, `${q.id}: feedback parts ${JSON.stringify(post)}`);
        ok(post.knowOpen === !expectOk, `${q.id}: knowledge open=${post.knowOpen} but answer ok=${expectOk}`);
        ok(post.links.every(u => u.startsWith('https://')) && post.src.includes(q.src), `${q.id}: links/src ${post.links} ${post.src}`);
        expectOk ? graded.right++ : graded.wrong++;
        await noHScroll(cid + ' fb ' + q.id);
        if (!shots[nc > 1 ? 'multi' : 'single']) { await p.screenshot({ path: SH + `06-${cid}-` + (nc > 1 ? 'multi-feedback.png' : 'feedback.png'), fullPage: true }); shots[nc > 1 ? 'multi' : 'single'] = true; }
        if (!expectOk && !shots.wrong) { await p.evaluate(() => document.querySelector('details.know').scrollIntoView()); await p.screenshot({ path: SH + `08-${cid}-knowledge.png` }); shots.wrong = true; }
        await p.locator('#btn-next').click({ timeout: 5000 });
      }
      if (rounds === 1) {
        await p.click('#btn-copy'); await p.waitForTimeout(300);
        const clip = (await p.evaluate(() => navigator.clipboard.readText())).replace(/\r\n/g, '\n'); console.log(`--- clipboard (${cid}) ---\n` + clip + '\n---');
        ok(new RegExp('^' + prac.results + ', \\d{4}-\\d\\d-\\d\\d\\nScore: \\d+/\\d+\\nMissed:\\n').test(clip), cid + ' copy format');
      }
      if (await p.locator('#s-end.on').count()) await p.click('#btn-home');
    }
    console.log(`${cid} practice: distinct questions seen: ${seen.size} of ${W} in ${rounds} rounds; ${JSON.stringify(graded)}`);
    ok(seen.size === W, `not all ${cid} practice questions shown: ${seen.size}`);

    // ================= Part C: each mock paper of this course, sat like the exam
    for (const mp of DATA.papers.filter(x => x.course === cid && x.kind === 'exam')) {
      const mpid = mp.id, MKS = mp.marks || 2, full = mp.questions.length * MKS;
      await p.click('#p-' + mpid); await p.waitForTimeout(150);
      ok(await p.locator('#m-exam:visible').count() === 1 && await p.locator('#m-mixed:visible').count() === 0, mpid + ' exam home');
      ok((await p.textContent('#m-exam-sub')).includes(MKS + ' marks each'), `${mpid}: marks per question shown`);
      if (/m1$/.test(mpid)) { await p.screenshot({ path: SH + `09-${mpid}-home.png`, fullPage: true }); await tapSizes(mpid + ' home'); }
      await p.click('#m-exam');
      const qs = mp.questions, plan = []; let expect = 0;
      for (let i = 0; i < qs.length; i++) {
        const pre = await shown(), q = qs[i];
        ok(norm(pre.prompt) === norm(plain(q.prompt)), `${mpid} Q${i + 1} order: ${pre.prompt.slice(0, 40)}`);
        ok(/one or more may be correct/i.test(pre.hint), `${mpid} exam hint`);
        ok(!/select all that apply/i.test(pre.prompt), `${q.id} gives away the number of answers`);
        ok(pre.fb === 0 && pre.marked === 0, `${mpid}: feedback during exam`);
        const idx = optIndex(q, pre.opts), right = idx.map((k, pos) => q.options[k].c ? pos : -1).filter(x => x >= 0);
        const nc = right.length; let picks;
        if (i % 4 === 0) picks = [];                                    // unanswered
        else if (i % 4 === 1) picks = [[0, 1, 2, 3].find(x => !right.includes(x))]; // wrong
        else if (i % 4 === 2 && nc > 1) picks = right.slice(0, 1);      // partial: 0 marks
        else picks = right;                                             // right
        const good = picks.length === nc && picks.every(x => right.includes(x)); if (good) expect += MKS;
        for (const pos of picks) await p.locator('.opt').nth(pos).click();
        if (i === 2) { // selection survives Previous / Next
          await p.click('#btn-prev'); await p.click('#btn-next');
          const sel = await p.evaluate(() => [...document.querySelectorAll('.opt')].map((b, j) => b.classList.contains('sel') ? j : -1).filter(j => j >= 0));
          ok(JSON.stringify(sel) === JSON.stringify([...picks].sort()), `${mpid}: selection lost after Previous: ${sel} vs ${picks}`);
        }
        if (i === 3 && /m1$/.test(mpid)) await p.screenshot({ path: SH + `10-${mpid}-question.png` });
        await noHScroll(mpid + ' q' + (i + 1)); await tapSizes(mpid + ' q' + (i + 1));
        plan.push(good);
        await p.click('#btn-next');
      }
      ok(await p.locator('#s-end.on').count() === 1, mpid + ' finished');
      const score = await p.textContent('#end-score');
      ok(score === `${expect}/${full}`, `${mpid}: score ${score}, expected ${expect}/${full}`);
      const rev = await p.evaluate(() => ({ n: document.querySelectorAll('details.rev').length, open: document.querySelectorAll('details.rev[open]').length }));
      ok(rev.n === qs.length && rev.open === plan.filter(g => !g).length, `${mpid}: review ${JSON.stringify(rev)}`);
      if (/m1$/.test(mpid)) { await p.screenshot({ path: SH + `11-${mpid}-end.png`, fullPage: true }); await noHScroll(mpid + ' end'); await tapSizes(mpid + ' end'); }
      await p.click('#btn-copy'); await p.waitForTimeout(300);
      const clip = (await p.evaluate(() => navigator.clipboard.readText())).replace(/\r\n/g, '\n'); if (/m1$/.test(mpid)) console.log(`--- clipboard (${mpid}) ---\n` + clip + '\n---');
      ok(new RegExp('^' + mp.results + `, \\d{4}-\\d\\d-\\d\\d\\nScore: ${expect}/${full}\\nMissed:\\n`).test(clip), mpid + ' copy format');
      await p.click('#btn-home');
      ok(await p.textContent('#st-mastered') === String(expect), `${mpid}: best score on home`);
      // practise the missed ones gives instant feedback
      await p.click('#m-missed'); ok(await p.locator('#s-quiz.on').count() === 1, mpid + ' practise missed');
      await p.locator('.opt').first().click();
      if (await p.locator('#btn-next:has-text("Check answer")').count()) await p.click('#btn-next');
      ok(await p.locator('#s-quiz .verdict').count() === 1, mpid + ' practise missed gives feedback');
      await p.click('#btn-quit'); if (await p.locator('#s-end.on').count()) await p.click('#btn-home');
    }
  }
  await p.click('#c-db'); await p.click('#p-dbm2'); await p.waitForTimeout(150);

  // leaving a paper half-way asks first (dialog accepted) and marks nothing
  await p.click('#m-exam'); await p.locator('.opt').first().click(); await p.click('#btn-quit');
  ok(await p.locator('#s-home.on').count() === 1, 'leave exam');

  // ================= Part E: every flashcard of every course's deck: hidden back, flip, self-grade, score, Again pile
  const shotTerms = {}, shotUml = {};
  const cardText = (c, s) => c === 'hs' ? s.replace(/`/g, '') : plain(s);   // what the page shows as text
  // 2026-12-29: every deck of kind "cards", so the Names decks (reverse term cards) are walked too
  ok(['db', 'sd', 'sec'].every(c => DATA.papers.some(x => x.course === c && x.kind === 'cards' && x.tab === 'Names')), 'db, sd, sec each have a Names deck');
  for (const deck of DATA.papers.filter(x => x.kind === 'cards')) {
    const cid = deck.course;
    await p.click('#c-' + cid); await p.click('#p-' + deck.id); await p.waitForTimeout(150);
    ok(await p.locator(`#p-${deck.id}[aria-selected=true]`).count() === 1, `${deck.id} tab selected`);
    ok(await p.locator('#m-topics .mode').count() === deck.topics.length, `${deck.id}: ${deck.topics.length} topic buttons`);
    ok(await p.locator('#m-mixed:visible').count() === 1 && await p.locator('#m-exam:visible').count() === 0, deck.id + ' home buttons');
    await p.screenshot({ path: SH + `14-cards-home-${deck.id}.png`, fullPage: true }); await noHScroll(deck.id + ' home'); await tapSizes(deck.id + ' home');
    const byFront = new Map(deck.questions.map(c => [norm(cardText(cid, c.front)), c]));
    ok(byFront.size === deck.questions.length, `${deck.id}: two cards share a front`);
    const model = {}; seen = new Set(); rounds = 0; let shot = false;
    while (seen.size < deck.questions.length && rounds < 80) {
      rounds++;
      const t = rounds % (deck.topics.length + 1);
      if (t === 0) await p.click('#m-mixed'); else await p.locator('#m-topics .mode').nth(t - 1).click();
      let got = 0, n = 0;
      for (let i = 0; i < 25; i++) {
        if (!(await p.locator('#s-quiz.on').count())) break;
        const pre = await p.evaluate(() => ({ front: (document.getElementById('fc-front') || {}).textContent || '', back: !!document.getElementById('fc-back'),
          opts: document.querySelectorAll('.opt').length, next: document.getElementById('btn-next').textContent,
          prevHidden: document.getElementById('btn-prev').hidden, dock: !document.getElementById('q-dock').hidden,
          timer: !document.getElementById('q-timer').hidden, fb: document.getElementById('q-fb').innerHTML.length }));
        const c = byFront.get(norm(pre.front));
        ok(!!c, `${deck.id}: card front on screen is not in the deck: ${pre.front.slice(0, 60)}`); if (!c) { await p.click('#btn-quit'); break; }
        ok(!pre.back && pre.opts === 0 && pre.fb === 0 && pre.dock && pre.next === 'Show answer' && pre.prevHidden && !pre.timer,
          `${c.id}: before flipping ${JSON.stringify(pre)}`);
        seen.add(c.id); n++;
        if (i === 0) { await noHScroll('card ' + c.id); await tapSizes('card ' + c.id); }
        if (!shot) await p.screenshot({ path: SH + `15-card-front-${deck.id}.png` });
        if (n % 2) await p.click('#btn-next'); else await p.click('#fc-front');   // flip by the button or by tapping the card
        const post = await p.evaluate(() => ({ back: (document.getElementById('fc-back') || {}).textContent || '',
          src: (document.querySelector('#q-card .fc-src') || {}).textContent || '', links: [...document.querySelectorAll('#q-card a')].map(a => a.href),
          next: document.getElementById('btn-next').textContent, prev: document.getElementById('btn-prev').textContent,
          prevHidden: document.getElementById('btn-prev').hidden }));
        ok(norm(post.back) === norm(cardText(cid, c.back)), `${c.id}: back on screen differs from the deck: ${post.back.slice(0, 80)}`);
        if (c.terms.length) {   // term and reverse cards: More detail lists every term with its meaning; a reverse card marks its own
          ok(await p.locator('#fc-more').count() === 1 && await p.locator('#fc-terms').count() === 0, `${c.id}: More detail button before the list`);
          await p.click('#fc-more');
          const det = await p.evaluate(() => ({ n: document.querySelectorAll('#fc-terms li').length, pick: [...document.querySelectorAll('#fc-terms li')].findIndex(li => li.classList.contains('pick')),
            first: ((document.querySelector('#fc-terms li b') || {}).textContent || '') }));
          ok(det.n === c.terms.length && det.pick === c.pick && norm(det.first) === norm(cardText(cid, c.terms[0][0])), `${c.id}: More detail list ${JSON.stringify(det)}`);
          if (!shotTerms[deck.id]) { await noHScroll('terms ' + c.id); await tapSizes('terms ' + c.id); await p.screenshot({ path: SH + `16b-terms-${deck.id}.png`, fullPage: true }); shotTerms[deck.id] = true; }
        } else ok(await p.locator('#fc-more').count() === 0, `${c.id}: no More detail on a plain card`);
        // 2026-12-30: a UML card shows its class diagram under the answer, inside a box that scrolls sideways, not the page
        const uml = await p.evaluate(() => { const u = document.getElementById('fc-uml'); return u ? { svg: u.querySelectorAll('svg.uml-svg').length,
          boxes: u.querySelectorAll('rect.bx').length, w: u.clientWidth, sw: u.scrollWidth, swipe: !document.getElementById('fc-swipe').hidden } : null; });
        if (c.uml) {
          ok(uml && uml.svg === 1 && uml.boxes === (c.uml.match(/class="bx"/g) || []).length && uml.boxes >= 4 && uml.swipe === (uml.sw > uml.w + 2), `${c.id}: UML diagram ${JSON.stringify(uml)}`);
          if (!shotUml[c.id]) { await noHScroll('uml ' + c.id); await p.screenshot({ path: SH + `21-uml-${c.id}.png`, fullPage: true }); shotUml[c.id] = true; }
        } else ok(uml === null, `${c.id}: a diagram on a card without one`);
        ok(post.src.includes(c.src) && post.links.length === (c.url ? 1 : 0) && post.links.every(u => u === c.url), `${c.id}: source line ${JSON.stringify(post)}`);
        ok(post.next === 'Got it' && post.prev === 'Again' && !post.prevHidden, `${c.id}: grade buttons ${JSON.stringify(post)}`);
        if (i === 0) { await noHScroll('card back ' + c.id); await tapSizes('card back ' + c.id); }
        if (!shot) { await p.screenshot({ path: SH + `16-card-back-${deck.id}.png`, fullPage: true }); shot = true; }
        const knew = Math.random() < 0.6, r = model[c.id] || (model[c.id] = { run: 0, pending: false });
        if (knew) { got++; r.run++; if (r.pending && r.run >= 2) r.pending = false; } else { r.run = 0; r.pending = true; }
        await p.click(knew ? '#btn-next' : '#btn-prev');
      }
      if (await p.locator('#s-end.on').count()) {
        ok(await p.textContent('#end-score') === `${got}/${n}`, `${deck.id}: end score ${await p.textContent('#end-score')}, expected ${got}/${n}`);
        if (rounds === 1) {
          await p.screenshot({ path: SH + `17-cards-end-${deck.id}.png`, fullPage: true }); await noHScroll(deck.id + ' end');
          await p.click('#btn-copy'); await p.waitForTimeout(300);
          const clip = (await p.evaluate(() => navigator.clipboard.readText())).replace(/\r\n/g, '\n'); if (cid === 'db') console.log('--- clipboard (cards) ---\n' + clip + '\n---');
          ok(new RegExp('^' + deck.results + `, \\d{4}-\\d\\d-\\d\\d\\nScore: ${got}/${n}\\nMissed:\\n`).test(clip), deck.id + ' copy format');
        }
        await p.click('#btn-home');
      }
    }
    console.log(`${deck.id}: distinct cards seen: ${seen.size} of ${deck.questions.length} in ${rounds} rounds`);
    const umlCards = deck.questions.filter(c => c.uml).map(c => c.id);
    ok(umlCards.every(id => shotUml[id]), `${deck.id}: UML cards not checked: ${umlCards.filter(id => !shotUml[id])}`);
    if (deck.id === 'sdf') ok(umlCards.length === 4, `sdf: ${umlCards.length} UML cards, expected 4`);
    ok(seen.size === deck.questions.length, `not all ${deck.id} cards shown: ${seen.size}`);
    const again = Object.values(model).filter(r => r.pending).length;
    ok(await p.textContent('#st-review') === String(again), `${deck.id}: Again pile on home ${await p.textContent('#st-review')}, expected ${again}`);
    if (again) {   // the Again pile studies only cards still in it
      await p.click('#m-missed'); const f = await p.textContent('#fc-front'); const c = byFront.get(norm(f));
      ok(!!c && model[c.id] && model[c.id].pending, `${deck.id}: Again-pile round showed a card not in the pile`);
      await p.click('#btn-quit'); if (await p.locator('#s-end.on').count()) await p.click('#btn-home');
    }
  }

  // ================= Part E2 (2026-12-30): Back to the last card undoes a mis-tapped Got it / Again
  {
    const deck = DATA.papers.find(x => x.kind === 'cards'), cid = deck.course;
    const byFront = new Map(deck.questions.map(c => [norm(cardText(cid, c.front)), c]));
    const store = () => p.evaluate(() => JSON.parse(localStorage.getItem('com2413-ch7-quiz-v1')));
    const front = async () => byFront.get(norm(await p.textContent('#fc-front'))) || {};
    const btns = () => p.evaluate(() => ({ next: document.getElementById('btn-next').textContent, prev: document.getElementById('btn-prev').textContent,
      back: !!document.getElementById('fc-back'), count: document.getElementById('q-count').textContent }));
    await p.click('#c-' + cid); await p.click('#p-' + deck.id); await p.waitForTimeout(150);
    await p.click('#m-mixed');
    ok(await p.locator('#btn-undo:visible').count() === 0, 'undo: no Back on the first card');
    const c1 = await front(), before = await store();
    await p.click('#btn-next'); await p.click('#btn-next');   // the double tap: flip, then Got it
    const c2 = await front();
    ok(c2.id && c2.id !== c1.id && await p.locator('#btn-undo:visible').count() === 1, 'undo: Back shows on the next card');
    await noHScroll('undo card'); await tapSizes('undo card'); await p.screenshot({ path: SH + '19-card-undo.png' });
    await p.click('#btn-undo');
    let after = await store(), b1 = await btns();
    ok((await front()).id === c1.id && b1.back && b1.next === 'Got it' && b1.prev === 'Again' && b1.count.startsWith('1 /'), 'undo: back on the first card, flipped ' + JSON.stringify(b1));
    ok(JSON.stringify(after.q[c1.id]) === JSON.stringify(before.q[c1.id]) && JSON.stringify(after.days) === JSON.stringify(before.days), 'undo: progress put back as it was');
    ok(await p.locator('#btn-undo:visible').count() === 0, 'undo: no Back once on the first card again');
    await p.click('#btn-prev');   // Again, as meant
    after = await store();
    ok(after.q[c1.id].pending && after.q[c1.id].wrong === ((before.q[c1.id] || {}).wrong || 0) + 1 && after.q[c1.id].seen === ((before.q[c1.id] || {}).seen || 0) + 1, 'undo: regraded once as Again');
    ok((await front()).id === c2.id, 'undo: Again moves on to the same next card');
    const before2 = await store();
    await p.click('#btn-next'); await p.click('#btn-next'); await p.click('#btn-quit');   // mis-tap, then the round ends
    ok(await p.locator('#s-end.on').count() === 1 && await p.locator('#end-undo:visible').count() === 1, 'undo: end screen offers Back');
    await tapSizes('undo end'); await p.screenshot({ path: SH + '20-end-undo.png', fullPage: true });
    await p.click('#end-undo');
    const b2 = await btns();
    ok(await p.locator('#s-quiz.on').count() === 1 && (await front()).id === c2.id && b2.back && b2.count.startsWith('2 /'), 'undo: end screen back to the last card ' + JSON.stringify(b2));
    ok(JSON.stringify((await store()).q[c2.id]) === JSON.stringify(before2.q[c2.id]), 'undo from the end: progress put back');
    await p.click('#btn-prev'); await p.click('#btn-quit');
    ok(await p.textContent('#end-score') === '0/2' && await p.locator('#end-undo:visible').count() === 1, 'undo: round scored after regrading ' + await p.textContent('#end-score'));
    await p.click('#btn-home');
  }

  // ================= Part F: "My weeks": tick some units; mixed / questions-only / cards-only rounds stay inside them
  const unitOf = (sp, q) => (sp.unitOf && sp.unitOf[q.topic]) || q.topic;
  for (const [cid, pick] of [['sd', ['W1', 'W3']], ['db', ['W7']], ['hs', ['C7', 'PB']], ['sec', ['Q2']]]) {
    const sp = DATA.papers.find(x => x.course === cid && x.kind === 'set');
    ok(!!sp, cid + ': has a My-weeks paper'); if (!sp) continue;
    ok(sp.questions.length === 0, sp.id + ': owns no questions (it reuses the other tabs)');
    const items = sp.sources.flatMap(id => PAPERS[id].questions.map(q => ({ q, card: PAPERS[id].kind === 'cards', unit: unitOf(sp, q) })));
    ok(items.every(x => sp.topics.some(t => t[0] === x.unit)), sp.id + ': every source item maps to a unit');
    ok(sp.sources.every(id => PAPERS[id].kind !== 'exam'), sp.id + ': mocks are not sources');
    const want = items.filter(x => pick.includes(x.unit)), nQ = want.filter(x => !x.card).length, nC = want.filter(x => x.card).length;
    const cardsBy = new Map(items.filter(x => x.card).map(x => [norm(cardText(cid, x.q.front)), x]));
    const qPapers = sp.sources.filter(id => PAPERS[id].kind !== 'cards');
    await p.click('#c-' + cid); await p.click('#p-' + sp.id); await p.waitForTimeout(150);
    ok(await p.locator('#set-box:visible').count() === 1 && await p.locator('#m-topics:visible').count() === 0, sp.id + ': picker shown, topic buttons hidden');
    ok(await p.locator('#set-units .unit').count() === sp.topics.length, `${sp.id}: ${sp.topics.length} unit buttons`);
    await p.click('#set-none');
    ok(await p.locator('#m-mixed').isDisabled() && await p.locator('#m-missed').isDisabled(), sp.id + ': Start disabled with nothing ticked');
    for (const u of pick) await p.click(`#set-units .unit[data-unit="${u}"]`);
    ok(await p.locator('#set-units .unit[aria-pressed=true]').count() === pick.length, sp.id + ': ticks shown');
    await p.screenshot({ path: SH + `19-set-home-${cid}.png`, fullPage: true }); await noHScroll(sp.id + ' home'); await tapSizes(sp.id + ' home');
    const walk = async () => {   // play one round; returns what was shown
      const got = { q: 0, c: 0, outside: [] };
      for (let i = 0; i < 30; i++) {
        if (!(await p.locator('#s-quiz.on').count())) break;
        if (await p.locator('#fc-front').count()) {
          const x = cardsBy.get(norm(await p.textContent('#fc-front')));
          ok(!!x, `${sp.id}: card on screen not found`); if (x && !pick.includes(x.unit)) got.outside.push(x.q.id);
          got.c++; if (i === 0) await tapSizes(sp.id + ' card');
          await p.click('#btn-next'); ok(await p.textContent('#btn-next') === 'Got it', sp.id + ': card flips');
          await p.click(i % 2 ? '#btn-next' : '#btn-prev');
        } else {
          const pre = await shown(), hits = findQ(qPapers, pre.prompt, pre.code);
          ok(hits.length >= 1, `${sp.id}: question on screen not found: ${pre.prompt.slice(0, 60)}`);
          hits.forEach(q => { if (!pick.includes(unitOf(sp, q))) got.outside.push(q.id); });
          ok(pre.fb === 0 && pre.marked === 0, `${sp.id}: feedback before answering`);
          got.q++; if (i === 0) await tapSizes(sp.id + ' q');
          await p.locator('.opt').first().click();
          if (await p.locator('#btn-next:has-text("Check answer")').count()) await p.click('#btn-next');
          ok(await p.locator('#s-quiz .verdict').count() === 1, sp.id + ': question gives feedback');
          await p.click('#btn-next');
        }
      }
      return got;
    };
    const nqB = Math.min(nQ, Math.max(8, 16 - nC)), ncB = Math.min(nC, 16 - nqB);
    for (const [mix, eq, ec] of [['b', nqB, ncB], ['q', Math.min(10, nQ), 0], ['c', 0, Math.min(20, nC)]]) {
      await p.click(`#set-mix [data-mix="${mix}"]`);
      ok(await p.locator(`#set-mix [data-mix="${mix}"][aria-pressed=true]`).count() === 1, `${sp.id}: mix ${mix} pressed`);
      await p.click('#m-mixed');
      const got = await walk();
      ok(got.q === eq && got.c === ec, `${sp.id} mix ${mix}: ${got.q} questions + ${got.c} cards, expected ${eq} + ${ec}`);
      ok(!got.outside.length, `${sp.id} mix ${mix}: items from unticked units: ${got.outside}`);
      ok(await p.locator('#s-end.on').count() === 1, `${sp.id} mix ${mix}: end screen`);
      ok((await p.textContent('#end-sub')).startsWith(sp.endsub), `${sp.id}: end subtitle ${await p.textContent('#end-sub')}`);
      const chips = sp.topics.filter(t => pick.includes(t[0])).map(t => t[3]);
      const rows = await p.$$eval('#end-tags .rowi .k', els => els.map(e => e.firstChild.textContent));
      ok(rows.length && rows.every(r => chips.includes(r)), `${sp.id}: breakdown is by ticked unit: ${rows}`);
      if (mix === 'b') {
        if (cid === 'sd') await p.screenshot({ path: SH + '20-set-end-sd.png', fullPage: true });
        await noHScroll(sp.id + ' end');
        await p.click('#btn-copy'); await p.waitForTimeout(300);
        const clip = (await p.evaluate(() => navigator.clipboard.readText())).replace(/\r\n/g, '\n'); if (cid === 'sd') console.log('--- clipboard (My weeks) ---\n' + clip + '\n---');
        ok(new RegExp('^' + sp.results + `, \\d{4}-\\d\\d-\\d\\d\\nScore: \\d+/${eq + ec}\\nMissed:\\n`).test(clip), sp.id + ' copy format');
      }
      await p.click('#btn-home');
      ok(await p.locator(`#p-${sp.id}[aria-selected=true]`).count() === 1, sp.id + ': back on the My-weeks tab');
    }
    // the ticks and the mix survive a reload
    await p.reload(); await p.waitForTimeout(400);
    ok(await p.locator(`#p-${sp.id}[aria-selected=true]`).count() === 1, sp.id + ': tab remembered');
    const ticked = await p.$$eval('#set-units .unit[aria-pressed=true]', els => els.map(e => e.dataset.unit));
    ok(JSON.stringify(ticked) === JSON.stringify(pick), `${sp.id}: ticks after reload ${ticked}`);
    ok(await p.locator('#set-mix [data-mix="c"][aria-pressed=true]').count() === 1, sp.id + ': mix after reload');
    // Missed only stays inside the ticked units too
    await p.click('#set-mix [data-mix="b"]');
    if (await p.locator('#m-missed').isEnabled()) {
      await p.click('#m-missed'); const got = await walk();
      ok(!got.outside.length && got.q + got.c > 0, `${sp.id} missed: ${JSON.stringify(got)}`);
      if (await p.locator('#s-end.on').count()) await p.click('#btn-home');
    } else ok(false, sp.id + ': nothing to clear after rounds with wrong answers');
  }

  // ================= Part D: persistence, storage key, settings, dark, timer, offline
  await p.click('#c-hs'); await p.click('#p-ch7');
  const before = await p.textContent('#st-review'); await p.reload(); await p.waitForTimeout(400);
  const after = await p.textContent('#st-review'); ok(before === after && +after > 0, `persistence ${before} vs ${after}`);
  ok(await p.evaluate(() => !!localStorage.getItem('com2413-ch7-quiz-v1')), 'storage key unchanged');
  await p.click('#m-missed'); ok(await p.locator('#s-quiz.on').count() === 1, 'missed mode starts'); await p.goBack(); await p.waitForTimeout(200);
  ok(await p.locator('#s-home.on, #s-end.on').count() === 1, 'back button leaves quiz');
  if (await p.locator('#s-end.on').count()) await p.click('#btn-home');
  await p.click('#btn-settings'); await p.screenshot({ path: SH + '12-settings.png' }); await tapSizes('settings');
  ok((await p.textContent('#ver')).endsWith(DATA.papers.filter(x => x.kind !== 'set').map(x => x.questions.length).join(' + ') + ' questions'), 'version line: ' + await p.textContent('#ver'));
  await p.click('[data-theme-v=dark]'); await p.click('#set-timer'); await p.click('#btn-close-set');
  await p.locator('#m-topics .mode').nth(1).click(); await p.waitForTimeout(1200);
  ok(await p.locator('#q-timer:visible').count() === 1, 'timer visible');
  await p.locator('.opt').nth(0).click(); await p.click('#btn-quit'); if (await p.locator('#s-end.on').count()) await p.click('#btn-home');
  await p.click('#c-sec'); await p.click('#p-secf'); await p.click('#m-mixed'); await p.waitForTimeout(1200);   // cards never run the timer
  ok(await p.locator('#q-timer:visible').count() === 0 && await p.locator('#fc-front').count() === 1, 'no timer on flashcards');
  await p.click('#btn-next'); await p.screenshot({ path: SH + '18-card-dark.png', fullPage: true });
  await p.click('#btn-quit'); if (await p.locator('#s-end.on').count()) await p.click('#btn-home');
  await p.click('#c-db'); await p.click('#p-dbw'); await p.click('#m-mixed'); await p.waitForTimeout(300);
  await p.locator('.opt').nth(0).click(); if (await p.locator('#btn-next:has-text("Check answer")').count()) await p.click('#btn-next');
  await p.screenshot({ path: SH + '13-db-feedback-dark.png', fullPage: true });
  await p.click('#btn-quit'); if (await p.locator('#s-end.on').count()) await p.click('#btn-home');
  await p.click('#btn-settings'); await p.click('[data-theme-v=auto]'); await p.click('#set-timer'); await p.click('#btn-close-set');
  await p.goto(URL); await p.waitForTimeout(1500);
  ok(await p.evaluate(async () => !!(await navigator.serviceWorker.getRegistration())), 'service worker registered');
  await ctx.setOffline(true); await p.reload(); await p.waitForTimeout(500);
  ok(await p.locator('#m-mixed').count() === 1 && await p.locator('#c-db').count() === 1, 'loads offline');
  await ctx.setOffline(false);
  // old saved progress (before the Databases course existed) still loads
  const ctx3 = await b.newContext({ viewport: { width: 360, height: 740 } }); const p3 = await ctx3.newPage(); const e3 = [];
  p3.on('pageerror', e => e3.push(String(e)));
  await p3.addInitScript(() => { if (!sessionStorage.getItem('seeded')) { sessionStorage.setItem('seeded', '1');
    localStorage.setItem('com2413-ch7-quiz-v1', JSON.stringify({ q: { Q04: { seen: 3, right: 1, wrong: 2, run: 0, pending: true, lastWrong: Date.now(), lastSeen: Date.now() } },
      settings: { tone: true, timer: false, theme: 'auto', paper: 'basics' }, days: { last: null, streak: 0 } })); } });
  await p3.goto(URL); await p3.waitForTimeout(300);
  ok(await p3.locator('#p-basics[aria-selected=true]').count() === 1, 'old progress: paper remembered');
  await p3.click('#p-ch7'); ok(await p3.textContent('#st-review') === '1', 'old progress: pending kept');
  ok(!e3.length, 'old progress crash: ' + e3);
  // storage blocked: must not crash
  const ctx2 = await b.newContext({ viewport: { width: 360, height: 740 } }); const p2 = await ctx2.newPage(); const e2 = [];
  p2.on('pageerror', e => e2.push(String(e)));
  await p2.addInitScript(() => { Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked'); } }); });
  await p2.goto(URL); await p2.waitForTimeout(300);
  ok(await p2.locator('#mem-notice:visible').count() === 1, 'memory notice shown'); await p2.click('#m-mixed'); await p2.locator('.opt').first().click();
  await p2.click('#btn-quit'); await p2.click('#btn-home'); await p2.click('#c-db'); await p2.click('#m-mixed'); await p2.locator('.opt').first().click();
  ok(!e2.length, 'crash with storage blocked: ' + e2);
  ok(!errs.length, 'console errors: ' + errs.join(' | '));
  console.log(`questions in the build: ${total}`);
  console.log(fails.length ? 'FAILS (' + fails.length + '):\n- ' + [...new Set(fails)].slice(0, 40).join('\n- ') : 'ALL CHECKS PASSED');
  await b.close();
})();
