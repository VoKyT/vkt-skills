---
name: redecrire-un-ecran
description: Retirer des blocs d'un écran déjà généré quand leur place doit être reprise par le reste, en le redécrivant puis en le régénérant de cette description, sans l'image d'avant. Use when Voky demande de retirer plusieurs blocs d'une page ou d'une miniature générée et que la répartition change, ou qu'une page régénérée garde des trous là où des blocs ont été retirés.
---

# Redécrire un écran

revu le : 2026-12-07

Né sur kumo (2026-12-07). La page du calendrier, régénérée depuis son image où deux blocs avaient été effacés,
a gardé deux places vides. Redécrite par un agent neuf, elle est sortie pleine. Voky : « tu prends un agent neutre,
tu décris du coup ce qu'on est censé voir dans tous les lieux, et tu refais une autre génération d'images avec les
nouvelles instructions ».

**Quand** : un retrait qui change la répartition, plusieurs blocs dont la place doit être reprise par les autres
(kumo, calendrier : la clé et les agendas retirés, « Trouver un moment » remonte, le mois s'élargit). Un
remplacement qui garde les proportions (un objet du décor pour un autre) part de l'image choisie, jointe comme
brouillon, avec le changement écrit dans le prompt : redécrite, la connexion de kumo a perdu son charme, ses
grands nuages devenus petits (Voky, 2026-12-07 : « il n'y avait pas besoin de refaire tout le design de A à Z
parce que les proportions elles étaient respectées »).

**L'image d'avant ne se joint jamais** : jointe, même retouchée, elle garde ses trous. Tout le reste reste
identique : histoire, contenu, monde, style, images de référence jointes (personnages, logo, icône), taille,
qualité, complexité, lanceur. Seule la description change.

## Étapes

1. **Un agent neuf décrit la nouvelle page.** Un agent par écran (`sonnet`, effort `medium`), lancés ensemble s'il
   y a plusieurs écrans. Il n'a pas la conversation, donc il voit l'image telle qu'elle est. Son brief suit
   [`brief.md`](brief.md). Fini quand le fichier de description est écrit et que l'agent l'a relu sans mot interdit.
2. **Le maître relit la description.** Retirer toute tournure qui nomme ce qui part (« the old … card ») et
   toute phrase sur le ciel qui contredit la norme du projet (« thin gaps » contre 25 % de ciel). Passer la regex
   des mots interdits (`maquette-par-reference`, « Ce qu'un prompt n'écrit pas »), hors du texte entre « ».
   Copier le résultat dans le dépôt, à côté des prompts (`description-<page>.txt`) : c'est la source du prompt.
   Fini quand la regex ne trouve rien et qu'aucune ligne ne nomme ce qui a été retiré.
3. **Construire le prompt en mode description.** Le constructeur de prompts du projet garde tout, sauf le
   brouillon : la description prend sa place sous « Where everything is: », et les images jointes perdent
   l'image d'avant. Chez kumo : `prompts.py page-description <page> <description.txt> <sortie.txt>`. Un
   projet dont le constructeur n'a pas ce mode le reçoit, avec son test (modèle : `prompt_page(…, brouillon=False)`).
4. **Générer** avec le même lanceur, la même taille et les mêmes options
   (`generer-image-api.sh <prompt> <dossier neuf> <taille> --page --destination=<page, px CSS> <références>`).
5. **Vérifier** : ciel mesuré (`mesurer-ciel.py`), page regardée en taille réelle. Chaque changement est fait,
   aucune place n'est vide, rien de ce qui est parti n'est revenu, le reste est fidèle. Un défaut se corrige
   dans la description (étape 2) puis se régénère, jamais en joignant l'image d'avant.
