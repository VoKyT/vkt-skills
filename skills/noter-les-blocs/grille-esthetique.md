# Grille du juge esthétique : est-ce beau, et est-ce à lui ?

revu le : 2026-12-31

Voky, 2026-12-31 : « il faudrait […] qu'il note aussi l'esthétisme, un juge esthétisme, et que la note minimale elle doit être minimum de 7 sur 10 […] que ça puisse
respecter toutes les règles de l'esthétique d'un design d'application mobile. Et d'ailleurs aussi web ».
Le juge UI compte les défauts et les normes ; un écran peut les tenir toutes et rester fade. Ce juge-ci note ce qu'il reste : la beauté et le caractère.
Il passe après les juges UI et UX, sur l'écran entier, puis une fois sur la planche de tous les écrans. **Seuil : 7.** Une beauté à 9 ne rachète pas une note UI ou UX sous 8.

**La note est le nombre de « oui » sur dix questions**, trois juges neufs, majorité par question (`accord.py`). Chaque réponse porte sa preuve, chaque « non » le geste qui en ferait un « oui ».
Le doute vaut « non ». Le juge reçoit : les captures écran par écran, le sujet et l'émotion voulue par le projet (une phrase), les décisions de Voky, et deux écrans d'applications ou de
sites reconnus du même genre. Il ne reçoit ni le code ni les notes d'avant.

| n | Question | Oui, si | Exemple de non |
|---|---|---|---|
| 1 | Retient-on une image ? | après trois secondes, image cachée, le juge nomme une chose précise de cet écran, qui tient à son sujet | « des cartes et un bouton » |
| 2 | Les couleurs vont-elles ensemble ? | une dominante, trois accents au plus, aucune teinte terne ou étrangère aux autres, photos comprises | un gris sale à côté d'un jaune vif ; cinq teintes à égalité |
| 3 | La composition tient-elle ? | l'œil suit un seul trajet (image, titre, action) ; ni moitié vide ni pavé dense, aucun alignement hésitant | tout le poids en haut, un grand trou en bas |
| 4 | Les images sont-elles belles ? | lumière, cadrage et netteté d'un professionnel, un seul monde d'une image à l'autre | visage coupé au front ; un objet en volume à côté d'un dessin plat |
| 5 | L'écriture est-elle dessinée ? | le texte dominant fait au moins 1,9 fois le texte courant, les coupes de lignes sont voulues, aucun mot seul en fin de titre | tout à la même taille ; « de » seul sur une ligne |
| 6 | Les surfaces sont-elles d'une même matière ? | arrondis, traits et ombres d'une même famille, lumière du même côté | trois arrondis différents, une ombre dure et une floue |
| 7 | Le détail tient-il au zoom ? | à 200 %, icônes, boutons et bords sont nets, finis, de la même main | une icône plus épaisse que ses voisines, un détourage sale |
| 8 | A-t-il son caractère ? | logo caché, on ne le prendrait pas pour une autre application ; aucun tic de page générée (dégradé violet, lueur, verre flou, émoji, pastille « Nouveau ») | un modèle tout fait repeint |
| 9 | Fait-il ressentir ce qu'il doit ? | l'émotion voulue par le projet se nomme sans l'avoir lue, ou se reconnaît parmi trois | une rencontre qui ressemble à une banque |
| 10 | Tient-il à côté des meilleurs ? | posé entre les deux écrans reconnus, il n'est pas le plus pauvre des trois, et le juge dit pourquoi | on devine tout de suite lequel est l'essai |

**Plafonds** : visage, main ou objet déformé, texte peint illisible dans une image : 4 au plus. Écran qui copie un écran reconnu : 4 au plus.

## Ce que vaut chaque note

| note | ce qu'on en dit |
|---|---|
| 0 | rien ne s'affiche |
| 1 | des éléments posés sans intention |
| 2 | laid au premier regard, plusieurs matières qui se battent |
| 3 | une seule chose réussie, le reste abîme |
| 4 | une image ratée ou une copie, on ne voit qu'elle |
| 5 | propre et fade : un modèle tout fait |
| 6 | agréable, mais on l'oublie |
| 7 | beau (seuil) : on le montrerait sans s'excuser, trois manques nommés |
| 8 | très beau : on s'y arrête, deux manques |
| 9 | remarquable : on le montre à quelqu'un, un manque |
| 10 | une référence : on voudrait savoir qui l'a fait |

## La planche de tous les écrans

Même grille, une seule note pour l'ensemble, avec deux conditions de plus pour 7 : les écrans sont visiblement de la même maison, et chacun se reconnaît sans lire. Un site et son application se
jugent aussi côte à côte, sur une planche commune.

## Rendu

`[{"ecran", "role": "esthetique", "reponses": [{"n", "oui": true|false, "preuve", "geste": "<si non>"}], "grave": "", "note": <nombre de oui, plafond compris>, "retenu": "<question 1>",
"emotion": "<question 9>", "idees": [], "non_vus": []}]`

Non encore examinée sur des écrans connus : au premier tour, deux écrans reconnus sont notés avec les nôtres, sans le dire ; notés sous 7, c'est la grille qu'on corrige.
