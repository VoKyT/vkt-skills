// Images par seconde sous WebKit (moteur de Safari), au repos puis en défilant 30 pas depuis `.souple` (sinon depuis un écran).
// node mesurer-webkit.mjs <base> <route> <largeur> <hauteur> [css | js:code]   ATTENTE=10000 : attente avant mesure (chargement fini).
// « ips »: null = aucune image dessinée pendant la mesure (page figée). Playwright pris dans PLAYWRIGHT (chemin de index.mjs).
const { webkit } = await import(process.env.PLAYWRIGHT || 'playwright')
const [base, route, L, H, css] = process.argv.slice(2)
const largeur = +L, hauteur = +H, mobile = largeur < 1000
const nav = await webkit.launch()
const ctx = await nav.newContext({ viewport: { width: largeur, height: hauteur }, deviceScaleFactor: mobile ? 3 : 1, isMobile: mobile, hasTouch: mobile })
const page = await ctx.newPage()
await page.goto(base + route, { waitUntil: 'load' }); if (css && css.startsWith('js:')) await page.evaluate(css.slice(3)); else if (css) await page.addStyleTag({ content: css })
await page.waitForTimeout(+process.env.ATTENTE || 2500)
async function mesure(action) {
  await page.evaluate(() => { window.__t = []; const f = (t) => { window.__t.push(t); window.__raf = requestAnimationFrame(f) }; window.__raf = requestAnimationFrame(f) })
  await action()
  return page.evaluate(() => {
    cancelAnimationFrame(window.__raf); const t = window.__t, d = []
    for (let i = 1; i < t.length; i++) d.push(t[i] - t[i - 1])
    const duree = (t.at(-1) - t[0]) / 1000
    return { ips: +(d.length / duree).toFixed(1), lentes: d.filter((x) => x > 50).length, pire: Math.round(Math.max(...d)) }
  })
}
const repos = await mesure(() => page.waitForTimeout(5000))
const debut = await page.evaluate(() => { const s = document.querySelector('.souple'); return s ? s.getBoundingClientRect().top + scrollY : innerHeight })
await page.evaluate((y) => scrollTo(0, y), debut); await page.waitForTimeout(800)
const defile = await mesure(async () => { for (let i = 0; i < 30; i++) { await page.evaluate((dy) => scrollBy(0, dy), mobile ? 120 : 200); await page.waitForTimeout(150) } })
console.log(JSON.stringify({ route, largeur, repos, defile }))
await nav.close()
