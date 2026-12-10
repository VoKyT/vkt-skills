// Renders the README visuals: node render.mjs [name…]
// Each diagrams/<name>.html exposes window.FRAMES, window.DURATIONS and window.show(i).
// Frames are shot at deviceScaleFactor 2 into frames/<name>/, then:
//   PNG (1 frame)  -> ../assets/<name>.png, 1800 px wide
//   GIF (n frames) -> ../assets/<name>.gif, 900 px wide, two-pass palette, infinite loop,
//                     plus frames/<name>-sheet.png, a contact sheet of every frame.
// It also warns about text that leaves the canvas, overlaps other text or is under 13 px.
import { chromium } from 'playwright';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ASSETS = path.join(HERE, '..', 'assets');
const FRAMES_DIR = path.join(HERE, 'frames');
const VISUALS = ['map', 'page-pipeline', 'background-layers', 'orchestra', 'remote-sessions', 'extensions'];
const GIF_WIDTH = 900;

async function launch() {
  try {
    return await chromium.launch();
  } catch (e) {
    // The API may look for another revision than the one cached: use any cached chromium.
    const cache = path.join(os.homedir(), '.cache', 'ms-playwright');
    const dirs = fs.readdirSync(cache).filter((d) => /^chromium-\d+$/.test(d)).sort().reverse();
    for (const d of dirs) {
      const exe = path.join(cache, d, 'chrome-linux64', 'chrome');
      if (fs.existsSync(exe)) return chromium.launch({ executablePath: exe });
    }
    throw e;
  }
}

function ffmpeg(args) {
  execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...args], { stdio: 'inherit' });
}

async function textProblems(page) {
  return page.evaluate(() => {
    const svg = document.querySelector('#stage svg');
    const W = svg.width.baseVal.value, H = svg.height.baseVal.value;
    const out = [];
    const boxes = [];
    for (const t of svg.querySelectorAll('text')) {
      let o = 1;
      for (let n = t; n && n !== svg; n = n.parentNode) o *= parseFloat(getComputedStyle(n).opacity || '1');
      if (o < 0.5 || !t.textContent.trim()) continue;
      const size = parseFloat(t.getAttribute('font-size'));
      const r = t.getBoundingClientRect();
      const label = t.textContent.slice(0, 40);
      if (size < 13 && !t.dataset.small) out.push(`under 13 px (${size}): "${label}"`);
      if (r.left < 2 || r.top < 2 || r.right > W - 2 || r.bottom > H - 2) out.push(`outside the canvas: "${label}"`);
      if (!t.dataset.overlapOk) boxes.push({ r, label });
    }
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const a = boxes[i].r, b = boxes[j].r;
      const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (ox > 2 && oy > 3) out.push(`text over text: "${boxes[i].label}" / "${boxes[j].label}"`);
    }
    return out;
  });
}

async function renderOne(browser, name) {
  const html = path.join(HERE, `${name}.html`);
  const dir = path.join(FRAMES_DIR, name);
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const page = await browser.newPage({ viewport: { width: 1000, height: 1000 }, deviceScaleFactor: 2 });
  await page.goto('file://' + html);
  await page.evaluate(() => document.fonts.ready);
  const { frames, durations, w, h, font } = await page.evaluate(() => {
    const s = document.querySelector('#stage svg');
    return {
      frames: window.FRAMES, durations: window.DURATIONS,
      w: s.width.baseVal.value, h: s.height.baseVal.value,
      font: document.fonts.check('16px Inter'),
    };
  });
  if (!font) console.warn(`  ${name}: Inter is not available, a fallback font is used`);
  await page.setViewportSize({ width: w, height: h });
  const problems = new Map();
  for (let i = 0; i < frames; i++) {
    await page.evaluate((k) => window.show(k), i);
    for (const p of await textProblems(page)) problems.set(p, (problems.get(p) || []).concat(i));
    await page.locator('#stage svg').screenshot({ path: path.join(dir, `f${String(i).padStart(3, '0')}.png`) });
  }
  await page.close();
  for (const [p, idx] of problems) console.warn(`  ${name}: ${p} (frames ${idx.join(',')})`);

  fs.mkdirSync(ASSETS, { recursive: true });
  if (frames === 1) {
    const out = path.join(ASSETS, `${name}.png`);
    fs.copyFileSync(path.join(dir, 'f000.png'), out);
    console.log(`${name}.png  ${w * 2}x${h * 2}  ${(fs.statSync(out).size / 1024).toFixed(0)} KB`);
    return;
  }
  // concat list with one duration per frame (the last file is repeated, as the concat demuxer wants).
  const list = path.join(dir, 'list.txt');
  const lines = [];
  for (let i = 0; i < frames; i++) {
    lines.push(`file 'f${String(i).padStart(3, '0')}.png'`, `duration ${(durations[i] / 1000).toFixed(3)}`);
  }
  lines.push(`file 'f${String(frames - 1).padStart(3, '0')}.png'`);
  fs.writeFileSync(list, lines.join('\n') + '\n');
  const palette = path.join(dir, 'palette.png');
  const scale = `scale=${GIF_WIDTH}:-1:flags=lanczos`;
  ffmpeg(['-f', 'concat', '-safe', '0', '-i', list, '-vf', `${scale},palettegen=stats_mode=full:max_colors=256`, palette]);
  const out = path.join(ASSETS, `${name}.gif`);
  ffmpeg(['-f', 'concat', '-safe', '0', '-i', list, '-i', palette, '-lavfi',
    `${scale}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle`,
    '-fps_mode', 'passthrough', '-loop', '0', out]);
  // Contact sheet of every frame, 3 per row, for the eye check.
  const rows = Math.ceil(frames / 3);
  ffmpeg(['-framerate', '1', '-i', path.join(dir, 'f%03d.png'), '-vf',
    `scale=600:-1:flags=lanczos,pad=iw+8:ih+8:4:4:color=0x888888,tile=3x${rows}`, '-frames:v', '1',
    path.join(FRAMES_DIR, `${name}-sheet.png`)]);
  const total = durations.reduce((a, b) => a + b, 0) / 1000;
  console.log(`${name}.gif  ${GIF_WIDTH}x${Math.round(h * GIF_WIDTH / w)}  ${frames} frames  ${total.toFixed(1)} s  ${(fs.statSync(out).size / 1024 / 1024).toFixed(2)} MB`);
}

const wanted = process.argv.slice(2);
const names = wanted.length ? wanted : VISUALS;
for (const n of names) if (!VISUALS.includes(n)) { console.error(`unknown visual: ${n}`); process.exit(2); }
const browser = await launch();
try {
  for (const n of names) await renderOne(browser, n);
} finally {
  await browser.close();
}
