"""Tests de generer-image-api.sh (relance sur un refus 429) :
uv run -q --with pytest python -m pytest -p no:cacheprovider ~/.claude/skills/maquette-par-reference/scripts

route_media.py est remplacé par un faux (FORGE_ROUTE_MEDIA_FAKE, sa couture de test) : la commande est vérifiée par le vrai,
puis remise au faux, qui joue un scénario (une réponse par appel) et compte ses appels. Aucun appel réseau."""
import os, pathlib, subprocess

SCRIPT = pathlib.Path(__file__).with_name('generer-image-api.sh')
FAUX = '''
import json, os, pathlib, sys
a = sys.argv; sortie = pathlib.Path(a[a.index('--out-dir') + 1])
compte = pathlib.Path(os.environ['FAUX_COMPTE']); n = int(compte.read_text()) if compte.exists() else 0
compte.write_text(str(n + 1))
if os.environ.get('FAUX_ARGS'): pathlib.Path(os.environ['FAUX_ARGS']).write_text(json.dumps(a))
scenario = os.environ['FAUX_SCENARIO'].split(',')
r = scenario[min(n, len(scenario) - 1)]
if r == 'ok':
    sortie.mkdir(parents=True); (sortie / 'generated.png').write_bytes(b'PNG')
    if os.environ.get('FAUX_VOILE'):                    # image transparente voilée, comme l'API la rend (2026-12-08)
        from PIL import Image
        im = Image.new('RGBA', (64, 64), (0, 0, 0, 10)); im.paste((200, 100, 50, 250), (16, 16, 48, 48)); im.save(sortie / 'generated.png')
    print(json.dumps({'status': 'ok', 'route': 'api:openai', 'artifact': str(sortie / 'generated.png')})); sys.exit(0)
sortie.mkdir(parents=True); (sortie / 'job.json').write_text(json.dumps({'status': 'failed'}))
print(f'error: api:openai: {r}: API HTTP 429 refus simule', file=sys.stderr); sys.exit(1)
'''


def _lance(tmp_path, scenario, *options, **env_plus):
    faux = tmp_path / 'faux_route_media.py'; faux.write_text(FAUX)
    cle = tmp_path / '.env'; cle.write_text('OPENAI_API_KEY=sk-test\n')
    prompt = tmp_path / 'prompt.txt'; prompt.write_text('un fantome\n')
    env = dict(os.environ, FORGE_ROUTE_MEDIA_FAKE=str(faux), FAUX_COMPTE=str(tmp_path / 'compte'), FAUX_SCENARIO=scenario,
               MAQUETTE_CLE_ENV=str(cle), MAQUETTE_REGISTRE=str(tmp_path / 'registre'), MAQUETTE_ATTENTE_429='0', **env_plus)
    sortie = tmp_path / 'gen' / 'essai'; options = list(options)
    if not any(o.startswith('--genre=') or o in ('--page', '--feuille', '--ecran') for o in options): options.append('--genre=element')
    page = any(o in ('--page', '--feuille', '--ecran') for o in options)
    if not any(o.startswith('--destination=') for o in options): options.append('--destination=1920x1080' if page else '--destination=1000x700')
    if '--sans-verification' in options: options = [o for o in options if not o.startswith(('--genre=', '--destination=', '--sans'))]
    p = subprocess.run(['bash', str(SCRIPT), str(prompt), str(sortie), '1024x1024', *options], env=env, capture_output=True, text=True, timeout=300)
    appels = int((tmp_path / 'compte').read_text()) if (tmp_path / 'compte').exists() else 0
    return p, appels, sortie


def test_relance_sur_rate_limit(tmp_path):
    """Deux refus de cadence, puis l'image : code 0, trois appels, aucun dossier refusé qui reste, une seule ligne JSON."""
    p, appels, sortie = _lance(tmp_path, 'rate_limit,rate_limit,ok')
    assert p.returncode == 0, p.stderr
    assert appels == 3 and (sortie / 'generated.png').exists()
    assert not list(sortie.parent.glob('essai.429-*'))
    assert len(p.stdout.strip().splitlines()) == 1 and '"status": "ok"' in p.stdout
    assert 'relance 1/6' in p.stderr and 'relance 2/6' in p.stderr


def test_quota_ne_relance_pas(tmp_path):
    """Un refus de quota ne passera pas en attendant : code 1 après un seul appel."""
    p, appels, _ = _lance(tmp_path, 'quota')
    assert p.returncode == 1 and appels == 1


def test_s_arrete_apres_les_relances(tmp_path):
    """Des refus de cadence sans fin : MAQUETTE_RELANCES_429 relances au plus, puis code 1."""
    p, appels, _ = _lance(tmp_path, 'rate_limit', MAQUETTE_RELANCES_429='2')
    assert p.returncode == 1 and appels == 3


def test_relance_une_fois_un_envoi_sans_reponse(tmp_path):
    """Un envoi resté sans réponse (submit_unknown : route_media.py ne transmet pas --submit-timeout, plafonné à 300 s) se relance
    une fois : code 0 après deux appels ; deux de suite : code 1 après deux appels."""
    (tmp_path / 'a').mkdir(); (tmp_path / 'b').mkdir()
    p, appels, _ = _lance(tmp_path / 'a', 'submit_unknown,ok')
    assert p.returncode == 0 and appels == 2, p.stderr
    p, appels, _ = _lance(tmp_path / 'b', 'submit_unknown')
    assert p.returncode == 1 and appels == 2


def _args(tmp_path, *options):
    import json
    p, _, _ = _lance(tmp_path, 'ok', *options, FAUX_ARGS=str(tmp_path / 'args.json'))
    assert p.returncode == 0, p.stderr
    args = json.loads((tmp_path / 'args.json').read_text())
    assert not any(a.startswith('--') and a in options for a in args), args
    return args


def test_effort_medium_complexite_basse_par_defaut(tmp_path):
    """Toute image part en effort medium, complexité basse (Voky, 2026-12-09 : « désormais, on sera en effort médium […] et
    complexité basse »)."""
    args = _args(tmp_path)
    assert 'openai:quality=medium' in args and 'openai:complexity=low' in args, args


def test_pages_et_feuilles_gardent_leur_grand_effort(tmp_path):
    """Une page ou une feuille de miniatures (--page, --feuille) part en max, un écran seul (--ecran) en xhigh, complexité basse :
    la norme medium ne vaut que pour les éléments (Voky, 2026-12-09 : « les grandes images, elles comportent 9 éléments […] il faut
    un effort vraiment maximal »)."""
    for i, (genre, effort) in enumerate((('--page', 'max'), ('--feuille', 'max'), ('--ecran', 'xhigh'))):
        d = tmp_path / str(i); d.mkdir()
        args = _args(d, genre)
        assert f'openai:quality={effort}' in args and 'openai:complexity=low' in args, (genre, args)


def test_effort_bas_refuse(tmp_path):
    """L'effort bas n'existe plus (Voky, 2026-12-09 : « on ne fait plus jamais d'effort bas ») : --effort-bas s'arrête en code 2,
    sans appel."""
    p, appels, _ = _lance(tmp_path, 'ok', '--effort-bas')
    assert p.returncode == 2 and appels == 0 and 'effort bas' in p.stderr, p.stderr


def test_option_inconnue_refusee(tmp_path):
    """« --effort=max » partait en image de référence : effort resté medium, appel raté sur une référence vide."""
    p, appels, sortie = _lance(tmp_path, 'ok', '--effort=max')
    assert p.returncode == 2 and appels == 0 and 'option inconnue : --effort=max' in p.stderr, p.stderr
    assert not sortie.parent.exists()


def _essai_rate(d, qualite):
    import hashlib, json
    e = d / f'essai-{qualite}'; e.mkdir()
    (e / 'job.json').write_text(json.dumps({'options': {'quality': qualite}, 'status': 'done', 'promptSha256': hashlib.sha256(b'un fantome\n').hexdigest()}))
    (e / 'rejet.txt').write_text('trop flou à la taille d\'affichage\n'); (e / 'generated.png').write_bytes(b'PNG')
    j = d / 'registre' / 'verifications.jsonl'; j.parent.mkdir(exist_ok=True)
    with open(j, 'a') as f: f.write(json.dumps({'conforme': True, 'outil': 'openai', 'genre': 'element', 'destination': [1000, 700], 'effort': qualite}) + '\n')
    return e


def test_monter_l_effort_d_un_cran(tmp_path):
    """Un premier essai qui ne convient pas monte d'un cran, sans second essai au même effort : high, puis xhigh, puis max ; le
    dossier de l'essai raté au cran du dessous est exigé (verifier-appel.py, Voky « 4a », 2026-12-11)."""
    for i, (option, effort, dessous) in enumerate((('--effort-haut', 'high', 'medium'), ('--effort-extra', 'xhigh', 'high'),
                                                   ('--effort-max', 'max', 'xhigh'))):
        d = tmp_path / str(i); d.mkdir()
        args = _args(d, option, f'--essai-rate={_essai_rate(d, dessous)}')
        assert f'openai:quality={effort}' in args and 'openai:quality=medium' not in args, (option, args)


def test_monter_sans_essai_rate_refuse(tmp_path):
    """Le cas du 2026-12-11 : 28 vignettes de 187 × 140 px en max sans essai medium ; refusé en code 3, sans appel."""
    p, appels, _ = _lance(tmp_path, 'ok', '--effort-max', '--destination=187x140')
    assert p.returncode == 3 and appels == 0 and 'refus' in p.stderr, p.stderr


def test_genre_et_destination_exiges(tmp_path):
    p, appels, _ = _lance(tmp_path, 'ok', '--sans-verification')
    assert p.returncode == 2 and appels == 0 and '--destination' in p.stderr, p.stderr


def test_complexite_sur_demande(tmp_path):
    """Complexité basse par défaut ; --complexite-moyenne donne medium, --complexite-haute high ; --complexite-basse reste
    accepté (sans effet)."""
    for i, (option, valeur) in enumerate((('--complexite-moyenne', 'medium'), ('--complexite-haute', 'high'), ('--complexite-basse', 'low'))):
        d = tmp_path / str(i); d.mkdir()
        args = _args(d, option)
        assert f'openai:complexity={valeur}' in args, (option, args)


def test_transparent_retire_le_voile(tmp_path):
    """--transparent : l'API rend le même voile que Codex (alpha 1 à 15 sur la toile, plein à 240-254 ; Yier et Bubu de kumo,
    2026-12-08, 28 à 38 % de pixels partiels) ; nettoyer-alpha.py le retire, l'original gardé en generated-brut.png."""
    import numpy as np
    from PIL import Image
    p, _, sortie = _lance(tmp_path, 'ok', '--transparent', FAUX_VOILE='1')
    assert p.returncode == 0, p.stderr
    a = np.asarray(Image.open(sortie / 'generated.png'))[..., 3]
    assert not ((a > 0) & (a <= 15)).any() and not ((a >= 240) & (a < 255)).any() and (sortie / 'generated-brut.png').exists()


def test_element_part_par_l_api_sans_compter_les_places_codex(tmp_path):
    """Codex résilié (2026-12-17) : un élément part par l'API sans option, même avec un plafond Codex ouvert ;
    --codex-impossible=<raison>, que des scripts de projets passent encore, reste accepté sans effet."""
    for i, options in enumerate(((), ('--codex-impossible=abonnement résilié',))):
        d = tmp_path / str(i); d.mkdir()
        p, appels, _ = _lance(d, 'ok', *options, MAQUETTE_IMAGES_MAX='16', FAUX_ARGS=str(d / 'args.json'))
        assert p.returncode == 0 and appels == 1 and 'Codex' not in p.stderr, p.stderr
        assert 'codex' not in (d / 'args.json').read_text()
        assert not (d / 'registre' / '.libres').exists()


def test_genre_contradictoire_ou_repete_refuse(tmp_path):
    """Réfutateur, 2026-12-11 : « --genre=element --genre=feuille » et « --feuille --genre=element » ne passent plus."""
    (tmp_path / 'a').mkdir(); (tmp_path / 'b').mkdir()
    p, appels, _ = _lance(tmp_path / 'a', 'ok', '--genre=element', '--genre=feuille')
    assert p.returncode == 2 and appels == 0, p.stderr
    p, appels, _ = _lance(tmp_path / 'b', 'ok', '--feuille', '--genre=element')
    assert p.returncode == 2 and appels == 0, p.stderr
