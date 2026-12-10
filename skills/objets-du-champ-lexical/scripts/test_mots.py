from mots import classer

DONNEES = {"nodes": [{"id": 1, "name": "_COM"}, {"id": 2, "name": "année"}, {"id": 3, "name": "mois"},
                     {"id": 4, "name": "objet avec les jours et mois de l'année"}, {"id": 5, "name": "calendrier de l'Avent"}, {"id": 6, "name": "agenda"}],
           "relations": [{"node2": 1, "w": 1e6}, {"node2": 3, "w": 709}, {"node2": 2, "w": 1000}, {"node2": 4, "w": 190},
                         {"node2": 5, "w": 94}, {"node2": 6, "w": 632}, {"node2": 3, "w": 12}]}


def test_ordre_par_poids_sans_technique_ni_definition_ni_doublon():
    assert [m for _, _, m in classer(DONNEES, 10)] == ["année", "mois", "agenda", "calendrier de l'Avent"]


def test_rangs_et_limite():
    assert classer(DONNEES, 2) == [(1, 1000, "année"), (2, 709, "mois")]
