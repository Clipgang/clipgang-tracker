// node fw_render.js <seite.html> <ausgabeordner> <modus> [args]
// modus "test": je Animation Phasen 0, .25, .5 als PNG; modus "alle": N Frames je Animation; modus "icons"/"kulissen": je Name ein Bild
const puppeteer = require('puppeteer-core');
const http = require('http'); const fs = require('fs'); const path = require('path');
const [seite, aus, modus, n = '32', nur = ''] = process.argv.slice(2);
fs.mkdirSync(aus, { recursive: true });
const types = { '.html': 'text/html', '.js': 'text/javascript' };
const srv = http.createServer((q, s) => {
  const f = path.join(__dirname, decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(f, (e, b) => { if (e) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); s.end(b); });
}).listen(+(process.env.PORT || 8766), async () => {
  const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage(); await p.setViewport({ width: 1080, height: 1920 });
  p.on('console', m => console.log('page:', m.text())); p.on('pageerror', e => console.log('err:', e.message));
  await p.goto('http://localhost:' + (process.env.PORT || 8766) + '/' + seite);
  await p.waitForFunction('window.FERTIG === true', { timeout: 120000 });
  const save = async (name) => { const d = await p.evaluate(() => window.bild()); fs.writeFileSync(path.join(aus, name), Buffer.from(d.split(',')[1], 'base64')); };
  let liste = await p.evaluate(() => window.ANIMS || window.NAMEN);
  if (nur) liste = liste.filter(x => nur.split(',').includes(x));
  const meta = {};
  if (modus === 'test' || modus === 'alle') {
    meta.anker = await p.evaluate(() => window.anker());
    for (const a of liste) {
      const phasen = modus === 'test' ? [0, .25, .5, .75] : [...Array(+n).keys()].map(i => i / +n);
      for (let i = 0; i < phasen.length; i++) { await p.evaluate((a, ph) => window.posiere(a, ph), a, phasen[i]); await save(`${a}_${String(i).padStart(2, '0')}.png`); }
      console.log('ok', a);
    }
  } else {
    for (const a of liste) { await p.evaluate((a) => window.zeige(a), a); await save(`${a}.png`); console.log('ok', a); }
  }
  fs.writeFileSync(path.join(aus, 'meta.json'), JSON.stringify(meta));
  await b.close(); srv.close();
});
