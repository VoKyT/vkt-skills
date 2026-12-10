"""Range les textes d'un rédacteur sous « ### <nom> » de « ## Pages de profil », en français et en anglais.

Usage : python3 fusionne.py <fichier rédigé> <profils.md> <profils.en.md> "<nom du profil>"
        python3 fusionne.py --schemas <rendu du schématiseur> <profils.md> "<nom du profil>"
Le fichier rédigé porte « ## FR », « ## EN » et « ## Choix et doutes » ; ses lignes « - Clé : valeur » et ses commentaires
« <!-- … --> » remplacent le corps de la sous-section, la ligne « - TJM : … » gardée juste sous la phrase et les lignes
« - Schéma, … » (avec leur commentaire de ligne) gardées à la fin. Un profil neuf reçoit sa sous-section à la fin de
« ## Pages de profil ». L'harmonie (voix, orthographe, renvois) se fait ensuite à la main.
--schemas : les lignes « - Schéma, <section> : … » du bloc « ## Schémas » du rendu remplacent celles du profil, dans profils.md
seul (l'anglais pose ses textes sur la même image), à la fin de sa sous-section ; ses textes ne bougent pas."""
import re
import sys
from pathlib import Path


def bloc(texte, langue):
    m = re.search(r"^## " + langue + r"\s*\n(.*?)(?=^## |\Z)", texte, flags=re.S | re.M)
    if not m:
        raise SystemExit(f"pas de « ## {langue} » dans le fichier rédigé")
    ouverts = [l for l in m.group(1).split("\n") if "<!--" in l and "-->" not in l.split("<!--")[-1]]
    if ouverts:
        raise SystemExit(f"« ## {langue} » : un commentaire s'étend sur plusieurs lignes ; l'écrire sur la ligne de sa clé : {ouverts[0][:60]}")
    lignes = [l.rstrip() for l in m.group(1).split("\n") if l.startswith(("- ", "<!--"))]
    if not lignes or not lignes[0].startswith("- Phrase : "):
        raise SystemExit(f"« ## {langue} » doit commencer par « - Phrase : »")
    return lignes


def ranger(fichier, nom, lignes):
    src = fichier.read_text()
    debut = src.index("## Pages de profil")
    fin_section = re.search(r"^## (?!Pages de profil)", src[debut + 3:], flags=re.M)
    fin_section = debut + 3 + fin_section.start() if fin_section else len(src)
    section = src[debut:fin_section]
    m = re.search(r"^### " + re.escape(nom) + r"\n(.*?)(?=^### |\Z)", section, flags=re.S | re.M)
    tjm = re.search(r"^- TJM : .+$", m.group(1), flags=re.M) if m else None
    schemas = re.findall(r"^- Schéma, .+$", m.group(1), flags=re.M) if m else []
    corps = "\n" + "\n".join([lignes[0]] + ([tjm[0]] if tjm else []) + lignes[1:] + schemas) + "\n\n"
    if m:
        section = section[:m.start(1)] + corps + section[m.end(1):]
    else:
        section = section.rstrip("\n") + f"\n\n### {nom}\n" + corps
    fichier.write_text(src[:debut] + section + src[fin_section:])
    return "remplacée" if m else "ajoutée"


def ranger_schemas(fichier, nom, lignes):
    src = fichier.read_text()
    debut = src.index("## Pages de profil")   # le même « ### <nom> » existe plus haut, sous « ## Écran 2 » (panneaux de Recrutez)
    m = re.compile(r"^### " + re.escape(nom) + r"\n(.*?)(?=^### |^## |\Z)", flags=re.S | re.M).search(src, debut)
    if not m:
        raise SystemExit(f"pas de « ### {nom} » sous « ## Pages de profil » de {fichier.name} : fusionner ses textes d'abord")
    gardees = [l for l in m.group(1).rstrip("\n").split("\n") if not l.startswith("- Schéma, ")]
    corps = "\n".join(gardees).rstrip("\n") + "\n" + "\n".join(lignes) + "\n\n"
    fichier.write_text(src[:m.start(1)] + corps + src[m.end(1):])


def main(argv):
    if len(argv) == 4 and argv[0] == "--schemas":
        rendu, fr, nom = Path(argv[1]).read_text(), Path(argv[2]), argv[3]
        b = re.search(r"^## Schémas\s*\n(.*?)(?=^## |\Z)", rendu, flags=re.S | re.M)
        lignes = [l.rstrip() for l in (b.group(1) if b else "").split("\n") if l.startswith("- Schéma, ")]
        if not lignes:
            raise SystemExit("pas de ligne « - Schéma, … » sous « ## Schémas » dans le rendu")
        ranger_schemas(fr, nom, lignes)
        print(fr.name, len(lignes), "schémas rangés")
        return 0
    if len(argv) != 4:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    redige, fr, en, nom = Path(argv[0]).read_text(), Path(argv[1]), Path(argv[2]), argv[3]
    for langue, fichier in (("FR", fr), ("EN", en)):
        print(fichier.name, ranger(fichier, nom, bloc(redige, langue)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
