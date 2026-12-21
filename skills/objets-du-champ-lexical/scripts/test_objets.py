"""Tests du vérificateur des objets d'une application (`objets.py`) : 10 au plus, un par bloc, fenêtres héritées, décor qui
complète, porte-titre unique, visage au seul soleil ou lune (plan PROMPT-20261210-002, Task 2.1)."""
import json, pathlib, subprocess, sys

from objets import MAXIMUM, verifier

ICI = pathlib.Path(__file__).parent
SCRIPT = ICI / 'objets.py'
ESSAIS = ICI / 'essais'


def structure(blocs=('a', 'b', 'c'), titre=None, fenetres=(('f1', 'entete'), ('f2', 'entete'))):
    """Un blocs.json : `blocs` (clés), `titre` (la clé du bloc titre ou None), `fenetres` ((clé, ouvre_depuis), …)."""
    return {'application': {'titre_page': 'T', 'histoire_en': '', 'sujet_en': 's', 'ou_vit_en': '', 'differences_en': ''},
            'blocs': [{'cle': k, 'nom': k, 'nom_en': k, 'titre': k == titre, 'contenu_en': '', 'apercu': ''} for k in blocs],
            'fenetres': [{'cle': k, 'nom': k, 'ouvre_depuis': o} for k, o in fenetres]}


def objet(cle, role, pour=None, porte_titre=False, en='a thing'):
    o = {'cle': cle, 'mot': cle, 'rang': 1, 'role': role, 'porte_titre': porte_titre, 'en': en}
    if pour is not None: o['pour'] = pour
    if porte_titre: o['titre_sur_en'] = 'the header'
    return o


def objets_justes(s, decor=None):
    """Un objet par bloc et par fenêtre de l'en-tête, le porte-titre sur le bloc titre, le décor jusqu'à MAXIMUM."""
    o = [objet(f'o_{b["cle"]}', 'bloc', b['cle'], b['titre']) for b in s['blocs']]
    o += [objet(f'o_{f["cle"]}', 'fenetre', f['cle']) for f in s['fenetres'] if f['ouvre_depuis'] == 'entete']
    n = MAXIMUM - len(o) if decor is None else decor
    return {'objets': o + [objet(f'd{i}', 'decor') for i in range(n)]}


def test_juste():
    s = structure(); assert verifier(objets_justes(s), s) == []


def test_dix_au_plus():
    s = structure(); o = objets_justes(s, decor=6)                       # 3 + 2 + 6 = 11
    assert '11 objets, 10 au plus' in verifier(o, s)


def test_decor_sans_obligation_de_remplir():
    """Voky, 2026-12-10 (« 5d ») : « On n'est pas forcément obligé de toujours remplir notre vue de l'application » : 3 + 2 + 4 = 9
    objets passent, et un décor vide aussi."""
    s = structure()
    assert verifier(objets_justes(s, decor=4), s) == []
    assert verifier(objets_justes(s, decor=0), s) == []


def test_trop_de_blocs():
    s = structure(blocs=[f'b{i}' for i in range(9)]); o = objets_justes(s, decor=0)
    e = verifier(o, s)
    assert '11 blocs et fenêtres, 10 au plus' in e
    assert not [l for l in e if l.startswith('décor')]


def test_un_objet_par_bloc():
    s = structure(); o = objets_justes(s)
    o['objets'] = [x for x in o['objets'] if x['pour' if 'pour' in x else 'cle'] != 'a']          # le bloc a sans objet
    o['objets'].append(objet('d_en_plus', 'decor'))
    assert any('bloc « a »' in l and 'aucun objet' in l for l in verifier(o, s))
    o = objets_justes(s); o['objets'][-1] = objet('o_a2', 'bloc', 'a')                             # deux objets pour a
    assert any('bloc « a »' in l and '2 objets' in l for l in verifier(o, s))


def test_fenetre_de_l_entete_a_son_objet():
    s = structure(); o = objets_justes(s)
    o['objets'] = [x for x in o['objets'] if x.get('pour') != 'f1'] + [objet('d_en_plus', 'decor')]
    assert any('fenêtre « f1 »' in l and 'aucun objet' in l for l in verifier(o, s))
    o = objets_justes(s); o['objets'][-1] = objet('o_f1b', 'fenetre', 'f1')
    assert any('fenêtre « f1 »' in l and '2 objets' in l for l in verifier(o, s))


def test_fenetre_d_un_bloc_herite():
    s = structure(fenetres=(('f1', 'entete'), ('f2', 'entete'), ('g', 'a')))
    o = objets_justes(s); o['objets'][-1] = objet('o_g', 'fenetre', 'g')
    assert any('fenêtre « g »' in l and 'hérite' in l for l in verifier(o, s))


def test_fenetre_d_un_bloc_inconnu():
    s = structure(fenetres=(('f1', 'entete'), ('f2', 'entete'), ('g', 'zz')))
    assert any('fenêtre « g »' in l and '« zz »' in l for l in verifier(objets_justes(s), s))


def test_objet_pour_une_cle_inconnue():
    s = structure(); o = objets_justes(s); o['objets'][-1] = objet('o_x', 'bloc', 'x')
    assert any('« o_x »' in l and '« x »' in l for l in verifier(o, s))


def test_porte_titre_est_le_bloc_titre():
    s = structure(titre='c')
    assert verifier(objets_justes(s), s) == []
    o = objets_justes(s); o['objets'][2]['porte_titre'] = False                                    # aucun porte-titre
    assert any('porte-titre' in l for l in verifier(o, s))
    o = objets_justes(s); o['objets'][2]['porte_titre'] = False; o['objets'][-1]['porte_titre'] = True   # un décor le porte
    assert any('porte-titre' in l and '« d4 »' in l for l in verifier(o, s))
    o = objets_justes(s); o['objets'][0]['porte_titre'] = True                                     # deux
    assert any('porte-titre' in l and '2' in l for l in verifier(o, s))
    s = structure(); assert verifier(objets_justes(s), s) == []                                    # sans bloc titre, aucun
    o = objets_justes(s); o['objets'][0]['porte_titre'] = True
    assert any('porte-titre' in l for l in verifier(o, s))


def test_porte_titre_dit_ou_se_pose_le_titre():
    """Le prompt des grilles écrit « printed on <titre_sur_en> of <en> » : sans ce champ, il s'arrête (Task 2.4 de kumo)."""
    s = structure(titre='c'); o = objets_justes(s)
    del next(x for x in o['objets'] if x['porte_titre'])['titre_sur_en']
    assert any('titre_sur_en' in l for l in verifier(o, s))


def test_visage_au_soleil_accepte():
    s = structure(); o = objets_justes(s); o['objets'][-1] = objet('soleil', 'decor', en='a smiling sun with a happy Face')
    assert verifier(o, s) == []


def test_visage_refuse_aux_autres():
    s = structure(); o = objets_justes(s); o['objets'][-1] = objet('fleur', 'decor', en='a flower with a smiling face')
    assert any('« fleur »' in l and 'visage' in l for l in verifier(o, s))
    o = objets_justes(s); o['objets'][0]['en'] = 'a camera with two eyes'                          # un bloc non plus
    assert any('« o_a »' in l and 'visage' in l for l in verifier(o, s))
    o = objets_justes(s); o['objets'][-1]['en'] = 'a sundial with a flat surface'                   # « surface » n'est pas un visage
    assert verifier(o, s) == []


def test_cles_uniques():
    s = structure(); o = objets_justes(s); o['objets'][-1]['cle'] = 'd0'
    assert any('« d0 »' in l and 'deux fois' in l for l in verifier(o, s))
    s = structure(fenetres=(('a', 'entete'), ('f2', 'entete')))                                    # un bloc et une fenêtre de même clé
    assert any('« a »' in l and 'deux fois' in l for l in verifier(objets_justes(s), s))


def test_role_inconnu():
    s = structure(); o = objets_justes(s); o['objets'][-1]['role'] = 'cadre'
    assert any('« d4 »' in l and 'cadre' in l for l in verifier(o, s))


def test_cas_du_calendrier_juste():
    s = structure(blocs=('reglages', 'calendrier', 'titre'), titre='titre',
                  fenetres=(('agendas', 'entete'), ('propositions', 'entete'), ('legende', 'calendrier'), ('evenement', 'calendrier'),
                            ('nouveau_planning', 'calendrier'), ('plus_de_reglages', 'reglages')))
    o = objets_justes(s)
    assert [x['role'] for x in o['objets']].count('decor') == 5 and verifier(o, s) == []


def test_cli_sur_le_calendrier():
    """Les 10 objets validés du calendrier (copie de kumo, maquette/objets/calendrier.json) et sa structure : code 0."""
    r = subprocess.run([sys.executable, str(SCRIPT), 'verifier', str(ESSAIS / 'objets-calendrier.json'),
                        str(ESSAIS / 'blocs-calendrier.json')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_cli_erreurs(tmp_path):
    s = structure(); o = objets_justes(s, decor=6)
    (tmp_path / 'o.json').write_text(json.dumps(o)); (tmp_path / 'b.json').write_text(json.dumps(s))
    r = subprocess.run([sys.executable, str(SCRIPT), 'verifier', str(tmp_path / 'o.json'), str(tmp_path / 'b.json')],
                       capture_output=True, text=True)
    assert r.returncode == 1 and '11 objets, 10 au plus' in r.stdout.splitlines()
