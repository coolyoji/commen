const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '../..');
const work = path.join(root, '.work-2026-12-18-reader');
const target = path.join(root, 'docs/html/longform/2026-12/amodalbox-reader.html');

(async () => {
  fs.mkdirSync(work, { recursive: true });
  const browser = await chromium.launch({
    headless: true,
    executablePath: process.env.READER_BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  });
  const results = [];
  try {
    for (const width of [360, 390, 768, 1024, 1440]) {
      const page = await browser.newPage({ viewport: { width, height: 1000 } });
      const errors = [];
      page.on('pageerror', error => errors.push(error.message));
      await page.goto(pathToFileURL(target).href, { waitUntil: 'networkidle', timeout: 45000 });
      await page.evaluate(async () => {
        for (const image of document.querySelectorAll('figure img')) image.loading = 'eager';
        await Promise.all([...document.querySelectorAll('figure img')].map(image =>
          image.complete ? null : new Promise(resolve => { image.onload = resolve; image.onerror = resolve; })));
        await window.MathJax?.startup?.promise;
        await document.fonts.ready;
      });
      const measures = await page.evaluate(() => {
        const ids = [...document.querySelectorAll('[id]')].map(node => node.id);
        const pairs = [...document.querySelectorAll('.bilingual')];
        const firstSection = document.querySelector('main h2');
        return {
          width: innerWidth,
          pageWidth: document.documentElement.scrollWidth,
          pairs: pairs.length,
          sourceParagraphs: ids.filter(id => /^S\d{3}$/.test(id)).length,
          visibleBody: !!firstSection && firstSection.getBoundingClientRect().height > 0 && !firstSection.closest('details'),
          alignedPairs: pairs.every(pair => {
            const zh = pair.querySelector('.chinese').getBoundingClientRect();
            const en = pair.querySelector('.english').getBoundingClientRect();
            return innerWidth > 820 ? en.left > zh.left && Math.abs(en.top - zh.top) < 2 : en.top >= zh.bottom;
          }),
          duplicateIds: ids.filter((id, index) => ids.indexOf(id) !== index),
          missingAnchors: [...document.querySelectorAll('a[href^="#"]')]
            .map(link => link.hash.slice(1)).filter(id => id && !document.getElementById(id)),
          sourcePageLinks: document.querySelectorAll('.source-nav a[href*="#page="]').length,
          images: [...document.querySelectorAll('figure img')].map(image => ({
            src: image.getAttribute('src'), loaded: image.complete && image.naturalWidth > 0,
            width: image.naturalWidth, height: image.naturalHeight,
          })),
          mathNodes: document.querySelectorAll('mjx-container').length,
          mathErrors: [...document.querySelectorAll('mjx-merror')].map(node => node.textContent),
          overflowingMath: [...document.querySelectorAll('mjx-container')]
            .filter(node => {
              if (!node.clientWidth) return false;
              const clipped = getComputedStyle(node).overflowX !== 'visible' && node.scrollWidth > node.clientWidth + 1;
              const content = node.querySelector('mjx-math')?.getBoundingClientRect();
              const parent = node.closest('.math, p, li, td')?.getBoundingClientRect();
              return clipped || !!(content && parent && (content.right > parent.right + 2 || content.left < parent.left - 2));
            })
            .map(node => ({ context: node.closest('p, li, .math')?.textContent.slice(0, 160),
              width: node.clientWidth, scroll: node.scrollWidth })),
          unwrappedTables: document.querySelectorAll('table:not(.table-scroll table)').length,
          lessons: document.querySelectorAll('.nearby-lesson').length,
          localLinks: [...document.querySelectorAll('a[href]')].map(link => link.href)
            .filter(href => href.startsWith('file:') && !href.includes('#')),
        };
      });
      const missingFiles = measures.localLinks.filter(href => !fs.existsSync(require('node:url').fileURLToPath(href)));
      await page.locator('[data-mode="chinese"]').click();
      const chineseMode = await page.locator('.english').evaluateAll(nodes =>
        nodes.every(node => getComputedStyle(node).display === 'none'));
      await page.locator('[data-mode="both"]').click();
      const bilingualMode = await page.locator('.english').evaluateAll(nodes =>
        nodes.every(node => getComputedStyle(node).display !== 'none'));
      await page.locator('details.provenance > summary').click();
      const provenance = await page.locator('details.provenance').evaluate(node => node.open && node.innerText.length > 500);
      await page.locator('details.provenance > summary').click();

      let navigation = true;
      for (const id of ['guide-start', 'lesson-lifting', 'lesson-scale-propagation', 'guide-transfer']) {
        if (width <= 820) await page.locator('.contents details').evaluate(node => { node.open = true; });
        await page.locator(`.contents a[href="#${id}"]`).click();
        await page.waitForFunction(anchor => {
          const y = document.getElementById(anchor).getBoundingClientRect().top;
          return location.hash === '#' + anchor && y >= 0 && y < innerHeight;
        }, id);
        navigation &&= width > 820 || !(await page.locator('.contents details').evaluate(node => node.open));
      }
      if (width === 390 || width === 1440) {
        await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
        await page.screenshot({ path: path.join(work, `amodalbox-top-${width}.png`) });
        for (const id of ['E002', 'lesson-lifting', 'E005', 'lesson-scale-propagation', 'guide-experiments', 'guide-evidence']) {
          await page.locator(`#${id}`).evaluate(node => node.scrollIntoView({ block: 'start', behavior: 'instant' }));
          await page.screenshot({ path: path.join(work, `amodalbox-${id}-${width}.png`) });
        }
      }

      let imageInteractions = true;
      let separateZoomControls = true;
      for (const image of await page.locator('figure img').all()) {
        await image.click();
        await page.waitForFunction(() => {
          const img = document.querySelector('dialog img');
          return img.complete && img.naturalWidth > 0;
        });
        imageInteractions &&= await page.locator('dialog').evaluate(node => node.open);
        await page.locator('.zoom-size').click();
        imageInteractions &&= await page.locator('dialog').evaluate(node => node.classList.contains('native'));
        separateZoomControls &&= await page.locator('dialog').evaluate(node => {
          const toolbar = node.querySelector('.zoom-toolbar').getBoundingClientRect();
          const content = node.querySelector('.zoom-content');
          const frame = content.getBoundingClientRect();
          content.scrollLeft = content.scrollWidth;
          content.scrollTop = content.scrollHeight;
          const close = node.querySelector('.close').getBoundingClientRect();
          const valid = frame.top >= toolbar.bottom && close.top >= toolbar.top && close.bottom <= toolbar.bottom &&
            toolbar.top >= 0 && toolbar.bottom <= innerHeight && frame.bottom <= innerHeight;
          content.scrollTo(0, 0);
          return valid;
        });
        const src = await image.getAttribute('src');
        if ((width === 390 || width === 1440) && src.includes('TEACH-')) {
          await page.screenshot({ path: path.join(work, `amodalbox-${path.basename(src, '.png')}-zoom-${width}.png`) });
        }
        await page.locator('dialog .close').click();
        imageInteractions &&= await page.locator('dialog').evaluate(node => !node.open);
      }
      const firstImage = page.locator('figure img').first();
      await firstImage.press('Enter');
      await page.keyboard.press('Escape');
      const keyboardClose = await page.locator('dialog').evaluate(node => !node.open);
      const focusReturned = await firstImage.evaluate(node => document.activeElement === node);

      const failures = [];
      if (measures.pageWidth > width + 1) failures.push('page overflow');
      if (!measures.visibleBody) failures.push('body collapsed');
      if (!measures.alignedPairs || !chineseMode || !bilingualMode) failures.push('bilingual layout or switching');
      if (measures.missingAnchors.length || measures.duplicateIds.length || missingFiles.length) failures.push('links');
      if (measures.sourcePageLinks !== 19) failures.push('PDF page navigation');
      if (!measures.mathNodes || measures.mathErrors.length || measures.overflowingMath.length) failures.push('math');
      if (measures.images.some(image => !image.loaded) || !imageInteractions || !separateZoomControls || !keyboardClose || !focusReturned) failures.push('images');
      if (!navigation || !provenance || measures.unwrappedTables || errors.length) failures.push('interactions');
      results.push({ ...measures, missingFiles, chineseMode, bilingualMode, provenance, navigation,
        imageInteractions, separateZoomControls, keyboardClose, focusReturned, pageErrors: errors, failures });
      console.log(JSON.stringify({ width, failures, math: measures.overflowingMath, errors }));
      await page.close();
    }
  } finally {
    await browser.close();
    fs.writeFileSync(path.join(work, 'amodalbox-layout-validation.json'), JSON.stringify({
      status: results.length === 5 && results.every(result => !result.failures.length) ? 'passed' : 'failed',
      checked_html_sha256: require('node:crypto').createHash('sha256').update(fs.readFileSync(target)).digest('hex'),
      results,
    }, null, 2) + '\n');
  }
  if (results.some(result => result.failures.length)) process.exitCode = 1;
})().catch(error => { console.error(error); process.exitCode = 1; });
