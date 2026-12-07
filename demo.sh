#!/usr/bin/env bash
# Démonstration de l'assistant QA : audit, génération, validation, mesure avant/après.
set -uo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")" || exit 1

usage() {
  cat <<'EOF'
Assistant QA — enrichir une suite de régression existante

  ./demo.sh                        Visite + audit + IA + validation + bilan
  ./demo.sh --auto                 Même parcours, sans pauses
  ./demo.sh --replay               Réexécuter les derniers tests IA archivés, sans LLM
  FAST=1 ./demo.sh --auto --replay  Répétition rapide et reproductible
  ./demo.sh --model NOM:TAG        Utiliser un autre modèle Ollama
  ./demo.sh --candidates 4 --seed 7 Ajuster le budget et le seed
  ./demo.sh --legacy [arguments]   Ancienne démonstration (archives)

Le projet mesure les défauts supplémentaires révélés par la suite augmentée.
Les tests IA sont validés 3 fois ; une correction est autorisée. Le catalogue
de défauts n'est pas transmis au modèle. Ctrl+C arrête les services temporaires.
Node ≥ 20, Python ≥ 3.10 et Ollama requis pour une génération en direct.
EOF
}

export DEMO_AUTO=${DEMO_AUTO:-0}
MODEL=${QA_MODEL:-qwen3.5:4b}
CANDIDATES=4
SEED=42
REPLAY=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --auto) DEMO_AUTO=1; shift ;;
    --replay)
      REPLAY=latest; shift
      if [[ $# -gt 0 && "$1" != --* ]]; then REPLAY=$1; shift; fi ;;
    --model|--candidates|--seed)
      [[ $# -ge 2 ]] || { usage; exit 2; }
      case "$1" in --model) MODEL=$2 ;; --candidates) CANDIDATES=$2 ;; --seed) SEED=$2 ;; esac
      shift 2 ;;
    --legacy) shift; exec ./demo_legacy.sh "$@" ;;
    *) echo "Argument inconnu : $1" >&2; usage; exit 2 ;;
  esac
done
[[ "$CANDIDATES" =~ ^[1-6]$ && "$SEED" =~ ^[0-9]+$ ]] || { usage; exit 2; }
if [[ ${MODEL##*/} != *:* ]]; then MODEL="$MODEL:latest"; fi
[[ -t 0 ]] || DEMO_AUTO=1
VISIBLE=1
if [[ ${FAST:-0} == 1 || ( $(uname -s) == Linux && -z ${DISPLAY:-}${WAYLAND_DISPLAY:-} ) ]]; then VISIBLE=""; fi
export HEADED="$VISIBLE"
if [[ -n "$VISIBLE" ]]; then export SLOWMO=${SLOWMO:-600}; else export SLOWMO=${SLOWMO:-0}; fi
MODE=live
[[ -z "$REPLAY" ]] || MODE=replay
source qa/bootstrap.sh

m2() {
  title 2 "GestStock : visite automatique de l'application"
  say "Connexion → ajout → modification → recherche → prix invalide → suppression → déconnexion."
  python3 -m http.server "$APP_PORT" --bind 127.0.0.1 --directory app >"$LOG_DIR/app.log" 2>&1 &
  APP_SERVER_PID=$!
  local attempt ready=0 status
  for ((attempt=0; attempt<40; attempt++)); do
    if curl -fsS -m 1 "http://127.0.0.1:$APP_PORT/index.html" >/dev/null 2>&1; then ready=1; break; fi
    kill -0 "$APP_SERVER_PID" 2>/dev/null || break
    sleep 0.1
  done
  if [[ "$ready" != 1 ]]; then stop_app; fail "Serveur indisponible ; voir build/demo/app.log."; return 1; fi
  node scripts/demo_app.js "http://127.0.0.1:$APP_PORT/"
  status=$?
  stop_app
  return "$status"
}

check_env || exit 1
say "Objectif : mesurer ce que l’assistance IA ajoute à la suite existante."
pause
m2 || exit $?
pause
qa_args=(--model "$MODEL" --candidates "$CANDIDATES" --seed "$SEED" --port "$TEST_PORT")
if [[ -n "$REPLAY" ]]; then qa_args+=(--replay "$REPLAY"); else qa_args+=(--live); fi
if [[ "$DEMO_AUTO" != 1 ]]; then qa_args+=(--guided); fi
if [[ -n "$VISIBLE" ]]; then qa_args+=(--visible); fi
run python3 -m qa.assist "${qa_args[@]}"
status=$?
if [[ "$status" == 0 ]]; then python3 -m qa.summary --write-report || exit 1; fi
exit "$status"
