#!/usr/bin/env bash
# Une image par l'API OpenAI : toujours pour une page (Voky, 2026-11-19), et pour un élément quand le plafond de Codex est fermé.
# Usage : generer-image-api.sh <prompt.txt> <dossier de sortie neuf> <taille> --genre=<genre> --destination=LxH [--essai-rate=<dossier>] [--effort-haut|--effort-extra|--effort-max] [--complexite-moyenne|--complexite-haute] [--transparent] [--dry-run] [référence…]
#   --genre (page, feuille, ecran, element, objet-neuf, decor, kit, trous ; --page, --feuille, --ecran le donnent) et --destination (la zone où
#   l'image s'affiche, px CSS) sont exigés : verifier-appel.py juge l'outil, la taille et l'effort avant l'envoi et refuse en code 3
#   (Voky, 2026-12-11 : « avant chaque appel de API payante, il faut qu'il y ait un vérificateur ») ; --essai-rate : le dossier de
#   l'essai raté au cran du dessous, exigé pour monter d'un cran au-dessus de l'effort du genre.
#   taille     : LARGEURxHAUTEUR, les deux multiples de 16 (2048x1152 en 16:9, 1536x1024 en 3:2, 1024x1024 en carré) ;
# Un élément (décor, isolement, kit, forme, bande) part en effort (quality) medium ; un premier essai qui ne convient pas monte d'un
# cran, sans second essai au même effort : --effort-haut (high), puis --effort-extra (xhigh), puis --effort-max (max) ; --effort-bas
# s'arrête en code 2 (Voky, 2026-12-09 : « on ne fait plus jamais d'effort bas »). Une page ou une feuille de miniatures (--page,
# --feuille) part en max, un écran seul (--ecran) en xhigh : « les grandes images, elles comportent 9 éléments […] il faut un effort
# vraiment maximal » (Voky, 2026-12-09). Complexité (complexity) basse partout (Voky, 2026-12-09).
# --complexite-moyenne ou --complexite-haute sur demande ; --complexite-basse, le défaut, reste accepté. Modèle gpt-image-2.6-sunburst.
# aucune valeur ne se passe en argument, seulement des options nommées. Mêmes défauts que
# decor-en-calques/scripts/commun.py (EFFORT, COMPLEXITE) : copie imposée par deux langages, à changer ensemble. Un ancien appel qui donne encore une
# complexité en quatrième argument est accepté : la valeur est ignorée et le script le dit.
# Sortie : <dossier>/generated.png et job.json (jetons facturés dans `providerUsage`), une ligne JSON d'état sur la sortie standard.
# La clé est lue dans MAQUETTE_CLE_ENV (par défaut le .env de MyApp) au moment de l'appel : jamais copiée, jamais affichée.
# Garde-fou : les réglages de Voky bloquent tout appel payant (FORGE_MAX_PAID_REQUESTS=0). Il a demandé cette route le
# 2026-11-18, puis « autant que nécessaire » tant que Codex ne permet pas l'image (2026-11-19) : ce script lève le
# garde-fou sans plafond. MAQUETTE_PAYANTES_MAX=N en remet un (N appels payants en tout par projet).
# Il annonce les places Codex libres : une place libre et une taille que Codex sait rendre → generer-image.sh.
set -uo pipefail
[ $# -ge 3 ] || { echo "usage : generer-image-api.sh <prompt.txt> <dossier neuf> <taille> --genre=<genre> --destination=LxH [--essai-rate=<dossier>] [--effort-haut|--effort-extra|--effort-max] [--complexite-moyenne|--complexite-haute] [--transparent] [--dry-run] [référence…]" >&2; exit 2; }
prompt=$(realpath "$1"); sortie=$(realpath -m "$2"); taille=$3; shift 3
case "${1:-}" in low|medium|high) echo "complexité « $1 » ignorée : basse, ou --complexite-moyenne, --complexite-haute (Voky, 2026-12-09)" >&2; shift;; esac
extra=(); refs=(); effort=medium; complexite=low; genre=; drapeau=; destination=; essai=(); codex_impossible=
for a in "$@"; do case "$a" in --page|--feuille) effort=max; drapeau=${a#--};; --ecran) effort=xhigh; drapeau=ecran;; --genre=*) [ -z "$genre" ] || { echo "--genre= donné deux fois" >&2; exit 2; }; genre=${a#--genre=};; --destination=*) destination=${a#--destination=};; --essai-rate=*) essai=(--essai-rate "$(realpath "${a#--essai-rate=}")");; --codex-impossible=*) codex_impossible=${a#--codex-impossible=};; --ordre=*) essai+=(--ordre "${a#--ordre=}");; --complexite-basse) ;; --effort-haut) effort=high;; --effort-extra) effort=xhigh;; --effort-max) effort=max;; --complexite-moyenne) complexite=medium;; --complexite-haute) complexite=high;; --effort-bas) echo "effort bas retiré (Voky, 2026-12-09) : medium par défaut, puis --effort-haut, --effort-extra, --effort-max" >&2; exit 2;; --transparent|--dry-run) extra+=("$a");; *) refs+=(--reference "$(realpath "$a")");; esac; done
[ -n "$drapeau" ] && [ -n "$genre" ] && [ "$genre" != "$drapeau" ] && { echo "--$drapeau et --genre=$genre se contredisent" >&2; exit 2; }
genre=${genre:-$drapeau}
[ -n "$genre" ] && [ -n "$destination" ] || { echo "--genre=<genre> et --destination=LxH exigés (la zone où l'image s'affiche, px CSS) : verifier-appel.py juge l'appel avant l'envoi" >&2; exit 2; }
mkdir -p "$(dirname "$sortie")"
# Même registre que generer-image.sh : un par projet, hors du dépôt, commun à ses worktrees.
commun=$(git -C "$(dirname "$sortie")" rev-parse --path-format=absolute --git-common-dir 2>/dev/null) \
  && projet=$(basename "$(dirname "$commun")") || projet=$(basename "$PWD")
forge="${MAQUETTE_REGISTRE:-${XDG_STATE_HOME:-$HOME/.local/state}/maquette-par-reference/$projet}"; mkdir -p "$forge"
cle=$(MAQUETTE_CLE_ENV="${MAQUETTE_CLE_ENV:-$HOME/projects/my-app/.env}" python3 -c '
import os, re
for l in open(os.environ["MAQUETTE_CLE_ENV"], errors="replace"):
    m = re.match(r"\s*(?:export\s+)?OPENAI_API_KEY\s*=\s*[\"\x27]?(sk-[A-Za-z0-9_\-]+)", l)
    if m: print(m.group(1)); break
')
[ -n "$cle" ] || { echo "aucune clé OPENAI_API_KEY lisible dans ${MAQUETTE_CLE_ENV:-le .env de MyApp} : s'arrêter, appeler Voky" >&2; exit 2; }
MAQUETTE_FORGE="$forge/.forge" python3 -c '
import json, os, sys, datetime
p = os.path.join(os.environ["MAQUETTE_FORGE"], "ledger.jsonl"); prises = {}
if os.path.exists(p):
    for l in open(p):
        try: d = json.loads(l)
        except ValueError: continue
        if d.get("quotaCall"): prises.setdefault(d["reservationId"], d)["status"] = d["status"]
maintenant = datetime.datetime.now(datetime.timezone.utc)
n = sum(1 for d in prises.values() if d["status"] != "not_sent"
        and maintenant - datetime.datetime.fromisoformat(d["ts"].replace("Z", "+00:00")) < datetime.timedelta(hours=12))
plafond = int(os.environ.get("MAQUETTE_IMAGES_MAX", "16")); libres = max(0, plafond - n)
conseil = " ; une taille que Codex sait rendre passe par generer-image.sh" if libres else ""
print(f"places Codex libres : {libres} sur {plafond}{conseil}", file=sys.stderr)
print(libres)
' > "$forge/.libres" || true
libres=$(cat "$forge/.libres" 2>/dev/null || echo 0)
# Un élément redessiné passe par Codex, gratuit, tant qu'il a des places (maquette-par-reference, « Les pages par l'API, les éléments
# par Codex ») ; --codex-impossible=<raison> le permet ici (taille que Codex ne rend pas, refus de Codex), raison au journal.
if [ "$genre" = element ] && [ "${libres:-0}" -gt 0 ] && [ -z "$codex_impossible" ]; then
  echo "vérificateur : refus : $libres places Codex libres : un élément passe par generer-image.sh (gratuit) ; sinon --codex-impossible=<raison>" >&2; exit 3
fi
# Le vérificateur neutre, avant tout envoi (--dry-run compris) ; sa décision va au journal du projet.
python3 "$(dirname "$(realpath "$0")")/verifier-appel.py" --outil openai --genre "$genre" --destination "$destination" --effort "$effort" \
  --taille "$taille" --prompt "$prompt" ${essai[@]+"${essai[@]}"} --journal "$forge/verifications.jsonl" || exit 3
if [ -n "${MAQUETTE_PAYANTES_MAX:-}" ]; then plafond=(env FORGE_MAX_PAID_REQUESTS="$MAQUETTE_PAYANTES_MAX"); else plafond=(env -u FORGE_MAX_PAID_REQUESTS); fi
# Relance d'un refus 429 de cadence (« : rate_limit: » dans l'erreur de route_media.py ; jamais « : quota: », qui ne passera
# pas en attendant). Mêmes variables et mêmes défauts que decor-en-calques/scripts/commun.py (RELANCES_429, ATTENTE_429,
# attente_429) : copie imposée par deux langages, à changer ensemble. route_media.py refuse un dossier qui existe : le dossier
# refusé passe en <sortie>.429-<n> avant la relance, supprimé quand l'appel passe.
# Un envoi resté sans réponse (« : submit_unknown: ») se relance une fois : route_media.py ne transmet pas --submit-timeout, que
# generate_media.py plafonne à 300 s (une page sur trente-cinq perdue ainsi, 2026-11-20) ; l'envoi perdu a pu être facturé.
relances=${MAQUETTE_RELANCES_429:-6}; base=${MAQUETTE_ATTENTE_429:-20}; erreur=$(mktemp); essai=0; inconnu=0
while :; do
  "${plafond[@]}" OPENAI_API_KEY="$cle" PYTHONUTF8=1 uv run -q --with "Pillow>=10.1" python \
    "$HOME/.claude/plugins/marketplaces/agent-sprite-forge/skills/generate2dmedia/scripts/route_media.py" image \
    --route openai --model gpt-image-2.6-sunburst --prompt-file "$prompt" "${refs[@]}" --size "$taille" \
    --provider-option openai:quality=$effort --provider-option openai:complexity=$complexite \
    --out-dir "$sortie" --project-dir "$forge" --purpose "maquette par référence (API)" --timeout 900 "${extra[@]}" 2>"$erreur"
  code=$?; cat "$erreur" >&2
  if [ $code -eq 0 ]; then rm -rf "$sortie".429-* "$sortie.inconnu"; break; fi
  if grep -q ': submit_unknown:' "$erreur" && [ $inconnu -lt 1 ]; then
    inconnu=1; [ -e "$sortie" ] && mv "$sortie" "$sortie.inconnu"; echo "envoi sans réponse : relance unique" >&2; continue
  fi
  grep -q ': rate_limit:' "$erreur" && [ $essai -lt "$relances" ] || break
  attente=$(python3 -c 'import random, sys; e, b = int(sys.argv[1]), float(sys.argv[2]); print(round(min(b * 2 ** e, 300.0) * (1 + 0.5 * random.random())))' "$essai" "$base")
  essai=$((essai + 1)); [ -e "$sortie" ] && mv "$sortie" "$sortie.429-$essai"
  echo "429 : relance $essai/$relances dans $attente s" >&2; sleep "$attente"
done
# Le voile d'alpha (1 à 15 sur la toile, plein à 240-254) que l'API rend aussi en --transparent (Yier et Bubu de kumo, 2026-12-08),
# retiré comme pour Codex (generer-image.sh) ; l'original : generated-brut.png
if [ $code -eq 0 ] && [[ " ${extra[*]} " == *" --transparent "* ]] && [ -f "$sortie/generated.png" ]; then
  uv run -q --with "Pillow>=10.1" --with numpy python "$(dirname "$(realpath "$0")")/nettoyer-alpha.py" "$sortie/generated.png" >&2
fi
rm -f "$erreur"; exit $code
