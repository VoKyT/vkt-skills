"""Page de relecture des textes des pages de profil, générée depuis profils.md et profils.en.md, à publier en artifact privé.

Usage : python3 page_textes.py <dossier du contenu> <sortie.html>
Lit « ## Pages de profil » (bloc commun et sous-sections) et les couleurs de « ## Écran 2 » ; les commentaires
« à confirmer par Voky » paraissent en orange et se comptent en tête ; sous chaque section, son schéma (« - Schéma, <Titre> : … »,
français seul), une case par morceau « · »."""
import html, re, sys
from pathlib import Path
if len(sys.argv) != 3:
    raise SystemExit("Usage : python3 page_textes.py <dossier du contenu> <sortie.html>")
C = Path(sys.argv[1]) if len(sys.argv) > 2 else None
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else None
e = html.escape
def section(src, titre):
    m = re.search(r"^## " + re.escape(titre) + r"\n(.*?)(?=^## |\Z)", src, flags=re.S | re.M)
    return m.group(1)
def lire(corps):
    """[(clé, valeur, [commentaires « à confirmer »])] dans l'ordre, commentaires rattachés à la clé qui précède."""
    out = []
    for l in corps.split("\n"):
        coms = re.findall(r"<!--\s*à confirmer par Voky\s*:\s*(.*?)\s*-->", l, flags=re.S)
        sans = re.sub(r"<!--.*?-->", "", l).rstrip()
        m = re.match(r"^- ([^:\n]+?) : (.+)$", sans)
        if m: out.append([m[1], m[2], coms])
        elif coms and out: out[-1][2] += coms
    return out
def profils(fichier):
    src = (C / fichier).read_text()
    pp = section(src, "Pages de profil")
    tete = dict((k, v) for k, v, _ in lire(pp.split("\n### ")[0]))
    subs = re.findall(r"^### ([^\n]+)\n(.*?)(?=^### |\Z)", pp, flags=re.S | re.M)
    couleurs = {n: re.search(r"#[0-9a-f]{6}", c)[0] for n, c in re.findall(r"^### ([^\n]+)\n.*?^- Couleur : ([^\n]+)", section((C / "profils.md").read_text(), "Écran 2"), flags=re.S | re.M)}   # couleurs : le français seul les porte
    return tete, [(n.strip(), lire(c), couleurs.get(n.strip(), "#8a8597")) for n, c in subs]
LIB = {"fr": {"tjm": "TJM", "signes": "Les signes", "recevez": None, "dessine": "Ce que le dessin montre", "premier": "Le premier échange",
              "arrivee": "L'arrivée", "semaines": "Les premières semaines", "autre": "Autre solution", "noncompris": "Non compris",
              "confirmer": "À confirmer", "ecran1": "Écran 1", "phrase": "La phrase", "schema": "Schéma de l'image"},
       "en": {"tjm": "Day rate", "signes": "The signs", "recevez": None, "dessine": "What the drawing shows", "premier": "The first conversation",
              "arrivee": "Arrival", "semaines": "The first weeks", "autre": "Another option", "noncompris": "Not included",
              "confirmer": "To confirm", "ecran1": "Screen 1", "phrase": "The sentence", "schema": "Picture layout (French only)"}}
def chip(coms, lang):
    return "".join(f'<p class="conf"><span class="pill">{LIB[lang]["confirmer"]}</span> {e(c)}</p>' for c in coms)
def page(lang, tete, nom, cles, couleur, i):
    d = {k: (v, c) for k, v, c in cles}; L = LIB[lang]
    def v(k): return e(d[k][0]) if k in d else ""
    def parts(k): return [e(x) for x in d[k][0].split(" · ")]
    def c(k): return chip(d.get(k, ("", []))[1], lang)
    def sch(n):   # le schéma de la section n (clé « Schéma, <Titre n> », français seul : l'anglais pose ses textes sur la même image)
        k = f"Schéma, {tete_fr[n if n == 'Titre du prix' else f'Titre {n}']}"
        return (f'<div class="schema"><p class="label">{L["schema"]}</p><ul>' + "".join(f"<li>{e(x)}</li>" for x in d[k][0].split(" · "))
                + f'</ul>{c(k)}</div>') if k in d else ""
    h = [f'<article class="profil" data-lang="{lang}" data-i="{i}" style="--profil:{couleur}"' + ('' if (lang, i) == ('fr', 0) else ' hidden') + '>']
    h.append(f'<header class="tete"><p class="eyebrow">{L["ecran1"]}</p><h2>{e(nom)}</h2><p class="phrase">{v("Phrase")}</p>{c("Phrase")}</header>')
    # 1
    s = [f'<li>{v(f"Signe {k}")}{c(f"Signe {k}")}</li>' for k in (1, 2, 3)]
    p = []
    for k in (1, 2):
        a, b = parts(f"S'en passer {k}")
        p.append(f'<li><span class="situation">{a}</span><span class="fleche" aria-hidden="true">→</span><span>{b}</span>{c(f"S'en passer {k}")}</li>')
    h.append(f'<section><h3><span class="num">1</span>{e(tete["Titre 1"])}</h3><ul class="signes">{"".join(s)}</ul>'
             f'<h4>{e(tete["Sous-titre 1"])}</h4><ul class="passer">{"".join(p)}</ul>{sch(1)}</section>')
    # 2
    m = []
    for k in (1, 2, 3):
        t, f, r = parts(f"Prise en charge {k}")
        m.append(f'<div class="mission"><h4>{t}</h4><p>{f}</p><p class="recu"><span>{e(tete["Sous-titre 2"])}</span>{r}</p>{c(f"Prise en charge {k}")}</div>')
    h.append(f'<section><h3><span class="num">2</span>{e(tete["Titre 2"])}</h3><div class="missions">{"".join(m)}</div>{sch(2)}</section>')
    # 3
    t, desc = parts("Exemple")
    contenu = "".join(f"<li>{x}</li>" for x in parts("Exemple, contenu"))
    h.append(f'<section><h3><span class="num">3</span>{e(tete["Titre 3"])}</h3><div class="exemple"><span class="tampon">{e(tete["Marque de l\'exemple"])}</span>'
             f'<h4>{t}</h4><p>{desc}</p><p class="label">{L["dessine"]}</p><ul>{contenu}</ul>{c("Exemple")}{c("Exemple, contenu")}</div>{sch(3)}</section>')
    # 4
    etapes = "".join(f"<li>{e(x)}</li>" for x in tete["Étapes de l'arrivée"].split(" · "))
    sem = "".join(f"<li>{x}</li>" for x in parts("Premières semaines"))
    h.append(f'<section><h3><span class="num">4</span>{e(tete["Titre 4"])}</h3><ol class="frise">{etapes}</ol>'
             f'<dl class="paires"><dt>{L["premier"]}</dt><dd>{v("Premier échange")}{c("Premier échange")}</dd>'
             f'<dt>{L["arrivee"]}</dt><dd>{v("Arrivée")}{c("Arrivée")}</dd>'
             f'<dt>{L["semaines"]}</dt><dd><ol class="semaines">{sem}</ol>{c("Premières semaines")}</dd>'
             f'<dt>{e(tete["Sous-titre 4"])}</dt><dd>{v("Priorités")}{c("Priorités")}</dd></dl>{sch(4)}</section>')
    # Le prix, puis 5 (Voky, 2026-12-01, « 15a » : l'écran 2 en quatre images, dont une pour le prix ; un bloc commun sans « Titre du
    # prix » garde l'ancienne section 5, prix compris)
    li = lambda ks: "".join(f"<li>{e(tete[k])}</li>" for k in ks)
    prix, reste = ("Cadre, formats", "Cadre, essai", "Cadre, facturation"), ("Cadre, lieu", "Cadre, contrat", "Cadre, garanties")
    nc = f'<p class="noncompris"><span>{L["noncompris"]}</span> {v("Non compris")}</p>{c("Non compris")}' if "Non compris" in d else ""
    tjm = f'<div class="tjm"><span>{L["tjm"]}</span><strong>{v("TJM")}</strong></div>'
    if "Titre du prix" in tete:
        h.append(f'<section><h3><span class="num">€</span>{e(tete["Titre du prix"])}</h3><div class="cadre">{tjm}<ul>{li(prix)}</ul></div>{nc}{sch("Titre du prix")}</section>')
        h.append(f'<section><h3><span class="num">5</span>{e(tete["Titre 5"])}</h3><div class="cadre"><ul>{li(reste)}</ul></div>{sch(5)}</section>')
    else:
        h.append(f'<section><h3><span class="num">5</span>{e(tete["Titre 5"])}</h3><div class="cadre">{tjm}<ul>{li(prix + reste)}</ul></div>{nc}{sch(5)}</section>')
    # 6
    col = tete["Comparatif, colonnes"].split(" · ")
    lignes = [("Comparatif, démarrage", "▸"), ("Comparatif, priorités", "▸"), ("Comparatif, arrêt", "▸")]
    noms = {"fr": ["Démarrage", "Qui fixe les priorités", "Comment on arrête"], "en": ["Start", "Who sets the priorities", "How it ends"]}[lang]
    rows = "".join(f'<tr><th scope="row">{noms[j]}</th>' + "".join(f"<td>{e(x)}</td>" for x in tete[k].split(" · ")) + "</tr>" for j, (k, _) in enumerate(lignes))
    a, b = parts("Autre solution")
    qs = "".join(f'<details open><summary>{parts(f"Question {k}")[0]}</summary><p>{parts(f"Question {k}")[1]}</p>{c(f"Question {k}")}</details>' for k in (1, 2))
    h.append(f'<section><h3><span class="num">6</span>{e(tete["Titre 6"])}</h3><div class="table"><table><thead><tr><th></th>'
             + "".join(f'<th scope="col">{e(x)}</th>' for x in col) + f'</tr></thead><tbody>{rows}</tbody></table></div>'
             f'<p class="autre"><span>{L["autre"]}</span> <strong>{a}</strong> : {b}</p>{c("Autre solution")}{sch(6)}</section>')
    h.append(f'<section><h3><span class="num">7</span>{e(tete["Titre 7"])}</h3>{qs}{sch(7)}</section>')
    h.append("</article>")
    return "".join(h)
fr, en = profils("profils.md"), profils("profils.en.md")
tete_fr = fr[0]
noms = [n for n, _, _ in fr[1]]
assert noms == [n for n, _, _ in en[1]]
total = sum(len(c) for _, cles, _ in fr[1] for _, _, c in cles)
resume = "".join(f'<li><button type="button" class="aller" data-i="{i}" style="--profil:{col}">{e(n)}</button> '
                 + "; ".join(e(k) for k, _, c in cles if c) + "</li>" for i, (n, cles, col) in enumerate(fr[1]) if any(c for _, _, c in cles))
onglets = "".join(f'<button type="button" role="tab" class="onglet" data-i="{i}" style="--profil:{col}" aria-selected="false"><span class="pastille" aria-hidden="true"></span>{e(n)}</button>' for i, (n, _, col) in enumerate(fr[1]))
articles = "".join(page("fr", fr[0], n, cles, col, i) for i, (n, cles, col) in enumerate(fr[1])) + "".join(page("en", en[0], n, cles, col, i) for i, (n, cles, col) in enumerate(en[1]))
CSS = Path(__file__).with_name("page_textes.css").read_text()
JS = Path(__file__).with_name("page_textes.js").read_text()
OUT.write_text(f"""<title>Textes des profils ACME</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700&family=Nunito:wght@400;600;700&display=swap">
<style>{CSS}</style>
<main class="page">
<header class="intro">
<p class="eyebrow">Refonte du site · écran 2 des pages de profil</p>
<h1>Textes des pages de profil</h1>
<p class="chapo">Les textes tirés des relevés vérifiés, en huit sections, tels qu'ils sont rangés dans <code>profils.md</code>. Lis, puis réponds au QCM dans le tchat.</p>
<div class="bascule" role="group" aria-label="Langue"><button type="button" class="langue" data-lang="fr" aria-pressed="true">Français</button><button type="button" class="langue" data-lang="en" aria-pressed="false">English</button></div>
</header>
<section class="aconfirmer" aria-labelledby="ac"><h2 id="ac">{total} points à confirmer</h2><ul>{resume}</ul></section>
<nav class="onglets" role="tablist" aria-label="Profils">{onglets}</nav>
{articles}
</main>
<script>{JS}</script>
""")
print(OUT, total, "points à confirmer", OUT.stat().st_size, "octets")
