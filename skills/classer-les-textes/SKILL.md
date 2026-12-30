---
name: classer-les-textes
description: Regarder chaque texte d'une application ou d'un site et juger s'il est dans la bonne classe, le bon niveau H (H1 à H7) et la bonne graisse (900, 600, 300), puis proposer de le monter, le descendre, changer sa graisse, ou de créer, fusionner ou corriger une classe, en images avant / après. Use when la table des tailles ou des graisses change, quand une application n'a pas encore eu ce contrôle, quand Voky demande si un texte est « dans le bon H » ou trouve un texte trop gros, trop petit, trop gras ou trop pâle, ou quand le juge UI signale un texte pris pour un titre.
---

# Classer les textes

Voky, 2026-12-27 : « Si on doit créer des nouvelles classes, ou mettre à jour une classe, ou transférer ces classes en un H inférieur ou un H supérieur
[…] Pareil pour les styles […] un H6, il peut descendre en H7 si le H7 il est en 900 […] C'est le juge UI qui doit penser à ça ».

**Classe** : une sorte de texte (« prix d'une carte »), qui porte un **style**, un H et une graisse. La table des 21 styles, leurs contextes et les classes
communes vivent dans `~/.claude/regles/interface.md` ; ce skill dit comment y ranger des textes. Les niveaux que Voky a choisis dans un projet (son
`CLAUDE.md`) se gardent ; en proposer un autre se fait devant lui, en le disant.

## Les étapes

1. **Relever.** Site : `node ${CLAUDE_SKILL_DIR}/releve-textes.mjs <url> <dossier> <route>…`, sur les pages déjà construites. Il range les
   textes par sorte dans `sortes.md`, liste les suspects et capture chaque page. Application : la liste des classes de texte du code et une capture par écran.
   *Fini : chaque écran, bureau et téléphone, est dans le relevé, `RATÉ` vide.*
2. **Juger, l'image d'abord.** Le juge UI regarde chaque capture sans le relevé et dit, ligne par ligne, ce qu'est le texte (`noter-les-blocs/grille-ui.md`) ;
   puis il ouvre le relevé et pose les quatre questions ci-dessous à **chaque sorte**, suspecte ou non.
   *Fini : chaque ligne de `sortes.md` porte « garder » ou un geste, avec sa raison.*
3. **Fabriquer l'avant / après** de chaque geste dans le navigateur (style posé en JavaScript sur la page déjà construite), bureau et téléphone. Regarder :
   un geste qui fait déborder, passer un titre sur une ligne de plus ou perdre la hiérarchie se retire, même si la table le demandait.
   Avant la capture d'après, cacher puis remontrer `body` : sans cela, l'ancien texte reste peint en fantôme sous le nouveau (ACME, 2026-12-27).
4. **Montrer à Voky**, un onglet du brouillon, une question par famille de gestes (pas par texte). Rien ne change dans le code avant sa réponse.
5. **Appliquer à la classe**, à sa seule source, puis relancer le relevé.
   *Fini : chaque écart restant est dit ou voulu par Voky ; la table des contextes a reçu les cas neufs.*

## Les quatre questions, dans l'ordre

1. **Qu'est-ce que c'est ?** Titre, chiffre, geste, état, nom de champ, texte, note : le rôle donne la graisse. Ce qui doit accrocher l'œil 900 (titre, bouton plein, choix fait), ce qui se lit
   et le bouton blanc 600, ce qui accompagne 300. Une ligne qui mêle deux rôles se coupe : « À partir de » 300, « 1 920 € » 900, « (8 h) » 300.
2. **Que voit-on avant et après lui ?** Le H se juge contre les voisins, jamais seul : un titre dépasse ce qu'il annonce, deux textes voisins de rôles
   différents ne portent pas le même style.
3. **A-t-il la place ?** Compter les lignes au téléphone, dans la carte la plus étroite et dans la langue la plus longue.
4. **Ses semblables ont-ils le même style ?** Même rôle sur une autre page : même classe.

## Monter, descendre, changer de graisse

Encre et largeur d'une même phrase, H7 600 = 1 (Nunito, mesuré le 2026-12-27 ; une autre police se remesure) :

| | 300 | 600 | 900 |
|---|---|---|---|
| **H5** | encre 2,5 · largeur 1,9 | 3,8 · 2,0 | 6,3 · 2,1 |
| **H6** | 1,3 · 1,35 | 2,0 · 1,4 | 3,2 · 1,5 |
| **H7** | 0,65 · 0,97 | 1 · 1 | 1,6 · 1,07 |

Un niveau vaut le double d'encre ; de 300 à 900, deux fois et demie. **Un H plus petit en 900 pèse donc plus que le H du dessus en 300, sur 21 % de largeur
en moins.** Le même échange vaut à tous les niveaux (H2 vers H3, H5 vers H6).

| Ce qu'on voit | Geste |
|---|---|
| un texte court qu'on doit repérer, serré, ou qui passe à 3 lignes et plus | descendre d'un H, en 900 (H6 600 ou 300 → H7 900) |
| une légende ou un sous-titre aussi fort que ce qu'il accompagne | garder le H, passer en 300 ; encore trop fort, descendre d'un H en 600 |
| un paragraphe à lire, petit dans un grand panneau vide | monter d'un H, en 600 (H7 → H6), 75 caractères par ligne au plus |
| un titre de même taille que son texte, seulement plus gras | monter le titre d'un H ; sans place, descendre le texte s'il n'est pas déjà en H7 |
| plus de trois 900 dans une carte | garder le titre, le chiffre et le geste ; les noms de champ passent en 300, leurs valeurs en 600 |
| deux titres de rangs différents au même style | descendre celui qui dépend de l'autre |

Un titre de carte peut descendre en H7 900 quand un fond, une pastille ou un filet le distingue déjà de son texte ; sinon il reste au-dessus de lui. Ce qui se
touche garde sa zone de 44 px quand son texte rapetisse.

## La classe, elle aussi, se juge

- **Créer** quand un rôle n'a pas de classe et paraît à deux endroits au moins ; son nom dit ce qu'est le texte (`prix-carte`), jamais son style (`gras-h6`).
- **Changer le style de la classe** quand tous ses textes ont le même défaut.
- **Sortir un texte vers une autre classe** quand lui seul a le défaut : il n'avait pas le bon rôle.
- **Couper** une classe qui sert deux rôles ; **fusionner** deux classes de même rôle. Deux rôles au même style gardent deux classes.
- **Un H différent au bureau et au téléphone** est un défaut, sauf s'il est voulu par Voky et écrit.

## Qui

Une application : le maître relève et montre ; un juge UI par groupe d'écrans (rôle `juge-ui`, `~/.claude/reference/choix-agents.md`), un seul d'abord, contrôlé, puis
les autres. Son brief porte ce fichier, `regles/interface.md`, les captures, `sortes.md` et les niveaux choisis par Voky. Il rend, par sorte :
`sorte | style actuel | garder ou geste | style proposé | raison (ce qu'on voit) | où`. Le maître regarde lui-même chaque avant / après.
