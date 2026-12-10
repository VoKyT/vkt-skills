"""La suite coupe les réservations de mémoire (registre des pics, creneau/inscrire.py) : un script qu'elle lance n'attend pas
derrière un vrai outil lourd et n'écrit pas au registre des pics."""
import os

os.environ['CRENEAUX'] = '0'
