// Chaque groupe qui apparaît au défilement doit finir entièrement visible en bas de page, quelle que soit la hauteur de la
// fenêtre : vue plein écran du canevas (800 à 1400 px) et vue sans défilement (3840 px, la page entière d'un coup).
// Usage : node apparitions.mjs <page.html> [sélecteur .apparait] ; lancer depuis un dossier qui a Playwright (app/ chez ACME).
// Code 1 si un groupe reste sous 0,99 d'opacité ou hors de sa place (transformation de l'apparition pas finie : avec
// animation-range: entry 0% cover 40%, opaque dès 70 % mais décalé et agrandi, 2026-11-20). Un artboard .dc.html se vérifie sur sa
// copie en HTML simple (apercu.py de acme-site, sc-if réglés).
import { createRequire } from 'node:module';
const require = createRequire(process.cwd() + '/'); const { chromium } = require('playwright');
// À sa place : transformation nulle ou identité (la fin interpolée vers none se calcule en matrix(1, 0, 0, 1, 0, 0)), à 0,5 px près.
const aSaPlace = t => { if (t === 'none') return true; const m = t.match(/^matrix\(([^)]*)\)$/); if (!m) return false;
  const [a, b, c, d, e, f] = m[1].split(',').map(Number); return Math.abs(a - 1) < 0.005 && Math.abs(b) < 0.005 && Math.abs(c) < 0.005 && Math.abs(d - 1) < 0.005 && Math.abs(e) < 0.5 && Math.abs(f) < 0.5; };
const [page, sel = '.apparait'] = process.argv.slice(2); const b = await chromium.launch(); let rate = false;
for (const h of [800, 1080, 1400, 3840]) {
  const p = await b.newPage({ viewport: { width: 1920, height: h } }); await p.goto('file://' + page); await p.waitForTimeout(500);
  await p.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight)); await p.waitForTimeout(400);
  const o = await p.evaluate(s => [...document.querySelectorAll(s)].map(e => [+getComputedStyle(e).opacity, getComputedStyle(e).transform]), sel);
  if (o.some(([v, t]) => v < 0.99 || !aSaPlace(t))) rate = true;
  console.log(`fenêtre de ${h} px, en bas de page : ${o.map(([v, t]) => v.toFixed(2) + (aSaPlace(t) ? '' : ` (pas à sa place : ${t})`)).join(' ')}`); await p.close();
}
await b.close(); process.exit(rate ? 1 : 0);
