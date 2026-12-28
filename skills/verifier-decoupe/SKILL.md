---
name: verifier-decoupe
description: Vérifier qu'une découpe de décor en calques est parfaite, sans miette ni oubli, en boucle jusqu'à zéro défaut. Use when decor-en-calques vient de découper une page (il l'appelle à la fin de chaque découpe), avant de montrer des calques à Voky, ou quand Voky signale un calque mal découpé, une miette qui bouge avec un élément, un signe d'expression oublié ou un élément qui touche l'interface en bougeant.
---

# Vérifier une découpe

Voky (2026-11-20) : « un skill vérificateur […] appelé par le découpeur à chaque fin de tâche, et ça continue en
boucle jusqu'à ce que le découpage soit parfait ». Rien ne se montre avant le code 0.

## La boucle

1. Lancer l'analyseur : `uv run -q --with Pillow --with numpy --with scipy python ${CLAUDE_SKILL_DIR}/../decor-en-calques/scripts/verifier.py <page.png> <fond.png> <dossier>`.
   Lire TOUTE sa sortie, liste « à regarder » comprise : ne rien filtrer (des traits oubliés y sont restés cachés une fois).
2. Pour chaque défaut, corriger la cause, jamais le symptôme, puis relancer la découpe (`decouper.py`) et l'analyseur.
3. Regarder `planche-calques.png` en entier : chaque calque sur orange, rien qui ne soit l'élément et ses signes.
4. Recommencer jusqu'au code 0. Seuls se nomment, sans se corriger, les écarts justifiés : grand groupe fixe,
   élément d'une scène fixe, paire écartée au montage. Une coupe nette ou une miette ne se garde jamais.
5. Un élément qui ne se découpe pas proprement après correction reste fixe au fond (`--ignorer`), et ça se dit.

## Ce que l'analyseur signale, et la correction

| Défaut | Correction |
|---|---|
| élément collé à un bandeau ou à des nuages voisins (BiRefNet lancé sur la page entière) | détourer sur une bande recadrée de la référence |
| détourage au calcul raté : dessin hors d'un verre uni, ou qui touche un voisin (pointe de bulle contre une tête) | passer à un redessin seul (`isoler-par-redessin`), sans répéter le détourage |
| oubli : morceau du décor qu'aucune zone ne couvre | une zone de plus (relancer `inventaire.py`) |
| signe oublié : petit morceau qui flotte près d'un calque | il rejoint son calque (traits, étincelles, gouttes) : zone trop petite ou morceau sorti d'elle |
| miette : morceau détaché emporté par un calque | bout de ciel, ombre de nuage fondue, morceau loin : `decouper.py` le retire ; sinon resserrer la zone ou la boîte voisine |
| voisin : calque hors de son territoire | il porte un bout d'un autre élément (anneau, sac d'une montgolfière voisine) : `decouper.py` l'y tient, relancer `inventaire.py` |
| incomplet : moins de 90 % de son élément | un morceau perdu (corps blanc parti avec un nuage ?), ou une ombre de nuage que le détoureur ne voit pas : `--ignorer` |
| coupe nette : bord droit contre une boîte | boîte d'interface trop grande ou trop basse : la resserrer |
| coupe nette : bord de la zone | zone trop petite : l'élargir |
| mouvement : un calque touche l'interface en bougeant | sa vie l'y mène (balayé par elle, contre les boîtes élargies de 2 px) : une autre vie (`flotte-cote` entre la barre et un bloc, `flotte-bas` sous la barre) ou un décalage, dans `montage.json` |
| fond : un bout de ciel ou de nuage collé au calque | `decouper.py` le retire (`commun.bouts_de_fond`) ; resté : la zone ou la boîte voisine |
| mouvement : un calque se détache du bord de la page en bougeant | une vie qui glisse le long du bord (`flotte-bas` contre un bord gauche ou droit) |
| trop proches : deux calques à moins de 384 px | le décalage de l'un s'écrit dans `montage.json`, que l'analyseur relit (code 0 aux places du montage) ; sinon le retirer |
| à regarder : bordé par le calque | le fond vu à travers lui (ciel entre des cordes) : le regarder, ce n'est pas un défaut ; « ni signe ni bordé » : une tache du fond |
| grand : calque de plus de 75 % de la largeur | il reste au fond, fixe |
| reflet : un trou blanc percé dans un œil ou un objet vif (BiRefNet le prend pour du fond) | `decouper.py` le rend au calque (`commun.reflets` : sous 600 px, blanc, pourtour sombre, ou coloré derrière un halo pâle si le blanc n'est pas froid) ; relancer la découpe |
