// Lueur peinte une fois par le navigateur (prototype mesuré, ACME 2026-12-16) : chaque texte visible à text-shadow reçoit un
// <canvas> en dessous (z-index:-1, parent en isolation:isolate) où ses ombres sont dessinées une fois, puis text-shadow:none en ligne.
// window.__PORTEE : sélecteur (défaut '*'), window.__K : pixels d'écran par pixel CSS du canevas (défaut 1). Sans JS, les lueurs CSS restent.
(async () => {
  await document.fonts.ready
  const K = +(window.__K || 1)   // résolution du calque de lueur, en pixels d'écran par pixel CSS visible
  const ombres = (v) => v.split(/,(?![^(]*\))/).map((s) => s.trim()).map((s) => {
    const couleur = (s.match(/rgba?\([^)]*\)|#[0-9a-f]{3,8}/i) || ['#fff'])[0]
    const n = s.replace(couleur, '').trim().split(/\s+/).map(parseFloat)
    return { couleur, x: n[0] || 0, y: n[1] || 0, flou: n[2] || 0 }
  })
  const zoomDe = (el) => { const p = document.createElement('div'); p.style.cssText = 'position:absolute;width:100px;height:0;visibility:hidden'; el.appendChild(p); const z = p.getBoundingClientRect().width / 100; p.remove(); return z || 1 }
  const portee = window.__PORTEE || '*'
  const els = [...document.querySelectorAll(portee)].filter((el) => {
    const s = getComputedStyle(el)
    return s.textShadow !== 'none' && el.getClientRects().length && !(el instanceof SVGElement) && [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())
  })
  const travaux = els.map((el) => {
    const s = getComputedStyle(el), liste = ombres(s.textShadow), z = zoomDe(el)
    const marge = Math.ceil(Math.max(...liste.map((o) => o.flou + Math.abs(o.x) + Math.abs(o.y)))) + 2
    const boite = el.getBoundingClientRect()
    const mots = []
    for (const n of el.childNodes) {
      if (n.nodeType !== 3) continue
      const re = /\S+/g; let m
      while ((m = re.exec(n.textContent))) {
        const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length)
        for (const q of r.getClientRects()) mots.push({ t: m[0], x: (q.left - boite.left) / z, y: (q.top - boite.top) / z })
      }
    }
    return { el, s, liste, marge, w: boite.width / z, h: boite.height / z, z, mots }
  })
  let octets = 0
  for (const { el, s, liste, marge, w, h, z, mots } of travaux) {
    const c = document.createElement('canvas'), W = w + 2 * marge, H = h + 2 * marge, e = z * K
    c.width = Math.ceil(W * e); c.height = Math.ceil(H * e); octets += c.width * c.height * 4
    c.style.cssText = `position:absolute;left:${-marge - el.clientLeft}px;top:${-marge - el.clientTop}px;width:${W}px;height:${H}px;z-index:-1;pointer-events:none;margin:0;padding:0`
    const x = c.getContext('2d'); x.scale(e, e)
    x.font = `${s.fontStyle} ${s.fontWeight} ${s.fontSize} ${s.fontFamily}`
    if ('letterSpacing' in x) x.letterSpacing = s.letterSpacing === 'normal' ? '0px' : s.letterSpacing
    const asc = x.measureText('Hg').fontBoundingBoxAscent
    for (const o of [...liste].reverse()) {
      x.shadowColor = o.couleur; x.shadowBlur = o.flou * e; x.shadowOffsetX = o.x * e; x.shadowOffsetY = o.y * e; x.fillStyle = '#fff'
      for (const m of mots) x.fillText(m.t, m.x + marge, m.y + marge + asc)
    }
    if (getComputedStyle(el).position === 'static') el.style.position = 'relative'
    el.style.isolation = 'isolate'
    el.style.setProperty('text-shadow', 'none', 'important')
    el.prepend(c)
  }
  window.__cuits = travaux.length; window.__Mo = Math.round(octets / 1e6)
})()
