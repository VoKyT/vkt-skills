"""Tests de verifier-appel.py : uv run -q --with pytest python -m pytest -p no:cacheprovider ~/.claude/skills/maquette-par-reference/scripts
Cas fondateur : 28 vignettes de 187 × 140 px en effort max sans essai medium (ACME, 2026-12-11)."""
import hashlib, importlib.util, json, pathlib

spec = importlib.util.spec_from_file_location('verifier_appel', pathlib.Path(__file__).with_name('verifier-appel.py'))
va = importlib.util.module_from_spec(spec); spec.loader.exec_module(va)


def juge(**k):
    base = dict(outil='openai', genre='element', destination=(187, 140), effort='medium', taille=None, classe=None, grille=(1, 1),
                essai=None, prompt=None)
    base.update(k)
    return va.juger(**base)


def test_cas_bubu1_max_refuse():
    r = juge(effort='max', taille=(944, 704))
    assert not r['conforme'] and any('max' in m for m in r['refus'])


def test_element_medium_minimum_api_conforme():
    assert juge(taille=(944, 704))['conforme']
    assert juge(taille=(1216, 560))['conforme']


def test_taille_trop_grande_refusee():
    r = juge(taille=(2048, 2048))
    assert not r['conforme'] and any('pixels' in m for m in r['refus'])


def test_gif_par_openai_refuse():
    r = juge(genre='gif', taille=(1280, 640))
    assert not r['conforme'] and any('Nano Banana 3' in m for m in r['refus'])


def test_gif_8_images():
    """Voky, 2026-12-11 : 8 images par GIF ; son exemple : une image voulue de 1920 × 1080 → 4K (1752 × 1168 en 3:2). La zone est
    l'image voulue, sans × 2 (Voky, 2026-12-12 : « C'est quoi les dimensions les plus proches ? »)."""
    assert juge(outil='nb3', genre='gif', destination=(1920, 1080), effort=None, classe='4K', grille=(2, 4))['conforme']
    assert not juge(outil='nb3', genre='gif', destination=(1920, 1080), effort=None, classe='8K', grille=(2, 4))['conforme']
    r = juge(outil='nb3', genre='gif', destination=(401, 212), effort=None, classe='2K', grille=(3, 8))
    assert not r['conforme'] and any('8 par GIF' in m for m in r['refus'])
    assert juge(outil='nb3', genre='gif', destination=(401, 212), effort=None, classe='1K', grille=(3, 8),
                ordre='« garde 24 images pour ce GIF », Voky, 2026-12-11')['conforme']


def test_gif_nb3_classe_la_plus_proche():
    """Voky, 2026-12-11 et 12 : la classe dont une image (planche ÷ 8) est la plus proche de la zone, sans × 2. Zone 200 × 100
    (20 000 px) ; 1K donne ~128 000 px par image sur 8 : 1K, la plus petite."""
    assert juge(outil='nb3', genre='gif', destination=(200, 100), effort=None, classe='1K', grille=(2, 4))['conforme']
    r = juge(outil='nb3', genre='gif', destination=(200, 100), effort=None, classe='2K', grille=(2, 4))
    assert not r['conforme'] and any('1K' in m for m in r['refus'])


def test_gif_duo_du_calendrier():
    """Le duo, affiché 401 × 212 (85 000 px) ; 1K donne ~128 000 par image sur 8, 2K ~512 000 : 1K est la plus proche."""
    assert juge(outil='nb3', genre='gif', destination=(401, 212), effort=None, classe='1K', grille=(2, 4))['conforme']
    assert not juge(outil='nb3', genre='gif', destination=(401, 212), effort=None, classe='2K', grille=(2, 4))['conforme']


def test_gif_ecran1_4k_conforme():
    # scène de l'écran 1 affichée 1920 × 960 (1,8 Mpx) : 4K donne ~2 Mpx par image sur 8, la plus proche ; 8K refusé ; 2K permis, dit
    assert juge(outil='nb3', genre='gif', destination=(1920, 960), effort=None, classe='4K', grille=(2, 4))['conforme']
    assert not juge(outil='nb3', genre='gif', destination=(1920, 960), effort=None, classe='8K', grille=(2, 4))['conforme']
    r = juge(outil='nb3', genre='gif', destination=(1920, 960), effort=None, classe='2K', grille=(2, 4))
    assert r['conforme'] and r['avis']   # plus petite que la plus proche : permis, dit


def test_gif_ecran_du_bas_du_product_manager():
    """Voky, 2026-12-12 : l'île de l'écran du bas, affichée 1925 × 746 : 4K (~2 300 × 890 par image), jamais 8K (4 600 × 1 780)."""
    assert juge(outil='nb3', genre='gif', destination=(1925, 746), effort=None, classe='4K', grille=(2, 4))['conforme']
    assert not juge(outil='nb3', genre='gif', destination=(1925, 746), effort=None, classe='8K', grille=(2, 4))['conforme']


def _essai(tmp_path, qualite, texte, rejet='les yeux flous à 187 px'):
    d = tmp_path / f'essai-{qualite}-{len(list(tmp_path.iterdir()))}'; d.mkdir()
    (d / 'job.json').write_text(json.dumps({'options': {'quality': qualite}, 'status': 'done',
                                            'promptSha256': hashlib.sha256(texte.encode()).hexdigest()}))
    if rejet: (d / 'rejet.txt').write_text(rejet + '\n')
    (d / 'generated.png').write_bytes(b'PNG')
    return d


def test_high_exige_un_essai_medium(tmp_path):
    p = tmp_path / 'prompt.txt'; p.write_text('un fantome\n')
    assert not juge(effort='high', taille=(944, 704), prompt=p)['conforme']
    assert juge(effort='high', taille=(944, 704), prompt=p, essai=_essai(tmp_path, 'medium', 'un fantome\n'))['conforme']
    r = juge(effort='high', taille=(944, 704), prompt=p, essai=_essai(tmp_path, 'low', 'un fantome\n'))
    assert not r['conforme']


def test_essai_vaut_pour_son_lot(tmp_path):
    """CAS-EFFORT : 1 ou 2 places essayées, puis tout le lot au cran qui a passé : un autre prompt du lot monte aussi."""
    p = tmp_path / 'prompt.txt'; p.write_text('un fantome\n')
    assert juge(effort='high', taille=(944, 704), prompt=p, essai=_essai(tmp_path, 'medium', 'autre case du lot\n'))['conforme']


def test_essai_sans_rejet_ecrit_refuse(tmp_path):
    r = juge(effort='high', taille=(944, 704), essai=_essai(tmp_path, 'medium', 'x\n', rejet=None))
    assert not r['conforme'] and any('rejet.txt' in m for m in r['refus'])


def test_effort_bas_refuse():
    assert not juge(effort='low', taille=(944, 704))['conforme']


def test_ordre_de_voky_leve_la_regle_d_effort():
    r = juge(effort='max', taille=(944, 704), ordre='« effort max pour ces vignettes », Voky, 2026-12-12')
    assert r['conforme'] and r['avis']


def test_page_etroite_est_un_element():
    assert not juge(genre='page', destination=(400, 300), effort='max', taille=(944, 704))['conforme']


def test_ordre_sans_date_refuse():
    assert not juge(effort='max', taille=(944, 704), ordre='x')['conforme']


def test_vignette_declaree_feuille_refusee():
    """Réfutateur, 2026-12-11 : « --feuille --destination=187x140 » passait en max à 3840 × 2160."""
    assert not juge(genre='feuille', destination=(187, 140), effort='max', taille=(3840, 2160))['conforme']
    assert not juge(genre='page', destination=(1280, 140), effort='max', taille=(2560, 288))['conforme']
    assert juge(genre='page', destination=(393, 852), effort='max', taille=(784, 1696))['conforme']   # page de téléphone


def test_grille_bornee():
    assert not juge(outil='nb3', genre='gif', destination=(187, 140), effort=None, classe='8K', grille=(20, 20))['conforme']


def test_zone_nulle_refusee():
    assert not juge(destination=(0, 0), taille=(944, 704))['conforme']


def test_essai_exige_sa_trace_au_journal(tmp_path):
    """Un faux essai (job.json écrit à la main) ne suffit plus : le journal doit porter un appel conforme du lot à l'effort du dessous."""
    e = _essai(tmp_path, 'medium', 'x\n'); j = tmp_path / 'journal.jsonl'; j.write_text('')
    assert not juge(effort='high', taille=(944, 704), essai=e, journal=j)['conforme']
    j.write_text(json.dumps({'conforme': True, 'outil': 'openai', 'genre': 'element', 'destination': [187, 140], 'effort': 'medium'}) + '\n')
    assert juge(effort='high', taille=(944, 704), essai=e, journal=j)['conforme']


def test_feuille_au_plafond():
    assert juge(genre='feuille', destination=(1920, 1080), effort='max', taille=(3840, 2160))['conforme']


def test_kit_et_forme():
    assert juge(genre='kit', destination=(700, 400), taille=(1408, 800))['conforme']                        # un kit par OpenAI (2026-12-11)
    assert not juge(outil='nb3', genre='kit', destination=(1062, 600), effort=None, classe='2K')['conforme']   # plus par Nano Banana 3
    assert not juge(outil='nb3', genre='decor', destination=(240, 360), effort=None, classe='1K')['conforme']
    assert juge(genre='forme', destination=(330, 200), taille=(1024, 640))['conforme']


def test_petite_zone_jamais_max_meme_avec_essai(tmp_path):
    p = tmp_path / 'prompt.txt'; p.write_text('x\n')
    r = juge(effort='max', taille=(944, 704), prompt=p, essai=_essai(tmp_path, 'xhigh', 'x\n'))
    assert not r['conforme']


def test_page_et_feuille_en_max():
    assert juge(genre='page', destination=(1920, 1080), effort='max', taille=(3840, 2160))['conforme']
    assert juge(genre='feuille', destination=(1920, 1080), effort='max', taille=(3840, 2160))['conforme']
    assert juge(genre='ecran', destination=(1920, 1080), effort='xhigh', taille=(3840, 2160))['conforme']


def test_page_plus_grande_que_l_api_au_plafond():
    r = juge(genre='page', destination=(1920, 4000), effort='max', taille=(1920, 3840))
    assert r['conforme']


def test_effort_plus_bas_que_le_genre_permis():
    assert juge(genre='page', destination=(1920, 1080), effort='medium', taille=(3840, 2160))['conforme']


def test_genre_inconnu_refuse():
    assert not juge(genre='montgolfiere', taille=(944, 704))['conforme']


def test_cli_journal_et_code(tmp_path):
    import subprocess, sys
    journal = tmp_path / 'verifications.jsonl'
    cmd = [sys.executable, str(pathlib.Path(__file__).with_name('verifier-appel.py')), '--outil', 'openai', '--genre', 'element',
           '--destination', '187x140', '--effort', 'max', '--taille', '944x704', '--journal', str(journal)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    assert p.returncode == 3 and 'refus' in p.stderr
    cmd[cmd.index('max')] = 'medium'
    assert subprocess.run(cmd, capture_output=True, text=True).returncode == 0
    lignes = [json.loads(l) for l in journal.read_text().splitlines()]
    assert [l['conforme'] for l in lignes] == [False, True]


def test_generer_nb3_refuse_avant_tout_appel(tmp_path, monkeypatch):
    """generer-nb3.py : une classe trop haute pour la zone s'arrête en code 3, avant la clé et l'appel (aucun gcloud lancé)."""
    import subprocess, sys
    p = tmp_path / 'prompt.txt'; p.write_text('un ours\n')
    env = dict(__import__('os').environ, MAQUETTE_REGISTRE=str(tmp_path))
    r = subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name('generer-nb3.py')), str(p), str(tmp_path / 'sortie.png'), '3:4',
                        '4K', '--genre=gif', '--destination=200x100', '--grille=2x4'], capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 3 and 'la plus proche' in r.stderr, r.stderr
    assert not (tmp_path / 'sortie.png').exists()
    r = subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name('generer-nb3.py')), str(p), str(tmp_path / 'sortie.png'), '3:4',
                        '2K', '--genre=element', '--destination=200x100'], capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 3 and 'OpenAI' in r.stderr, r.stderr


def test_photo_par_nano_banana_classe_la_plus_haute():
    r = juge(outil='openai', genre='photo', taille=(1024, 1024))
    assert not r['conforme'] and any('Nano Banana' in m for m in r['refus'])
    r = juge(outil='nb3', genre='photo', classe='2K', destination=(800, 600))
    assert not r['conforme'] and any('la plus haute' in m for m in r['refus'])
    assert juge(outil='nb3', genre='photo', classe='8K', destination=(800, 600))['conforme']


def test_icone_planche_nb3_conforme():
    """Voky, 2026-12-21 : icônes de MyApp par Nano Banana 3, fond transparent ; une planche 4 × 4 d'icônes de 48 px → 1K."""
    r = juge(outil='nb3', genre='icone', destination=(48, 48), effort=None, classe='1K', grille=(4, 4))
    assert r['conforme'], r['refus']


def test_icone_par_openai_refuse():
    r = juge(genre='icone', destination=(48, 48), taille=(1024, 1024))
    assert not r['conforme'] and any('Nano Banana 3' in m for m in r['refus'])


def test_icone_classe_trop_grande_refusee():
    r = juge(outil='nb3', genre='icone', destination=(48, 48), effort=None, classe='4K', grille=(4, 4))
    assert not r['conforme'] and any('1K' in m for m in r['refus'])


def test_habillage_nb3_conforme():
    """Voky, 2026-12-21 : fonds, bords et petites images d'une interface d'app par Nano Banana 3."""
    r = juge(outil='nb3', genre='habillage', destination=(300, 300), effort=None, classe='1K', grille=(1, 1))
    assert r['conforme'], r['refus']


def test_habillage_par_openai_refuse():
    r = juge(genre='habillage', destination=(300, 300), taille=(1024, 1024))
    assert not r['conforme'] and any('Nano Banana 3' in m for m in r['refus'])
