const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(process.env.READER_PLAYWRIGHT_MODULE || 'playwright');

const root = path.resolve(__dirname, '../..');
const revisionDate = process.env.READER_REVISION_DATE || '2026-12-15';
const work = path.join(root, `.work-${revisionDate}-reader`);
const papers = [
  ['observation-conditioned-latent-energy', 'E003', 'guide-figures', 'guide-results', 'lesson-energy'],
  ['omnilatent', 'E001', 'guide-completion', 'guide-results', 'lesson-flow'],
  ['sscb', 'E007', 'guide-figures', 'guide-results', 'lesson-nullspace'],
  ['amodalmate', 'E002', 'F002-detail', 'experiments', 'lesson-geometry-pose'],
];

(async () => {
  const browser = await chromium.launch({
    headless: true,
    executablePath: process.env.READER_BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  });
  const context = await browser.newContext({ deviceScaleFactor: 1 });
  const results = [];
  try {
    for (const [slug, equation, figure, experiment, lesson] of papers) {
      for (const width of [360, 390, 1024, 1440]) {
        const page = await context.newPage();
        await page.setViewportSize({ width, height: 1000 });
        const errors = [];
        page.on('pageerror', error => errors.push(error.message));
        await page.goto(pathToFileURL(path.join(root, `docs/html/longform/2026-12/${slug}-reader.html`)).href,
          { waitUntil: 'networkidle', timeout: 45000 });
        await page.evaluate(async () => {
          for (const image of document.querySelectorAll('figure img')) image.loading = 'eager';
          await Promise.all([...document.querySelectorAll('figure img')].map(image =>
            image.complete ? null : new Promise(resolve => { image.onload = resolve; image.onerror = resolve; })));
          await window.MathJax?.startup?.promise;
          await document.fonts.ready;
        });
        const measurements = await page.evaluate(() => {
          const pairs = [...document.querySelectorAll('.bilingual')];
          const ids = [...document.querySelectorAll('[id]')].map(node => node.id);
          const displays = [...document.querySelectorAll('.math mjx-container')];
          return {
            viewport: innerWidth,
            documentWidth: document.documentElement.scrollWidth,
            sourceUnits: ids.filter(id => /^S\d{3}$/.test(id)).length,
            duplicateIds: ids.filter((id, index) => ids.indexOf(id) !== index),
            pairs: pairs.length,
            pairColumns: getComputedStyle(pairs[0]).gridTemplateColumns,
            pairedLayout: pairs.every(pair => {
              const en = pair.querySelector('.english').getBoundingClientRect();
              const zh = pair.querySelector('.chinese').getBoundingClientRect();
              return innerWidth > 820 ? en.left > zh.left && Math.abs(zh.top - en.top) < 2 : en.top >= zh.bottom;
            }),
            images: [...document.querySelectorAll('figure img')].map(image =>
              ({ src: image.getAttribute('src'), loaded: image.complete && image.naturalWidth > 0 })),
            mathNodes: document.querySelectorAll('mjx-container').length,
            mathErrors: [...document.querySelectorAll('mjx-merror')].map(node => node.textContent),
            overflowingDisplayEquations: displays.filter(node => node.scrollWidth > node.clientWidth + 1).map(node =>
              ({ text: node.textContent, width: node.clientWidth, scrollWidth: node.scrollWidth })),
            missingAnchorLinks: [...document.querySelectorAll('a[href^="#"]')].map(link => link.hash.slice(1))
              .filter(id => id && !document.getElementById(id)),
            tables: document.querySelectorAll('table').length,
            unwrappedTables: document.querySelectorAll('table:not(.table-scroll table)').length,
            workedExamples: document.querySelectorAll('section.worked-example').length,
            workedExamplePairs: document.querySelectorAll('section.worked-example .bilingual').length,
            nearbyLessons: [...document.querySelectorAll('section.nearby-lesson')].map(section => ({
              anchor: section.querySelector('a[id]')?.id,
              pairs: section.querySelectorAll('.bilingual').length,
              characters: section.innerText.length,
            })),
          };
        });
        if (width === 390 || width === 1440) {
          await page.screenshot({ path: path.join(work, `${slug}-top-${width}.png`) });
          for (const [name, selector] of [
            ['pipeline', '#guide-start'], ['figure', `#${figure}`],
            ['equation', `#${equation}`], ['experiment', `#${experiment}`],
            ['worked-example', `#${lesson}`],
          ]) {
            const target = page.locator(selector);
            if (await target.count()) {
              await target.evaluate(node => node.scrollIntoView({ block: 'start', behavior: 'instant' }));
              await page.screenshot({ path: path.join(work, `${slug}-${name}-${width}.png`) });
            }
          }
          for (const section of await page.locator('section.nearby-lesson').all()) {
            const anchor = await section.locator('a[id]').first().getAttribute('id');
            await section.evaluate(node => node.scrollIntoView({ block: 'start', behavior: 'instant' }));
            await page.screenshot({ path: path.join(work, `${slug}-${anchor}-${width}.png`) });
          }
        }
        await page.locator('[data-mode="chinese"]').click();
        const chineseMode = await page.evaluate(() =>
          [...document.querySelectorAll('.bilingual .english')].every(node => getComputedStyle(node).display === 'none'));
        await page.locator('[data-mode="both"]').click();
        await page.locator('.provenance summary').click();
        const provenanceOpened = await page.locator('.provenance').evaluate(node => node.open && node.innerText.length > 100);
        await page.locator('.provenance summary').click();
        if (width <= 820) await page.locator('.contents summary').click();
        const firstNav = page.locator('.contents a').first();
        await firstNav.click();
        await page.waitForFunction(() => location.hash === '#guide-start');
        await page.waitForFunction(() => {
          const y = document.querySelector('#guide-start').getBoundingClientRect().top;
          return y >= 0 && y < innerHeight;
        });
        const tocJump = await page.locator('#guide-start').evaluate(node => {
          const y = node.getBoundingClientRect().top;
          return y >= 0 && y < innerHeight;
        });
        if (width <= 820) await page.locator('.contents summary').click();
        await page.locator(`.contents a[href="#${lesson}"]`).click();
        await page.waitForFunction(id => location.hash === '#' + id, lesson);
        await page.waitForFunction(id => {
          const y = document.getElementById(id).getBoundingClientRect().top;
          return y >= 0 && y < innerHeight;
        }, lesson);
        const workedExampleJump = await page.locator(`#${lesson}`).evaluate(node => {
          const y = node.getBoundingClientRect().top;
          return y >= 0 && y < innerHeight;
        });
        await page.locator('figure img').first().click();
        await page.waitForFunction(() => document.querySelector('dialog img').naturalWidth > 0);
        const zoomOpened = await page.locator('dialog').evaluate(node => node.open);
        await page.locator('.zoom-size').click();
        const nativeSize = await page.locator('dialog').evaluate(node => node.classList.contains('native'));
        if (width === 390) await page.screenshot({ path: path.join(work, `${slug}-zoom-${width}.png`) });
        await page.keyboard.press('Escape');
        const escapeClosed = await page.locator('dialog').evaluate(node => !node.open);
        await page.locator('figure img').first().press('Enter');
        await page.locator('dialog .close').click();
        const buttonClosed = await page.locator('dialog').evaluate(node => !node.open);
        let newFigureInteractions = true;
        if (width === 390 || width === 1440) {
          const details = page.locator('figure img[data-detail]');
          for (let index = 0; index < await details.count(); index++) {
            const image = details.nth(index);
            const name = path.basename(await image.getAttribute('src'), '.png');
            await image.evaluate(node => node.scrollIntoView({ block: 'center', behavior: 'instant' }));
            await page.screenshot({ path: path.join(work, `${slug}-detail-${name}-${width}.png`) });
            await image.click();
            await page.waitForFunction(() => document.querySelector('dialog img').naturalWidth > 0);
            newFigureInteractions &&= await page.locator('dialog').evaluate(node => node.open);
            await page.keyboard.press('Escape');
          }
          const teaching = page.locator('figure img[src*="TEACH-"]');
          await teaching.click();
          await page.waitForFunction(() => document.querySelector('dialog img').naturalWidth > 0);
          await page.locator('.zoom-size').click();
          newFigureInteractions &&= await page.locator('dialog').evaluate(node =>
            node.open && node.classList.contains('native') && node.querySelector('img').naturalWidth === 1440);
          await page.screenshot({ path: path.join(work, `${slug}-teaching-zoom-${width}.png`) });
          await page.locator('dialog .close').click();
        }
        const failures = [];
        if (measurements.documentWidth > width + 1) failures.push('page overflow');
        if (measurements.images.some(image => !image.loaded)) failures.push('image loading');
        if (!measurements.mathNodes || measurements.mathErrors.length) failures.push('math rendering');
        if (measurements.overflowingDisplayEquations.length) failures.push('display equation overflow');
        if (errors.length) failures.push('page errors');
        if (!measurements.pairedLayout) failures.push('bilingual layout');
        if (measurements.missingAnchorLinks.length || measurements.duplicateIds.length) failures.push('anchors');
        if (measurements.unwrappedTables) failures.push('table wrapping');
        if (measurements.workedExamples !== 1 || measurements.workedExamplePairs < 3) failures.push('worked example content');
        if (!measurements.nearbyLessons.length || measurements.nearbyLessons.some(section =>
          !section.anchor || section.pairs < 2 || section.characters < 1000)) failures.push('nearby lesson content');
        if (![chineseMode, provenanceOpened, tocJump, workedExampleJump, zoomOpened, nativeSize, escapeClosed, buttonClosed, newFigureInteractions].every(Boolean)) failures.push('interaction');
        results.push({ slug, ...measurements, pageErrors: errors, chineseMode, tocJump, zoomOpened,
          workedExampleJump, provenanceOpened, nativeSize, escapeClosed, buttonClosed, newFigureInteractions, failures });
        console.log(JSON.stringify({ slug, width, failures,
          overflow: measurements.overflowingDisplayEquations, missing: measurements.missingAnchorLinks }));
        await page.close();
      }
    }
  } finally {
    await browser.close();
  }
  const status = results.every(result => result.failures.length === 0) ? 'passed' : 'failed';
  fs.writeFileSync(path.join(work, 'layout-validation.json'), JSON.stringify({ status, results }, null, 2) + '\n');
  if (status === 'failed') process.exitCode = 1;
})().catch(error => { console.error(error); process.exitCode = 1; });
