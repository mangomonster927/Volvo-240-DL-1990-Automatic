// close-up renders: node test/look3d.js name camX,camY,camZ tgtX,tgtY,tgtZ (car coords) [opaque]
const puppeteer = require('puppeteer-core'); const path = require('path');
(async () => {
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.setViewport({ width: 1500, height: 1000 });
  await p.goto('file://' + path.resolve(__dirname, '../index_local.html')); await new Promise(r => setTimeout(r, 500));
  await p.evaluate(() => openCircuit(process_c = 'power_start')).catch(() => {});
  await p.click('#tab3'); await p.addStyleTag({ content: '#panel,#ov3,.zm{display:none!important}' }); await new Promise(r => setTimeout(r, 1500));
  const shots = JSON.parse(process.argv[2]);
  for (const [nm, c, t, mode] of shots) {
    await p.evaluate((c, t, mode) => { const D = window.__t3; D.FADE.forEach(m => { if (mode === 'x') { m.opacity = Math.min(.95, .2 * m.userData.f); m.transparent = true; m.depthWrite = false } else if (mode === 'solid' || mode === 'parts') { m.opacity = mode === 'parts' ? 0.04 : m.userData.f > 1.5 ? 1 : 0.08; m.transparent = m.opacity < 1; m.depthWrite = m.opacity >= 1 } });
      D.cam.position.copy(D.P(c)); D.ctl.target.copy(D.P(t)); D.ctl.update() }, c, t, mode || 'solid');
    await new Promise(r => setTimeout(r, 700));
    const el = await p.$('#v3'); await el.screenshot({ path: `test/look_${nm}.png` });
  }
  console.log(errs.length ? errs.join('\n') : 'ok'); await b.close();
})();
