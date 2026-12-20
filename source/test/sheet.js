// node test/sheet.js <circuit> [out.png] — whole 2D sheet, side panel hidden, big viewport
const puppeteer = require('puppeteer-core'); const path = require('path');
(async () => {
  const [cid, out] = process.argv.slice(2);
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await b.newPage(); await p.setViewport({ width: 1800, height: 1300 });
  await p.goto('file://' + path.resolve(__dirname, '../index_local.html')); await new Promise(r => setTimeout(r, 400));
  await p.evaluate(id => openCircuit(id), cid); await new Promise(r => setTimeout(r, 300)); await p.click('#tab2'); await new Promise(r => setTimeout(r, 500));
  const r = await p.evaluate(() => { const s = document.querySelector('#v2'); const D = window.__app.D; const sh = D.sheet || {}; const W = sh.w || (sh.size || [])[0] || 1300, H = sh.h || (sh.size || [])[1] || 960; const bb = s.getBBox(); s.setAttribute('viewBox', [bb.x - 10, bb.y - 10, bb.width + 20, bb.height + 20].join(' ')); const rc = s.getBoundingClientRect(); return [rc.x, rc.y, rc.width, rc.height] });
  await new Promise(r => setTimeout(r, 200));
  await p.screenshot({ path: out || `test/sheet_${cid}.png`, clip: { x: r[0], y: r[1], width: r[2], height: r[3] } }); await b.close();
})();
