# Tests de fusionne.py : uv run -q --with pytest python -m pytest -p no:cacheprovider -q (depuis ce dossier)
import subprocess, sys
from pathlib import Path

ICI = Path(__file__).parent
PROFILS = """# Profils

## Écran 2

### QA Engineer

- Étiquette : QA Engineer

## Pages de profil

- Titre 1 : Quand faire appel à ce profil

### QA Engineer

- Phrase : Ancienne phrase.
- TJM : 480 € TTC par jour
- Signe 1 : Ancien signe.
- Schéma, Ce que nous prenons en charge : trois cases · case 1 : Prise en charge 1 · scène : le fantôme vérifie une liste.
- Schéma, Le cadre : une case · case 1 : TJM, Cadre · scène : le fantôme tient un calendrier.

### Autre profil

- Phrase : Autre.

## Écran 2
"""
REDIGE = """## FR
- Phrase : Nouvelle phrase.
- Signe 1 : Nouveau signe.
## EN
- Phrase : New sentence.
- Signe 1 : New sign.
## Choix et doutes
Rien.
"""


def lance(*args):
    return subprocess.run([sys.executable, str(ICI / 'fusionne.py'), *map(str, args)], capture_output=True, text=True)


def fichiers(tmp_path):
    fr, en, red = tmp_path / 'profils.md', tmp_path / 'profils.en.md', tmp_path / 'redige.md'
    fr.write_text(PROFILS); en.write_text(PROFILS.replace('€ TTC par jour', 'per day').replace('Schéma', 'X').split('- X')[0] + '\n### Autre profil\n\n- Phrase : Other.\n\n## Écran 2\n')
    red.write_text(REDIGE)
    return fr, en, red


def test_refusion_garde_les_schemas(tmp_path):
    """Refusionner les textes d'un profil remplace ses textes et garde ses lignes « - Schéma, … » à l'identique (conception de
    l'écran 2 du 2026-12-01 : les schémas vivent dans profils.md, sous « ### <profil> »)."""
    fr, en, red = fichiers(tmp_path)
    r = lance(red, fr, en, 'QA Engineer')
    assert r.returncode == 0, r.stderr
    s = fr.read_text()
    assert '- Phrase : Nouvelle phrase.' in s and 'Ancien signe' not in s and '- TJM : 480 € TTC par jour' in s
    for l in PROFILS.split('\n'):
        if l.startswith('- Schéma, '):
            assert s.count(l) == 1, l
    assert s.index('## Pages de profil') < s.index('Nouveau signe') < s.index('- Schéma, Ce que nous') < s.index('### Autre profil')


def test_ranger_les_schemas(tmp_path):
    """--schemas range les lignes « - Schéma, … » d'un rendu de schématiseur sous « ### <profil> » de profils.md seul : celles
    d'avant sont remplacées, les textes gardés, l'anglais intact (il pose ses textes sur la même image)."""
    fr, en, _ = fichiers(tmp_path)
    avant_en = en.read_text()
    rendu = tmp_path / 'qa-engineer-schemas.md'
    rendu.write_text('## Schémas\n- Schéma, Quand faire appel à ce profil : deux cases · case 1 : Signe 1 · scène : neuve.\n'
                     '- Schéma, Le cadre : une case · case 1 : TJM · scène : neuve.\n## Choix et doutes\nRien.\n')
    r = lance('--schemas', rendu, fr, 'QA Engineer')
    assert r.returncode == 0, r.stderr
    s = fr.read_text()
    assert 'scène : neuve.' in s and 'le fantôme tient un calendrier' not in s and 'Ce que nous prenons en charge : trois' not in s
    assert '- Phrase : Ancienne phrase.' in s and s.count('- Schéma, ') == 2 and en.read_text() == avant_en
    assert s.index('- Schéma, Quand faire') > s.index('## Pages de profil') and s.index('- Schéma, Le cadre') < s.index('### Autre profil')
