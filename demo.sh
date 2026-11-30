#!/usr/bin/env bash
# Démonstration du projet, par modules.
#
#   ./demo.sh              menu : choisir les modules dans l'ordre que l'on veut
#   ./demo.sh 5 T02        lancer directement un module (ici : le cas de test T02)
#   ./demo.sh tout         enchaîner tous les modules 1 → 8
#   FAST=1 ./demo.sh       navigateur invisible (répétition rapide)
#
# Les tests Playwright utilisent leur propre serveur sur le port 8091 :
# pas de conflit avec l'application ouverte sur le port 8080.
set -u
cd "$(dirname "$0")"

export TEST_PORT=8091
APP_PORT=8080
VISIBLE=$([ -n "${FAST:-}" ] && echo "" || echo 1)
VIS_FLAG=$([ -n "$VISIBLE" ] && echo "--visible" || echo "")

B=$'\033[1m'; C=$'\033[1;36m'; Y=$'\033[1;33m'; G=$'\033[1;32m'; R=$'\033[1;31m'; D=$'\033[2m'; N=$'\033[0m'

title() {
  echo; echo "${C}════════════════════════════════════════════════════════════════════${N}"
  echo "${C}  MODULE $1 – $2${N}"
  echo "${C}════════════════════════════════════════════════════════════════════${N}"
}
say()   { echo "${D}  $*${N}"; }
run()   { echo; echo "${Y}\$ $*${N}"; eval "$@"; }
pause() { echo; read -r -p "${B}  ⏎ Entrée pour continuer…${N}" _; }

# ---------------------------------------------------------------- vérifications
check_env() {
  echo "${C}  Vérification de l'environnement${N}"
  source "${NVM_DIR:-$HOME/.nvm}/nvm.sh" >/dev/null 2>&1 && nvm use default >/dev/null 2>&1
  local major; major=$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)
  if [ "$major" -ge 20 ]; then echo "  ${G}✔${N} Node $(node -v) + Playwright"
  else echo "  ${R}✘ Node $(node -v 2>/dev/null) : il faut Node ≥ 20 (nvm use 22)${N}"; exit 1; fi
  if [ ! -d node_modules/@playwright/test ]; then
    echo "  ${R}✘ dépendances absentes : npm install && npx playwright install chromium${N}"; exit 1
  fi
  OLLAMA_OK=""
  if ! curl -s -m 3 localhost:11434/api/version >/dev/null; then
    echo "  ${Y}!${N} Ollama ne répond pas : seul le module 6 en a besoin (lancer « ollama serve »)"
  elif ! ollama list 2>/dev/null | grep -q '^qwen3.5:4b'; then
    echo "  ${Y}!${N} modèle qwen3.5:4b absent : seul le module 6 en a besoin (ollama pull qwen3.5:4b)"
  else
    OLLAMA_OK=1; echo "  ${G}✔${N} Ollama actif, modèle qwen3.5:4b"
  fi
  for p in $TEST_PORT $APP_PORT; do
    if (exec 3<>"/dev/tcp/127.0.0.1/$p") 2>/dev/null; then
      echo "  ${R}✘ port $p occupé (ancien « npm run serve » ?) : l'arrêter avec Ctrl+C${N}"; exit 1
    fi
  done
  echo "  ${G}✔${N} ports $APP_PORT et $TEST_PORT libres"
  [ -n "$VISIBLE" ] && say "Mode visible : Chromium s'ouvre et chaque action est ralentie."
}

# ---------------------------------------------------------------- modules
m1() {
  title 1 "Le besoin : exigences et cas de test"
  python3 scripts/demo.py base
}

m2() {
  title 2 "L'application testée : GestStock"
  say "Application web HTML/CSS/JS, données dans le navigateur, compte admin / admin123."
  say "À montrer : connexion, ajout, prix -5 refusé, recherche « souris » en minuscules, déconnexion."
  python3 -m http.server $APP_PORT --bind 127.0.0.1 --directory app >/dev/null 2>&1 &
  local server=$!
  sleep 1
  local url="http://127.0.0.1:$APP_PORT/"
  echo; echo "${Y}  Application : $url${N}"
  if command -v xdg-open >/dev/null; then xdg-open "$url" >/dev/null 2>&1
  elif command -v open >/dev/null; then open "$url"
  else say "Ouvrir cette adresse dans le navigateur."; fi
  pause
  kill $server 2>/dev/null; wait $server 2>/dev/null
  say "Serveur de l'application arrêté."
}

m3() {
  title 3 "Approche 1 : les 10 tests écrits à la main, exécutés par Playwright"
  say "Playwright = un robot qui ouvre un navigateur, clique, tape et VÉRIFIE le résultat attendu."
  say "Exemple, le test T08 : il essaie un prix négatif (-5) puis la valeur limite (0)."
  run "sed -n '89,99p' tests/manual/app.spec.js"
  pause
  say "Exécution des 10 tests sur l'application CORRECTE :"
  run "PORT=$TEST_PORT APP_DIR=app HEADED=$VISIBLE npx playwright test tests/manual --reporter=list"
  say "10 réussis sur l'application correcte : aucun faux positif."
}

m4() {
  title 4 "Injection de 3 défauts (erreur → défaut → défaillance)"
  run "python3 bugs/make_buggy.py"
  say "Les 3 lignes modifiées dans app.js :"
  echo; echo "${Y}\$ diff app/app.js app-buggy/app.js${N}"
  diff app/app.js app-buggy/app.js | grep -E '^(<|>)' |
    sed -E "s/^< +/${G}  original : /; s/^> +/${R}  défaut   : /; s/\$/${N}/"
  echo
  say "bug1 → EF-10 prix négatifs acceptés"
  say "bug2 → EF-11 recherche sensible à la casse"
  say "bug3 → EF-03 connexion avec n'importe quel mot de passe"
  say "Versions créées : build/bug1, build/bug2, build/bug3 (un défaut chacune) et app-buggy (les 3)."
  pause
  say "Les 10 tests manuels sur app-buggy : on attend 3 échecs, un par défaut (T02, T06, T08)."
  run "PORT=$TEST_PORT APP_DIR=app-buggy npx playwright test tests/manual --reporter=list 2>&1 | grep -E '✓|✘|passed|failed'"
}

m5() {
  title 5 "Un cas de test de A à Z : besoin → test humain / test IA → exécution → verdict"
  local cas=${1:-}
  if [ -z "$cas" ]; then
    say "Cas conseillés : T08 (l'IA rate le défaut), T06 (les deux détectent), T02 (faux positif IA)."
    read -r -p "${B}  Quel cas ? T01…T10, « tous » [T08] : ${N}" cas
    cas=${cas:-T08}
  fi
  if [ "$cas" = "tous" ]; then
    for t in T01 T02 T03 T04 T05 T06 T07 T08 T09 T10; do
      python3 scripts/demo.py cas "$t" $VIS_FLAG; pause
    done
  else
    python3 scripts/demo.py cas "$cas" $VIS_FLAG
  fi
}

m6() {
  title 6 "Approche 2 en direct : l'IA (Ollama, qwen3.5:4b, en local) écrit un test"
  if [ -z "$OLLAMA_OK" ]; then
    echo "  ${R}Ollama ou le modèle qwen3.5:4b n'est pas disponible :${N}"
    say "ollama serve   (dans un autre terminal)   puis   ollama pull qwen3.5:4b"
    return
  fi
  local cas=${1:-${DEMO_TEST:-}}
  if [ -z "$cas" ]; then
    read -r -p "${B}  Quel cas l'IA doit-elle écrire ? T01…T10 [T03] : ${N}" cas
    cas=${cas:-T03}
  fi
  say "Entrées du modèle : les exigences + le code HTML/JS + le scénario $cas."
  say "1) l'IA écrit le test  2) Playwright l'exécute sur l'application correcte"
  say "3) s'il échoue : SECONDE CHANCE, l'erreur est renvoyée à l'IA qui corrige son test"
  say "4) Playwright exécute le test corrigé."
  say "Résultat dans tests/demo/ : chaque génération peut donner un test un peu différent."
  pause
  run "PORT=$TEST_PORT python3 ai/generate_tests.py --live --only $cas --repair 1"
}

m7() {
  title 7 "Matrice : chaque test × chaque version de l'application"
  say "20 tests (10 manuels + 10 IA) × 5 versions = 100 exécutions réelles (≈ 1 min)."
  python3 scripts/demo.py matrice
}

m8() {
  title 8 "Résultats mesurés et conclusion"
  python3 scripts/demo.py resultats
}

menu() {
  echo
  echo "${C}  ┌───────────────────────────────────────────────────────────────┐${N}"
  echo "${C}  │${N}  ${B}DÉMONSTRATION – Tests Playwright : manuels vs IA (Ollama)${N}    ${C}│${N}"
  echo "${C}  ├───────────────────────────────────────────────────────────────┤${N}"
  echo "${C}  │${N}  1  Le besoin : exigences et cas de test                      ${C}│${N}"
  echo "${C}  │${N}  2  L'application GestStock                                   ${C}│${N}"
  echo "${C}  │${N}  3  Tests manuels exécutés par Playwright                     ${C}│${N}"
  echo "${C}  │${N}  4  Injection des 3 défauts                                   ${C}│${N}"
  echo "${C}  │${N}  5  Un cas de test de A à Z (humain vs IA, app vs défaut)     ${C}│${N}"
  echo "${C}  │${N}  6  L'IA écrit un test en direct                              ${C}│${N}"
  echo "${C}  │${N}  7  Matrice : tous les tests × toutes les versions            ${C}│${N}"
  echo "${C}  │${N}  8  Résultats mesurés et conclusion                           ${C}│${N}"
  echo "${C}  │${N}  t  Tout enchaîner (1 → 8)          q  Quitter                ${C}│${N}"
  echo "${C}  └───────────────────────────────────────────────────────────────┘${N}"
}

run_module() {
  case "$1" in
    1|2|3|4|7|8) "m$1" ;;
    5) m5 "${2:-}" ;;
    6) m6 "${2:-}" ;;
    t|tout) for m in 1 2 3 4; do "m$m"; pause; done
            m5 T08; pause; m6 T03; pause; m7; pause; m8 ;;
    *) echo "${R}  Choix inconnu : $1${N}" ;;
  esac
}

check_env
if [ $# -gt 0 ]; then
  run_module "$@"
  exit 0
fi
while true; do
  menu
  read -r -p "${B}  Module : ${N}" choice || break
  [ "$choice" = "q" ] && break
  [ -z "$choice" ] && continue
  run_module $choice
  pause
done
echo "${G}  Fin de la démonstration.${N}"
