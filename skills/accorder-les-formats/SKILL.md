---
name: accorder-les-formats
description: Vérifier que le bureau et le téléphone d'une même application ont le même design (conformité, cohérence, similitude entre les deux versions), écran par écran, côte à côte, puis accorder celui qui a pris du retard. Use when un format vient d'être refait, allégé ou corrigé sans l'autre, avant de proposer une mise en ligne, avant d'écrire « téléphone inchangé » ou « bureau inchangé », ou quand Voky trouve les deux versions trop différentes.
---

# Accorder les formats

Voky (2026-12-30), devant un calendrier épuré au bureau seulement : « là je crois que c'est un peu trop différent le design […] c'est
pas normal que ça soit trop différent, tu aurais dû voir toi-même ». Chaque juge avait noté son format à 8 ou plus : une bonne note
de chaque côté ne prouve pas que les deux se ressemblent.

Sorti de `noter-les-blocs` (Voky, 2026-12-30 : « C'est pas mieux de séparer les skills ? ») : la règle y était depuis le 2026-12-12, au milieu des notes, et n'a pas été suivie.

## Quand
- **D'office**, dans le passage même où un format change d'aspect : le changement se fait aux deux, puis ce contrôle.
- « Téléphone inchangé » ou « bureau inchangé » dans un plan est un signal d'alerte : le skill passe avant de continuer.

## Les étapes
1. **Référence** : le format que Voky a choisi en dernier. L'autre en reprend tous les choix (groupes et cartes, hiérarchie, couleurs secondaires, boutons
   pleins ou en contour, états plats, espaces, décisions de Voky), adaptés à sa largeur et à sa table des tailles (Voky, 2026-12-12 : « reprendre toutes les
   parties et tous les choix et tous les designs de la version desktop », et l'inverse).
2. **Paires** : les mêmes écrans, mêmes données, aux deux formats (`NN-nom-b.png`, `NN-nom-m.png`) : ouverture, plein, vide, chaque
   panneau, chaque fenêtre, chaque menu. `scripts/paires.py` les met côte à côte ; je regarde chaque planche de mes yeux.
3. **Juge neuf** sur les paires (rôle `juge-ui`), une réponse « pareil » ou « différent » par ligne et par écran :

   | Ligne | Pareil, si |
   |---|---|
   | Surfaces | mêmes cadres, traits et fonds pour un même objet (liste à plat des deux côtés, ou cartes des deux côtés) |
   | Contenu | mêmes éléments, même nombre d'objets montrés avant « voir tout » (un écart se justifie par la place, mesurée) |
   | Mots | même libellé sur le même bouton, mêmes phrases d'aide |
   | Boutons | même forme, même rôle plein ou en contour, même bouton principal |
   | Ordre | même ordre de haut en bas dans un bloc |
   | Alignement | titre, texte et boutons posés de la même façon |
   | Champs | même forme de champ |
4. **Accorder** à la cause (style commun, pas un réglage par format), puis repasser les paires jusqu'à zéro « différent ».
5. Les juges de chaque format (`noter-les-blocs`) repassent sur les écrans changés.

## Ce qui a le droit de différer
La mise en page (deux panneaux côte à côte ou l'un après l'autre), la table des tailles, un en-tête rangé dans un menu, une fenêtre en
pleine largeur. Une zone à toucher de 44 px s'obtient par une zone invisible autour du bouton : elle n'excuse pas un bouton deux fois plus haut.

*Fini : chaque écran a sa paire regardée, zéro « différent » non justifié, chaque écart gardé écrit avec sa raison.*
