// node render.js <folder with *.svg and jobs.txt> <fonts folder>: draws every SVG at its size with Chromium, transparent background
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const [dir, fonts] = process.argv.slice(2), face = (n, f) => `@font-face{font-family:${n};src:url(data:font/ttf;base64,${fs.readFileSync(path.join(fonts, f)).toString('base64')})}`;
  const css = face('PortSans', 'PortSans-Bold.ttf') + face('PortUI', 'PortUI-Bold.ttf') + face('PortBrush', 'PortBrush.ttf') + "@font-face{font-family:Slab;src:local('DejaVu Serif Bold'),local('DejaVuSerif-Bold')}"; // Slab: only for the four letters of the shop's tile
  const b = await chromium.launch(), p = await b.newPage();
  for (const l of fs.readFileSync(path.join(dir, 'jobs.txt'), 'utf8').trim().split('\n')) {
    const [n, w, h] = l.split(' '), svg = fs.readFileSync(path.join(dir, n + '.svg'), 'utf8');
    await p.setViewportSize({ width: +w, height: +h });
    await p.setContent(`<style>${css}html,body{margin:0;background:none}svg{display:block;width:${w}px;height:${h}px}</style>${svg}`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(dir, n + '.png'), omitBackground: true });
  }
  await b.close();
})();
