# ARTEX — Référence d’architecture

## Objet

Ce dossier rassemble les études d’ARTEX et de son SDK Norma réalisées pour la conception d’Argos V2. Il documente leurs responsabilités, leurs choix techniques et leurs limites afin d’éclairer les décisions d’architecture d’Argos, sans reproduire systématiquement leurs composants.

## Corpus étudié

| Projet | Révision de référence | Licence |
| --- | --- | --- |
| ARTEX | [`becc47a58fa8859274a9fcd5cd9e599173f5445b`](https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b) | AGPL-3.0 |
| Norma | [`6f8b270a424f028cd4657b6a91dd92277b13163b`](https://github.com/BaaRai/Norma/tree/6f8b270a424f028cd4657b6a91dd92277b13163b), v0.4.12 | Apache-2.0 |

Le [go.mod d’ARTEX](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/go.mod) déclare `github.com/Autumn-27/norma v0.4.11` et le remplace par `github.com/BaaRai/Norma v0.4.12`. Ces révisions bornent la revue ; elles ne désignent pas nécessairement les versions les plus récentes.

## Index des études

**4 études techniques clôturées sur 12 (33,3 %).** Voir le
[registre de couverture](../../synthesis/AUDIT_COVERAGE.md) pour les
périmètres, les preuves et les limites.

| Nº | Document | Statut | Contenu |
| ---: | --- | --- | --- |
| 01 | [ARCHITECTURE.md](ARCHITECTURE.md) | Clôturée | Architecture générale, dépendances et responsabilités. |
| 02 | [COMPONENTS.md](COMPONENTS.md) | Clôturée | Cartographie transversale des composants et de leur maturité. |
| 03 | [NORMA_SDK.md](NORMA_SDK.md) · [NORMA_SDK_INTEGRATION.md](NORMA_SDK_INTEGRATION.md) · [NORMA_SDK_DIFF.md](NORMA_SDK_DIFF.md) | Clôturée | Contrats natifs de F v0.4.12. Contrats hôtes, autorités et frontières de confiance dans ARTEX épinglé. Filiation et écarts C/F/O/P de Norma, y compris les limites des oracles statiques. |
| 04 | [AGENT_ARCHITECTURE.md](AGENT_ARCHITECTURE.md) | Clôturée sur le plan documentaire | Rôles agentiques, Engine et séparation des responsabilités. |
| 05 | [DOUBLE_GRAPH.md](DOUBLE_GRAPH.md) | Prochaine étude | Asset Graph, Exploration Graph, couverture et persistance. |
| 06 | [TOOLS.md](TOOLS.md) | Pilotage parallèle distinct | Inventaire des outils, formats, catalogue, MCP et dépendances. |
| 07 | [KNOWLEDGE_AND_SKILLS.md](KNOWLEDGE_AND_SKILLS.md) | À auditer | Référentiels, consultation documentaire et skills. |
| 08 | [MEMORY_AND_LESSONS.md](MEMORY_AND_LESSONS.md) | À auditer | Sessions, mémoire, enseignements et limites du RSI. |
| 09 | [EXECUTION_AND_TRUST.md](EXECUTION_AND_TRUST.md) | À auditer | Contrats d’exécution, autorisation, isolation et frontières de confiance. |
| 10 | [OBSERVABILITY_LIFECYCLE.md](OBSERVABILITY_LIFECYCLE.md) | À auditer | Observabilité, preuves, archives et cycle de vie. |
| 11 | [BENCHMARKS.md](BENCHMARKS.md) | À auditer | Tests, corpus d’évaluation, métriques et limites de qualification. |
| 12 | [RECOMMENDATIONS.md](RECOMMENDATIONS.md) | À consolider après ARTEX_DIFF | Synthèse des enseignements et décisions proposées pour Argos V2. |

### ARTEX_DIFF

La comparaison ARTEX_DIFF est prévue après l’étude 11 — BENCHMARKS et avant
l’étude 12 — RECOMMENDATIONS. Les révisions prévues sont
[`d1196853dc9567977cb36eed8f7912b6e27f2c9f`](https://github.com/JN13012/ARTEX/tree/d1196853dc9567977cb36eed8f7912b6e27f2c9f),
[`becc47a58fa8859274a9fcd5cd9e599173f5445b`](https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b) et
[`f2723d43a27d422cf73dfbbd9941fa08025d8bd3`](https://github.com/JN13012/ARTEX/tree/f2723d43a27d422cf73dfbbd9941fa08025d8bd3).
Cette comparaison est hors numérotation des douze études techniques, comme
la consolidation finale des index, qui constitue une opération distincte.

## Provenance et limites

- La revue repose sur les sources, schémas, tests et documents des révisions épinglées. Les mécanismes présents dans le code, les annonces et les qualifications rapportées sont distingués.
- Les études à venir et ARTEX_DIFF suivent la [méthodologie de recherche](../../README.md#méthodologie-des-études-externes), exclusivement via l’intégration GitHub distante en lecture seule.
- ARTEX, ses outils et les benchmarks n’ont pas été exécutés dans le cadre de cette étude. Aucune garantie générale de production, d’isolation, de restauration ou de performance comparative n’en est déduite.
- Les documents historiques conservés (`ARCHITECTURE.md`, `OBSERVABILITY_LIFECYCLE.md`, `EXECUTION_AND_TRUST.md`) gardent leur contexte d’origine. Les comparaisons concernant Argos V1 ne constituent pas des décisions pour V2.
- Les recommandations V2 sont des propositions à valider dans les documents d’architecture et de roadmap. La présence d’un composant chez ARTEX ne justifie pas à elle seule son adoption.
- Les jeux de données embarqués conservent leurs licences propres, notamment CC BY-SA 4.0 pour WSTG et les conditions MITRE pour ATT&CK et CWE. L’étude décrit des concepts sans importer de code ni de dépendance. Voir les [notices des données](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/NOTICE) et les licences [ARTEX](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/LICENSE) et [Norma](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/LICENSE).

La revue initiale est conservée dans l’[archive Argos V1](https://github.com/JN13012/argos/tree/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/artex).

[Retour aux recherches](../../README.md) · [Architecture Argos](../../../ARCHITECTURE.md) · [Roadmap Argos](../../../ROADMAP.md)
