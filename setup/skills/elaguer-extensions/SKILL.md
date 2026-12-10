---
name: elaguer-extensions
description: Retire de la sélection d'un projet les extensions (plugins, skills, copies locales) qui ne lui servent pas. Use when Voky dit « retire ce qui ne sert pas » ou « élague », ou après piocher-extensions dans un tri (le hook dit « tri dû »).
---

# Élaguer les extensions d'un projet

La méthode commune (vue, besoin, QCM, application) : `~/.claude/reference/extensions-par-projet.md`. La lire
en entier d'abord.

1. Projet : celui que Voky nomme, sinon le projet de la session (la commande le trouve). Aucun : QCM des
   dossiers de `~/projects`.
2. `python3 ~/.claude/bin/extensions-projet.py etat [--projet DIR]`, puis le `CLAUDE.md` et le `SPEC.md`
   du projet s'il en a.
3. Candidates : chaque extension `allumée` par le projet, chaque élément du `socle` sans besoin visible ici
   (à couper ici), chaque skill local, chaque doublon. Fini quand chacune a un verdict : garder, ou retirer
   parce que l'empreinte montre que le projet n'en a pas le besoin. L'usage garde ; son absence seule ne
   retire rien (référence § Juger le besoin).
4. Rien à retirer : `extensions-projet.py marque [--projet DIR]`, le dire ; fin, sans QCM. Sinon le QCM des
   retraits, coût gagné par chacun (référence § Le QCM).
5. Sur réponse : référence § Appliquer. Un retrait sort aussi de l'union des sessions de `projects`, sauf si
   un autre projet allume la même extension.
