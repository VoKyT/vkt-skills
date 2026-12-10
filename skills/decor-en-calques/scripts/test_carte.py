"""Tests de carte.py : uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider test_carte.py"""
import fcntl, subprocess, sys
from pathlib import Path
import pytest
import carte

ICI = Path(__file__).resolve().parent


def _interdit(_):
    raise AssertionError('dormir appelé : la carte devait être prise sans attente')


@pytest.fixture(autouse=True)
def sans_carte_tenue(monkeypatch):
    monkeypatch.setattr(carte, '_TENU', None); yield
    if carte._TENU is not None: carte._TENU.close()


def _nouvelle(appels):
    def nouvelle(modele, providers): appels.append((modele, providers)); return 'session'
    return nouvelle


def test_processeur_sans_cuda(tmp_path):
    """onnxruntime sans CUDA (rembg[cpu], machine sans NVIDIA) : processeur, la carte n'est pas attendue."""
    appels = []
    assert carte.session(active=True, fournisseurs=['CPUExecutionProvider'], nouvelle=_nouvelle(appels),
                         prendre=lambda n: pytest.fail('carte attendue')) == 'session'
    assert appels == [('birefnet-general-lite', ['CPUExecutionProvider'])] and carte._TENU is None


def test_coupee_par_la_variable():
    appels = []
    carte.session(active=False, fournisseurs=['CUDAExecutionProvider', 'CPUExecutionProvider'], nouvelle=_nouvelle(appels),
                  prendre=lambda n: pytest.fail('carte attendue'))
    assert appels == [('birefnet-general-lite', ['CPUExecutionProvider'])]


def test_sur_la_carte_avec_les_reglages_mesures(tmp_path):
    """CUDA vu : la carte est prise une fois pour le process, la session part avec OPTIONS_CUDA (sans TF32, 8 Go)."""
    appels, prises = [], []
    prendre = lambda n: prises.append(n) or open(tmp_path / 'v', 'a')
    for _ in range(2): carte.session(active=True, fournisseurs=['CUDAExecutionProvider', 'CPUExecutionProvider'], nouvelle=_nouvelle(appels), prendre=prendre)
    assert len(prises) == 1 and carte._TENU is not None
    (modele, (cuda, cpu)), = set((m, tuple(p if isinstance(p, str) else (p[0], tuple(sorted(p[1].items()))) for p in pr)) for m, pr in appels)
    assert cuda[0] == 'CUDAExecutionProvider' and dict(cuda[1])['use_tf32'] == '0' and dict(cuda[1])['gpu_mem_limit'] == str(8 * 1024 ** 3)
    assert cpu == 'CPUExecutionProvider'


def test_prend_le_verrou_libre(tmp_path):
    f = carte.prendre_la_carte('x', verrou=tmp_path / 'lot.lock', port_pris=lambda: False, dormir=_interdit)
    with open(tmp_path / 'lot.lock', 'a') as g, pytest.raises(BlockingIOError): fcntl.flock(g, fcntl.LOCK_EX | fcntl.LOCK_NB)
    f.close()


def test_attend_un_lot_comfyui(tmp_path):
    """Un lot ComfyUI tient le verrou (lot.sh) : on attend, on le dit ; on ne repasse pas au processeur (Voky, 1b)."""
    lot = open(tmp_path / 'lot.lock', 'a'); fcntl.flock(lot, fcntl.LOCK_EX | fcntl.LOCK_NB); dits = []
    f = carte.prendre_la_carte('x', verrou=tmp_path / 'lot.lock', port_pris=lambda: False, dormir=lambda _: lot.close(), dire=dits.append)
    assert f is not None and dits == ['decor-en-calques : x attend la carte graphique (un lot ComfyUI la tient)']


def test_attend_un_comfyui_hors_lot_et_rend_le_verrou_pendant(tmp_path):
    """Port de ComfyUI pris sans lot : on attend le port, sans garder le verrou pendant (un lot pourrait en avoir besoin pour finir)."""
    port, dits, vus = [True, True, False], [], []
    def dormir(_):
        with open(tmp_path / 'lot.lock', 'a') as g:
            try: fcntl.flock(g, fcntl.LOCK_EX | fcntl.LOCK_NB); vus.append('libre')
            except BlockingIOError: vus.append('tenu')
    f = carte.prendre_la_carte('x', verrou=tmp_path / 'lot.lock', port_pris=lambda: port.pop(0), dormir=dormir, dire=dits.append)
    assert f is not None and vus == ['libre', 'libre'] and dits == ['decor-en-calques : x attend la carte graphique (ComfyUI tourne hors lot sur le port 8188)']


def test_le_verrou_ne_passe_pas_aux_enfants(tmp_path):
    """Un enfant lancé par le détenteur (verifier.py, uv) ne garde pas la carte après sa mort."""
    f = carte.prendre_la_carte('x', verrou=tmp_path / 'lot.lock', port_pris=lambda: False, dormir=_interdit)
    p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])
    try:
        f.close()
        with open(tmp_path / 'lot.lock', 'a') as g: fcntl.flock(g, fcntl.LOCK_EX | fcntl.LOCK_NB)   # rendu malgré l'enfant vivant
    finally: p.kill(); p.wait()


def test_la_suite_coupe_la_carte():
    r = subprocess.run([sys.executable, '-c', 'import carte; print(carte.ACTIVE)'], cwd=ICI, capture_output=True, text=True, check=True)
    assert r.stdout.strip() == 'False'
