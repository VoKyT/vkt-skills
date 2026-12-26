---
name: enquete-profil-metier
description: Enquête de marché sur un profil métier, vérifiée par un agent neuf qui garde l'utile et enlève le reste, puis textes de sa page de profil en français et en anglais. Use when un nouveau profil entre dans l'offre et sa page est à écrire, quand Voky demande ce qu'une page de profil doit afficher pour convaincre un recruteur, ou quand une page de profil se refait d'après le marché.
---

# Enquête d'un profil métier

Ce qu'une page de profil dit pour qu'une entreprise recrute ce profil se **mesure** sur le marché, puis se **vérifie** par un
regard neuf (Voky, 2026-11-26 : « Si c'est pas trop important, on enlève. Si c'est vraiment utile, on garde. »). Né sur les six
profils d'ACME, le 2026-11-26.

```
 0      structure de la page      décidée ? sinon un agent neuf la juge, en lecture seule
 0 bis  profil neuf               ses entrées au QCM, son panneau, les outils de son métier interdits
 1      chercheur, un par profil  ─► rapport : E1…En par section, chacun sa preuve
 2      vérificateur neuf         ─► verdict : garder ou enlever, deux manques au plus, « ### Liste finale »
 3      maître                    ─► affirmations sur le dépôt revérifiées, relevé rangé, relayé à Voky
 4      rédacteur, un par profil  ─► textes FR et EN, clés exactes
 5      maître                    ─► fusion, contrôles, page de relecture, QCM
```

- Les étapes 1, 2 et 4 tournent en agents **neufs** (type de la ligne du rôle : `general-purpose` aux étapes 1 et 2, pour le web,
  `ouvrier` à l'étape 4 ; sans `name` : un nom ferait un coéquipier), un par
  profil, lancés ensemble : aucun ne voit la conversation ni le travail d'un autre, c'est ce qui les rend objectifs. Briefs :
  [briefs.md](briefs.md), à recopier en remplaçant les champs `{…}`. Chaque lancement s'annonce en une ligne, chaque fin se relaie.
- Leurs dossiers : `<dépôt>/paillasse/recherche-profils/<slug>` (chercheur, vérificateur) et `<dépôt>/paillasse/textes-profils`
  (rédacteur), la surface de travail du dépôt, non suivie par Git. Un dossier temporaire s'efface au redémarrage et laisserait
  les relevés pointer dans le vide.
- Le skill tient lieu de plan (`CLAUDE.md`, « Une demande ») : ses étapes se cochent sous l'ID de la demande dans
  `taches_ia/<jour>`, et chaque étape finie se committe sur la branche de la demande.

## Les entrées, chez ACME

| Quoi | Où |
|---|---|
| Panneaux de Recrutez (étiquette, puces, étapes, couleur), phrases courtes | `refonte/contenu/profils.md`, « ## Écran 2 » et « ## Phrases courtes », et `profils.en.md` |
| Textes de chaque page, bloc commun en tête | les mêmes fichiers, « ## Pages de profil » |
| Faits déjà vrais (contrat, préavis, essai facturé, lieu, fin de mission, assurance, droits cédés) | `refonte/contenu/faq.md` |
| TJM, formats, garanties | décidés par Voky seul ; la ligne « TJM » de chaque page |
| Interdits | `refonte/interdits.json`, tenus par `npm run refonte:interdits` (depuis `app/`) |
| Tests du contenu | `refonte/montage/test_commun.py` |
| Couleurs, symboles et lots des dessins | `refonte/montage/prompts_pages.py` (`TEINTES_EN`, `SYMBOLES`, `LOTS_PROFILS`) |

## 0. La structure de la page

- La structure retenue tient en huit sections, écrites ici seulement (les briefs les recopient) : les sept du bloc commun et « Le prix »
  (Voky, 2026-12-01). Une page neuve la reprend.
  1. Quand faire appel à ce profil, et quand s'en passer.
  2. Ce que nous prenons en charge, chaque mission avec ce que vous recevez.
  3. Un exemple de livrable.
  4. Comment le profil rejoint votre équipe, et qui fixe les priorités.
  5. Le prix : le TJM en vedette, avec les formats, l'essai et la facturation.
  6. Le cadre : le lieu, le contrat et les garanties.
  7. Renfort, recrutement ou agence ?
  8. Vos questions : les deux questions du profil.
  Avant : six sections (Voky, « 1a », 2026-11-26).
- Si elle doit changer : un seul agent neuf, en lecture seule, reçoit les faits et la liste des sections **sans les verdicts du
  maître** ; il lit au moins cinq pages du marché et juge chaque section par famille de profils (brief « Structure »).
- *Fini quand : un verdict par section et par famille, avec ses sources lues.*

## 0 bis. Un profil neuf

- Un QCM à Voky : son nom en français et en anglais, son slug, les trois puces de son panneau (ses missions), son TJM, sa
  couleur, le symbole de son métier, son lot de dessins.
- Son panneau dans « ## Écran 2 » des deux fichiers, à sa place : les pages de profil suivent l'ordre des panneaux
  (`test_pages_de_profil`). Sa ligne dans « ## Phrases courtes », dans les deux langues.
- Une couleur neuve prend son nom dans `TEINTES_EN` et dans `test_une_couleur_par_profil` ; le symbole va dans `SYMBOLES`, le
  lot dans `LOTS_PROFILS`.
- Les tests et prompts figés au nombre de profils se mettent à jour : `test_sous_sections_des_profils`,
  `test_une_couleur_par_profil`, la liste de `test_un_tjm_par_profil` ; « exactly six ghosts », l'équipe de Projets dans
  `prompts_pages.py` ; `compose-recrutez.py`.
- Les outils et logiciels du métier entrent dans `refonte/interdits.json` (`technologies`), puis le garde-fou se fait échouer
  exprès sur l'un d'eux. Un logiciel qui porte un mot courant (Tableau, Spring) va aussi dans `casse_exacte` : « tableau de
  bord » reste permis.
- Les pistes du chercheur se prennent dans les « Pages lues » du relevé d'un profil voisin.
- *Fini quand : Voky a répondu, le panneau et la phrase courte existent dans les deux langues, le garde-fou a échoué sur un outil du métier.*

## 1. Le chercheur

- Brief « Chercheur », `sonnet`, effort `medium`. Chacun écrit dans son seul dossier, ses scripts compris : deux chercheurs qui posaient leurs
  outils dans un dossier commun se sont écrasés l'un l'autre.
- Malt, Toptal et Go Fractional refusent la lecture automatique : la page se lit par WebFetch, qui rend un résumé, et le rapport
  le dit ; une page non lue ne se cite pas.
- *Fini quand : `rapport.md` existe, chaque affirmation sur une page porte son URL, « Pages lues » donne chaque page et son texte brut.*

## 2. Le vérificateur neuf

- Lancé dès qu'un chercheur rend, sans attendre les autres ; brief « Vérificateur »,
  `sonnet`, effort `medium`.
- Il relit lui-même au moins trois pages citées : ce qu'un rapport attribue à une page est une affirmation (un délai de
  présentation pris pour un délai de démarrage, un chiffre d'affaires de freelance pris pour un budget client).
- Un point juridique soulevé se lit sur une source officielle (`code.travail.gouv.fr`, `service-public.gouv.fr`, `legifrance.gouv.fr`)
  et se rend comme une lecture des textes, pas un avis.
- *Fini quand : un verdict « garder » ou « enlever » par élément avec sa raison, les pages relues et ce qu'il y a trouvé, et la
  liste finale sous le titre « ### Liste finale », que le rédacteur lit.*

## 3. Le maître range

- Chaque affirmation sur notre dépôt se relit de sa main. Un « manque » est souvent déjà dit par la FAQ (le lieu, la passation, ce
  qu'un rôle fait) : le reprendre et le dire, sans question à Voky.
- `python3 ${CLAUDE_SKILL_DIR}/scripts/assemble.py <dossier du profil> <slug> "<nom>" <dépôt> [AAAA-MM-JJ] [ID]`
  range la vérification puis le rapport en un relevé à la racine, `releve-marche-page-profil-<slug>.md`, daté « Consulté le »
  comme le corpus de la racine.
- Sous « Consulté le », une ligne « Note de suivi : » dit ce que le maître a corrigé et ce que Voky a répondu : un point confirmé
  ne revient pas au QCM de l'étape 5.
- Relayer à Voky : un tableau (pages lues, gardés sur proposés, exemple de livrable, manques) ; les points juridiques en tâche
  manuelle (`taches_manuelles/<jour>`) ; le coût mesuré dans les DETAILS de la demande.
- *Fini quand : relevé commité, tableau envoyé, chaque fait que seul Voky connaît posé au QCM.*

## 4. Le rédacteur

- Brief « Rédacteur », `sonnet`, effort `medium`. Le bloc commun de « Pages de profil » (titres, étapes de l'arrivée, cadre, comparatif)
  s'écrit une fois : le brief le donne pour que le rédacteur ne le redise pas.
- *Fini quand : le fichier porte `## FR`, `## EN` et `## Choix et doutes`, chaque clé dans l'ordre, chaque commentaire sur la ligne
  de sa clé.* Le garde-fou passe à l'étape 5, sur les fichiers de contenu : « Choix et doutes » peut nommer un logiciel.

## 4 bis. Le schématiseur

- Ce que l'écran 2 d'une page de profil montre s'écrit avant toute image (Voky, 2026-12-01 : « il faudra redemander cet
  algorithme » pour un profil neuf) : par section, le nombre de cases, les clés de texte de chaque case et la scène fixe de son
  image. Les huit sections du § 0 (« Vos questions », « Titre 7 », est une section à part entière, Voky 2026-12-01 ; « Le prix » est le « Titre du prix »), une par image de l'écran 2 en quatre (`maquette-par-reference`). Brief « Schématiseur », `sonnet`, effort `medium`, un agent neuf par profil, après la validation de ses textes ; le premier profil
  seul, puis les autres ensemble, le brief corrigé de ce que la première relecture a appris.
- Le brief ne donne aucune scène en exemple : un exemple de Voky ne s'écrit pas, il serait recopié.
- Rangement : `python3 ${CLAUDE_SKILL_DIR}/scripts/fusionne.py --schemas <slug>-schemas.md refonte/contenu/profils.md "<nom>"`,
  clés « - Schéma, <titre de section> : … » sous « ### <nom> » de « ## Pages de profil », en français seul (l'anglais pose ses textes
  sur la même image) ; une refusion des textes les garde. La page de relecture (`page_textes.py`) les montre sous chaque section.
- Relire de sa main : chaque clé du profil portée par une case et une seule ; une scène propre au métier, fixe, sans logo ni
  nombre ; aucune scène venue d'un exemple de Voky. Puis la page publiée, et le QCM.
- Ensuite, `maquette-par-reference` peint l'écran 2 depuis les textes et les schémas, en quatre images (prompts
  `ecran2-fiche-<clé>-s12`, `-s34`, `-prix`, `-s567`).
- *Fini quand : huit lignes « Schéma, » par profil (sept sections et « Le prix »), rangées, relues, validées par Voky.*

## 4 ter. Le relecteur (sur demande)

- Un agent par profil, jamais un par section : un rédacteur qui voit toutes les sections évite les redites entre elles et garde les
  motifs d'une section à l'autre ; six agents qui ne se voient pas en feraient plus (Voky, 2026-12-01, « 11a »).
  C'est la qualité qui borne ici, pas les jetons ; les profils, eux, partent tous ensemble.
- Un relecteur neuf par profil relit section par section (brief « Relecteur », `sonnet`, effort `medium`) quand un défaut a été vu ou qu'un profil
  neuf arrive ; mesuré : un agent de ce coût ≈ 100 000 à 140 000 jetons, la réflexion plus que la lecture.

## 5. Le maître fusionne

- `python3 ${CLAUDE_SKILL_DIR}/scripts/fusionne.py <fichier rédigé> refonte/contenu/profils.md refonte/contenu/profils.en.md "<nom>"`
  range les clés sous « ### <nom> » dans les deux langues, la ligne TJM gardée. Un profil neuf reçoit sa sous-section, et sa ligne
  TJM s'écrit sous sa phrase, en HT, donnée entière : `- TJM : 400 € HT par jour`, `- TJM : €400 per day, excl. VAT`. La page la montre
  « 400 €* » sur l'objet du prix, la « Note du prix » du bloc commun juste dessous (« * HT, hors taxes (TVA de 20 % en plus) ») : « excl.
  VAT » allongeait l'anglais (Voky, « 1d », 2026-12-02 ; le TTC de « 16b » est défait). Chez ACME, `commun.prix_affiche` coupe le
  TJM, seule source du montage et du prompt de l'image du prix.
- Relire chaque texte de sa main, sur les écarts déjà vus : un signe qui cite le client en « je » ou « nous » ; une orthographe
  anglaise britannique (« Prioritize » fait foi) ; un métier vague là où un autre de nos profils répond ; une phrase ailleurs dans le
  fichier que le relevé contredit (« Nous pilotons votre stratégie marketing », retirée le 2026-11-26).
- Contrôles, tous à code 0 :
  - depuis `app/`, `npm run refonte:interdits -- ../refonte/contenu/profils.md --exempte prix_par_jour`, puis `.en.md` ; il
    attrape aussi le tiret cadratin (`verifie-tirets.mjs` ne lit pas `refonte/`) ;
  - depuis `refonte/montage/`, `uv run -q --with pytest --with Pillow --with numpy --with scipy python -m pytest -p no:cacheprovider -q`.
- La revue cochée va sous l'ID dans `taches_ia/<jour>` ; puis la page de relecture,
  `python3 ${CLAUDE_SKILL_DIR}/scripts/page_textes.py refonte/contenu <sortie.html>`, publiée en artifact
  privé ; les « à confirmer » partent au QCM, et un point confirmé perd son commentaire.
- *Fini quand : contrôles à code 0, revue cochée, page publiée, QCM posé.*

## Coût mesuré (2026-11-26, six profils)

Un chercheur ≈ 180 000 jetons (5 à 6 min), un vérificateur ≈ 140 000 (5 à 8 min), un rédacteur ≈ 150 000 (5 à 6 min) : environ
470 000 jetons et vingt minutes par profil, les profils menés en parallèle.
