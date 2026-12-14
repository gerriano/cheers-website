const { chromium } = require('playwright');
const fs = require('fs');
const [,, mode, ...args] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage();
  p.on('console', m => console.log('[page]', m.text()));
  p.on('pageerror', e => console.log('[err]', e.message));
  await p.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/index.html');
  await p.waitForFunction('window.ready === true', null, { timeout: 120000 });
  const jobs = JSON.parse(fs.readFileSync(args[0]));
  for (const j of jobs) {
    const t0 = Date.now();
    if (j.type === 'render') {
      const r = await p.evaluate(([ids, w, h, o]) => window.renderPair(ids, w, h, o), [j.ids, j.w, j.h, j.opts || {}]);
      for (const k of Object.keys(r)) fs.writeFileSync(`${j.out}_${k}.png`, Buffer.from(r[k].split(',')[1], 'base64'));
    } else if (j.type === 'glb') {
      const r = await p.evaluate(id => window.exportGLB(id), j.id);
      fs.writeFileSync(j.out, Buffer.from(r.b64, 'base64'));
      console.log(JSON.stringify(r.info));
    }
    console.log('done', j.out, (Date.now() - t0) / 1000 + 's');
  }
  await b.close();
})();
