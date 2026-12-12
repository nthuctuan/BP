// Brand portfolio – převod SVG log na PNG a HTML tiskovin na PDF/PNG (Playwright + Chromium).
// Spouštět po `python3 tools/brand/build.py`:  node tools/brand/render.mjs
import { createRequire } from 'node:module';
import { readFileSync, readdirSync, existsSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..', '..');
const brand = join(root, 'brand');
const manifest = JSON.parse(readFileSync(join(here, '.cache', 'print', 'manifest.json'), 'utf8'));

const browser = await chromium.launch();

// 1) loga → PNG (výška 400 px pro locky, 512 px pro symbol/favicon), na průhledném pozadí
const logoPage = await browser.newPage();
for (const dir of readdirSync(brand).filter((d) => /^[a-c]-/.test(d))) {
  const logoDir = join(brand, dir, 'logo');
  for (const f of readdirSync(logoDir).filter((x) => x.endsWith('.svg'))) {
    const svg = readFileSync(join(logoDir, f), 'utf8');
    const [, w, h] = svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/).map(Number);
    const target = /symbol|favicon|motiv/.test(f) ? 512 : 400;
    const scale = target / h;
    const W = Math.round(w * scale), H = Math.round(h * scale);
    await logoPage.setViewportSize({ width: W, height: H });
    const sized = svg.replace(/width="[\d.]+" height="[\d.]+"/, `width="${W}" height="${H}"`);
    await logoPage.setContent(`<html><body style="margin:0;background:transparent">${sized}</body></html>`);
    await logoPage.screenshot({ path: join(logoDir, f.replace('.svg', '.png')), omitBackground: true, clip: { x: 0, y: 0, width: W, height: H } });
  }
  console.log('✓ loga PNG', dir);
}

// 2) tiskoviny
const PDF = { vizitka: { width: '91mm', height: '61mm' }, 'hlavickovy-papir': { width: '210mm', height: '297mm' } };
const SHOT = { vizitka: [344, 230], 'hlavickovy-papir': [794, 1123], linkedin: [1200, 627], web: [1440, 860] };
for (const { dir, piece, src } of manifest) {
  const page = await browser.newPage();
  const [w, h] = SHOT[piece];
  await page.setViewportSize({ width: w, height: piece === 'vizitka' ? h * 2 : h });
  await page.goto(pathToFileURL(src).href);
  await page.evaluate(() => document.fonts.ready);
  if (PDF[piece]) {
    await page.pdf({ path: join(brand, dir, 'tiskoviny', `${piece}.pdf`), ...PDF[piece], printBackground: true, preferCSSPageSize: true });
  }
  const out = join(brand, dir, 'nahledy');
  if (!existsSync(out)) mkdirSync(out, { recursive: true });
  if (piece === 'vizitka') {
    // náhled vizitky: přední a zadní strana vedle sebe, bez spadávky (3 mm ≈ 11 px)
    await page.setViewportSize({ width: 344, height: 460 });
    const cards = await page.$$('.card');
    for (const [i, c] of cards.entries()) {
      const b = await c.boundingBox();
      await page.screenshot({ path: join(out, `vizitka-${i ? 'zadni' : 'predni'}.png`), clip: { x: b.x + 11, y: b.y + 11, width: b.width - 22, height: b.height - 22 } });
    }
  } else {
    await page.screenshot({ path: join(out, `${piece}.png`), clip: { x: 0, y: 0, width: w, height: h } });
  }
  await page.close();
  console.log('✓', dir, piece);
}
await browser.close();
