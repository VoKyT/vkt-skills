"""Vérifie la taille des objets de décor d'une page d'après leur hauteur réelle (skill respecter-les-proportions). Les
personnages-étalons (les ours, 1 m) ne se mesurent pas : leur hauteur visible moyenne dans la page donne l'échelle, et chaque objet
de décor doit montrer (ses mètres / les mètres de l'étalon) × cette hauteur, à la tolérance près (15 % par défaut).

  table    JSON du projet : {"_": "source et date", "sortes": {"ours": {"metres": 1, "etalon": true}, "fleur": {"metres": 0.5}, …}} ;
           une seule sorte marquée "etalon" ; une sorte posée absente de la table est une erreur (SorteInconnue), jamais ignorée.
  objets   JSON : [{"nom": …, "sorte": …, "image": <png, relatif au fichier des objets>, "largeur": <px CSS posés>}, …]
  hauteur  visible : la boîte des pixels d'alpha ≥ ALPHA, mise à l'échelle de la largeur posée (les marges transparentes ne comptent pas).

Usage (uv run -q --with Pillow --with numpy python proportions.py …) :
  proportions.py --table <proportions.json> --objets <objets.json> [--tolerance 0.15]   tableau ; code 0 si tout tient, 1 sinon, 2 si la table ou la page est fausse
  proportions.py --cible <sorte> --table <proportions.json> --etalon-px <px>            hauteur visible cible, en px
"""
import json, pathlib, sys

import numpy as np
from PIL import Image

ALPHA = 8          # alpha sous lequel un pixel est vide (voile de Codex et de l'API : nettoyer-alpha.py) ; semer.py le reprend d'ici
TOLERANCE = 0.15   # écart relatif permis à la hauteur cible


class SorteInconnue(KeyError):
    """Une sorte posée dans la page n'a pas de hauteur réelle dans la table du projet."""
    def __str__(self): return f'sorte absente de la table des proportions : {self.args[0]!r} (ajouter ses mètres à la table)'


def hauteur_visible(image, largeur_posee):
    """Hauteur, en px de la page, de la boîte des pixels d'alpha ≥ ALPHA de `image` (PIL ou chemin) posée à `largeur_posee` px."""
    im = image if isinstance(image, Image.Image) else Image.open(image)
    lignes = np.nonzero((np.asarray(im.convert('RGBA'))[..., 3] >= ALPHA).any(axis=1))[0]
    if not lignes.size: return 0.0
    return float(lignes[-1] - lignes[0] + 1) * largeur_posee / im.width


def _etalon(table):
    """Nom de la sorte étalon : exactement une sorte marquée "etalon"."""
    e = [s for s, v in table['sortes'].items() if v.get('etalon')]
    if len(e) != 1: raise ValueError(f'la table des proportions doit marquer un seul étalon ("etalon": true), elle en a {len(e)}')
    return e[0]


def _metres(sorte, table):
    if sorte not in table['sortes']: raise SorteInconnue(sorte)
    return float(table['sortes'][sorte]['metres'])


def hauteur_cible(sorte, table, hauteur_etalon_px):
    """Hauteur visible attendue, en px, d'un objet de `sorte` quand l'étalon montre `hauteur_etalon_px` px."""
    return _metres(sorte, table) / _metres(_etalon(table), table) * hauteur_etalon_px


def verifier(objets, table, tolerance=TOLERANCE):
    """Pour chaque objet de décor (pas l'étalon), dans l'ordre : nom, sorte, hauteur, cible, ecart (relatif, signé) et ok."""
    etalon = _etalon(table)
    for o in objets: _metres(o['sorte'], table)                       # toute sorte inconnue arrête tout, avant la moindre mesure
    etalons = [hauteur_visible(o['image'], o['largeur']) for o in objets if o['sorte'] == etalon]
    if not etalons: raise ValueError(f'aucun objet étalon ({etalon!r}) dans la page : pas d\'échelle')
    h_etalon = sum(etalons) / len(etalons); sortie = []
    for o in objets:
        if o['sorte'] == etalon: continue
        h = hauteur_visible(o['image'], o['largeur']); c = hauteur_cible(o['sorte'], table, h_etalon); e = h / c - 1
        sortie.append({'nom': o['nom'], 'sorte': o['sorte'], 'hauteur': h, 'cible': c, 'ecart': e, 'ok': abs(e) <= tolerance})
    return sortie


def _option(args, nom, defaut=None):
    return args[args.index(nom) + 1] if nom in args else defaut


def main(argv):
    args = list(argv); table_p = _option(args, '--table')
    if not table_p or not ({'--objets', '--cible'} & set(args)): sys.exit(__doc__)
    table = json.loads(pathlib.Path(table_p).read_text())
    if '--cible' in args:
        print(f"{hauteur_cible(_option(args, '--cible'), table, float(_option(args, '--etalon-px'))):.1f}"); return 0
    # registre des pics de mémoire (creneau/inscrire.py) : charge des images, réserve sa mémoire, se mesure
    sys.path.append(str(pathlib.Path(__file__).resolve().parents[3])); from creneau.inscrire import inscrire; inscrire((0, 1))
    objets_p = pathlib.Path(_option(args, '--objets')); objets = json.loads(objets_p.read_text())
    for o in objets: o['image'] = objets_p.parent / o['image']
    tolerance = float(_option(args, '--tolerance', TOLERANCE))
    try: lignes = verifier(objets, table, tolerance)
    except (SorteInconnue, ValueError) as e: print(f'proportions : {e}', file=sys.stderr); return 2
    print(f"{'objet':<24}{'sorte':<12}{'visible':>9}{'cible':>9}{'écart':>9}")
    for l in lignes:
        print(f"{l['nom']:<24}{l['sorte']:<12}{l['hauteur']:>9.1f}{l['cible']:>9.1f}{l['ecart'] * 100:>+8.1f}%  "
              f"{'ok' if l['ok'] else 'HORS TOLÉRANCE'}")
    hors = sum(not l['ok'] for l in lignes)
    print(f'{len(lignes) - hors}/{len(lignes)} objets dans la tolérance de {tolerance * 100:.0f} %')
    return 1 if hors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
