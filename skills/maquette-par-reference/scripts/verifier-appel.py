"""Vérificateur neutre, avant chaque appel payant d'image : le bon outil, la définition juste pour la zone d'affichage, l'effort justifié.
Voky, 2026-12-11 : « avant chaque appel de API payante, il faut qu'il y ait un vérificateur qui vérifie si cet appel c'est le bon […] il
analyse […] le lieu de destination en termes de PX […] Il ne faut pas qu'il y ait de gaspillage d'argent ». Cas fondateur : 28 vignettes
affichées à 187 × 140 px, générées en effort max sans essai medium (ACME, 3,9 $ ; le medium rend la même finition, 4,7 fois moins
cher). Appelé par generer-image-api.sh, generer-nb3.py et commun.appel_images (animer-gif.py, remplir-trous.py) : une seule source.

Usage : verifier-appel.py --outil openai|nb3 --genre <genre> --destination LxH [--effort medium|high|xhigh|max] [--taille LxH]
        [--classe 1K|2K|4K|8K] [--grille CxR] [--prompt <prompt.txt>] [--essai-rate <dossier>] [--journal <fichier.jsonl>]
  --destination : la zone où l'image s'affiche, px CSS (pour un GIF : une image du GIF) ; --grille : images de la planche (Nano Banana 3).
  Code 0 conforme, 3 refusé (raisons sur stderr), 2 usage. Chaque décision s'ajoute au journal (une ligne JSON)."""
import argparse, datetime, json, os, pathlib, re, sys

DENSITE = 2                     # px réels par px CSS : écrans Retina (Voky, « 1a », 2026-12-11)
# Voky, 2026-12-11 (remplace le 2026-12-10) : tout objet par OpenAI, ou par Codex tant qu'il a des places (generer-image.sh, gratuit) ;
# Nano Banana 3 pour les GIF et les grands objets qui prennent toute la largeur de la page (la colline : « les résultats des collages
# ils sont propres ») ; les plantes du décor (« nanobanana ne rend pas ça chibi ») et les kits extensibles (« ils doivent respecter le
# côté kawaii cute animé, ce que n'arrive pas à faire nanobanana3 ») par OpenAI. Pages, feuilles et écrans par OpenAI.
OUTIL = {'page': 'openai', 'feuille': 'openai', 'ecran': 'openai', 'element': 'openai', 'objet-neuf': 'openai', 'forme': 'openai',
         'trous': 'openai', 'decor': 'openai', 'kit': 'openai', 'gif': 'nb3', 'colline': 'nb3',
         'photo': 'nb3', 'icone': 'nb3', 'habillage': 'nb3'}   # colline : tout grand objet pleine largeur ; photo : visages, scène de photographe, produit photo, classe la plus haute
# icone : planche d'icônes d'interface sur fond transparent, une icône par case (Voky, 2026-12-21, MyApp : « créer tes propres
# icônes avec Nano Banana 3 avec fond transparent »)
# habillage : tout ce qui habille une interface d'app (fonds, bords, petites images de remplissage, blocs dessinés), par Nano Banana 3
# (Voky, 2026-12-21, MyApp : « Tu vas utiliser juste l'API Nano Banana 3 et tu décris juste ce que tu souhaites »)
PAGE_MIN = (380, 300_000)       # px CSS : une page, un écran ou une feuille a un petit côté et une aire au moins égaux à ceux d'un
                                # téléphone (393 × 852) ; en dessous, c'est un élément (réfutateur, 2026-12-11 : vignette déclarée feuille)
GRILLE_MAX = 32                 # images d'une planche de GIF au plus (norme : 24 ; essai de Voky : 32)
NOM_OUTIL = {'openai': 'OpenAI (gpt-image-2.6-sunburst)', 'nb3': 'Nano Banana 3'}
CRANS = ['medium', 'high', 'xhigh', 'max']
EFFORT = {'page': 'max', 'feuille': 'max', 'ecran': 'xhigh'}   # le reste : medium (generer-image-api.sh, maquette-par-reference)
ZONE_MAX = 400                  # px CSS : une zone plus petite ne part jamais en max (même avec un essai raté)
PIXELS_MIN, BORD_MAX = 655_360, 3840   # OpenAI : pixels d'une image au moins, côté au plus (decor-en-calques/commun.py, PIXELS_API)
MARGE = 1.10                    # tolérance des tailles d'OpenAI (multiples de 16, rapport imposé)
# Nano Banana 3 : une classe est un nombre de pixels de la planche entière (« 3K » refusé en 400, animer-en-gif). Mesurés en 3:4 :
# 2K = 1752 × 2336, 4K = 3504 × 4672 (planches de kumo et d'ACME) ; 1K et 8K d'après le rapport ×4 par classe (Google : ~1, 4,
# 16 Mpx), à mesurer au premier appel. Une image d'un GIF reçoit la planche divisée par le nombre d'images.
IMAGES_GIF = 8                  # images par GIF, 400 ms chacune (Voky, 2026-12-11 ; 24 de 250 ms avant)
CLASSES = {'1K': 1_022_000, '2K': 4_093_000, '4K': 16_370_000, '8K': 65_480_000}


def _taille(v):
    l, h = (int(x) for x in v.lower().split('x')); return l, h


def _essai_verifie(journal, outil, genre, destination, effort):
    """Le journal porte-t-il un appel conforme de ce lot (même outil, genre, zone) à cet effort ?"""
    try: lignes = pathlib.Path(journal).read_text(encoding='utf-8').splitlines()
    except OSError: return False
    for l in lignes:
        try: d = json.loads(l)
        except ValueError: continue
        if d.get('conforme') and d.get('outil') == outil and d.get('genre') == genre and d.get('destination') == list(destination) \
                and d.get('effort') == effort:
            return True
    return False


def juger(outil, genre, destination, effort=None, taille=None, classe=None, grille=(1, 1), essai=None, prompt=None, ordre=None, journal=None):
    """{'conforme', 'refus': [...], 'avis': [...]} pour un appel ; aucune lecture hors de `essai` et `prompt`. `ordre` : un ordre daté
    de Voky pour CET objet (« effort max pour la page Recrutez, 2026-11-20 »), qui seul lève la règle d'effort, inscrit au journal."""
    refus, avis = [], []
    if genre not in OUTIL:
        return {'conforme': False, 'refus': [f'genre inconnu « {genre} » ; genres : {", ".join(OUTIL)}'], 'avis': []}
    if OUTIL[genre] != outil:
        refus.append(f'le genre {genre} passe par {NOM_OUTIL[OUTIL[genre]]}, pas par {NOM_OUTIL[outil]} (Voky, 2026-12-10)')
    if min(destination) <= 0:
        return {'conforme': False, 'refus': [f'zone {destination[0]} × {destination[1]} px impossible'], 'avis': []}
    if genre in ('page', 'ecran', 'feuille') and (min(destination) < PAGE_MIN[0] or destination[0] * destination[1] < PAGE_MIN[1]):
        refus.append(f'{genre} affiché sur {destination[0]} × {destination[1]} px : une page, un écran ou une feuille fait au moins '
                     f'{PAGE_MIN[0]} px de petit côté et {PAGE_MIN[1]:,} px² ; plus petit, c\'est un élément'.replace(',', ' '))
    if genre == 'gif' and grille[0] * grille[1] != IMAGES_GIF and not ordre:
        refus.append(f'GIF de {grille[0] * grille[1]} images : {IMAGES_GIF} par GIF (Voky, 2026-12-11 : « désormais, on va travailler en 8 '
                     f'frames »), grille 2x4 ou 4x2')
    if grille[0] * grille[1] > GRILLE_MAX or min(grille) < 1:
        refus.append(f'grille {grille[0]} × {grille[1]} : {GRILLE_MAX} images au plus')
    bl, bh = destination[0] * DENSITE, destination[1] * DENSITE                 # besoin, px réels par côté (× 2 par côté), par image
    if genre == 'feuille':                                                       # Voky la regarde entière : le plafond de l'outil
        bl, bh = BORD_MAX, BORD_MAX
    if outil == 'openai' and taille:
        permis = max(bl * bh, PIXELS_MIN) * MARGE
        if taille[0] * taille[1] > permis and max(taille) > min(max(bl, bh), BORD_MAX) + 16:
            refus.append(f'{taille[0]} × {taille[1]} = {taille[0] * taille[1]:,} pixels pour une zone de {destination[0]} × '
                         f'{destination[1]} px (× {DENSITE} : {bl} × {bh}) : {int(permis):,} pixels au plus'.replace(',', ' '))
        if max(bl, bh) > BORD_MAX:
            avis.append(f'la zone demande {max(bl, bh)} px de côté : OpenAI plafonne à {BORD_MAX} ; image au plafond')
    if outil == 'nb3' and not classe:
        refus.append('classe exigée (1K, 2K, 4K, 8K)')
    if outil == 'openai' and not taille:
        refus.append('taille exigée (LxH)')
    if outil == 'nb3' and classe:
        if classe not in CLASSES:
            refus.append(f'classe « {classe} » inconnue ; classes : {", ".join(CLASSES)}')
        elif genre == 'photo':   # Voky, 2026-12-18 : « tu fais une grande image » ; la classe la plus haute, pas la plus proche
            if classe != max(CLASSES, key=CLASSES.get):
                refus.append(f'photo : classe {max(CLASSES, key=CLASSES.get)} (la plus haute), pas {classe} (Voky, 2026-12-18)')
        else:
            import math
            n = grille[0] * grille[1]; zl, zh = destination; besoin = zl * zh   # pixels voulus pour une image : la zone, sans × 2 (Voky, 2026-12-12)
            par_image = {c: px / n for c, px in CLASSES.items()}
            # la classe dont une image est la plus proche du besoin (Voky, 2026-12-11 : « faut que tu prennes la valeur qui est la plus
            # proche »), écart compté en côté (racine du rapport des pixels)
            juste = min(CLASSES, key=lambda c: abs(math.log(par_image[c] / besoin)))
            detail = ', '.join(f'{c} : {round(math.sqrt(par_image[c] * zl / zh))} × {round(math.sqrt(par_image[c] * zh / zl))}'
                               for c in CLASSES)
            if CLASSES[classe] > CLASSES[juste]:
                refus.append(f'classe {classe} : une image du GIF ({n} images) serait plus loin de la zone ({zl} × {zh}) que {juste} ; '
                             f'la plus proche est {juste} (par image : {detail})')
            elif classe != juste:
                avis.append(f'classe {classe} plus petite que la plus proche, {juste} (par image : {detail})')
    if outil == 'openai' and effort:
        if effort not in CRANS:
            refus.append(f'effort « {effort} » refusé ; crans : {", ".join(CRANS)} (« on ne fait plus jamais d\'effort bas », 2026-12-09)')
        elif ordre and not (re.search(r'\d{4}-\d{2}-\d{2}', ordre) and len(ordre.strip()) >= 20):
            refus.append(f'ordre « {ordre} » sans citation datée (AAAA-MM-JJ) : un ordre de Voky se cite, mots et date')
        elif ordre:
            avis.append(f'règle d\'effort levée par un ordre de Voky : {ordre}')
        else:
            base = EFFORT.get(genre, 'medium')
            if effort == 'max' and max(destination) < ZONE_MAX and genre not in EFFORT:
                refus.append(f'effort max pour une zone de {max(destination)} px (moins de {ZONE_MAX}) : jamais ; medium rend la même '
                             f'finition, 4,7 fois moins cher (essai du 2026-12-11)')
            elif CRANS.index(effort) > CRANS.index(base):
                attendu = CRANS[CRANS.index(effort) - 1]
                if not essai:
                    refus.append(f'effort {effort} au-dessus de {base} (genre {genre}) sans essai raté : --essai-rate <dossier de '
                                 f"l'essai en {attendu}>")
                else:
                    try: job = json.loads((pathlib.Path(essai) / 'job.json').read_text())
                    except (OSError, ValueError): job = None
                    rejet = pathlib.Path(essai) / 'rejet.txt'
                    if job is None:
                        refus.append(f'essai raté illisible : {essai}/job.json')
                    else:
                        q = (job.get('options') or {}).get('quality')
                        if q != attendu:
                            refus.append(f"l'essai raté est en {q} : il faut le cran juste en dessous de {effort}, {attendu}")
                        if job.get('status') != 'done' or not any(pathlib.Path(essai).glob('*.png')):
                            refus.append(f"l'essai n'a pas abouti (statut {job.get('status')}, image absente) : un essai raté est une image regardée")
                        if journal is not None and not _essai_verifie(journal, outil, genre, destination, attendu):
                            refus.append(f'aucun appel conforme en {attendu} pour ce lot ({genre}, zone {destination[0]} × {destination[1]}) '
                                         f'au journal : un essai raté passe d\'abord par le vérificateur')
                    if not rejet.exists() or not rejet.read_text().strip():
                        refus.append(f"l'essai raté n'a pas de {rejet.name} : le défaut vu à la taille d'affichage, en une phrase")
                    # un essai vaut pour tout son lot (même genre, même zone) : CAS-EFFORT, 1 ou 2 places essayées, puis le lot
    return {'conforme': not refus, 'refus': refus, 'avis': avis}


def journal_par_defaut():
    reg = os.environ.get('MAQUETTE_REGISTRE') or str(pathlib.Path.home() / '.local/state/maquette-par-reference' /
                                                         pathlib.Path(os.getcwd()).name)
    return pathlib.Path(reg) / 'verifications.jsonl'


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--outil', required=True, choices=('openai', 'nb3')); ap.add_argument('--genre', required=True)
    ap.add_argument('--destination', required=True, type=_taille); ap.add_argument('--effort')
    ap.add_argument('--taille', type=_taille); ap.add_argument('--classe'); ap.add_argument('--grille', type=_taille, default=(1, 1))
    ap.add_argument('--prompt'); ap.add_argument('--essai-rate'); ap.add_argument('--journal'); ap.add_argument('--ordre')
    a = ap.parse_args(argv)
    j = pathlib.Path(a.journal) if a.journal else journal_par_defaut(); j.parent.mkdir(parents=True, exist_ok=True)
    r = juger(a.outil, a.genre, a.destination, a.effort, a.taille, a.classe, a.grille, a.essai_rate, a.prompt, a.ordre, j)
    ligne = dict(date=datetime.datetime.now().isoformat(timespec='seconds'), outil=a.outil, genre=a.genre, destination=list(a.destination),
                 effort=a.effort, taille=list(a.taille) if a.taille else None, classe=a.classe, grille=list(a.grille), prompt=a.prompt,
                 essai_rate=a.essai_rate, ordre=a.ordre, **r)
    import fcntl
    with open(j, 'a', encoding='utf-8') as f:                 # appels lancés ensemble : une ligne entière chacun
        fcntl.flock(f, fcntl.LOCK_EX); f.write(json.dumps(ligne, ensure_ascii=False) + '\n'); fcntl.flock(f, fcntl.LOCK_UN)
    for m in r['avis']: print(f'vérificateur : avis : {m}', file=sys.stderr)
    if not r['conforme']:
        for m in r['refus']: print(f'vérificateur : refus : {m}', file=sys.stderr)
        return 3
    print(f'vérificateur : conforme ({NOM_OUTIL[a.outil]}, {a.genre}, zone {a.destination[0]} × {a.destination[1]})', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
