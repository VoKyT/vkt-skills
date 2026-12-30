# Grille du juge UX : ce qui se comprend

revu le : 2026-12-29

Le juge UX note chaque bloc sur 10, en note entière, plus un bloc `écran entier` pour le parcours, d'après la ligne ci-dessous
dont **toutes** les conditions tiennent (la plus haute). Il se met à la place de quelqu'un qui ouvre l'écran pour la première
fois, sans la conversation : à chaque bouton, signe et état, il se demande « est-ce que je sais ce que ça fait, ce qui se passe et
ce qui va se passer ? ». Il compte les défauts par gravité (définis dans le brief de `SKILL.md`), puis lit la ligne. Seuil :
**plus de 7,5, donc 8**. Le 7 se gagne sans défaut visible ; 8 et plus demandent des qualités en plus. Règles citées : `CLAUDE.md`
§ Vérification (« Toute application guide son utilisateur ») et § Tout signe porte sa clé.

## Les défauts UX, par gravité

- **Grave** (il ne peut pas faire ce pour quoi il vient, ou il se trompe) : action principale introuvable, ou dont le nom ne dit
  pas ce qu'elle fait (« Lancer la nuit maintenant, je sais même pas il sert à quoi », 2026-12-19) ; impasse (aucun moyen
  d'avancer ni de revenir) ; erreur sans cause ni issue (« Lecture impossible » sans dire quoi faire) ; action qu'on ne peut pas
  défaire, sans confirmation.
- **Visible** (il hésite) : bouton secondaire au nom vague (« OK », « Valider » sans son objet) ; signe sans clé (pastille,
  couleur, icône seule, abréviation qui porte du sens) ou clé qui ne nomme pas tous les états ; état vide muet (liste vide sans
  phrase ni action) ; attente de plus d'une seconde sans signe ; écran à plusieurs boutons sans bouton « i » qui les décrit ; ce
  qui suit un clic non dit (« Proposer » : à qui, quand ?) ; étape suivante à deviner (« un créneau proposé : et après ? »,
  agent neutre, 2026-12-16) ; fonction présente dans un format et absente de l'autre (le jour touché qui n'existait qu'au
  téléphone, 2026-12-18).
- **Léger** (il comprend, mais relit) : jargon ou anglicisme que l'utilisateur n'emploie pas (« sync », « token ») ; deux mots
  pour la même chose sur l'écran ; aide « i » qui oublie un bouton ; retour d'une action trop discret (confirmation partie en
  moins de 2 s, sans trace).

Un état que le juge n'a pas sous les yeux (vide, attente, erreur, aide « i » ouverte) n'est pas un défaut : il le liste dans
`non_vus`, et la note s'arrête à 8 tant qu'un état de l'écran reste non vu.

## Combien de choix par écran ?

Voky, 2026-12-29 : « pour les body mobiles, ce sera 10 choix maximum », puis, pour le bureau : « on va diviser en deux la partie droite et partie gauche […] 10 interactions à gauche et
10 interactions maximum à droite […] Quand il y a trop d'informations à gauche, moi, je trouve ça bof ». Remplace 20 sur tout le corps.
Voky, 2026-12-30 : « à part les interactions qui sont répétitives, par exemple les jours du calendrier, ça compte pas » ; puis « je voulais pas dire moins de 10, je voulais vraiment dire 10 maximum ». Donc 10 est accepté, 11 refusé.
Un écran trop rempli fait peur à qui le découvre. Chiffres de Voky : aucune source n'en donne pour un écran entier.

| Corps de l'écran | Téléphone | Bureau, moitié gauche | Bureau, moitié droite |
|---|---|---|---|
| Choix au plus | **10** | **10** | **10** |

- **Où couper, au bureau** : entre les deux panneaux quand l'écran en a deux, sinon au milieu du corps. Un choix compte du côté où est son centre ; posé à cheval sur la coupe, il
  compte des deux côtés. Un côté peu rempli ne rachète jamais l'autre : 12 à gauche et 4 à droite, écran refusé.

- **Ce qui se compte** : tout ce qui se touche dans le corps (bouton, lien, champ, onglet), même éteint, **compté écran par écran en défilant** : la limite vaut pour chaque
  hauteur d'écran, pas pour la page entière (Voky, 2026-12-29 : « Quand tu scrolles à l'écran suivant, est-ce qu'on voit aussi 10 interactions possibles ou est-ce qu'on en voit toujours plus »).
- **Ne se compte pas** : l'en-tête et le pied de page (« des zones qu'on aura déjà mémorisées »).
- **Ne compte pas non plus** : les répétitions que tout le monde connaît, jours du mois et jours de la semaine (Voky, 2026-12-30).
- **Compte pour un** : un groupe de choix semblables (une liste de livres, une rangée d'onglets, un même
  bouton répété sur chaque ligne) ; un menu fermé, quel que soit son contenu. Ouvert, le menu ou la fenêtre est un écran à part, compté seul.
- **Ne se groupe pas** : des champs ou des boutons différents rangés dans un même cadre ; un cadre n'est pas un groupe. Dans le doute, compter un par un et le dire.
- **Au-delà de la limite, d'un seul côté suffit : défaut visible**, donc 6 au plus au bloc `écran entier`. Le juge écrit la liste comptée et ce qui irait derrière un bouton ou un autre écran, le moins
  utilisé d'abord. Cacher un geste courant pour faire le compte est un défaut **visible** aussi.

**Fini sur une application** : `python3 ~/.claude/bin/journal-skills.py fait <projet> choix-par-ecran "<écrans, vues, dépassements>"` ; `etat <projet>` avant de recompter.

## Ensuite : les écritures et la présentation guident-elles ?

Même question que le juge UI (Voky, 2026-12-27, `grille-ui.md`), posée du côté de la compréhension : parmi les 21 styles, celui de chaque texte mène-t-il l'œil dans
l'ordre utile (où je suis, ce que je peux faire, ce qui vient ensuite) ? Le juge écrit les trois premiers textes que l'œil attrape, puis les trois dont l'utilisateur a besoin.
Il compare ensuite une autre présentation du même contenu. **Un autre style ou un autre ordre qui ferait comprendre plus vite : la note s'arrête à 7**, avec le geste exact et
l'hésitation qu'il enlève ; comparaison non écrite, 7 aussi. Mêmes exceptions que l'UI : choix de Voky, propositions déjà écartées.

## L'échelle

| note | ce qu'elle vaut | conditions (toutes) | référence |
|---|---|---|---|
| 0 | inutilisable | on ne comprend pas à quoi sert le bloc ni comment s'en servir | écran sans titre ni libellé, que des icônes muettes |
| 1 | perdu | 3 défauts graves ou plus | boutons aux noms internes, erreur muette, aucune issue |
| 2 | bloquant | 2 défauts graves | « Lancer la nuit maintenant » incompris et une erreur sans issue |
| 3 | trompeur | 1 défaut grave et 3 visibles ou plus | action principale incomprise, pastilles sans clé, liste vide muette, pas de « i » |
| 4 | risqué | 1 défaut grave, 2 visibles au plus | « Lancer la nuit maintenant » seul défaut grave, le reste clair |
| 5 | hésitant | aucun grave, 3 visibles ou plus | pastilles de couleur sans clé, « Valider » sans objet, attente sans signe |
| 6 | presque clair | aucun grave, 1 ou 2 visibles ; ou aucun visible et 4 légers ou plus | une seule pastille sans clé sur un écran par ailleurs clair |
| 7 | clair | aucun grave ni visible, 3 légers au plus | tout se comprend, mais « sync » et une confirmation trop brève font relire |
| 8 | guidé (seuil) | aucun grave ni visible, 1 léger au plus ; **et** l'écran dit où l'on est, ce qu'on peut y faire et ce qui vient ensuite (titre, phrase d'aide ou bouton « i » qui décrit chaque bouton) ; **et** chaque bouton dit son effet par son nom (verbe et objet) ; **et** aucun style ni ordre qui ferait comprendre plus vite, comparaisons écrites | un écran dont le « i » ouvre la description de chacun de ses boutons, et dont le bouton principal dit « Proposer ce créneau » |
| 9 | rassurant | aucun défaut ; chaque état de l'écran (vide, attente, erreur, réussite) vu, avec sa phrase et son action ; chaque signe a sa clé visible à côté ; chaque action dit ce qui va se passer avant le clic et confirme après | Gmail : « Message envoyé » avec « Annuler » juste après l'envoi |
| 10 | évident | 9, **et** un débutant ferait le parcours de bout en bout sans aide ni hésitation, **et** le juge ne trouve rien à proposer | le paiement Stripe Checkout : chaque champ expliqué, chaque erreur dit sa cause et sa correction sur place |

## Ce que le juge rend

La note entière, le texte de sa ligne (`ligne`), la preuve (les défauts comptés par gravité, chacun avec le libellé ou le signe
en cause et la question que l'utilisateur se pose, et pour 8 et plus les qualités constatées), les états non vus,
`choix` (`{"compte", "limite", "liste", "a_ranger"}` pour le corps de l'écran ; au bureau, un par côté : `{"gauche": {…}, "droite": {…}}`),
`styles` (les trois premiers textes vus, les trois utiles, le geste s'ils diffèrent) et `presentation` (l'autre façon comparée, la meilleure des deux, raison).
