#!/usr/bin/env node
// Déduit la taille d'un texte de sa largeur mesurée sur la référence.
// Usage (depuis un dossier où Playwright est installé) :
//   node mesurer-texte.mjs <mesures.json> "<adresse css2 de Google Fonts>"
// mesures.json : [["800 Xpx 'Baloo 2'", "Voir nos projets", 73.5], …]
//   police CSS où X tient la place de la taille, texte exact, largeur en px CSS relevée sur la référence.
// Sortie : une ligne par texte, « 9.8 px · Voir nos projets ».
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire(process.cwd() + '/');
const { chromium } = require('playwright');
const [fichier, polices] = process.argv.slice(2);
if (!fichier || !polices) { console.error('usage : node mesurer-texte.mjs <mesures.json> "<adresse css2 de Google Fonts>"'); process.exit(2); }
const cas = JSON.parse(readFileSync(fichier, 'utf8'));
const navigateur = await chromium.launch();
const page = await navigateur.newPage();
const amorces = [...new Set(cas.map(([f]) => f))].map((f) => `<p style="font: ${f.replace('X', '20')}">x</p>`).join('');
await page.setContent(`<link rel="stylesheet" href="${polices}">${amorces}`, { waitUntil: 'networkidle' });
await page.evaluate(() => document.fonts.ready);
const lignes = await page.evaluate((cas) => {
  const c = document.createElement('canvas').getContext('2d');
  return cas.map(([police, texte, largeur]) => { c.font = police.replace('X', '100'); return `${(largeur / c.measureText(texte).width * 100).toFixed(1)} px · ${texte}`; });
}, cas);
console.log(lignes.join('\n'));
await navigateur.close();
