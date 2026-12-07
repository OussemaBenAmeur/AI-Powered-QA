# Historique des exécutions QA

Chaque ligne est une exécution mesurée. Une relecture ne constitue pas une génération indépendante.
Les paramètres, prompts, versions et corrections ont évolué pendant le développement ; cet historique n’est pas une comparaison statistique entre modèles.

| Exécution UTC | Mode | Modèle | Seed | Tests avant/après | Défauts avant/après | Gain |
|---|---|---|---:|---:|---:|---:|
| [20261207T231330076561Z](20261207T231330076561Z/REPORT.md) | Relecture | qwen3.5:4b | 42 | 10 → 13 | 3 → 5 / 13 | +2 |
| [20261207T231444828263Z](20261207T231444828263Z/REPORT.md) | Génération | qwen3.5:4b | 42 | 10 → 10 | 3 → 3 / 13 | +0 |
| [20261207T233000935983Z](20261207T233000935983Z/REPORT.md) | Génération | qwen3.5:4b | 42 | 10 → 12 | 3 → 5 / 13 | +2 |
| [20261207T234043001371Z](20261207T234043001371Z/REPORT.md) | Relecture | qwen3.5:4b | 42 | 10 → 12 | 3 → 5 / 13 | +2 |
| [20261207T235025016576Z](20261207T235025016576Z/REPORT.md) | Relecture | qwen3.5:4b | 42 | 10 → 12 | 3 → 5 / 13 | +2 |

## Exécutions sans résultat scientifique complet

Les erreurs de génération ou de mise au point sont conservées. Elles ne sont pas comptées comme des expériences réussies.

- `20261207T230423605630Z` : error — HTTP Error 500: Internal Server Error
- `20261207T230734051915Z` : error — Erreur du moteur de test : Error: No tests found
- `20261207T231118947194Z` : error — Erreur du moteur de test : Error: No tests found
- `20261207T231931946878Z` : error — Ollama HTTP 500 : {"error":"prediction aborted, token repeat limit reached"}
- `20261207T232233592134Z` : error — Plan QA invalide après correction : Référence à une exigence inconnue
