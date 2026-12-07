# Fonctions de préparation et de nettoyage, appelées depuis demo.sh.
LOG_DIR="$PWD/build/demo"
APP_SERVER_PID=""
OLLAMA_PID=""

B=$'\033[1m'; C=$'\033[1;36m'; Y=$'\033[1;33m'; G=$'\033[1;32m'; R=$'\033[1;31m'; D=$'\033[2m'; N=$'\033[0m'
title() {
  echo; echo "${C}════════════════════════════════════════════════════════════════════${N}"
  echo "${C}  $1 – $2${N}"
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
    awk '{print $1}' | grep -Fx -- "$MODEL" >/dev/null
}
ensure_ollama() {
  command -v ollama >/dev/null || { fail "Installer Ollama avant la génération IA."; return 1; }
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
    say "Premier lancement : téléchargement de $MODEL (taille selon le modèle)…"
    OLLAMA_HOST=http://127.0.0.1:11434 ollama pull "$MODEL" || return 1
  fi
  model_ready || { fail "Le modèle $MODEL n'est pas disponible."; return 1; }
  echo "  ${G}✔${N} Ollama actif, modèle $MODEL"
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
    live) ensure_ollama || return 1 ;;
    *) say "Relecture des tests archivés : aucun appel LLM." ;;
  esac
  if [[ -n "$VISIBLE" ]]; then say "Navigateurs visibles, actions ralenties (${SLOWMO} ms)."
  else say "Mode sans fenêtre de navigateur."; fi
  if [[ "$DEMO_AUTO" == 1 ]]; then say "Mode automatique : aucune saisie nécessaire."
  else say "Entrée pour avancer ; Ctrl+C pour arrêter."; fi
}
