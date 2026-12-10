"""La suite coupe les réservations de mémoire (registre des pics, creneau/inscrire.py) : un script qu'elle lance n'attend pas derrière
une vraie découpe et n'écrit pas au registre des pics. commun.py s'importe par chemin depuis decor-en-calques, comme dans les scripts."""
import os, pathlib, sys

os.environ['CRENEAUX'] = '0'
sys.path.append(str(pathlib.Path(__file__).resolve().parents[2] / 'decor-en-calques' / 'scripts'))
