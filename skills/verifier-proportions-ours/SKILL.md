---
name: verifier-proportions-ours
description: Mesurer, image par image, les proportions de Yier (panda blanc) et Bubu (ours brun) contre le modèle du projet, et refuser une tête étirée ou écrasée. Use when une image ou un GIF qui peint Yier ou Bubu vient d'être généré, redessiné, animé ou redimensionné, avant de le montrer à Voky, ou quand Voky trouve un ours déformé.
---

# Vérifier les proportions des ours

Né le 2026-12-20 : Voky a refusé une pose d'attente aux têtes trop hautes, partie en GIF sans que personne la mesure.

## La boucle

1. Lancer la mesure (commande plus bas) sur l'image, puis sur le GIF ou le WebP qui en sort.
2. Regarder les planches de `--controle` : lignes rouges au sommet du crâne, au menton et aux pieds, lignes bleues aux joues.
   Une ligne mal posée est un défaut du script : le corriger, ne pas croire le verdict.
3. Agir selon le code. *Fini : code 0, ou chaque tête non jugée regardée à l'œil à côté du modèle et nommée à Voky.*

| Code | Sens | Suite |
|---|---|---|
| 0 | toutes les têtes attendues jugées, dans le seuil | montrer |
| 1 | au moins une tête ou un corps hors du seuil | refaire l'image ; jamais étirer ni écraser l'image entière pour passer |
| 2 | réglage ou appel fautif | corriger le réglage |
| 3 | rien de refusé, mais une tête non lue ou non jugée | la regarder à l'œil ; ce n'est pas un « bon » |

## Ce qui se mesure

- **Tête** : du sommet du crâne (sans les oreilles) au haut du trait du menton, sur la largeur, dans l'axe des yeux (±30°).
- **Corps** : hauteur de tête sur hauteur totale, debout seulement. Assis, penché, jambe levée : « corps non jugé », sans changer le code.
- L'écart se compte contre le modèle, mesuré par le même code à chaque lancement.
- Seuil : 10 % partout (Voky, 2026-12-20, « 2c »), réglable à part au repos (image fixe, image 1 d'une animation) et en mouvement (les suivantes).

## Le réglage du projet

Un JSON du projet ; `modele` se lit depuis le dossier du JSON, ou depuis `racine` s'il la nomme. Le modèle montre chaque personnage debout,
de face. Ces dessins sont d'un tiers : aucun ne se copie dans ce skill.

```json
{
  "racine": "..",
  "modele": "references/yier-et-bubu/turnaround/both/front-view.png",
  "personnages": {"yier": {"peau": "#FFFFFF"}, "bubu": {"peau": "#DCA68A"}},
  "seuils": {"repos": 0.10, "mouvement": 0.10}
}
```

## Les commandes

| Geste | Commande |
|---|---|
| Mesurer | `uv run -q --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/scripts/proportions_ours.py <image>… --reglage <projet>/….json --controle <dossier>` |
| Un seul ours sur l'image | ajouter `--personnages yier` (ou `bubu` ; `yier,yier,bubu` : deux Yier) ; sans l'option, les deux sont attendus |
| Essayer un autre seuil | `--repos 0.08`, `--mouvement 0.15` |
| Tester | `uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -q -p no:cacheprovider ${CLAUDE_SKILL_DIR}/scripts` |

## Ce que le script ne lit pas

- Un visage où un œil ou la bouche est caché, de profil ou de dos : « non lu ».
- Un menton caché des deux côtés par des pattes ou un objet : « non jugé ».
- Une tête de moins de 60 px de large : « non jugé ».
- Une scène entière (page, décor, texte) : des lettres blanches y passent pour des visages et un ours manqué peut ne pas se dire ;
  découper chaque ours d'abord (`isoler-par-redessin`, `cadrer.py`).
- Un ours accroupi sur deux jambes se lit debout : son écart de corps se regarde à l'œil.
- Les oreilles, les bras, les yeux et la place des traits du visage ne sont pas mesurés.
