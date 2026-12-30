---
name: filmer-l-application
description: Faire la vidéo d'une application en train d'être utilisée (un doigt touche, écrit, fait défiler), filmée image par image sur la vraie application avec des données inventées, puis posée sur la page de présentation du site. Use when Voky veut montrer aux visiteurs comment marche une application, demande « une vidéo de l'application qui fonctionne », une démonstration animée pour un site ou un store, ou quand un écran filmé a changé et que le film est à refaire.
---

# Filmer l'application

Voky (2026-12-29) : « c'est comme si elle était en train d'être utilisée […] pour montrer au client comment ça marche notre application. Et ça va donner
envie aux gens de le télécharger ». Né sur SixthApp (Flutter). Gratuit : aucun appel payant.

**La vraie application, jamais une maquette ni une vidéo générée** : le film dit ce que le visiteur aura. Chaque image attend que l'écran soit prêt, donc
aucune saccade, même sur un PC chargé.

## Les étapes

1. **Le parcours** : une histoire de 20 à 35 s pour donner envie (site, store), 60 à 90 s pour un tuto (§ Le rythme d'un tuto), 4 ou 5 gestes et les défilements, qui finit par le résultat que le visiteur veut (SixthApp : je veux cette figurine, un
   membre l'a, je propose, l'échange est fait, je note). Un objet et une personne suivis du début à la fin. Un délai réel se dit par un carton (« Quelques
   jours plus tard ») : sans lui, le film promet un échange immédiat.
   **Chaque page plus longue que l'écran défile sous le doigt avant qu'on y touche** (Voky, 2026-12-29 : « tu ouvres les écrans, après tu cliques sur le premier truc qui arrive […] j'aimerais
   bien aussi que tu scrolles […] un effet d'une application un peu vivante ») : ouvrir, défiler, s'arrêter une demi-seconde, puis toucher un objet que le défilement a amené. Une page au moins
   remonte. Le doigt glisse et s'arrête avant de lâcher : l'élan dépend de l'heure réelle et désaccorde les images.
2. **Les données** : inventées, tenues par le mode démonstration ou simulé du projet. Rien de réel (nom, adresse, agenda), aucun « Essai » dans un nom,
   une heure ronde de journée (l'heure du PC donnait « réponse avant 2 h 54 »), aucun visuel de marque.
3. **La prise de vue** :
   | Application | Outil |
   |---|---|
   | Flutter | un essai : `film.dart` (l'outil : `tap`, `type`, `scroll`, `card`, `hold`) et `film_site.dart` (le parcours), dans `~/projects/sixth-app/app/test/juges/` ; à copier, puis adapter l'ouverture |
   | Web | `scripts/filmer_web.py <parcours.json> <dossier>` ; son en-tête dit la forme du parcours, `init` pose le mode simulé avant la page |
4. **Répéter en images arrêtées** (`FILM_ARRETS=1` ou `--arrets`, 1 min) et regarder la planche, avant le film entier (Flutter : 775 images en 3 à
   15 min). Lancer le film en arrière-plan.
5. **Monter** : `scripts/monter.sh <dossier d'images> <sortie sans extension>` rend le MP4 (H.264, lisible partout, Safari compris), l'image d'attente
   et une planche d'une image par seconde. Regarder la planche entière.
6. **Poser sur la page** : dans un cadre de téléphone, au rapport exact de l'écran filmé ; `muted`, `loop`, `playsinline`, `controls` (une animation de plus
   de 5 s doit pouvoir s'arrêter), `preload="none"`, `poster`, `aria-label` qui raconte le film. Lecture lancée par script, sauf mouvement réduit.
   Les boutons des stores restent visibles à côté du film.
7. **Vérifier dans le navigateur**, bureau, téléphone et Safari : la vidéo avance (`currentTime`), rien ne déborde, mouvement réduit à l'arrêt.

## Le rythme d'un tuto
Voky (2026-12-30) : « tu ne laisses pas assez de temps à l'utilisateur pour réfléchir et comprendre […] en tant que nouvel utilisateur, je ne sais pas comment
utiliser l'application si le tuto vidéo va trop vite ». Le premier film (35 s pour 13 gestes) est refusé ; les durées ci-dessous en donnent 80 à 90.

| Moment | Durée |
|---|---|
| Premier écran, avant tout geste | 3 s |
| Le doigt va au bouton | 1 s |
| **Il s'arrête dessus avant de presser**, le temps de lire le bouton | 0,7 s |
| Après le geste, le temps de lire ce qui vient d'apparaître | 1 s pour trouver où regarder, puis 3 mots par seconde : 3 s au moins pour un écran neuf, 1,5 s après une fermeture |
| Une lettre écrite | 0,15 s |
| Un défilement | 2 s, puis 2 s d'arrêt |
| Un carton | 2,2 s |

Un film long se rend supportable par des étapes à toucher (chacune va à sa seconde), jamais en accélérant. Il se regarde une fois en entier, à vitesse réelle,
en se demandant à chaque geste « ai-je eu le temps de voir ce qu'il touche, puis ce que ça a fait ? » : une planche d'images ne montre pas le rythme.

*Fini : la planche est regardée sans défaut, le film est regardé à vitesse réelle, les images animées gardent leur vitesse (mesurée), chaque page longue y défile, le film joue sur l'aperçu aux deux formats, et le document du projet dit la commande qui le refait.*

## Pièges

- **Les images animées (GIF, WebP) s'emballent** : l'horloge arrêtée ne les tient pas, elles suivent l'heure du PC, et une image du film prend 0,3 à 0,7 s : 10 à 20 fois
  trop vite (Voky, 2026-12-30 : « le GIF il bouge sans arrêt, ça fait bizarre »). `filmer_web.py` les découpe et les montre d'après l'horloge du film. Contrôle : sur
  90 images de repos, l'animation change à sa durée d'origine (250 ms = toutes les 7 ou 8 images), pas à chaque image. Une `<video>` ou un fond CSS animé : pas encore tenu.
- Le doigt garde un fond transparent (0,35) : à 0,72, il cachait le mot du bouton touché.
- Flutter : décoder les images avant chaque prise (`precacheImage`), peindre les ombres (`debugDisableShadows = false`), charger la vraie police.
- Flutter : un libellé porte des espaces insécables ; chercher le texte sans elles, et seulement ce qui se touche (`hitTestable`).
- Web : `playwright` filme sa propre vidéo en basse qualité ; ici, l'horloge de la page avance image par image. Une page en `<canvas>` ou en vidéo :
  skill `open-3d-skills:frame-capture`.
- Web : essayé sur une page témoin (minuterie, animation, saisie, défilement) et deux pages publiques, 2026-12-29 ; pas encore sur un parcours connecté.
- **Un défilement qui ne bouge pas la page passe inaperçu** : le doigt partait sur le pied fixe. Le faire partir du milieu de la page, et comparer
  l'image d'avant et celle d'après (SixthApp, 2026-12-30).
- **Suivre un seul objet du début à la fin** (la figurine voulue est celle qu'on reçoit), et donner à chaque objet montré son dessin ou sa teinte : le même
  dessin sous trois noms fait croire à une erreur. Chaque photo montre ce que son nom dit (« Boîte » : une boîte).
- **L'image d'attente n'est pas la première image** : prendre celle où l'écran est le plus parlant ; elle se voit avant la lecture et en mouvement réduit.
- `monter.sh` règle la qualité à 23 ; à 27, le film d'une application perd 30 % de son poids sans différence visible.
- L'application change : le film ment. Le refaire quand un écran filmé change.
