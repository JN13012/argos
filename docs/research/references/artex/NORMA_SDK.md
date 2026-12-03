# ARTEX — Étude du SDK Norma

## 1. Périmètre et niveau de preuve

Étude documentaire et lecture statique de fichiers sources, complémentaire à [ARCHITECTURE_V0.md](ARCHITECTURE_V0.md) et [COMPONENTS.md](COMPONENTS.md).

| Élément | Révision étudiée |
| --- | --- |
| ARTEX | `becc47a58fa8859274a9fcd5cd9e599173f5445b` |
| Norma | `BaaRai/Norma v0.4.12`, `6f8b270a424f028cd4657b6a91dd92277b13163b` |
| Langage | Go |
| Licence du SDK | Apache-2.0 |

Le [go.mod d'ARTEX](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/go.mod) déclare `github.com/Autumn-27/norma v0.4.11` et substitue `github.com/BaaRai/Norma v0.4.12` par une directive `replace`. La licence du SDK ne se confond pas avec celle d'ARTEX (AGPL-3.0).

Les observations portent sur ces révisions, non sur la dernière version disponible. Les fonctionnalités décrites dans le README sont distinguées des interfaces directement relues. Aucun test, benchmark ou audit exhaustif du SDK n'a été exécuté.

## 2. Responsabilité du SDK

Norma est une bibliothèque agentique généraliste, non un moteur métier de cybersécurité. Elle fournit des primitives réutilisables pour les modèles, les conversations, les outils, le contexte et la persistance. ARTEX conserve la responsabilité de ses données métier, de ses constats et de ses règles applicatives.

```mermaid
flowchart TD
    A[Application ARTEX] --> N[Norma SDK]
    N --> L[Fournisseurs LLM]
    A --> D[PostgreSQL et stockage métier]
    N --> T[Transcriptions de sessions]
```

La séparation est logique : elle ne signifie pas que le SDK constitue un service indépendant ni que ses mécanismes garantissent à eux seuls l'isolation du processus.

## 3. Inventaire des packages

Les responsabilités ci-dessous sont celles déclarées dans le [README de Norma](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/README.md). Les interfaces explicitement inspectées sont indiquées dans la section suivante.

| Package | Responsabilité générale |
| --- | --- |
| `agentcore` | Interface publique de session et invocation du modèle |
| `llm` | Modèle de messages, interfaces fournisseurs et événements de streaming |
| `harness` | Infrastructure d'exécution des interactions et événements |
| `tool` | Contrats, registre et schémas des outils |
| `permission` | Décisions et règles de permission applicatives |
| `hook` | Points d'extension du cycle de vie |
| `compaction` | Gestion de la taille du contexte et résumés |
| `transcript` | Persistance des conversations et reprise |
| `memory` | Mémoire persistante sous forme documentaire |
| `skill` | Chargement des packages documentaires `SKILL.md` |
| `mcp` | Interopérabilité MCP, notamment stdio et serveurs internes |
| `plan` | Fonctions génériques de planification |
| `subagent`, `coordinator` | Primitives génériques de délégation et coordination |

La présence de ces packages dans le SDK ne prouve pas qu'ARTEX utilise toutes leurs fonctionnalités. En particulier, les rôles métier d'ARTEX ne doivent pas être confondus avec les abstractions génériques de Norma.

## 4. Interfaces vérifiées dans le code

| Source | Observation | Limite |
| --- | --- | --- |
| `agentcore/agentcore.go` | `Session`, `Prompt`, `Resume`, `Messages`, `Usage` et `Close` | Reprendre une conversation ne garantit pas la reprise correcte d'effets externes |
| `llm/provider.go` | `Provider`, `Config`, `StreamEvent`, `NewProvider` | Compatibilité et fidélité à vérifier par fournisseur |
| `transcript/transcript.go` | `Store`, `Append`, `Load`, `Writer`, transcriptions JSONL et identifiants de session | Le format append-only ne démontre ni immutabilité ni intégrité cryptographique |
| `memory/memory.go` | `Store`, `Scan`, `Read`, `Save`, `Index` | Persistance documentaire, non preuve de pertinence ou d'apprentissage |
| `skill/skill.go` | `Registry`, `LoadDir`, consultation des skills | Une instruction documentaire ne constitue pas une permission |
| `hook/hook.go` | Registre de callbacks et événements du cycle de vie | Un hook n'est pas une frontière d'isolation système |

Le README documente aussi la compaction, les permissions, les sous-agents et le support MCP. Le comportement complet de ces packages n'a pas été vérifié dans cette tranche d'étude.

## 5. Comparaison avec la stack Python d'Argos

Voir [l'étude LangChain, LangGraph et Deep Agents](../../frameworks/LANGCHAIN_LANGGRAPH_DEEP_AGENTS.md) pour les versions et les sources déjà examinées.

| Responsabilité | Norma | Équivalent Python à examiner |
| --- | --- | --- |
| Modèles et messages | `llm` | LangChain et intégrations fournisseurs |
| Interface agentique | `agentcore`, `harness` | LangChain `create_agent`, runtime LangGraph |
| Contexte | `compaction` | Middlewares LangChain, selon le besoin |
| État persistant | `transcript`, sessions | Checkpoints LangGraph ; transcript distinct si nécessaire |
| Mémoire durable | `memory` | LangGraph Store, selon la portée et le besoin |
| Extensions | `hook` | Middlewares et callbacks LangChain |
| Outils documentaires | `tool` | Interfaces natives de LangChain |
| MCP | `mcp` | Intégration MCP à qualifier |
| Skills | `skill` | Markdown et YAML ; support Deep Agents à étudier si nécessaire |
| Permissions | `permission` | Contrôles indépendants de l'application et de l'environnement |

Ces correspondances sont fonctionnelles, non des équivalences garanties. Un checkpoint n'est pas un transcript complet, un store n'est pas une preuve et un middleware ne remplace pas une frontière de sécurité. Le graphe d'exécution LangGraph ne représente pas automatiquement les données métier d'ARTEX.

## 6. Points forts et limites

| Point fort observé | Limite ou risque associé |
| --- | --- |
| Interface de session unifiée | Dépendance aux formats et au cycle de vie du SDK |
| Abstraction des fournisseurs | Différences de capacités, coûts et comportements des modèles |
| Streaming et événements | Charge de traitement et conservation à mesurer |
| Transcriptions locales | Confidentialité, rétention, compatibilité et restauration à qualifier |
| Compaction documentée | Perte de détails possible dans les résumés, à mesurer |
| Skills documentaires | Provenance, qualité et obsolescence des contenus |
| Points d'extension | Contrôles à vérifier indépendamment du comportement du modèle |
| Licence Apache-2.0 | Obligations de licence et provenance des dépendances à respecter |

Ces limites sont des risques ou questions d'évaluation ; elles ne constituent pas une liste de vulnérabilités démontrées.

## 7. Niveau de maturité et qualification

- **Vérifié statiquement :** version substituée, licence, arborescence et interfaces listées en section 4.
- **Documenté :** fonctionnalités génériques annoncées dans le README, sans confirmation expérimentale de chaque comportement.
- **À mesurer :** latence, consommation de tokens, fidélité des résumés, compatibilité des fournisseurs, reprise, confidentialité et séparation des sessions.
- **Non démontré :** supériorité de Norma sur LangChain/LangGraph, équivalence complète des fonctionnalités ou résistance exhaustive aux injections de prompt.

Les comparaisons expérimentales devront utiliser des tâches documentaires et des données synthétiques, des conditions reproductibles et des résultats distincts des déclarations du modèle. La version effective du fournisseur et les limites de chaque essai devront être enregistrées.

Les choix d'Argos seront consolidés dans [RECOMMENDATIONS.md](RECOMMENDATIONS.md) ; ce document n'introduit pas de nouvelle dépendance ni de décision d'implémentation.

## 8. Sources primaires

- [Norma — README](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/README.md)
- [Norma — LICENSE](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/LICENSE)
- [Norma — agentcore](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go)
- [Norma — provider](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/provider.go)
- [Norma — transcript](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/transcript/transcript.go)
- [Norma — memory](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/memory.go)
- [Norma — skills](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/skill/skill.go)
- [Norma — hooks](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/hook/hook.go)
- [ARTEX — architecture](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/ARCHITECTURE.md)
