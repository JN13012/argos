# ARTEX — Architecture des agents

## 1. Périmètre et méthode

Étude complémentaire pour Argos V2, fondée sur une lecture statique du fork ARTEX au commit `becc47a58fa8859274a9fcd5cd9e599173f5445b`. Les références sont épinglées à cette révision. L'étude décrit les responsabilités, les frontières entre composants et les limites de preuve ; elle ne constitue ni une qualification opérationnelle ni une spécification de reproduction d'ARTEX.

La dépendance Norma est étudiée séparément dans [NORMA_SDK.md](NORMA_SDK.md). La présente étude complète [ARCHITECTURE.md](ARCHITECTURE.md) et [COMPONENTS.md](COMPONENTS.md).

## 2. Séparation des responsabilités

ARTEX associe des rôles LLM spécialisés, un moteur applicatif écrit en Go, les services de Norma et des stores métier. Il ne faut pas assimiler chaque composant à un agent indépendant ni chaque agent à un processus isolé.

| Composant | Nature | Responsabilité | Source |
| --- | --- | --- | --- |
| Goals | Rôle LLM | Formalisation des objectifs et contraintes de travail | [agent/goals.go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/goals.go) |
| Planner | Rôle LLM | Organisation des travaux en fonction des objectifs et informations disponibles | [agent/planner.go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/planner.go) |
| Worker | Rôle LLM | Traitement d'une tâche délimitée | [agent/worker.go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/worker.go) |
| Main Agent | Rôle LLM | Interface conversationnelle avec l'opérateur | [agent/mainagent.go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/mainagent.go) |
| Retester | Rôle conversationnel | Réévaluation d'un constat | [agent/retester.go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/retester.go) |
| Engine | Composant Go | Coordination et cycle de vie des travaux | [server/engine.go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go) |
| Norma | SDK externe | Sessions, modèles, échanges et primitives agentiques | [NORMA_SDK.md](NORMA_SDK.md) |

## 3. Observations par rôle

### Goals

Le rôle Goals concerne les objectifs de travail. Cette responsabilité est distincte de l'autorisation : une sortie du modèle ne constitue pas un mandat d'exécution. La présence de tests de contrat dans `agent/goals_contract_test.go` et de tests serveur dans `server/goals_test.go` montre que le domaine des objectifs est également traité par du code applicatif.

### Planner

Le type `Planner` est présent dans le code ; son commentaire le décrit comme un planificateur LLM événementiel. Il appartient à la logique d'ARTEX, et non au contrat générique de Norma. La présence de ce rôle ne prouve pas la pertinence des décisions produites ni la complétude d'une analyse.

### Worker

Le type `Worker` est également présent. Son commentaire décrit un rôle de travail à responsabilité délimitée et distingue les slots réutilisables des identités de travail. Une séparation logique des rôles n'est pas, à elle seule, une isolation de processus ni une séparation des privilèges.

### Main Agent

Le type `MainAgent` est décrit comme une interface légère d'orchestration tournée vers l'humain. Il faut distinguer les échanges conversationnels des opérations applicatives effectivement enregistrées. Une réponse naturelle du modèle n'est pas une preuve de l'exécution d'une action.

### Retester

Point de précision : `agent/retester.go` ne contient pas une structure Go `Retester` analogue à `Planner` ou `Worker`. Le fichier définit un prompt par défaut pour un rôle conversationnel éditable. Le domaine de réévaluation possède également des fichiers dédiés côté serveur et stockage (`server/finding_retests.go`, `db/finding_retests.go`). La présence de ce rôle n'établit pas l'indépendance du jugement ni la fiabilité du verdict.

## 4. Engine et infrastructure générique

`server/engine.go` contient un type `Engine`. La documentation amont attribue au serveur la coordination et le cycle de vie applicatif. Norma prend en charge les primitives de session et de communication avec les modèles. Le moteur applicatif et le SDK sont donc deux responsabilités différentes.

La documentation décrit des opérations de pause, d'annulation et de suppression, ainsi que l'enregistrement de causes d'arrêt. Ces propriétés doivent être appréciées au regard de la totalité des frontières d'exécution et des effets externes, pas seulement des états internes.

La qualification doit distinguer une demande d'arrêt, sa prise en compte et la cessation effective d'une opération. Une reprise de conversation ne garantit pas une reprise exacte de tous les effets précédents.

Référence : [architecture amont, contrôle d'exécution](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/ARCHITECTURE.md#4-execution-control).

## 5. Données et frontières de confiance

| Information | Responsabilité distincte |
| --- | --- |
| Conversation | Session et transcript |
| État de travail | Domaine applicatif |
| Inventaire | Données métier |
| Activité passée | Historique métier |
| Preuve | Artefact et provenance vérifiable |
| Autorisation | Contrôle indépendant du modèle |

ARTEX utilise PostgreSQL pour ses données métier et des transcriptions JSONL privées pour les sessions. Le fichier `agent/session.go` contient une fonction de reprise : son commentaire distingue un transcript absent d'un transcript illisible ou corrompu ; les erreurs de lecture sont propagées plutôt que silencieusement assimilées à une conversation neuve.

Les sorties de modèles, documents externes et résultats d'outils ne doivent pas être considérés comme des sources d'autorisation. Voir [EXECUTION_AND_TRUST.md](EXECUTION_AND_TRUST.md) pour l'étude des frontières de confiance et [OBSERVABILITY_LIFECYCLE.md](OBSERVABILITY_LIFECYCLE.md) pour la conservation des données.

## 6. Points forts et limites

| Point fort observé | Limite ou risque à qualifier |
| --- | --- |
| Rôles aux responsabilités distinctes | Multiplication possible des échanges et coûts LLM |
| Réutilisation de Norma | Couplage aux contrats et versions du SDK |
| État métier distinct de la conversation | Cohérence entre représentations et reprise après incident |
| Interaction avec un opérateur | Qualité des informations de supervision et maîtrise effective des opérations |
| Domaine de réévaluation séparé | Indépendance et qualité du verdict non établies |
| Contrôles de cycle de vie documentés | Garanties effectives dépendantes de l'environnement |

Les risques de surcoût, de concurrence et de divergence ne sont pas des anomalies démontrées à cette révision. La lecture statique ne permet pas de mesurer leurs fréquences ni leur impact.

## 7. Maturité et qualification

Le dépôt contient les rôles et le moteur applicatif ainsi que des fichiers de tests portant notamment sur les contrats d'objectifs, les sessions, l'intervention opérateur, les causes d'annulation et la réévaluation des constats.

| Source de tests identifiée | Sujet nominal |
| --- | --- |
| [agent/goals_contract_test.go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/goals_contract_test.go) | Contrat des objectifs |
| [agent/session_test.go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/session_test.go) | Sessions |
| [server/engine_cancelcause_test.go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_cancelcause_test.go) | Causes d'annulation |
| [db/finding_retests_test.go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_retests_test.go) | Persistance des réévaluations |

Les fichiers de tests ont été recensés, mais leurs assertions n'ont pas toutes été auditées et les suites n'ont pas été exécutées. Aucun taux de couverture, temps de réponse ni résultat de benchmark ne peut être attribué à cette révision sur cette seule base.

## 8. Questions de conception à examiner pour Argos V2

Ces questions concernent l'assistance documentaire, l'analyse défensive et la revue supervisée de résultats existants. Elles ne constituent pas une architecture d'exécution offensive autonome.

- Quelles responsabilités exigent réellement un modèle de langage, et lesquelles relèvent d'une fonction déterministe ?
- L'organisation en plusieurs rôles améliore-t-elle la fidélité des analyses et des citations par rapport à un agent unique, sur un corpus documentaire contrôlé ?
- Comment préserver la distinction entre contexte, historique métier et preuve ?
- Comment vérifier les constats et corrections à partir d'artefacts fournis, en conservant les incertitudes et la provenance ?
- Les primitives de LangChain et LangGraph répondent-elles déjà aux besoins génériques, sans moteur propriétaire supplémentaire ?
- Les limites de confidentialité, l'isolation, les permissions et la révocation sont-elles garanties indépendamment du modèle ?

Les recommandations définitives seront centralisées dans [RECOMMENDATIONS.md](RECOMMENDATIONS.md). Aucun choix de nombre d'agents, de topologie ou de mécanisme de coordination n'est validé par ce document.

## 9. Références principales

- [ARTEX : architecture amont](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/ARCHITECTURE.md)
- [ARTEX : package agent](https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent)
- [ARTEX : assemblage serveur](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/assembly.go)
- [Étude LangChain, LangGraph et Deep Agents](../../frameworks/LANGCHAIN_LANGGRAPH_DEEP_AGENTS.md)

**Statut :** revue documentaire et lecture ciblée des déclarations et commentaires du code. Pas d'audit exhaustif des corps de fonctions, pas d'essai opérationnel et pas de qualification expérimentale.
