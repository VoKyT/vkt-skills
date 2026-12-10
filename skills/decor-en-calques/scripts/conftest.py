"""La suite coupe les réservations de mémoire (registre des pics, creneau/inscrire.py) et la carte graphique (carte.py) : un
script qu'elle lance n'attend pas derrière une vraie découpe ni derrière un rendu ComfyUI, et n'écrit pas au registre des pics."""
import os

os.environ['CRENEAUX'] = '0'
os.environ['DECOR_CARTE'] = '0'
