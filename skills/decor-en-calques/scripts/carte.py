"""Carte graphique : BiRefNet tourne sur le GPU NVIDIA quand onnxruntime-gpu est installé (commande du SKILL.md), sinon sur le
processeur. La carte se partage avec ComfyUI : on attend son verrou (~/ComfyUI/.lot.lock, celui de lot.sh) puis que son port
soit libre, et on le tient jusqu'à la mort du process (la mémoire de la carte n'est rendue qu'à la fin de la session BiRefNet).
Une découpe attend la carte, elle ne repasse pas au processeur (Voky, 1b, 2026-11-29) : une même commande, la même image.
Mesures (2026-11-29, RTX 4080 SUPER, BiRefNet lite 1024 px) : 0,17 à 0,21 s par passe contre 11 à 16 s sur le processeur ; avec
OPTIONS_CUDA, 8 Go de carte (7 Go et moins : échec) ; sans TF32, le masque est celui du processeur à 1/255 près (0 à 2 px par
million changent de côté à 127 ; avec TF32 : 20/255, jusqu'à 205 px). Surcharges : DECOR_CARTE=0 (processeur), DECOR_CARTE_VERROU."""
import fcntl, os, subprocess, sys, time
from pathlib import Path

OPTIONS_CUDA = {'cudnn_conv_use_max_workspace': '0',          # sans : la carte se remplit (15,8 Go sur 16) et déborde sous WSL
                'arena_extend_strategy': 'kSameAsRequested', 'cudnn_conv_algo_search': 'HEURISTIC',
                'gpu_mem_limit': str(8 * 1024 ** 3), 'use_tf32': '0'}
PORT_COMFY = 8188
REDIRE_S = 30
ACTIVE = os.environ.get('DECOR_CARTE', '1') != '0'
VERROU = Path(os.environ.get('DECOR_CARTE_VERROU') or Path.home() / 'ComfyUI/.lot.lock')
_TENU = None   # le verrou de la carte de ce process, gardé ouvert jusqu'à sa mort


def _dire(message):
    print(message, file=sys.stderr, flush=True)


def port_pris(port=PORT_COMFY):
    """Un ComfyUI lancé hors lot tient-il son port ? Lu dans le noyau par ss, comme lot.sh (un ComfyUI en plein rendu ne répond pas)."""
    try: r = subprocess.run(['ss', '-ltnH', f'sport = :{port}'], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired): return False
    return bool(r.stdout.strip())


def prendre_la_carte(nom, *, verrou=None, port_pris=port_pris, attente=2.0, dire=_dire, horloge=time.monotonic, dormir=time.sleep):
    """Attend le verrou de la carte puis que le port de ComfyUI soit libre ; rend le fichier verrouillé (le garder = garder la carte).
    Le dit sur stderr toutes les 30 s. Le fichier ne passe pas aux enfants (Python ne les laisse pas hériter)."""
    verrou = Path(VERROU if verrou is None else verrou); verrou.parent.mkdir(parents=True, exist_ok=True)
    f, dit = open(verrou, 'a'), None
    while True:
        try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); tenu = True
        except BlockingIOError: tenu = False
        if tenu and not port_pris(): return f
        if tenu: fcntl.flock(f, fcntl.LOCK_UN)
        t = horloge()
        if dit is None or t - dit >= REDIRE_S:
            dire(f'decor-en-calques : {nom} attend la carte graphique '
                 + ('(un lot ComfyUI la tient)' if not tenu else f'(ComfyUI tourne hors lot sur le port {PORT_COMFY})')); dit = t
        dormir(attente)


def session(modele='birefnet-general-lite', *, active=None, fournisseurs=None, nouvelle=None, prendre=None):
    """La session rembg du modèle : sur la carte (OPTIONS_CUDA, carte prise jusqu'à la mort du process) si onnxruntime voit CUDA et
    que DECOR_CARTE ne la coupe pas, sinon sur le processeur."""
    global _TENU
    if nouvelle is None: from rembg import new_session as nouvelle
    if not (ACTIVE if active is None else active): return nouvelle(modele, providers=['CPUExecutionProvider'])
    if fournisseurs is None:
        import onnxruntime as ort; fournisseurs = ort.get_available_providers()
    if 'CUDAExecutionProvider' not in fournisseurs: return nouvelle(modele, providers=['CPUExecutionProvider'])
    if _TENU is None: _TENU = (prendre or prendre_la_carte)(Path(sys.argv[0]).stem if sys.argv and sys.argv[0] else 'python')
    try:
        import onnxruntime as ort; ort.preload_dlls()            # les bibliothèques CUDA et cuDNN des paquets pip (onnxruntime-gpu[cuda,cudnn])
    except (ImportError, AttributeError): pass
    return nouvelle(modele, providers=[('CUDAExecutionProvider', dict(OPTIONS_CUDA)), 'CPUExecutionProvider'])
