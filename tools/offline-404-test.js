const { chromium } = require('playwright'); const http=require('http'), fs=require('fs'), path=require('path');
const S=process.argv[2]; if(!S){console.error('usage: node offline-404-test.js <copy of docs/>');process.exit(1);} let down=false;
const types={'.html':'text/html','.js':'text/javascript','.png':'image/png','.webmanifest':'application/manifest+json'};
const srv=http.createServer((q,r)=>{ let f=q.url.split('?')[0]; if(f.endsWith('/')) f+='index.html';
  const fp=path.join(S,f); if((down&&!f.endsWith('sw.js'))||!fs.existsSync(fp)){ r.writeHead(404,{'content-type':'text/html'}); return r.end('<h1>404 There isn\'t a GitHub Pages site here.</h1>'); }
  r.writeHead(200,{'content-type':types[path.extname(fp)]||'application/octet-stream'}); fs.createReadStream(fp).pipe(r); }).listen(8767);
(async()=>{
  const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:360,height:740}}); const p=await ctx.newPage();
  await p.goto('http://localhost:8767/'); await p.waitForTimeout(1500); await p.reload(); await p.waitForTimeout(800);
  console.log('controlled by worker:', await p.evaluate(()=>!!navigator.serviceWorker.controller));
  down=true;
  await p.reload(); await p.waitForTimeout(600);
  console.log('site returns 404 -> app still loads:', await p.locator('#m-mixed').count()===1);
  await p.click('#m-mixed',{timeout:3000}).catch(()=>{}); console.log('round starts with 5 options:', await p.locator('.opt').count()===5);
  await p.goto('http://localhost:8767/'); await p.waitForTimeout(400);
  console.log('still fine on next open:', await p.locator('#m-mixed').count()===1);
  down=false; await p.goto('http://localhost:8767/'); await p.waitForTimeout(400);
  console.log('site back -> loads normally:', await p.locator('#m-mixed').count()===1);
  await b.close(); srv.close();
})();
