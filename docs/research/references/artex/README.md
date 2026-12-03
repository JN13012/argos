# ARTEX

Relecture sélective de l’étude statique Argos V1, sur ARTEX au commit
`becc47a58fa8859274a9fcd5cd9e599173f5445b` (AGPL-3.0). Le complément historique
a aussi lu Norma v0.4.12, épinglé à `6f8b270a424f028cd4657b6a91dd92277b13163b`
(Apache-2.0). L’observation du code et des tests décrit les mécanismes visibles.
La couverture des contrôles sur un hôte et la restauration complète restent à
qualifier. [Étude archivée](https://github.com/JN13012/argos/tree/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/artex) ·
[Licence ARTEX](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/LICENSE) ·
[Licence Norma](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/LICENSE)

- Le serveur porte le cycle des tâches et les transitions métier. Les
  métadonnées sont dans PostgreSQL, tandis que les transcriptions de session
  sont des fichiers privés. Une reprise doit donc tenir compte des deux
  supports. [Moteur](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go) ·
  [Sessions](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/session.go)
- Les références de preuve en base pointent vers des contenus privés
  adressés par empreinte. Les tests lus portent sur la cohérence de ces
  liaisons et les opérations concurrentes. L’empreinte vérifie le contenu
  par rapport à une référence, et l’écriture SQL garde sa propre frontière.
  [Contrat de preuve](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/vulnerability-traffic-evidence.md) ·
  [Tests du store](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store_test.go)
- Les contrôles applicatifs et la protection de l’hôte ont des périmètres
  différents. La revue historique a identifié des autotests pour certaines
  préconditions. [Isolation](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation.go)

**Comparaison historique Argos V1.** Les commentaires sur la lecture fédérée,
les stores locaux et les générations de preuve visaient l’architecture
et les contrats V1. [Architecture V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/ARCHITECTURE.md) ·
[ADR 0008 V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md)
