// node test/shots2d.js <circuit> '[["name", [x,y,w,h] | null, "selId"|null]]'
const puppeteer = require('puppeteer-core'); const path = require('path');
(async () => {
  const [cid, spec] = process.argv.slice(2); const L = JSON.parse(spec || '[["fit",null,null]]');
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  p.on('console', m => { if (m.type() === 'error' && !m.text().includes('ERR_UNKNOWN_URL_SCHEME')) errs.push(m.text()) });
  await p.setViewport({ width: 1400, height: 900 });
  await p.goto('file://' + path.resolve(__dirname, '../index_local.html')); await new Promise(r => setTimeout(r, 400));
  await p.evaluate(id => openCircuit(id), cid); await new Promise(r => setTimeout(r, 300)); await p.click('#tab2'); await new Promise(r => setTimeout(r, 600));
  for (const [n, vb, s] of L) {
    if (s) { await p.evaluate(s => window.__app.select(s), s); await new Promise(r => setTimeout(r, 500)); }
    if (vb) await p.evaluate(vb => document.querySelector('#v2').setAttribute('viewBox', vb.join(' ')), vb);
    await new Promise(r => setTimeout(r, 200));
    await p.screenshot({ path: `test/s2_${cid}_${n}.png` });
  }
  console.log(errs.length ? errs.join('\n') : 'no errors'); await b.close();
})();
