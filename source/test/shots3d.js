const puppeteer = require('puppeteer-core'); const path = require('path');
(async () => {
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage(); const errs = [];
  p.on('console', m => { if (m.type() === 'error' && !m.text().includes('ERR_UNKNOWN_URL_SCHEME')) errs.push(m.text()) }); p.on('pageerror', e => errs.push(String(e)));
  await p.setViewport({ width: 1400, height: 900 });
  await p.goto('file://' + path.resolve(__dirname, '../index_local.html')); await new Promise(r => setTimeout(r, 500));
  const circ = process.argv[2] || 'power_start', views = (process.argv[3] || 'overview,engine,dash,rear,under').split(','), xr = process.argv[4];
  await p.evaluate(id => openCircuit(id), circ); await p.click('#tab3'); await new Promise(r => setTimeout(r, 2000));
  if (xr) await p.evaluate(v => { const e = document.querySelector('#xray'); e.value = v; e.dispatchEvent(new Event('input')) }, xr);
  for (const v of views) {
    if (v.startsWith('sel:')) await p.evaluate(id => __app.select(id), v.slice(4));
    else await p.click(`[data-pre="${v}"]`);
    await new Promise(r => setTimeout(r, 1400));
    await p.screenshot({ path: `test/s3_${circ}_${v.replace(':', '_')}.png`, clip: { x: 0, y: 316, width: 1000, height: 584 } });
  }
  console.log(errs.length ? 'ERRORS:\n' + errs.join('\n') : 'ok'); await b.close();
})();
