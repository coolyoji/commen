const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('C:/Users/华硕/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root = path.resolve(__dirname, '../..');
const work = path.join(root, '.work-2026-12-26');
const file = path.join(root, 'docs/html/longform/2026-12/simuscene-reader.html');

(async () => {
  const browser = await chromium.launch({headless:true, executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
  const results = [];
  try {
    for (const width of [360,390,1024,1440]) {
      const page = await browser.newPage({viewport:{width,height:1000},deviceScaleFactor:1});
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      await page.goto(pathToFileURL(file).href, {waitUntil:'networkidle',timeout:60000});
      await page.evaluate(async () => {
        document.querySelectorAll('figure img').forEach(i=>i.loading='eager');
        await Promise.all([...document.querySelectorAll('figure img')].map(i=>i.complete?null:new Promise(done=>{i.onload=done;i.onerror=done})));
        await window.MathJax?.startup?.promise;
        await document.fonts.ready;
      });
      const state = await page.evaluate(() => {
        const ids = [...document.querySelectorAll('[id]')].map(n=>n.id);
        return {width:innerWidth,documentWidth:document.documentElement.scrollWidth,
          duplicateIds:ids.filter((v,i)=>ids.indexOf(v)!==i),
          missingAnchors:[...document.querySelectorAll('a[href^="#"]')].map(n=>n.hash.slice(1)).filter(v=>v&&!document.getElementById(v)),
          pairs:document.querySelectorAll('.bilingual').length,
          aligned:[...document.querySelectorAll('.bilingual')].every(n=>{
            const zh=n.querySelector('.chinese').getBoundingClientRect(),en=n.querySelector('.english').getBoundingClientRect();
            return innerWidth>900?en.left>zh.left&&Math.abs(en.top-zh.top)<2:en.top>=zh.bottom;
          }),
          images:[...document.querySelectorAll('figure img')].map(n=>({src:n.getAttribute('src'),loaded:n.complete&&n.naturalWidth>0})),
          math:document.querySelectorAll('mjx-container').length,
          mathErrors:[...document.querySelectorAll('mjx-merror')].map(n=>n.textContent),
          clippedDisplayMath:[...document.querySelectorAll('mjx-container[display="true"]')].map(n=>({
            rendered:n.querySelector('mjx-math')?.getBoundingClientRect().width||0, available:n.clientWidth
          })).filter(n=>n.rendered>n.available+2),
          localLinks:[...document.querySelectorAll('a[href]')].map(n=>n.href).filter(v=>v.startsWith('file:'))};
      });
      if ([390,1440].includes(width)) {
        await page.screenshot({path:path.join(work,`simuscene-top-${width}.png`)});
        for (const [name,sel] of [['pipeline','#F001'],['ratio','#E002'],['stretch','#E003'],['preference','#E004'],['resampling','#F002'],['training','#F003'],['progressive','#F004'],['experiment','#T001'],['threshold','#T003']]) {
          await page.locator(sel).evaluate(n=>n.scrollIntoView({block:'start',behavior:'instant'}));
          await page.screenshot({path:path.join(work,`simuscene-${name}-${width}.png`)});
        }
      }
      state.tableScroll = await page.locator('.table-scroll').evaluateAll(nodes=>nodes.map(n=>{
        const needed=n.scrollWidth>n.clientWidth+1;
        n.scrollLeft=n.scrollWidth;
        const moved=n.scrollLeft;
        n.scrollLeft=0;
        return {needed,moved,passed:!needed||moved>0};
      }));
      if(width===390) {
        await page.locator('#T001').evaluate(n=>n.scrollIntoView({block:'start',behavior:'instant'}));
        await page.locator('.table-scroll').first().evaluate(n=>n.scrollLeft=n.scrollWidth);
        await page.screenshot({path:path.join(work,'simuscene-table-right-390.png')});
        await page.locator('.table-scroll').first().evaluate(n=>n.scrollLeft=0);
      }
      await page.locator('[data-mode="chinese"]').click();
      state.chineseMode = await page.locator('.english').evaluateAll(ns=>ns.every(n=>getComputedStyle(n).display==='none'));
      await page.locator('[data-mode="both"]').click();
      state.bilingualRestored = await page.locator('.english').evaluateAll(ns=>ns.every(n=>getComputedStyle(n).display!=='none'));
      if (width<=900) {
        await page.locator('.reader-toc summary').click();
        state.mobileToc = await page.locator('.reader-toc').evaluate(n=>n.open);
      }
      await page.locator('.contents a').first().click();
      await page.waitForFunction(()=>location.hash.length>1);
      state.toc = await page.evaluate(()=>!!document.querySelector(location.hash));
      await page.locator('figure img').first().click();
      await page.waitForFunction(()=>document.querySelector('dialog img').naturalWidth>0);
      state.zoom = await page.locator('dialog').evaluate(n=>n.open);
      await page.locator('.zoom-size').click();
      state.nativeZoom = await page.locator('dialog').evaluate(n=>n.classList.contains('native'));
      if(width===390) await page.screenshot({path:path.join(work,'simuscene-zoom-390.png')});
      await page.keyboard.press('Escape');
      state.escape = await page.locator('dialog').evaluate(n=>!n.open);
      await page.locator('figure img').first().click();
      await page.locator('dialog .close').click();
      state.close = await page.locator('dialog').evaluate(n=>!n.open);
      state.errors = errors;
      results.push(state);
      await page.close();
    }
    const daily = await browser.newPage({viewport:{width:390,height:1000}});
    await daily.goto(pathToFileURL(path.join(root,'docs/html/2026-12-26.html')).href,{waitUntil:'networkidle'});
    await daily.evaluate(async()=>await window.MathJax?.startup?.promise);
    const day=await daily.evaluate(()=>({width:innerWidth,documentWidth:document.documentElement.scrollWidth,mathErrors:document.querySelectorAll('mjx-merror').length}));
    await daily.screenshot({path:path.join(work,'daily-mobile-390.png')});
    fs.writeFileSync(path.join(work,'browser-checks.json'),JSON.stringify({results,daily:day},null,2));
    console.log(JSON.stringify({results:results.map(({localLinks,...n})=>n),daily:day},null,2));
    if(results.some(n=>n.documentWidth>n.width||n.math===0||n.mathErrors.length||n.clippedDisplayMath.length||n.tableScroll.some(t=>!t.passed)||n.errors.length||!n.aligned||n.duplicateIds.length||n.missingAnchors.length||n.images.some(i=>!i.loaded)||!n.chineseMode||!n.bilingualRestored||!n.toc||!n.zoom||!n.nativeZoom||!n.escape||!n.close)||day.documentWidth>day.width||day.mathErrors) process.exitCode=1;
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
