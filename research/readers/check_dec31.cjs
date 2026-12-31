const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require('C:/Users/华硕/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=path.resolve(__dirname,'../..'),work=path.join(root,'.work-2026-12-31');
const file=path.join(root,'docs/html/longform/2026-12/slalom-reader.html');
const readerOnly=process.argv.includes('--reader-only');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
 const results=[],daily=[];
 try{
  for(const width of [360,390,1024,1440]){
   const page=await browser.newPage({viewport:{width,height:1000},deviceScaleFactor:1}),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   await page.goto(pathToFileURL(file).href,{waitUntil:'networkidle',timeout:60000});
   await page.evaluate(async()=>{
    document.querySelectorAll('figure img').forEach(i=>i.loading='eager');
    await Promise.all([...document.querySelectorAll('figure img')].map(i=>i.complete?null:new Promise(d=>{i.onload=d;i.onerror=d})));
    await window.MathJax?.startup?.promise;await document.fonts.ready;
   });
   const state=await page.evaluate(()=>{
    const ids=[...document.querySelectorAll('[id]')].map(n=>n.id);
    return {width:innerWidth,documentWidth:document.documentElement.scrollWidth,
     duplicateIds:ids.filter((v,i)=>ids.indexOf(v)!==i),
     missingAnchors:[...document.querySelectorAll('a[href^="#"]')].map(n=>n.hash.slice(1)).filter(v=>v&&!document.getElementById(v)),
     pairs:document.querySelectorAll('.bilingual').length,
     aligned:[...document.querySelectorAll('.bilingual')].every(n=>{const z=n.querySelector('.chinese').getBoundingClientRect(),e=n.querySelector('.english').getBoundingClientRect();return innerWidth>900?e.left>z.left&&Math.abs(e.top-z.top)<2:e.top>=z.bottom}),
     images:[...document.querySelectorAll('figure img')].map(n=>({src:n.getAttribute('src'),loaded:n.complete&&n.naturalWidth>0})),
     math:document.querySelectorAll('mjx-container').length,
     mathErrors:[...document.querySelectorAll('mjx-merror')].map(n=>n.textContent),
     clippedDisplayMath:[...document.querySelectorAll('mjx-container[display="true"]')].map(n=>({text:n.textContent,rendered:n.querySelector('mjx-math')?.getBoundingClientRect().width||0,available:n.clientWidth})).filter(n=>n.rendered>n.available+2)};
   });
   if([390,1440].includes(width)){
    await page.screenshot({path:path.join(work,`slalom-top-${width}.png`)});
    for(const [name,sel] of [['pipeline','#F001'],['detections','#E001'],['training','#E002'],['map','#E003'],['gate','#E004'],['graph','#E005'],['covariance','#E006'],['main','#T003'],['ablation','#T005'],['training-ablation','#T006'],['gap','#F002'],['success','#F003'],['failure','#F004'],['failure-detail','#F005'],['diagnostic','#T008']]){
     await page.locator(sel).evaluate(n=>n.scrollIntoView({block:'start',behavior:'instant'}));
     await page.screenshot({path:path.join(work,`slalom-${name}-${width}.png`)});
    }
   }
   state.tableScroll=await page.locator('.table-scroll').evaluateAll(ns=>ns.map(n=>{const needed=n.scrollWidth>n.clientWidth+1;n.scrollLeft=n.scrollWidth;const moved=n.scrollLeft;n.scrollLeft=0;return {needed,moved,passed:!needed||moved>0}}));
   await page.locator('[data-mode="chinese"]').click();
   state.chineseMode=await page.locator('.english').evaluateAll(ns=>ns.every(n=>getComputedStyle(n).display==='none'));
   await page.locator('[data-mode="both"]').click();
   state.bilingualRestored=await page.locator('.english').evaluateAll(ns=>ns.every(n=>getComputedStyle(n).display!=='none'));
   if(width<=900){await page.locator('.reader-toc summary').click();state.mobileToc=await page.locator('.reader-toc').evaluate(n=>n.open)}
   await page.locator('.contents a').first().click();await page.waitForFunction(()=>location.hash.length>1);
   await page.waitForFunction(()=>{const target=document.querySelector(location.hash);if(!target)return false;const top=target.getBoundingClientRect().top;return top>=60&&top<innerHeight},{},{timeout:5000});
   state.toc=await page.evaluate(()=>{const target=document.querySelector(location.hash);if(!target)return false;const top=target.getBoundingClientRect().top;return top>=60&&top<innerHeight});
   await page.locator('figure img').first().click();await page.waitForFunction(()=>document.querySelector('dialog img').naturalWidth>0);
   state.zoom=await page.locator('dialog').evaluate(n=>n.open);
   await page.locator('.zoom-size').click();state.nativeZoom=await page.locator('dialog').evaluate(n=>n.classList.contains('native'));
   if(width===390)await page.screenshot({path:path.join(work,'slalom-zoom-390.png')});
   await page.keyboard.press('Escape');state.escape=await page.locator('dialog').evaluate(n=>!n.open);
   await page.locator('figure img').first().click();await page.locator('dialog .close').click();state.close=await page.locator('dialog').evaluate(n=>!n.open);
   state.errors=errors;results.push(state);await page.close();
  }
  for(const width of readerOnly?[]:[390,1440]){
   const page=await browser.newPage({viewport:{width,height:1000}});
   await page.goto(pathToFileURL(path.join(root,'docs/html/2026-12-31.html')).href,{waitUntil:'networkidle'});
   await page.evaluate(async()=>await window.MathJax?.startup?.promise);
   daily.push(await page.evaluate(()=>({width:innerWidth,documentWidth:document.documentElement.scrollWidth,mathErrors:document.querySelectorAll('mjx-merror').length})));
   await page.screenshot({path:path.join(work,`daily-${width}.png`)});await page.close();
  }
  fs.writeFileSync(path.join(work,readerOnly?'browser-reader-checks.json':'browser-checks.json'),JSON.stringify({results,daily},null,2));
  const failed=results.some(n=>n.documentWidth>n.width||!n.math||n.mathErrors.length||n.clippedDisplayMath.length||n.tableScroll.some(t=>!t.passed)||n.errors.length||!n.aligned||n.duplicateIds.length||n.missingAnchors.length||n.images.some(i=>!i.loaded)||!n.chineseMode||!n.bilingualRestored||!n.toc||!n.zoom||!n.nativeZoom||!n.escape||!n.close)||daily.some(n=>n.documentWidth>n.width||n.mathErrors);
  console.log(JSON.stringify({passed:!failed,results,daily},null,2));if(failed)process.exitCode=1;
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
