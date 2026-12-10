"""Tests de la mesure du ciel visible (`mesurer-ciel.py`)."""
from PIL import Image

import importlib.util, pathlib
_spec = importlib.util.spec_from_file_location('ciel', pathlib.Path(__file__).with_name('mesurer-ciel.py'))
ciel = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(ciel)


def moitie(couleur):
    im = Image.new("RGB", (100, 50), (255, 255, 255))
    im.paste(Image.new("RGB", (50, 50), couleur), (0, 0))
    return im


def test_ciel_compte():
    assert ciel.part_ciel(moitie((0xa2, 0xe0, 0xf5))) == 0.5  # le ciel du site, #a2e0f5


def test_bleu_de_l_interface_et_nuage_pas_comptes():
    assert ciel.part_ciel(moitie((0x00, 0x58, 0xe0))) == 0  # titres et boutons, #0058e0
    assert ciel.part_ciel(moitie((0xe0, 0xd3, 0xf9))) == 0  # ombre des nuages, #e0d3f9
