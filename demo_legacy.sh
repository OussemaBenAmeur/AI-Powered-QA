#!/usr/bin/env bash
# Un seul lancement : ./demo.sh, ou ./demo.sh --auto sans pauses.
set -uo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")" || exit 1

usage() {
  cat <<'EOF'
Usage : ./demo.sh [--auto] [menu | 1…8 | tout] [T01…T10]

  ./demo.sh                 Parcours complet ; Entrée pour avancer
  ./demo.sh --auto          Parcours complet sans aucune saisie
  ./demo.sh menu            Choisir et rejouer les modules
  ./demo.sh 5 T08           Rejouer un cas de test
  ./demo.sh 6 T03           Génération IA en direct
  FAST=1 ./demo.sh --auto   Répétition rapide, navigateurs invisibles
  SLOWMO=300 ./demo.sh      Ajuster le délai entre les actions (ms)

Ollama démarre si nécessaire. Les dépendances, Chromium et le modèle manquants
sont téléchargés au premier lancement. Node ≥ 20, Python ≥ 3.10 et Ollama requis.
Ctrl+C arrête la démonstration et ses services temporaires.
EOF
}

export DEMO_AUTO=${DEMO_AUTO:-0}
positional=()
for arg in "$@"; do
  case "$arg" in
    --auto) DEMO_AUTO=1 ;;
    -h|--help) usage; exit 0 ;;
    --*) echo "Option inconnue : $arg" >&2; usage; exit 2 ;;
    *) positional+=("$arg") ;;
  esac
done
set -- "${positional[@]}"
MODE=${1:-tout}
case "$MODE" in menu|1|2|3|4|5|6|7|8|t|tout) ;; *) usage; exit 2 ;; esac
if [[ ! -t 0 ]]; then DEMO_AUTO=1; fi
VISIBLE=1
if [[ ${FAST:-0} == 1 ]]; then VISIBLE=""; fi
if [[ $(uname -s) == Linux && -z ${DISPLAY:-}${WAYLAND_DISPLAY:-} ]]; then VISIBLE=""; fi
VIS_ARGS=()
if [[ -n "$VISIBLE" ]]; then VIS_ARGS=(--visible); fi
export HEADED="$VISIBLE"
if [[ -n "$VISIBLE" ]]; then export SLOWMO=${SLOWMO:-600}
else export SLOWMO=${SLOWMO:-0}; fi
LOG_DIR="$PWD/build/demo"
APP_SERVER_PID=""
OLLAMA_PID=""

B=$'\033[1m'; C=$'\033[1;36m'; Y=$'\033[1;33m'; G=$'\033[1;32m'; R=$'\033[1;31m'; D=$'\033[2m'; N=$'\033[0m'
title() {
  echo; echo "${C}════════════════════════════════════════════════════════════════════${N}"
  echo "${C}  MODULE $1 – $2${N}"
  echo "${C}════════════════════════════════════════════════════════════════════${N}"
}
say() { echo "${D}  $*${N}"; }
fail() { echo "${R}  ✘ $*${N}" >&2; return 1; }
run() { echo; printf '%s$ ' "$Y"; printf '%q ' "$@"; printf '%s\n' "$N"; "$@"; }
pause() {
  if [[ "$DEMO_AUTO" != 1 ]]; then
    echo
    read -r -p "${B}  ⏎ Entrée pour continuer…${N}" _ || exit 130
  fi
}
stop_app() {
  if [[ -n "$APP_SERVER_PID" ]]; then
    kill "$APP_SERVER_PID" 2>/dev/null || true
    wait "$APP_SERVER_PID" 2>/dev/null || true
    APP_SERVER_PID=""
  fi
}
cleanup() {
  stop_app
  if [[ -n "$OLLAMA_PID" ]]; then
    kill "$OLLAMA_PID" 2>/dev/null || true
    wait "$OLLAMA_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

ollama_ready() { curl -fsS -m 2 http://127.0.0.1:11434/api/version >/dev/null 2>&1; }
model_ready() {
  OLLAMA_HOST=http://127.0.0.1:11434 ollama list 2>/dev/null |
    awk '{print $1}' | grep -qx 'qwen3.5:4b'
}
ensure_ollama() {
  command -v ollama >/dev/null || { fail "Installer Ollama avant le module IA."; return 1; }
  if ! ollama_ready; then
    say "Démarrage d'Ollama (journal : build/demo/ollama.log)…"
    OLLAMA_HOST=127.0.0.1:11434 ollama serve >"$LOG_DIR/ollama.log" 2>&1 &
    OLLAMA_PID=$!
    local attempt
    for ((attempt=0; attempt<40; attempt++)); do
      ollama_ready && break
      kill -0 "$OLLAMA_PID" 2>/dev/null || break
      sleep 0.5
    done
    ollama_ready || { fail "Ollama indisponible ; voir build/demo/ollama.log."; return 1; }
  fi
  if ! model_ready; then
    say "Premier lancement : téléchargement de qwen3.5:4b (environ 3,3 Go)…"
    OLLAMA_HOST=http://127.0.0.1:11434 ollama pull qwen3.5:4b || return 1
  fi
  model_ready || { fail "Le modèle qwen3.5:4b n'est pas disponible."; return 1; }
  echo "  ${G}✔${N} Ollama actif, modèle qwen3.5:4b"
}
choose_port() {
  python3 - "$1" "$2" "$3" <<'PY'
import socket
import sys
start, excluded = int(sys.argv[1]), int(sys.argv[3])
explicit = sys.argv[2] == 'explicit'
if not 1024 <= start <= 65535:
    sys.exit('Le port doit être compris entre 1024 et 65535.')
for port in range(start, min(start + (1 if explicit else 50), 65536)):
    if port == excluded:
        continue
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(('127.0.0.1', port))
        except OSError:
            continue
    print(port)
    break
else:
    sys.exit(f'Port {start} occupé : choisir APP_PORT et TEST_PORT libres.')
PY
}
check_env() {
  echo "${C}  Préparation de la démonstration${N}"
  local tool major
  for tool in python3 curl; do
    command -v "$tool" >/dev/null || { fail "Commande requise : $tool"; return 1; }
  done
  python3 -c 'import sys; assert sys.version_info >= (3, 10), "Python ≥ 3.10 requis"' || return 1
  major=$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)
  if [[ "$major" -lt 20 && -f "${NVM_DIR:-$HOME/.nvm}/nvm.sh" ]]; then
    source "${NVM_DIR:-$HOME/.nvm}/nvm.sh" >/dev/null 2>&1
    nvm use default >/dev/null 2>&1 || true
    major=$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)
  fi
  [[ "$major" -ge 20 ]] || { fail "Node ≥ 20 requis : nvm use 22"; return 1; }
  command -v npm >/dev/null || { fail "npm est requis."; return 1; }
  mkdir -p "$LOG_DIR" || return 1
  if [[ ! -d node_modules/@playwright/test ]]; then npm ci || return 1; fi
  if ! node -e "const fs=require('fs');const {chromium}=require('@playwright/test');process.exit(fs.existsSync(chromium.executablePath())?0:1)"; then
    npx playwright install chromium || return 1
  fi
  if ! node -e "const {chromium}=require('@playwright/test');(async()=>{const b=await chromium.launch();await b.close()})().catch(e=>{console.error(e.message);process.exitCode=1})" >"$LOG_DIR/chromium.log" 2>&1; then
    fail "Chromium ne démarre pas ; voir build/demo/chromium.log."; return 1
  fi
  echo "  ${G}✔${N} Node $(node -v), Python, Playwright et Chromium"
  APP_PORT=$(choose_port "${APP_PORT:-8080}" "${APP_PORT:+explicit}" 0) || return 1
  TEST_PORT=$(choose_port "${TEST_PORT:-8091}" "${TEST_PORT:+explicit}" "$APP_PORT") || return 1
  export APP_PORT TEST_PORT
  echo "  ${G}✔${N} Ports : application $APP_PORT ; tests $TEST_PORT"
  case "$MODE" in
    tout|t|6) ensure_ollama || return 1 ;;
    *) say "Ollama sera préparé automatiquement au lancement du module 6." ;;
  esac
  if [[ -n "$VISIBLE" ]]; then say "Navigateurs visibles, actions ralenties (${SLOWMO} ms)."
  else say "Mode sans fenêtre de navigateur."; fi
  if [[ "$DEMO_AUTO" == 1 ]]; then say "Mode automatique : aucune saisie nécessaire."
  else say "Entrée pour avancer ; Ctrl+C pour arrêter."; fi
}
m1() {
  title 1 "Le besoin : exigences et cas de test"
  python3 scripts/demo.py base
}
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
m3() {
  title 3 "Les 10 tests écrits à la main, exécutés par Playwright"
  say "Exemple T08 : prix négatif −5 et valeur limite 0."
  run sed -n '89,99p' tests/manual/app.spec.js
  pause
  run env PORT="$TEST_PORT" APP_DIR=app npx playwright test tests/manual --reporter=list || return $?
  say "10 réussis sur l'application correcte : aucun faux positif."
}
m4() {
  title 4 "Injection de 3 défauts : erreur → défaut → défaillance"
  run python3 bugs/make_buggy.py || return $?
  diff app/app.js app-buggy/app.js | grep -E '^(<|>)' |
    sed -E "s/^< +/${G}  original : /; s/^> +/${R}  défaut   : /; s/\$/${N}/" || true
  say "bug1 : prix négatifs ; bug2 : casse de la recherche ; bug3 : mauvais mot de passe."
  pause
  python3 scripts/demo.py defauts "${VIS_ARGS[@]}"
}
m5() {
  title 5 "Un cas de A à Z : besoin → test humain / IA → verdict"
  local cas=${1:-T08} t
  if [[ "$cas" == tous ]]; then
    for t in T01 T02 T03 T04 T05 T06 T07 T08 T09 T10; do
      python3 scripts/demo.py cas "$t" "${VIS_ARGS[@]}" || return $?
      pause
    done
  else
    python3 scripts/demo.py cas "$cas" "${VIS_ARGS[@]}"
  fi
}
m6() {
  title 6 "L'IA écrit un test en direct, puis reçoit une seconde chance"
  ensure_ollama || return 1
  local cas=${1:-${DEMO_TEST:-T03}}
  say "Exigences + scénario + code → Ollama → test → Playwright → une correction si nécessaire."
  say "La génération reste dans tests/demo/ ; les mesures archivées sont conservées."
  pause
  run env PORT="$TEST_PORT" python3 ai/generate_tests.py --live --only "$cas" --repair 1
}
m7() {
  title 7 "Matrice : chaque test × chaque version"
  say "20 tests × 5 versions = 100 exécutions réelles."
  python3 scripts/demo.py matrice
}
m8() {
  title 8 "Résultats mesurés et conclusion"
  python3 scripts/demo.py resultats
}
run_all() {
  local module cas
  echo "${B}  Parcours : 1 → 2 → 3 → 4 → T08 → T06 → T02 → IA → matrice → résultats${N}"
  for module in 1 2 3 4; do "m$module" || return $?; pause; done
  for cas in T08 T06 T02; do m5 "$cas" || return $?; pause; done
  m6 || return $?; pause
  m7 || return $?; pause
  m8 || return $?
  echo; echo "${G}  ✔ Démonstration complète terminée.${N}"
}
menu() {
  echo
  echo "${C}  DÉMONSTRATION – Playwright : tests manuels vs IA${N}"
  echo "  1 Exigences       2 Application      3 Tests manuels    4 Défauts"
  echo "  5 Cas de A à Z    6 IA en direct     7 Matrice          8 Résultats"
  echo "  t Tout enchaîner  q Quitter"
}
run_module() {
  case "$1" in
    1|2|3|4|7|8) "m$1" ;;
    5) m5 "${2:-T08}" ;;
    6) m6 "${2:-${DEMO_TEST:-T03}}" ;;
    t|tout) run_all ;;
    *) fail "Choix inconnu : $1" ;;
  esac
}
check_env || exit 1
if [[ "$MODE" != menu ]]; then
  run_module "$MODE" "${2:-}"
  exit $?
fi
while true; do
  menu
  read -r -p "${B}  Module : ${N}" choice || break
  [[ "$choice" == q ]] && break
  [[ -z "$choice" ]] && continue
  read -r -a selection <<< "$choice"
  run_module "${selection[@]}"
  pause
done
