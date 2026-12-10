"""Assemble le relevé vérifié d'un profil : la vérification, qui fait foi, puis le rapport, qui garde les preuves.

Usage : python3 assemble.py <dossier du profil> <slug> "<nom du profil>" <dépôt> [AAAA-MM-JJ] [ID de la demande]
Lit <dossier>/verification.md et <dossier>/rapport.md ; écrit <dépôt>/releve-marche-page-profil-<slug>.md, daté
« Consulté le » comme le corpus de la racine d'ACME. Les textes bruts des pages restent dans le dossier de travail."""
import datetime
import re
import sys
from pathlib import Path


def corps(texte):
    """Sans son titre ni sa date, les titres descendus d'un rang."""
    lignes = [l for l in texte.split("\n") if not l.startswith(("# ", "revu le", "Consulté le"))]
    return "\n".join(("#" + l) if l.startswith("#") else l for l in lignes).strip("\n")


def main(argv):
    if len(argv) < 4:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    dossier, slug, nom, depot = Path(argv[0]), argv[1], argv[2], Path(argv[3])
    reste = argv[4:]
    jour = reste.pop(0) if reste and re.fullmatch(r"\d{4}-\d{2}-\d{2}", reste[0]) else datetime.date.today().isoformat()
    demande = f"`{reste.pop(0)}`. " if reste and re.fullmatch(r"PROMPT-\d{8}-\d{3}", reste[0]) else ""
    if reste:
        print(f"argument inattendu : {reste[0]} (une date AAAA-MM-JJ, puis un ID PROMPT-AAAAMMJJ-NNN)", file=sys.stderr)
        return 2
    v, r = (dossier / "verification.md").read_text(), (dossier / "rapport.md").read_text()
    sortie = depot / f"releve-marche-page-profil-{slug}.md"
    sortie.write_text(f"""# Page de profil {nom} : relevé de marché vérifié

Consulté le {jour}

{demande}Un premier agent a lu les pages du marché en texte brut et proposé des éléments ; un second agent, neuf, a relu ses sources
et gardé l'utile, enlevé le reste (Voky : « Si c'est pas trop important, on enlève. Si c'est vraiment utile, on garde. »). La
liste finale de la vérification fait foi ; le rapport garde les preuves. Les textes bruts des pages sont restés dans le dossier
de travail de la session, hors du dépôt.

## Vérification

{corps(v)}

## Rapport de recherche

{corps(r)}
""")
    print(sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
