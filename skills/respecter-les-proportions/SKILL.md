---
name: respecter-les-proportions
description: Poser chaque objet de décor (buisson, fleur, nuage) à sa hauteur réelle par rapport aux personnages-étalons de la page (les ours, 1 m), d'après une table de mètres propre au projet, et le vérifier par script. Use when un objet de décor se pose, se sème ou se redessine dans une page où vivent des personnages-étalons, quand Voky trouve un objet trop petit ou trop grand, ou quand une page se recompose.
---

# Respecter les proportions

Origine (Voky, 2026-12-10, maquettes de kumo) : « je trouve [les buissons] trop petits […] il faut créer un skill qui vérifie si
les tailles sont bien respectées par rapport à la proportion réelle des éléments du décor […] les ours ça compte pas. Les ours ils
ont une taille de 1 mètre. Les buissons aussi […] Et les fleurs […] 50 cm […] les nuages […] 1 mètre de hauteur autant que les
buissons. »

- L'**étalon** est le personnage (les ours) : il donne l'échelle, il ne se mesure pas.
- Hauteur visible attendue d'un objet = (ses mètres / mètres de l'étalon) × hauteur visible de l'étalon dans la page.
- Hauteur visible : la boîte des pixels d'alpha ≥ 8, à l'échelle de la largeur posée ; les marges transparentes ne comptent pas.
- Les mètres sont un choix du projet, écrits dans sa table, jamais dans le code.

## La colline

La colline de la bande du sol est l'arrière-plan ultime (Voky, 2026-12-10) : chaque objet du sol (buisson, fleur) se pose devant
elle, sa base sur le sol, jamais derrière sa crête ni coupé par elle. *Vu sur la capture : chaque buisson entier, devant la colline.*

## Au loin

Un objet du fond (buisson, touffe de fleurs posés sur la crête) est plus petit qu'au premier plan : sa hauteur attendue × `loin`, un
facteur écrit dans la table (`"loin": 0.45`), jamais dans le code (Voky, 2026-12-11 : « vu qu'ils sont au loin, ça veut dire que de
notre point de vue ils vont être petits »). Il passe derrière les personnages et l'interface.

## D'un format à l'autre

Un format plus petit (téléphone) garde les mêmes rapports : chaque objet à ses mètres × le mètre du format, et les écarts du décor
(distance aux personnages, entre deux objets, pied sous la crête) multipliés par le rapport des mètres ; on pose ce que la place
laisse plutôt que de grossir, en serrant s'il le faut (massifs de buissons, fleurs rangées sans se toucher : `composer-le-fond`), mais tous les objets du grand format restent (Voky, 2026-12-13 : « rétrécir les buissons et les fleurs […] proportionnellement à la
version en bureau »). Les personnages-étalons d'un petit format ont la hauteur du bloc-titre (« les personnages ils ont la même hauteur
de l'objet qui contient le titre »).

## Les étapes

1. **Table** : la table du projet, dans son `docs/ui.md` (bloc JSON) ou dans un `proportions.json` à côté du montage :
   `{"_": "source et date", "sortes": {"ours": {"metres": 1, "etalon": true}, "buisson": {"metres": 1}, "fleur": {"metres": 0.5}, "nuage": {"metres": 1}}}`.
   Une sorte absente se demande à Voky (QCM de valeurs plausibles). *Fini : chaque sorte posée a ses mètres, un seul étalon.*
2. **Mesurer l'étalon** : hauteur visible de chaque ours posé (`hauteur_visible(image, largeur)` de `proportions.py`), moyenne.
   *Fini : la hauteur de l'étalon en px, par format (bureau et mobile ont chacun la leur).*
3. **Poser** : la hauteur cible de chaque sorte (`--cible`) ; un objet unique se pose à la largeur qui la donne, un objet répété se
   sème à `semer.py --hauteur <cible>` (skill `repeter-en-trois-formes`). *Fini : chaque objet de décor posé, l'étalon inchangé.*
4. **Vérifier** : un `objets.json` qui liste chaque objet posé, ours compris (`nom`, `sorte`, `image` relative au fichier,
   `largeur` posée en px CSS), puis `proportions.py --table … --objets …`. *Fini : code 0.*
5. **Comparer les formats** (Voky, 2026-12-13 : « il faut toujours un vérificateur qui vérifie si les proportions du mobile et du
   desktop soient respectés, en termes d'objets ») : chaque objet présent dans deux formats, sa hauteur de dessin à l'écran ÷ celle
   des étalons, égale à 3 % près (ou 1,5 px, l'arrondi d'une petite image) ; un objet d'un petit format absent du grand se signale (kumo :
   `test_telephone_aux_proportions_du_bureau`). Un rendu qui « paraît » différent se compare d'abord à la même échelle d'étalons,
   image côte à côte, avant de toucher aux tailles. *Fini : vérificateur vert, et rouge sur un état faux (fait échouer exprès).*
6. **Regarder la capture**, à chaque format : tailles lisibles, règle de la colline tenue, écart de 5 % entre objets
   (`repeter-en-trois-formes`). *Fini : capture regardée, aucun objet coupé ni caché.*

## Les commandes

`${CLAUDE_SKILL_DIR}/scripts/proportions.py`, lancé par `uv run -q --with Pillow --with numpy python` ;
inscrit au registre des pics (`reference/memoire.md`).

| Geste | Commande |
|---|---|
| Hauteur cible d'une sorte | `proportions.py --cible <sorte> --table <proportions.json> --etalon-px <px>` |
| Vérifier une page | `proportions.py --table <proportions.json> --objets <objets.json> [--tolerance 0.15]` (code 0 tout tient, 1 hors tolérance, 2 table ou page fausse) |
| Tester | `uv run -q --with pytest --with Pillow --with numpy python -m pytest -q -p no:cacheprovider ${CLAUDE_SKILL_DIR}/scripts` |
