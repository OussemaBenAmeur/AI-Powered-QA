# Rapport — Assistant QA pour l’enrichissement de tests

**ENISo · IA3.1 · Test et Validation Logicielle**
Oussema Ben Ameur · Yacin Ben Kacem — Encadrante : Agnès Ghorbel

## 1. Problème et objectif

Une suite de régression peut réussir tout en omettant des comportements importants. Le projet aide
un ingénieur QA à identifier ces lacunes, produire des propositions de tests et mesurer leur valeur.
La comparaison porte sur **la même suite avant et après assistance**, sans classement entre un humain
et un modèle. GestStock reste une application support volontairement petite.

## 2. Méthode

L’assistant exécute les dix tests existants et recueille les blocs V8 observés dans Chromium. Il fournit
au modèle la base de test (`requirements.md`, `qa/contract.md`), le code de référence, la suite existante
et les blocs non exécutés. Le modèle propose des scénarios, des exigences couvertes et des oracles,
puis produit les tests correspondants.

Un candidat doit réussir trois exécutions indépendantes sur la référence. Une seule correction du test
à partir de l’erreur et de l’état réel de la page est autorisée. Les tests rejetés sont archivés ; les tests
initiaux ne sont jamais supprimés. Les candidats retenus restent soumis à une revue humaine des oracles.

## 3. Évaluation de l’apport

Les tests sont figés avant de construire les versions défectueuses. Le modèle ne reçoit ni le catalogue
de mutations, ni les tests témoins, ni les résultats de cette évaluation pendant la génération.

Les 13 défauts synthétiques couvrent authentification, espaces, validation, recherche, persistance,
annulation et suppression. Chaque défaut entre dans le dénominateur uniquement si son témoin passe
sur la référence et échoue sur la version modifiée. Un détecteur doit lui aussi réussir sur la référence.

## 4. Dernière exécution complète

Source : [`20261207T235025016576Z`](../results/qa/20261207T235025016576Z/REPORT.md).
Modèle `qwen3.5:4b`, seed 42, date UTC 2026-12-07T23:50:25.016724+00:00.
Mode : relecture de tests archivés.

| Indicateur | Avant | Après |
|---|---:|---:|
| Tests valides sur la référence | 10 | 12 |
| Défauts détectés / 13 | 3 | 5 |
| Score de mutation | 23.1 % | 38.5 % |
| Couverture des blocs V8 | 93.2 % | 93.2 % |

**Apport mesuré : +2 défaut(s) détecté(s).**

Défauts supplémentaires : M06 — Nom composé uniquement d’espaces accepté (QA03) ; M09 — Déconnexion non persistante (QA02).

La génération archivée de ces tests a utilisé 9 appels et 164.06 s LLM.
Les compteurs rapportés sont 52217 tokens d’entrée et 7889
tokens de sortie.
Les coûts de relecture et de génération sont distingués. Les traces complètes incluent les empreintes,
requêtes, réponses, candidats rejetés, rapports Playwright et témoins des mutations.

## 5. Limites et lien avec le cours

Le benchmark est synthétique et spécifique à l’application ; il ne permet pas une conclusion générale
sur les modèles ou les humains. Masquer les défauts au LLM évite un ajustement direct aux résultats,
mais ne rend pas ce catalogue universel. La couverture V8 utilise un dénominateur commun avant/après ;
elle reste un indicateur secondaire qui ne prouve pas la justesse des assertions. Trois réussites ne
prouvent pas l’absence de flakiness. Les résultats peuvent ne montrer aucun gain.

Le projet applique les notions du cours : **oracle**, partitions d’équivalence, valeurs limites,
faux positifs/négatifs et régression. Les références de pages se trouvent dans les notes du diaporama.
L’[historique complet](../results/qa/SUMMARY.md) conserve les résultats nuls, relectures et erreurs de
développement ; il ne faut pas en déduire une moyenne de générations indépendantes.

L’ancien rapport comparant une suite dite manuelle à dix tests générés est conservé dans
[`archives/RAPPORT_COMPARAISON.md`](archives/RAPPORT_COMPARAISON.md). Ses mesures ne sont pas celles
de ce nouveau workflow.
