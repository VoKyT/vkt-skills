#!/usr/bin/env python3
"""Filme une application web en train d'être utilisée, image par image, un doigt dessiné par-dessus.

    uv run --with playwright python filmer_web.py <parcours.json> <dossier d'images> [--arrets]

Le parcours : {"url", "largeur", "hauteur", "densite", "ips", "init": "<script joué avant la page>", "gestes": [...]}
Un geste : {"attendre": 1.2} · {"toucher": "<sélecteur Playwright>"} · {"ecrire": "<sélecteur>", "texte": "…"} ·
{"defiler": 300} · {"viser": 0.7} (arrêt sur chaque bouton avant de presser, dès ce geste ; tuto) · {"carton": "Le lendemain", "aller": "<url facultative>"} · {"repere": "nom"}.
--arrets : une image par geste, pour régler le parcours. L'horloge de la page (minuteries, requestAnimationFrame, dates)
et ses animations CSS avancent d'une image à la fois : aucune saccade, même sur un PC chargé.
"""
import datetime
import json
import pathlib
import shutil
import sys

from playwright.sync_api import sync_playwright

DOIGT = """
(() => {
  const d = document.createElement('div');
  d.id = '__doigt';
  d.style.cssText = 'position:fixed;left:0;top:0;width:40px;height:40px;margin:-20px 0 0 -20px;border-radius:50%;'
    + 'box-sizing:border-box;border:3px solid #2B2445;background:rgba(255,255,255,.35);pointer-events:none;'
    + 'z-index:2147483647;opacity:0';
  const c = document.createElement('div');
  c.id = '__carton';
  c.style.cssText = 'position:fixed;inset:0;display:grid;place-items:center;text-align:center;padding:40px;'
    + 'font-size:20px;color:#2B2445;background:#E6DFFE;pointer-events:none;z-index:2147483646;opacity:0';
  c.style.fontFamily = getComputedStyle(document.body).fontFamily;
  document.documentElement.append(c, d);
})()
"""
# Les animations CSS suivent l'horloge du film, pas celle du PC.
ANIMATIONS = """(pas) => {
  for (const a of document.getAnimations()) {
    if (!a.__film) { a.__film = true; a.pause(); a.currentTime = a.currentTime ?? 0; }
    a.currentTime += pas;
    const fin = a.effect?.getComputedTiming().endTime;
    if (fin !== undefined && a.currentTime >= fin) a.finish();
  }
}"""

# Les images animées (GIF, WebP) suivent l'heure du PC, pas l'horloge arrêtée : chacune est découpée une fois, puis montrée à la bonne image.
IMAGES_ANIMEES = r"""async (ms) => {
  const F = window.__images ??= new Map()
  const decouper = async (url) => {
    const r = await fetch(url), type = r.headers.get('content-type')?.split(';')[0] ?? ''
    if (!/^image\/(gif|webp|png|avif)$/.test(type)) return null
    const d = new ImageDecoder({ data: await r.arrayBuffer(), type })
    await d.tracks.ready; await d.completed
    const nombre = d.tracks.selectedTrack.frameCount
    if (nombre < 2) return null
    const vues = []
    for (let i = 0, fin = 0; i < nombre; i++) {
      const { image: v } = await d.decode({ frameIndex: i }), c = new OffscreenCanvas(v.displayWidth, v.displayHeight)
      c.getContext('2d').drawImage(v, 0, 0)
      fin += (v.duration ?? 100000) / 1000
      vues.push({ fin, src: URL.createObjectURL(await c.convertToBlob({ type: 'image/png' })) }); v.close()
    }
    return vues
  }
  await Promise.all([...document.images].map(async (img) => {
    const url = img.dataset.film ?? img.currentSrc
    if (!url || (url.startsWith('blob:') && !img.dataset.film)) return
    if (!F.has(url)) F.set(url, decouper(url).catch(() => null))
    const vues = await F.get(url)
    if (!vues) return
    if (!img.dataset.film) { img.dataset.film = url; img.removeAttribute('srcset'); img.loading = 'eager'; for (const s of img.closest('picture')?.querySelectorAll('source') ?? []) s.remove() }
    const t = ms % vues.at(-1).fin, vue = vues.find((v) => t < v.fin)
    if (img.src !== vue.src) { img.src = vue.src; await img.decode().catch(() => {}) }
  }))
  return [...F.values()].length
}"""


def doux(t):
    return 4 * t**3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


class Film:
    def __init__(self, page, parcours, sortie, arrets):
        self.page, self.sortie, self.arrets = page, sortie, arrets
        self.ips = parcours.get("ips", 30)
        self.pas = 1000 / self.ips
        self.n, self.restes = 0, 0.0
        self.doigt = (parcours["largeur"] * 0.75, parcours["hauteur"] * 0.8)
        self.vu, self.viser = 0.0, 0.0
        self.reperes = {}

    def poser(self, presse=0.0):
        x, y = self.doigt
        self.page.evaluate(
            "([x,y,o,p]) => { const d = document.getElementById('__doigt'); if (!d) return;"
            "d.style.transform = `translate(${x}px,${y}px) scale(${1 - 0.2 * p})`; d.style.opacity = o;"
            "d.style.boxShadow = p ? `0 0 0 ${14 * p}px rgba(43,36,69,${0.16 * p})` : 'none'; }",
            [x, y, self.vu, presse],
        )

    def image(self, garder=False):
        # L'horloge n'avance que par millisecondes entières : le reste passe à l'image suivante.
        self.restes += self.pas
        entier = int(self.restes)
        self.restes -= entier
        self.page.clock.run_for(entier)
        self.page.evaluate(ANIMATIONS, self.pas)
        self.page.evaluate(IMAGES_ANIMEES, self.n * self.pas)
        if garder or not self.arrets:
            self.page.screenshot(path=self.sortie / f"{self.n:05d}.png", animations="allow")
        self.n += 1

    def attendre(self, secondes):
        total = max(1, round(secondes * self.ips))
        for i in range(total):
            self.image(i == total - 1)

    def aller(self, x, y, secondes=0.6):
        x0, y0 = self.doigt
        total = round(secondes * self.ips)
        for i in range(1, total + 1):
            t = doux(i / total)
            self.doigt = (x0 + (x - x0) * t, y0 + (y - y0) * t)
            self.vu = min(1.0, self.vu + 0.15)
            self.poser()
            self.image()

    def toucher(self, selecteur):
        cible = self.page.locator(selecteur).first
        boite = cible.bounding_box()
        vue = self.page.viewport_size
        if not boite:
            raise SystemExit(f"« {selecteur} » n'est pas affiché")
        x, y = boite["x"] + boite["width"] / 2, boite["y"] + boite["height"] / 2
        if not (0 <= x <= vue["width"] and 0 <= y <= vue["height"]):
            raise SystemExit(f"« {selecteur} » est hors de la vue : ajouter un geste « defiler »")
        self.aller(x, y, 1.0 if self.viser else 0.6)
        if self.viser:
            self.attendre(self.viser)
        self.page.mouse.move(x, y)
        self.page.mouse.down()
        for i in range(1, 5):
            self.poser(i / 4)
            self.image(i == 4)
        self.page.mouse.up()
        for i in range(3, -1, -1):
            self.poser(i / 4)
            self.image()

    def ecrire(self, selecteur, texte):
        # Un champ éteint laisserait la barre d'espace faire défiler la page.
        if not self.page.locator(selecteur).first.is_editable():
            raise SystemExit(f"« {selecteur} » ne s'écrit pas : champ éteint ou en lecture seule")
        self.toucher(selecteur)
        for i, lettre in enumerate(texte):
            self.page.keyboard.type(lettre)
            self.image(i == len(texte) - 1)

    def defiler(self, distance, secondes=0.8):
        total, fait = round(secondes * self.ips), 0.0
        self.page.mouse.move(*self.doigt)
        for i in range(1, total + 1):
            voulu = distance * doux(i / total)
            self.page.mouse.wheel(0, voulu - fait)
            fait = voulu
            self.image(i == total)

    def carton(self, texte, adresse=None):
        montrer = "([t,o]) => { const c = document.getElementById('__carton'); c.textContent = t; c.style.opacity = o; }"
        for i in range(1, 9):
            self.page.evaluate(montrer, [texte, i / 8])
            self.image()
        if adresse:
            self.page.goto(adresse)
            self.page.evaluate(DOIGT)
            self.page.evaluate(montrer, [texte, 1])
        self.attendre(1.3)
        self.vu = 0.0
        self.poser()
        for i in range(7, -1, -1):
            self.page.evaluate(montrer, [texte, i / 8])
            self.image()


def chromium():
    """Le Chromium le plus récent déjà installé, quelle que soit la version de Playwright."""
    racine = pathlib.Path.home() / ".cache/ms-playwright"
    trouves = [*racine.glob("chromium*/chrome*linux*/chrome"), *racine.glob("chromium*/chrome*linux*/chrome-headless-shell")]
    if not trouves:
        raise SystemExit("aucun Chromium : playwright install chromium")
    return max(trouves, key=lambda c: int(c.parts[-3].rsplit("-", 1)[1]))


def main():
    arrets = "--arrets" in sys.argv
    fichiers = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(fichiers) != 2:
        raise SystemExit(__doc__)
    parcours = json.loads(pathlib.Path(fichiers[0]).read_text())
    sortie = pathlib.Path(fichiers[1])
    if sortie.exists() and any(f.suffix != ".png" for f in sortie.iterdir()):
        raise SystemExit(f"{sortie} contient autre chose que des images : choisir un dossier neuf")
    shutil.rmtree(sortie, ignore_errors=True)
    sortie.mkdir(parents=True)
    with sync_playwright() as p:
        navigateur = p.chromium.launch(executable_path=chromium())
        page = navigateur.new_context(
            viewport={"width": parcours["largeur"], "height": parcours["hauteur"]},
            device_scale_factor=parcours.get("densite", 2),
            locale="fr-FR",
            bypass_csp=True,
        ).new_page()
        erreurs = []
        page.on("pageerror", lambda e: erreurs.append(str(e)))
        if parcours.get("init"):
            page.add_init_script(parcours["init"])
        page.clock.install()
        page.goto(parcours["url"], wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.evaluate(DOIGT)
        # Installée, l'horloge suit encore celle du PC : l'arrêter, puis l'avancer d'une image à la fois.
        page.clock.pause_at(datetime.datetime.fromtimestamp(page.evaluate("Date.now()") / 1000 + 1))
        film = Film(page, parcours, sortie, arrets)
        for geste in parcours["gestes"]:
            if "attendre" in geste:
                film.attendre(geste["attendre"])
            elif "toucher" in geste:
                film.toucher(geste["toucher"])
            elif "ecrire" in geste:
                film.ecrire(geste["ecrire"], geste["texte"])
            elif "defiler" in geste:
                film.defiler(geste["defiler"])
            elif "viser" in geste:
                film.viser = geste["viser"]
            elif "carton" in geste:
                film.carton(geste["carton"], geste.get("aller"))
            elif "repere" in geste:
                film.reperes[geste["repere"]] = round(film.n / film.ips, 2)
            else:
                raise SystemExit(f"geste inconnu : {geste}")
        navigateur.close()
    print(json.dumps({"images": film.n, "secondes": round(film.n / film.ips, 2), "reperes": film.reperes}, ensure_ascii=False))
    if erreurs:
        raise SystemExit("erreurs dans la page : " + " | ".join(erreurs[:5]))


if __name__ == "__main__":
    main()
