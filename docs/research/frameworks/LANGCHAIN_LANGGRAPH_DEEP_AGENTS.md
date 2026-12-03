# LangChain, LangGraph et Deep Agents

Revue documentaire et lecture statique du SDK Python. Les versions
ci-dessous bornent l’étude. La documentation officielle évolue
indépendamment des versions et les métadonnées déclarées ne constituent
pas un verrou de dépendances pour Argos.

| Paquet examiné | Version et licence | Dépendances déclarées pertinentes |
| --- | --- | --- |
| LangChain | 1.5.2, MIT, Python ≥ 3.11. [Métadonnées](https://github.com/langchain-ai/langchain/blob/ced9bdb1a8899516b6c541fc0e19ab5f349aa0ea/libs/langchain_v1/pyproject.toml) | LangChain Core ≥ 1.8.0 et < 2, LangGraph ≥ 1.2.12 et < 1.3, Pydantic. |
| LangChain Core | 1.8.5, MIT, Python ≥ 3.11. [Métadonnées](https://github.com/langchain-ai/langchain/blob/a2d98c255a705e577019bd7b747c5073747e25b5/libs/core/pyproject.toml) | Inclut notamment LangSmith, HTTPX et Pydantic. |
| LangGraph | 1.2.24, MIT, Python ≥ 3.10. [Métadonnées](https://github.com/langchain-ai/langgraph/blob/58a6e1cc5b7dfc3619fc6e7e7573b040d554649b/libs/langgraph/pyproject.toml) | LangChain Core, LangGraph Checkpoint, LangGraph SDK, LangGraph Prebuilt, xxhash et Pydantic. |
| Deep Agents | 0.7.42, MIT, Python ≥ 3.11. [Métadonnées](https://github.com/langchain-ai/deepagents/blob/bbda2294c784600b507551eb7858d42de44b75d8/libs/deepagents/pyproject.toml) | LangChain ≥ 1.5.2, Core ≥ 1.8.5 et LangGraph ≥ 1.2.24. Les intégrations Anthropic et Google GenAI ainsi que LangSmith figurent dans les dépendances directes à ce SHA. |

## LangChain

- **Documenté.** La bibliothèque fournit une interface commune aux modèles
  et une construction d’agent avec middleware. Le contexte d’invocation
  et l’historique de conversation répondent à des besoins différents.
  L’intégration du modèle reste propre au fournisseur. [Agents](https://docs.langchain.com/oss/python/langchain/agents)
- **Vérifié dans le code.** `create_agent` assemble un `StateGraph`, lui
  passe le schéma de contexte et lui délègue le checkpointer et le store
  à la compilation. Les middlewares et le format de réponse sont des
  points d’extension du constructeur. [Constructeur](https://github.com/langchain-ai/langchain/blob/ced9bdb1a8899516b6c541fc0e19ab5f349aa0ea/libs/langchain_v1/langchain/agents/factory.py)
- **À qualifier.** Compatibilité des modèles locaux retenus, fidélité des
  sorties structurées, gestion des erreurs et données accessibles aux
  intégrations, traces ou fournisseurs. La présence de LangSmith parmi
  les dépendances ne suffit pas à établir les flux réseau en exploitation.

## LangGraph

- **Documenté.** Un checkpointer persiste l’état d’un thread. Un store
  peut porter des données applicatives accessibles entre threads.
  L’identifiant de thread sert au rattachement de l’état. Le contexte
  d’une invocation et les données de travail conservées ont des portées
  distinctes. [Persistance](https://docs.langchain.com/oss/python/langgraph/persistence)
- **Vérifié dans le code.** `StateGraph.compile` reçoit le checkpointer et
  le store. `BaseCheckpointSaver` définit le contrat du premier. Le
  corpus contient un sérialiseur chiffrant explicite. Son existence
  n’établit ni son activation ni la protection des traces, stores ou
  sauvegardes. [Compilation](https://github.com/langchain-ai/langgraph/blob/58a6e1cc5b7dfc3619fc6e7e7573b040d554649b/libs/langgraph/langgraph/graph/state.py) ·
  [Contrat de checkpoint](https://github.com/langchain-ai/langgraph/blob/58a6e1cc5b7dfc3619fc6e7e7573b040d554649b/libs/checkpoint/langgraph/checkpoint/base/__init__.py) ·
  [Sérialiseur](https://github.com/langchain-ai/langgraph/blob/58a6e1cc5b7dfc3619fc6e7e7573b040d554649b/libs/checkpoint/langgraph/checkpoint/serde/encrypted.py)
- **À qualifier.** Reprise après interruption, compatibilité des
  checkpoints après évolution du schéma, écritures concurrentes,
  séparation entre sessions, rétention et suppression. Établir ce qui
  est rejoué et ce qui doit être réconcilié pour les effets externes.

## Deep Agents

- **Documenté.** Le SDK assemble des fonctions génériques de planification,
  de délégation et de gestion du contexte. Il expose des backends de
  fichiers avec des portées et des supports de persistance différents.
  [Présentation Python](https://docs.langchain.com/oss/python/deepagents/overview) ·
  [Backends](https://docs.langchain.com/oss/python/deepagents/backends)
- **Vérifié dans le code.** `create_deep_agent` assemble ces fonctions
  autour de `create_agent`, utilise `StateBackend` par défaut et transmet
  le contexte, le checkpointer et le store. `BackendProtocol` définit
  une interface d’extension. Le code confirme la composition, avec un
  stockage effectif dépendant de la configuration. [Assemblage](https://github.com/langchain-ai/deepagents/blob/bbda2294c784600b507551eb7858d42de44b75d8/libs/deepagents/deepagents/graph.py) ·
  [Protocole backend](https://github.com/langchain-ai/deepagents/blob/bbda2294c784600b507551eb7858d42de44b75d8/libs/deepagents/deepagents/backends/protocol.py)
- **À qualifier si un besoin apparaît.** Gain mesurable pour ce besoin,
  portée du contexte entre délégations, contrôle des données persistées
  et des extensions, coûts d’exploitation et compatibilité lors des
  mises à jour d’un SDK pré-1.0. [Politique de versions](https://github.com/langchain-ai/docs/blob/main/src/oss/release-policy.mdx)

## Recouvrements et dépendance aux frameworks

L’assemblage en couches expose plusieurs interfaces pour l’état, le contexte,
la persistance et les traces. Une seconde copie de l’historique ou plusieurs
résumés concurrents peuvent diverger. Les objets internes sérialisés
compliquent la migration entre versions. À la conception, identifier les
responsabilités déjà couvertes, le propriétaire de chaque donnée et les
contrats nécessitant une indépendance vis-à-vis du framework.

Le thread, le store et les middlewares ont des fonctions techniques.
L’autorisation, la révocation, l’isolation, la confidentialité et
l’intégrité restent des garanties à vérifier indépendamment du modèle.
Le choix des adaptateurs et la compatibilité effective des versions
restent à qualifier. [Sécurité Argos](../../SECURITY.md)
