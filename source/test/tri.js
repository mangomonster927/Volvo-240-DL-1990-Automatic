// node test/tri.js — "Find the cause": blower stuck on with the key on + SRS lamp stays lit should rank the A/C knob first
// and report that no single fault explains both; blower stuck with the key OFF + SRS lamp should put the ignition switch first.
const puppeteer = require('puppeteer-core'); const path = require('path');
(async () => {
  const b = await puppeteer.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] }); const p = await b.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e))); await p.setViewport({ width: 1400, height: 1000 });
  await p.goto('file://' + path.resolve(__dirname, '../index_local.html') + '#blower-ac'); await new Promise(r => setTimeout(r, 600));
  const wait = ms => new Promise(r => setTimeout(r, ms)); let fails = 0;
  const check = (name, ok) => { console.log((ok ? '  ok  ' : '  FAIL ') + name); if (!ok) fails++ };
  await p.click('#bTri'); await wait(700);
  await p.click('[data-triadd="blower_ac|BLW75|stuck"]'); await wait(200);
  await p.select('#triSys', 'srs'); await wait(200); await p.click('[data-triadd="srs|SRSL44|stuck"]'); await wait(300);
  let t = await p.evaluate(() => [...document.querySelectorAll('.shv,.tricard')].map(x => x.innerText));
  check('stuck any time + SRS: one fault explains both', /One fault could explain/.test(t[0]));
  check('…and it is the ignition switch', /Ignition switch/.test(t[1]));
  await p.select('[data-trist="0"]', 'on'); await wait(300);
  t = await p.evaluate(() => [...document.querySelectorAll('.shv,.tricard')].map(x => x.innerText));
  check('stuck with key on + SRS: no single fault', /No single fault/.test(t[0]));
  check('…A/C knob is the top blower suspect', /A\/C switch/.test(t[1]));
  check('…an SRS loop fault is listed', t.some(x => /Contact reel/.test(x)));
  check('overlay drawn', await p.evaluate(() => document.querySelectorAll('.triover polyline').length > 5));
  console.log(errs.length ? errs : 'no console errors'); await b.close(); process.exit(fails ? 1 : 0);
})();
