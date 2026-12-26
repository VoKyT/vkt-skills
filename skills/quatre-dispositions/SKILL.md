---
name: quatre-dispositions
description: Avant de dessiner une interface neuve ou refaite (écran d'app, atelier, page d'application), proposer quatre dispositions vraiment différentes en plans gris, les noter sur des critères de simplicité (gestes en un clic, boutons visibles, repère « où je suis »…), recommander la mieux notée, la montrer à Voky et la prendre d'office sans réponse en 15 min ; le style ne se pose qu'ensuite. Use when une nouvelle interface utilisateur est à concevoir, quand un écran se refait de A à Z, quand Voky trouve une interface trop compliquée ou demande « plusieurs dispositions », ou avant la première maquette d'une application.
---

# Quatre dispositions

Voky (2026-12-21) : « désormais, on va toujours proposer, quand on veut faire une nouvelle interface UI, […] 4 dispositions,
et ensuite, on choisit celle qui est recommandée » ; « la priorité numéro 1, c'est la simplicité […] tout doit être accessible
en un clic, mais tout ne doit pas être compliqué non plus » ; « il faut que tu cherches et que tu inventes les caractéristiques.
Et ensuite, ça formera des notations pour les 4 […] Et c'est ce qui donnera la recommandation ». Cas fondateur : l'atelier de
MyApp, trois styles refaits avant que la disposition soit pensée pour la simplicité.

## Ordre
1. **Le contenu d'abord** : la liste de ce que l'écran doit loger (fonctions, menu, repères) et les gestes à compter, tirée de la spec.
2. **Les principes de simplicité de cet écran** (6 à 10, chacun avec sa raison) : un repère « où je suis » fixe, un seul endroit
   qui montre l'ensemble, les actions courantes à une place fixe, une action principale colorée par zone, un plafond de boutons
   visibles, un repli à un clic au plus, rien ne bouge, même ordre au bureau et au téléphone.
3. **Quatre dispositions vraiment différentes** (pas quatre variantes d'une même), nommées en mots simples. Pour chacune : ce
   qu'on voit toujours, ce qui est caché et derrière quoi, les clics de chaque geste, comment on sait où l'on est, ses défauts.
4. **Plans gris** (fils de fer : boîtes étiquetées, vrais mots, une teinte « action principale », une « où je suis »), bureau et
   téléphone aux tailles de `regles/interface.md`, capturés et mesurés (0 débordement, 0 chevauchement).
5. **Les critères et les notes** : le tableau compare les quatre sur des critères cherchés et inventés pour cet écran, chacun noté
   sur 10 ; la recommandée est la mieux notée au total, jamais un goût. Critères de base, à compléter :
   | Critère | Ce qui se mesure |
   |---|---|
   | Gestes en 1 clic | gestes à 1 clic au plus sur le total, bureau et téléphone |
   | Geste le plus loin | clics du geste le plus profond |
   | Boutons visibles | cibles visibles hors liste (moins = mieux, sous le plafond des principes) |
   | L'essentiel se voit en entier | l'objet central (livre, mois, liste) visible sans ouvrir |
   | Repère « où je suis » | toujours visible, au même endroit |
   | Bureau et téléphone se ressemblent | même ordre, mêmes mots |
   | Place de la zone de travail | surface de la zone principale |
   | Clics depuis l'accueil | de la page d'accueil aux destinations clés |
   | Risque de se perdre | contenu caché, panneaux qui se remplacent |
   | S'adapte au nombre | objets entiers vus sans défiler avec 1, 3, 12 et 40 objets ; peu d'objets, de grandes cases ; beaucoup, des petites ; l'interface toujours visible |
6. **Montrer** dans un onglet du brouillon (`reference/artefact-brouillon.md`) : principes, les quatre plans (bureau et
   téléphone), le tableau des critères avec les notes, la recommandée en premier ; QCM `1a` = la mieux notée.
7. **Sans réponse en 15 min, la recommandée se prend d'office** (réveil `CronCreate`, Voky, 2026-12-21) : c'est l'exception
   voulue à « jamais d'office une disposition déjà vue », pour le choix entre ces quatre plans seulement.
8. **Le style après** : couleurs, motifs, polices et animations se posent sur la disposition choisie, sans en déplacer les
   places ; puis les juges (`noter-les-blocs`).

## Pièges
- Un plan dessiné avec trois objets seulement : il cache ce que devient la page quand il y en a quarante. Chaque plan d'une liste se
  dessine avec 3 et avec 12 objets, et la place vide n'est pas une faute en soi (MyApp, Voky, 2026-12-23 : « j'ai envie que
  on puisse avoir plein de livres […] plus il y a de livres, plus tu diminues les cadres »).
- Des notes sans leur calcul : dire à côté du total ce que vaut chaque critère, et si la note est mesurée ou estimée sur plan.
- Styler avant de choisir la disposition : chaque style refait coûte un tour (MyApp, 2026-12-21 : trois styles en 4 h).
- Quatre variantes d'une même idée : la comparaison ne départage rien.
- Un critère sans mesure (« plus clair ») : il ne note rien ; chaque note sort d'un nombre ou d'un oui/non.
- Contredire une décision de la spec sans le dire : la disposition qui l'écarte le nomme dans sa fiche et dans le QCM.
