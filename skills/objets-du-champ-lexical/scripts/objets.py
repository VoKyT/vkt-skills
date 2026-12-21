#!/usr/bin/env python3
"""Vérifie les objets d'une application contre ses blocs et ses fenêtres (skill objets-du-champ-lexical), avant la validation de Voky.

Usage : objets.py verifier <objets.json> <blocs.json>
Sortie : une erreur par ligne et le code 1, ou « juste : N objets » et le code 0.

Règles (Voky, 2026-12-10) : MAXIMUM objets au plus, fenêtres comprises ; un objet par bloc ; une fenêtre qui s'ouvre d'un bloc prend
l'objet de ce bloc (elle n'en a pas à elle) ; une fenêtre de l'en-tête a le sien ; le décor va jusqu'à MAXIMUM, sans obligation de remplir (« 5d ») ; un seul
porte-titre, l'objet du bloc titre (aucun sans bloc titre) ; un visage au seul objet unique au monde (clé ou mot « soleil » ou
« lune »), à aucun autre, quel que soit son rôle.
Schémas (plan PROMPT-20261210-002 de kumo, Task 2.1) :
  blocs.json  = {"application": {"titre_page", "terme" (le mot de mots.py), "histoire_en", "sujet_en", "ou_vit_en", "differences_en", "monde_en", "variantes_en",
                                  "tailles_en": {"24", "16", "13", "10"}},
                 "blocs": [{"cle", "nom", "nom_en", "titre": bool, "contenu_en", "apercu"}],
                 "fenetres": [{"cle", "nom", "ouvre_depuis": "<clé de bloc>" | "entete"}]}
  objets.json = {"objets": [{"cle", "mot", "rang", "role": "bloc" | "fenetre" | "decor", "pour": "<clé de bloc ou de fenêtre>" (sauf
                 décor), "porte_titre": bool, "titre_sur_en" (porte-titre seulement : où
                 le titre se pose, « the cardboard header »), "en"}]}
Un champ « maximum » d'objets.json est ignoré : le maximum est la constante MAXIMUM. Exemple : essais/.
"""
import json
import re
import sys
from collections import Counter

MAXIMUM = 10                                       # « il faut toujours rester à une limite de 10 » (Voky, 2026-12-10, « 57a »)
ROLES = ('bloc', 'fenetre', 'decor')
ENTETE = 'entete'                                  # `ouvre_depuis` d'une fenêtre ouverte depuis l'en-tête
VISAGE = re.compile(r'\b(faces?|eyes?|smil\w*|mouth)\b', re.I)   # un visage dit dans la description anglaise
UNIQUES = {'soleil', 'lune'}                       # uniques au monde : eux seuls portent un visage (clé ou mot)


def verifier(objets: dict, structure: dict) -> list[str]:
    """Les erreurs, une phrase chacune ; [] si les objets sont justes."""
    e = []
    obj = objets.get('objets', [])
    blocs = structure.get('blocs', []); fenetres = structure.get('fenetres', [])
    cles_blocs = {b['cle'] for b in blocs}; cles_fenetres = {f['cle'] for f in fenetres}

    for cle, n in Counter([o['cle'] for o in obj] + [b['cle'] for b in blocs] + [f['cle'] for f in fenetres]).items():
        if n > 1: e.append(f'clé « {cle} » employée deux fois ou plus ({n}), une seule permise')
    if len(obj) > MAXIMUM: e.append(f'{len(obj)} objets, {MAXIMUM} au plus')

    for o in obj:
        if o.get('role') not in ROLES:
            e.append(f'objet « {o["cle"]} » : rôle « {o.get("role")} » inconnu (bloc, fenetre ou decor)')
        elif o['role'] == 'bloc' and o.get('pour') not in cles_blocs:
            e.append(f'objet « {o["cle"]} » : pour « {o.get("pour")} », qui n\'est pas un bloc')
        elif o['role'] == 'fenetre' and o.get('pour') not in cles_fenetres:
            e.append(f'objet « {o["cle"]} » : pour « {o.get("pour")} », qui n\'est pas une fenêtre')

    for o in obj:
        visage = VISAGE.search(o.get('en', ''))
        if visage and not UNIQUES & {o.get('cle'), o.get('mot')}:
            e.append(f'objet « {o["cle"]} » : visage sur un objet qui n\'est pas unique au monde (« {visage.group(0)} »)')

    def compte(role, cle):
        return sum(1 for o in obj if o.get('role') == role and o.get('pour') == cle)

    for b in blocs:
        n = compte('bloc', b['cle'])
        if n != 1: e.append(f'bloc « {b["cle"]} » : ' + ('aucun objet' if n == 0 else f'{n} objets') + ', un attendu')
    entete = 0
    for f in fenetres:
        n = compte('fenetre', f['cle']); depuis = f.get('ouvre_depuis')
        if depuis == ENTETE:
            entete += 1
            if n != 1: e.append(f'fenêtre « {f["cle"]} » (en-tête) : ' + ('aucun objet' if n == 0 else f'{n} objets') + ', un attendu')
        elif depuis not in cles_blocs:
            e.append(f'fenêtre « {f["cle"]} » : s\'ouvre depuis « {depuis} », ni un bloc ni l\'en-tête')
        elif n:
            e.append(f'fenêtre « {f["cle"]} » : hérite de l\'objet du bloc « {depuis} », pas d\'objet à elle')

    requis = len(blocs) + entete
    if requis > MAXIMUM:
        e.append(f'{requis} blocs et fenêtres, {MAXIMUM} au plus')

    titres = [b['cle'] for b in blocs if b.get('titre')]
    porteurs = [o for o in obj if o.get('porte_titre')]
    if len(titres) > 1: e.append(f'{len(titres)} blocs titre ({", ".join(titres)}), un au plus')
    if len(porteurs) > 1:
        e.append(f'{len(porteurs)} porte-titre ({", ".join(o["cle"] for o in porteurs)}), un seul')
    for o in porteurs:
        if not o.get('titre_sur_en'):
            e.append(f'porte-titre « {o["cle"]} » : titre_sur_en manque (où le titre se pose sur lui, « the cardboard header »)')
        if o.get('role') != 'bloc' or o.get('pour') not in titres:
            e.append(f'porte-titre « {o["cle"]} » : il doit être l\'objet du bloc titre' if titres
                     else f'porte-titre « {o["cle"]} » : aucun bloc titre, aucun porte-titre')
    if len(titres) == 1 and not any(o.get('role') == 'bloc' and o.get('pour') == titres[0] for o in porteurs):
        e.append(f'porte-titre : l\'objet du bloc titre « {titres[0]} » doit le porter')
    return e


def main(argv):
    if len(argv) != 3 or argv[0] != 'verifier': sys.exit(__doc__)
    lire = lambda p: json.loads(open(p, encoding='utf-8').read())
    objets, structure = lire(argv[1]), lire(argv[2])
    erreurs = verifier(objets, structure)
    print('\n'.join(erreurs) if erreurs else f'juste : {len(objets.get("objets", []))} objets')
    return 1 if erreurs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
