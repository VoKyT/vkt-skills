---
name: piocher-extensions
description: Ajoute à la sélection d'un projet les extensions (plugins, skills) dont il a besoin. Use when Voky dit « ajoute ce qui sert », après un nouvel install de plugin ou de skill, ou quand le hook dit « tri dû » ou « pas encore de sélection » (un tri : piocher-extensions, puis elaguer-extensions).
---

# Piocher les extensions d'un projet

La méthode commune (vue, besoin, QCM, application) : `~/.claude/reference/extensions-par-projet.md`. La lire
en entier d'abord.

1. Projet : celui que Voky nomme, sinon le projet de la session (la commande le trouve). Aucun : QCM des
   dossiers de `~/projects`.
2. `python3 ~/.claude/bin/extensions-projet.py etat [--projet DIR]`, puis le `CLAUDE.md` et le `SPEC.md`
   du projet s'il en a.
3. Candidates : chaque extension `éteinte`, les `nouvelle` d'abord. Fini quand chacune a un verdict, à
   proposer ou non, d'après un besoin visible dans l'empreinte ou la doc (référence § Juger le besoin).
4. Rien à proposer : `extensions-projet.py marque [--projet DIR]`, le dire ; fin, sans QCM. Sinon le QCM des
   ajouts, groupés par source, coût de chacun (référence § Le QCM).
5. Sur réponse : référence § Appliquer. Chaque ajout entre aussi dans l'union des sessions de `projects`
   (la commande la régénère et en dit le coût).
6. Un tri (le hook, ou « fais le tri ») continue par `elaguer-extensions` sur le même projet.
