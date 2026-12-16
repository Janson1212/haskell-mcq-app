const { chromium } = require('playwright');
(async()=>{
  const b=await chromium.launch();
  const ctx=await b.newContext({viewport:{width:360,height:740},deviceScaleFactor:2,hasTouch:true,isMobile:true,permissions:['clipboard-read','clipboard-write']});
  const p=await ctx.newPage(); await p.goto('http://localhost:8765/');
  await p.click('#c-hs'); await p.click('#p-basics'); await p.waitForTimeout(200);
  await p.screenshot({path:(process.env.OUT||'.')+'/basics-home.png'});
  for(let r=0;r<15;r++){
    await p.click('[id="m-t-B.1"]');
    for(let i=0;i<10;i++){
      const code=await p.textContent('#q-code');
      if(code.startsWith('((*2) . (+1)) 5')){
        await p.screenshot({path:(process.env.OUT||'.')+'/basics-question.png'});
        const opts=await p.locator('.opt-text').allTextContents();
        await p.locator('.opt').nth(opts.indexOf('11')).click(); await p.waitForTimeout(500);
        await p.evaluate(()=>document.getElementById('fbcard').scrollIntoView()); await p.waitForTimeout(200);
        await p.screenshot({path:(process.env.OUT||'.')+'/basics-feedback.png'});
        await p.click('#btn-quit'); await p.click('#btn-copy'); await p.waitForTimeout(300);
        console.log(await p.evaluate(()=>navigator.clipboard.readText()));
        await b.close(); return;
      }
      await p.locator('.opt').first().click(); await p.locator('#btn-next').click();
    }
    if(await p.locator('#s-end.on').count()) await p.click('#btn-home');
  }
  await b.close();
})();
