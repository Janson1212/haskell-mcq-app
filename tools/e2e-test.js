const { chromium } = require('playwright');
const SH=(process.env.SHOTS||'./shots')+'/'; require('fs').mkdirSync(SH,{recursive:true});
const URL='http://localhost:8765/';
const fails=[]; const ok=(c,m)=>{ if(!c) fails.push(m); };
(async()=>{
  const b=await chromium.launch();
  const ctx=await b.newContext({viewport:{width:360,height:740},deviceScaleFactor:1,hasTouch:true,isMobile:true,
    permissions:['clipboard-read','clipboard-write']});
  const p=await ctx.newPage(); const errs=[];
  p.on('console',m=>{ if(m.type()==='error') errs.push(m.text()); }); p.on('pageerror',e=>errs.push(String(e)));
  await p.goto(URL); await p.waitForTimeout(500);
  const noHScroll=async(tag)=>{ const r=await p.evaluate(()=>[document.documentElement.scrollWidth,window.innerWidth,[...document.querySelectorAll('body *')].filter(e=>e.offsetParent!==null&&e.getBoundingClientRect().right>361&&!e.closest('.dock')).length]); ok(r[0]<=360&&r[1]<=360&&r[2]===0,`h-scroll on ${tag}: ${r}`); };
  const tapSizes=async(tag)=>{ const s=await p.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>{const r=b.getBoundingClientRect();return [b.id||b.className||b.textContent.trim().slice(0,20),Math.round(r.height),Math.round(r.width)];}).filter(x=>x[1]<44||x[2]<44)); ok(!s.length,`small taps on ${tag}: ${JSON.stringify(s)}`); };
  await p.screenshot({path:SH+'01-home.png',fullPage:true}); await noHScroll('home'); await tapSizes('home');
  const seen=new Set(); let rounds=0, firstShot=true;
  while(seen.size<62 && rounds<60){
    rounds++;
    if(rounds===2) await p.click('#p-basics'); if(rounds===40) await p.click('#p-ch7');
    await p.click(rounds%3===1?'#m-mixed':rounds%3===2?'#m-t1':'#m-t2');
    for(let i=0;i<10;i++){
      if(!(await p.locator('#s-quiz.on').count())) break;
      // pre-answer: no hints anywhere in DOM
      const pre=await p.evaluate(()=>({fb:document.getElementById('q-fb').innerHTML.length, right:document.querySelectorAll('.is-right,.is-wrong').length,
        attrs:[...document.querySelectorAll('.opt')].flatMap(o=>[...o.attributes].map(a=>a.name)).filter(n=>n.startsWith('data-')),
        name:document.getElementById('q-prompt').textContent, code:document.getElementById('q-code').textContent}));
      ok(pre.fb===0&&pre.right===0&&!pre.attrs.length,`hint visible before answer: ${pre.name}`);
      seen.add(pre.name+'|'+pre.code);
      await noHScroll('q '+pre.name); await tapSizes('q '+pre.name);
      if(firstShot){ await p.screenshot({path:SH+'02-question.png'}); }
      // pick a random option
      const n=Math.floor(Math.random()*5);
      await p.locator('.opt').nth(n).click();
      const post=await p.evaluate(()=>({right:document.querySelectorAll('.opt.is-right').length, dis:[...document.querySelectorAll('.opt')].every(b=>b.disabled),
        whys:document.querySelectorAll('.whys li').length, verdict:document.querySelector('.verdict b').textContent}));
      ok(post.right===1&&post.dis&&post.whys===4,`feedback wrong for ${pre.name}: ${JSON.stringify(post)}`);
      // second tap must not change anything
      await p.locator('.opt').nth((n+1)%5).click({force:true}).catch(()=>{});
      await noHScroll('fb '+pre.name);
      if(firstShot){ await p.screenshot({path:SH+'03-feedback.png'}); await p.screenshot({path:SH+'03b-feedback-full.png',fullPage:true}); firstShot=false; }
      await p.locator('#btn-next').click({timeout:5000});
    }
    if(rounds===1){ await p.screenshot({path:SH+'04-end.png',fullPage:true}); await noHScroll('end'); await tapSizes('end');
      await p.click('#btn-copy'); await p.waitForTimeout(300);
      const clip=await p.evaluate(()=>navigator.clipboard.readText()); console.log('--- clipboard ---\n'+clip+'\n---');
      ok(/^COM2413 Ch 7 quiz, \d{4}-\d\d-\d\d\nScore: \d+\/10\nMissed:\n/.test(clip),'copy format');
      if(await p.locator('#btn-retry:visible').count()){ await p.click('#btn-retry'); ok(await p.locator('#s-quiz.on').count()===1,'retry starts'); await p.click('#btn-quit'); }
    }
    if(await p.locator('#s-end.on').count()) await p.click('#btn-home');
  }
  console.log('distinct questions seen:',seen.size,'in',rounds,'rounds');
  ok(seen.size===62,'not all questions shown: '+seen.size);
  // persistence
  const before=await p.textContent('#st-review'); await p.reload(); await p.waitForTimeout(400);
  const after=await p.textContent('#st-review'); ok(before===after && +after>0,`persistence ${before} vs ${after}`);
  console.log('to review after reload:',after,' mixed sub:',await p.textContent('#m-mixed-sub'));
  await p.screenshot({path:SH+'05-home-progress.png'});
  // missed mode only serves pending
  await p.click('#m-missed'); ok(await p.locator('#s-quiz.on').count()===1,'missed mode starts'); await p.goBack(); await p.waitForTimeout(200);
  ok(await p.locator('#s-home.on, #s-end.on').count()===1,'back button leaves quiz');
  if(await p.locator('#s-end.on').count()) await p.click('#btn-home');
  // settings + dark
  await p.click('#btn-settings'); await p.screenshot({path:SH+'06-settings.png'}); await tapSizes('settings');
  await p.click('[data-theme-v=dark]'); await p.click('#set-timer'); await p.click('#btn-close-set');
  await p.screenshot({path:SH+'07-home-dark.png'});
  await p.click('#m-t2'); await p.waitForTimeout(1200);
  ok(await p.locator('#q-timer:visible').count()===1,'timer visible');
  await p.screenshot({path:SH+'08-q-dark-timer.png'});
  await p.locator('.opt').nth(0).click(); await p.screenshot({path:SH+'09-fb-dark.png',fullPage:true});
  // service worker + offline
  await p.goto(URL); await p.waitForTimeout(1500);
  const swOk=await p.evaluate(async()=>!!(await navigator.serviceWorker.getRegistration()));
  ok(swOk,'service worker registered');
  await ctx.setOffline(true); await p.reload(); await p.waitForTimeout(500);
  ok(await p.locator('#m-mixed').count()===1,'loads offline');
  await ctx.setOffline(false);
  // storage blocked: must not crash
  const ctx2=await b.newContext({viewport:{width:360,height:740}}); const p2=await ctx2.newPage(); const e2=[];
  p2.on('pageerror',e=>e2.push(String(e)));
  await p2.addInitScript(()=>{ Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked');}}); });
  await p2.goto(URL); await p2.waitForTimeout(300);
  ok(await p2.locator('#mem-notice:visible').count()===1,'memory notice shown'); await p2.click('#m-mixed'); await p2.locator('.opt').first().click();
  ok(!e2.length,'crash with storage blocked: '+e2);
  ok(!errs.length,'console errors: '+errs.join(' | '));
  console.log(fails.length?'FAILS:\n- '+fails.join('\n- '):'ALL CHECKS PASSED');
  await b.close();
})();
