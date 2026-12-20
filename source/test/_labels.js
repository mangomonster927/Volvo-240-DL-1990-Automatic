const puppeteer = require('puppeteer-core'); const path = require('path');
(async () => {
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.setViewport({ width: 1400, height: 900 });
  await p.goto('file://' + path.resolve(__dirname, '../index_local.html')); await new Promise(r => setTimeout(r, 400));
  await p.evaluate(() => openCircuit('all_circuits')); await new Promise(r => setTimeout(r, 300));
  await p.click('#tab3'); await new Promise(r => setTimeout(r, 2500));
  await p.evaluate(() => { document.querySelector('[data-pre=engine]').click() }); await new Promise(r => setTimeout(r, 1200));
  await p.click('#cnames'); await new Promise(r => setTimeout(r, 600));
  await p.screenshot({ path: 'test/s3_all_labels_engine.png' });
  console.log(await p.evaluate(() => [...document.querySelectorAll('#clabs .lab3')].filter(e => /Engine|dipstick|belt/.test(e.textContent)).map(e=>e.textContent+':'+e.style.display+':'+e.style.left+','+e.style.top).join(' ; ')), await p.evaluate(() => [...document.querySelectorAll('#clabs .lab3')].filter(e => e.style.display !== 'none').map(e => e.textContent).join(' | ')));
  console.log(errs.join('\n') || 'no errors'); await b.close();
})();
