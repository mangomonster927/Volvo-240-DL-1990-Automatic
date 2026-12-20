// node test/clutter.js [circuit...]  — lists overlapping labels/boxes and wires that pass through other parts' boxes on the 2D sheets
const puppeteer = require('puppeteer-core'); const path = require('path');
(async () => {
  const only = process.argv.slice(2).filter(a => !a.startsWith('--')); const verbose = process.argv.includes('--v');
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await b.newPage(); await p.setViewport({ width: 1400, height: 900 });
  await p.goto('file://' + path.resolve(__dirname, '../index_local.html')); await new Promise(r => setTimeout(r, 400));
  const order = await p.evaluate(() => window.__app.order || Object.keys(window.__app.ALL || {}));
  const ids = only.length ? only : await p.evaluate(() => [...document.querySelectorAll('select option')].map(o => o.value).filter(v => v && v !== 'all_circuits'));
  let total = 0;
  for (const cid of ids) {
    await p.evaluate(id => openCircuit(id), cid); await new Promise(r => setTimeout(r, 250)); await p.click('#tab2'); await new Promise(r => setTimeout(r, 400));
    const res = await p.evaluate(() => {
      const svg = document.querySelector('#v2'), m = svg.getScreenCTM().inverse();
      const toS = (r) => { const a = new DOMPoint(r.left, r.top).matrixTransform(m), c = new DOMPoint(r.right, r.bottom).matrixTransform(m); return [a.x, a.y, c.x, c.y] };
      const T = [], B = [];
      for (const g of svg.querySelectorAll('g.ent')) { const id = g.dataset.id;
        for (const t of g.querySelectorAll('text')) { if (!t.textContent.trim()) continue; const r = toS(t.getBoundingClientRect()); T.push({ id, s: t.textContent.trim().slice(0, 28), r: [r[0] + 1, r[1] + 2, r[2] - 1, r[3] - 2] }) }
        for (const x of g.querySelectorAll('rect.box,rect.cbox')) B.push({ id, r: toS(x.getBoundingClientRect()) }) }
      const ov = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
      const out = [];
      for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) { const o = ov(T[i].r, T[j].r); if (o > 6) out.push(`text/text  ${T[i].id}:"${T[i].s}"  ×  ${T[j].id}:"${T[j].s}"`) }
      for (const t of T) for (const x of B) if (x.id !== t.id && ov(t.r, x.r) > 6) out.push(`text/box   ${t.id}:"${t.s}"  on box ${x.id}`);
      for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) if (ov(B[i].r, B[j].r) > 1) out.push(`box/box    ${B[i].id} × ${B[j].id}`);
      // wires through other parts' boxes
      const D = window.__app.D; const box = {}; for (const c of D.components) if (c.sch) box[c.id] = c.sch;
      for (const w of D.wires) { if (w.stub) continue; let pts; try { pts = window.__app.wirePts2(w) } catch (e) { continue }
        const ends = new Set([w.from.split('.')[0], w.to.split('.')[0]]);
        for (const [cid, s] of Object.entries(box)) { if (ends.has(cid)) continue;
          for (let k = 1; k < pts.length; k++) { const [a, c] = [pts[k - 1], pts[k]];
            const x0 = Math.min(a[0], c[0]), x1 = Math.max(a[0], c[0]), y0 = Math.min(a[1], c[1]), y1 = Math.max(a[1], c[1]);
            if (x1 > s.x + 2 && x0 < s.x + s.w - 2 && y1 > s.y + 2 && y0 < s.y + s.h - 2) { out.push(`wire/box   ${w.id} through ${cid}`); break } } } }
      return out;
    });
    total += res.length; console.log(`${cid}: ${res.length}`); if (verbose || only.length) for (const r of res) console.log('   ' + r);
  }
  console.log('total', total); await b.close();
})();
