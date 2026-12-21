"""Tests de proportions_ours.py, sur des ours fabriqués ici (aucun dessin du projet) :
uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -q -p no:cacheprovider test_proportions_ours.py"""
import json

import pytest
from PIL import Image, ImageDraw

import proportions_ours as po

BLANC, BRUN, NOIR = (255, 255, 255, 255), (220, 166, 138, 255), (0, 0, 0, 255)


def ours(peau, debout=True, etire=1.0, oreilles=True, visage=True, cou_ouvert=False, objet=False, jambe=0):
    """Un ours de 400 × 560 : tête de 300 × 240, corps dessous ; `etire` n'allonge que la tête, vers le haut."""
    im = Image.new("RGBA", (400, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    haut = 290 - 240 * etire
    if debout:
        d.rounded_rectangle((115, 250, 285, 440), 30, peau, NOIR, 6)
        for x, plus in ((125, 0), (220, jambe)):
            d.rounded_rectangle((x, 400, x + 55, 480 - plus), 20, peau, NOIR, 6)
        d.rectangle((121, 380, 279, 425), peau)
    else:
        d.rounded_rectangle((80, 250, 320, 440), 60, peau, NOIR, 6)
        for x in (110, 210):
            d.ellipse((x, 380, x + 80, 446), peau, NOIR, 6)
    if oreilles:
        for x in (62, 268):
            d.ellipse((x, haut - 6, x + 70, haut + 64), NOIR)
    d.rounded_rectangle((50, haut, 350, 290), 115, peau, NOIR, 6)
    if cou_ouvert:
        d.rectangle((150, 270, 250, 300), peau)
    if visage:
        for x in (128, 246):
            d.ellipse((x, 200, x + 26, 226), NOIR)
        d.arc((184, 208, 200, 224), 0, 180, NOIR, 5)
        d.arc((198, 208, 214, 224), 0, 180, NOIR, 5)
    if objet:
        d.rectangle((60, 255, 340, 330), (240, 120, 150, 255), NOIR, 6)
    return im


def duo(**k):
    im = Image.new("RGBA", (860, 560), (0, 0, 0, 0))
    im.paste(ours(BLANC, **k), (0, 0))
    im.paste(ours(BRUN, cou_ouvert=True, **k), (440, 0))
    return im


@pytest.fixture
def projet(tmp_path):
    duo().save(tmp_path / "modele.png")
    (tmp_path / "ours.json").write_text(json.dumps({
        "modele": "modele.png", "personnages": {"yier": {"peau": "#FFFFFF"}, "bubu": {"peau": "#DCA68A"}}}))

    def lancer(image, *options, nom="essai.png", **enregistrer):
        image.save(tmp_path / nom, **enregistrer)
        return po.main([str(tmp_path / nom), "--reglage", str(tmp_path / "ours.json"), *options])
    lancer.dossier = tmp_path
    return lancer


def test_le_modele_est_bon_et_sa_mesure_est_celle_du_dessin(projet, capsys):
    assert projet(duo()) == 0
    sortie = capsys.readouterr().out
    assert "corps non jugés : 0" in sortie
    peaux = {"yier": po.couleur("#FFFFFF"), "bubu": po.couleur("#DCA68A")}
    m = po.lire_modele(projet.dossier / "modele.png", peaux)
    for nom in peaux:  # crâne 50, haut du trait du menton 284, largeur 301, pieds 480
        assert m[nom]["tete"] == pytest.approx(234 / 301, abs=0.02)
        assert m[nom]["corps"] == pytest.approx(234 / 431, abs=0.02)


def test_tete_etiree_refusee(projet, capsys):
    assert projet(duo(etire=1.2)) == 1
    assert capsys.readouterr().out.count("REFUSÉ tête") == 2


def test_image_etiree_ou_ecrasee_refusee(projet):
    im = duo()
    assert projet(im.resize((im.width, int(im.height * 1.25)))) == 1
    assert projet(im.resize((im.width, int(im.height * 0.8)))) == 1


def test_un_corps_raccourci_seul_est_refuse(projet, capsys):
    im = duo()
    bas = im.crop((0, 300, 860, 560)).resize((860, 130))
    court = Image.new("RGBA", im.size, (0, 0, 0, 0))
    court.paste(im.crop((0, 0, 860, 300)), (0, 0))
    court.paste(bas, (0, 300))
    assert projet(court) == 1
    assert "(corps," in capsys.readouterr().out


@pytest.mark.parametrize("angle", [-20, -10, 10, 20])
def test_tete_penchee_mesuree_dans_son_axe(projet, capsys, angle):
    penche = duo().rotate(angle, Image.BICUBIC, expand=True)
    assert projet(penche) == 0
    sortie = capsys.readouterr().out
    assert f"axe {-angle:+d}°" in sortie and "tête penchée" in sortie
    etire = duo(etire=1.2).rotate(angle, Image.BICUBIC, expand=True)
    assert projet(etire) == 1


def test_assis_la_tete_se_juge_le_corps_se_dit_non_juge(projet, capsys):
    assert projet(duo(debout=False)) == 0
    assert capsys.readouterr().out.count("corps non jugé (assis") == 2


def test_jambe_levee_corps_non_juge(projet, capsys):
    projet(duo(jambe=25))
    assert capsys.readouterr().out.count("corps non jugé (") == 2


def test_sans_visage_non_lu_code_3(projet, capsys):
    assert projet(duo(visage=False)) == 3
    assert capsys.readouterr().out.count("NON LU") == 2


def test_un_personnage_absent_se_dit_sauf_si_un_seul_est_attendu(projet, capsys):
    seul = ours(BLANC)
    assert projet(seul) == 3
    assert "bubu   NON LU" in capsys.readouterr().out
    assert projet(seul, "--personnages", "yier") == 0
    assert projet(seul, "--personnages", "yier,yier") == 3


def test_sans_oreilles_ce_n_est_pas_un_ours(projet, capsys):
    assert projet(ours(BLANC, oreilles=False), "--personnages", "yier") == 3
    assert "ÉCARTÉ" in capsys.readouterr().out


def test_menton_cache_par_un_objet_non_juge(projet, capsys):
    assert projet(duo(objet=True)) == 3
    assert capsys.readouterr().out.count("NON JUGÉ") == 2


def test_crane_coupe_par_le_bord_non_juge(projet, capsys):
    assert projet(duo(etire=1.35)) == 3
    assert capsys.readouterr().out.count("NON JUGÉ") == 2


def test_lueur_sous_la_transparence_ignoree(projet):
    im = duo()
    fond = Image.new("RGBA", im.size, (0, 0, 0, 60))
    fond.alpha_composite(im)
    assert projet(fond) == 0


def test_gif_premiere_image_au_repos_les_suivantes_en_mouvement(projet, capsys):
    bon, limite, mauvais = duo(), duo(etire=1.14), Image.new("RGBA", (860, 560), (0, 0, 0, 0))
    mauvais.paste(bon.resize((660, 560)), (0, 0))  # têtes 30 % plus hautes que larges
    suite = dict(nom="a.webp", save_all=True, duration=400, lossless=True)
    assert projet(bon, append_images=[limite], **suite) == 1  # 10 % partout par défaut
    large = ("--mouvement", "0.20")
    assert projet(bon, *large, append_images=[limite], **suite) == 0
    assert projet(limite, *large, append_images=[bon], **suite) == 1
    assert projet(bon, *large, append_images=[mauvais], **suite) == 1
    assert projet(bon, append_images=[duo(visage=False)], **suite) == 3
    assert "(images [2])" in capsys.readouterr().out


def test_fichier_qui_n_est_pas_une_image_code_3(projet, tmp_path):
    (tmp_path / "x.png").write_text("rien")
    assert po.main([str(tmp_path / "x.png"), "--reglage", str(tmp_path / "ours.json")]) == 3


def test_reglage_fautif_code_2(projet, tmp_path):
    assert po.main(["x.png", "--reglage", str(tmp_path / "absent.json")]) == 2
    assert projet(duo(), "--personnages", "kuma") == 2
    duo(debout=False).save(tmp_path / "modele.png")
    assert projet(duo()) == 2


def test_trop_petite_non_jugee(projet):
    assert projet(duo().resize((137, 90), Image.LANCZOS)) == 3
