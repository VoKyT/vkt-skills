#!/usr/bin/env python3
"""Les N mots les plus associés à un terme dans JeuxDeMots (LIRMM), du plus immédiat au moins immédiat.

Usage : mots.py <terme> [--n 50] [--json <relations.json déjà téléchargé>]
Sortie : une ligne par mot, « rang<TAB>poids<TAB>mot ». Le poids d'une association dit à quelle vitesse les joueurs y pensent.
Retirés : les nœuds techniques (« _COM », « _SW ») et les définitions (plus de quatre mots : « objet avec les jours et mois de l'année »).
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request

API = "https://jdm-api.demo.lirmm.fr/v0/relations/from/{terme}?types_ids=0&limit=5000"   # type 0 : idée associée


def classer(donnees: dict, n: int) -> list[tuple[int, float, str]]:
    """Les n premiers mots par poids décroissant, sans nœud technique ni définition."""
    noms = {nd["id"]: nd["name"] for nd in donnees.get("nodes", [])}
    vus, sortie = set(), []
    for r in sorted(donnees.get("relations", []), key=lambda r: -r["w"]):
        mot = noms.get(r["node2"], "")
        if not mot or mot.startswith("_") or len(mot.split()) > 4 or mot in vus:
            continue
        vus.add(mot)
        sortie.append((len(sortie) + 1, r["w"], mot))
        if len(sortie) == n:
            break
    return sortie


def telecharger(terme: str) -> dict:
    req = urllib.request.Request(API.format(terme=urllib.parse.quote(terme)), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as rep:
        return json.load(rep)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("terme"); a.add_argument("--n", type=int, default=50); a.add_argument("--json")
    o = a.parse_args()
    donnees = json.load(open(o.json)) if o.json else telecharger(o.terme)
    lignes = classer(donnees, o.n)
    if not lignes:
        sys.exit(f"aucun mot pour « {o.terme} »")
    for rang, poids, mot in lignes:
        print(f"{rang}\t{poids:g}\t{mot}")
