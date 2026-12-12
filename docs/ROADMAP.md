# Roadmap

Les jalons suivent la [vision produit](VISION.md) et les responsabilités de l’[architecture cible](ARCHITECTURE.md). Le CLI est prioritaire pour l’assistance aux audits web et API autorisés.

| Jalon | Intitulé | État |
| --- | --- | --- |
| [M0](#m0) | V1 Archive | Clôturé |
| [M1](#m1) | Clean Start & Product Vision | Clôturé |
| [M1.1](#m11) | Documentation & Research | En cours |
| [M2](#m2) | Architecture Design | Soumis à validation indépendante |
| [M3](#m3) | Technology Qualification | Prochain jalon, sous réserve de ses prérequis |
| [M4](#m4) | Technical Planning | Planifié |
| [M5](#m5) | Core & Agentic Infrastructure | Planifié |
| [M6](#m6) | Business State & Evidence | Planifié |
| [M7](#m7) | Tools & Interoperability | Planifié |
| [M8](#m8) | Knowledge & Skills | Planifié |
| [M9](#m9) | Agents & Workflows | Planifié |
| [M10](#m10) | Reporting | Planifié |
| [M11](#m11-backend-api) | Backend API | Planifié |
| [M12](#m12) | Frontend | Planifié |
| [M13](#m13) | System Qualification & Benchmarks | Planifié |

La sécurité, l’observabilité, les tests, les benchmarks, la qualité du code et la documentation accompagnent chaque incrément. Les contrats techniques sont définis progressivement avant les incréments qui en dépendent. Les interfaces natives sont privilégiées et une abstraction est introduite lorsqu’un besoin concret la justifie. Voir les [garanties de sécurité](SECURITY.md) et le [guide de développement](DEVELOPMENT.md).

Les évaluations documentaires et défensives accompagnent le développement. Le choix des corpus et des protocoles reste soumis à qualification. Voir la [stratégie d’évaluation](ARCHITECTURE.md#8-qualification-et-décisions-ouvertes) et l’[étude ARTEX sur les benchmarks](research/references/artex/BENCHMARKS.md).

## Périmètre par jalon

### M0

Préserver Argos V1, son historique et sa documentation comme références de travail.

- **Prérequis.** Identifier l’état V1 à archiver.
- **Livrable.** [Branche d’archive V1](https://github.com/JN13012/argos/tree/archive/argos-v1) et références historiques épinglées.
- **Validation.** Les références d’archive donnent accès au code et à la documentation aux révisions attendues.

### M1

Poser le point de départ d’Argos V2 et définir sa vision, ses domaines, son public et sa priorité CLI.

- **Prérequis.** Archive V1 disponible.
- **Livrable.** Dépôt de départ et vision produit V2.
- **Validation.** Le périmètre initial et les objectifs à terme sont explicités.

### M1.1

Rassembler les études historiques et les compléments V2 utiles à la conception, avec leurs sources et leurs limites.

Les études 01 à 04 sont clôturées sur le plan documentaire, soit **4/12 études techniques (33,3 %)**.
La prochaine dans l’ordre de recherche est [05 — DOUBLE_GRAPH](research/references/artex/DOUBLE_GRAPH.md). L’étude 06 relève d’un pilotage parallèle distinct.
[ARTEX_DIFF](research/references/artex/README.md#artex_diff) est prévu après
11 — BENCHMARKS et avant 12 — RECOMMENDATIONS. La consolidation finale des
index constitue une opération distincte.

- **Prérequis.** Vision produit et corpus de recherche identifiés.
- **Livrable.** [Index de recherche](research/README.md), études et questions de conception.
- **Validation.** L’audit indépendant examine la traçabilité des sources et la distinction entre observations, résultats rapportés et décisions Argos.

### M2

Définir l’architecture logique, la stack, les responsabilités, les autorités sur les données et les frontières de sécurité.

- **Prérequis.** Vision et résultats de recherche disponibles pour la revue.
- **Livrables.** Architecture cible, exigences de sécurité, conventions de développement et roadmap.
- **Validation.** L’audit indépendant examine la cohérence du dossier, les garanties indépendantes du modèle et la traçabilité des décisions ouvertes.

### M3

Qualifier les choix technologiques sur des données synthétiques, des documents locaux et des fonctions sans effets externes.

- **Prérequis.** Architecture cible et conclusions d’audit pertinentes pour le périmètre des essais.
- **Livrable.** Bilan reproductible des versions, des modèles locaux et des primitives éprouvées, avec résultats et limites.
- **Validation.** Les critères de qualification définis dans l’architecture sont vérifiés sur le périmètre annoncé. Les essais absents ou inconclusifs sont identifiés.
- **Décisions ouvertes.** Versions compatibles, choix des modèles, mécanismes natifs adaptés et intégrations facultatives à examiner selon les besoins.

### M4

Traduire l’architecture et les résultats de M3 en un plan de réalisation par incréments, avec leurs dépendances et leurs critères de validation.

- **Prérequis.** Résultats et limites de M3 documentés.
- **Livrable.** Plan technique et contrats nécessaires aux premiers incréments.
- **Validation.** Chaque incrément a un périmètre utile, des prérequis identifiés et des critères vérifiables. Les contrats des incréments ultérieurs restent à préciser au moment utile.

### M5

Mettre en place le socle Python, le CLI initial, la configuration et l’infrastructure agentique native de LangChain et LangGraph.

- **Prérequis.** Socle qualifié en M3 et contrats nécessaires définis en M4.
- **Livrable.** Socle local reproductible, tests et parcours CLI contrôlé couvrant les primitives de contexte, de session et d’état technique retenues.
- **Validation.** Les vérifications du socle, notamment la persistance et la reprise sur les parcours annoncés, réussissent dans le périmètre prévu.
- **Décisions ouvertes.** Support des transcripts et modalités de persistance des sessions selon la qualification.

### M6

Mettre en place l’état métier, l’Asset Graph, l’Exploration Graph, le Coverage Ledger et la conservation des preuves originales.

- **Prérequis.** Socle M5 et contrats de données et de persistance définis.
- **Livrable.** Persistance métier PostgreSQL et preuves avec métadonnées et artefacts privés associés.
- **Validation.** L’autorité des données, leur provenance, l’intégrité des preuves, la portée de la couverture et la cohérence entre la base et les fichiers après restauration sont vérifiables.

### M7

Définir les interfaces et l’inventaire des outils, ainsi que l’import structuré de résultats fournis et les intégrations justifiées.

- **Prérequis.** Contrats d’autorisation, d’entrée et de données applicables aux intégrations retenues.
- **Livrable.** Inventaire initial, import supervisé pour les formats retenus et intégration MCP uniquement si le besoin et sa qualification le justifient.
- **Validation.** Les résultats importés conservent leur provenance. Les autorisations, l’isolation, la révocation et les flux de données sont vérifiés sur les interfaces concernées.
- **Décisions ouvertes.** Catalogue définitif des logiciels et formats, après l’étude comparative prévue dans l’architecture.

### M8

Introduire le socle documentaire retenu, sa consultation en lecture seule et les skills méthodologiques.

- **Prérequis.** Socle M5 et provenance, licences et intégrité des ressources vérifiées.
- **Livrable.** Référentiels versionnés, `knowledge_lookup` et skills approuvées au format `SKILL.md`.
- **Validation.** Recherche exacte et lexicale, fidélité des citations et séparation entre ressources documentaires et autorisations vérifiées.
- **Décisions ouvertes.** Recherche sémantique, indexation vectorielle et sources dynamiques selon les besoins établis.

### M9

Définir les rôles et les workflows utiles aux parcours documentaires, défensifs et de revue supervisée de résultats fournis.

- **Prérequis.** Socle M5 et contrats des services retenus parmi M6 à M8.
- **Livrable.** Parcours supervisés avec rôles, limites et mécanismes de reprise documentés.
- **Validation.** Les scénarios contrôlés vérifient la qualité des résultats, les limites d’accès et la maîtrise des opérations par l’utilisateur.
- **Décisions ouvertes.** Répartition des rôles et adoption éventuelle de Deep Agents selon un besoin démontré.

### M10

Restituer les analyses, les constats et leurs preuves pour les parcours retenus.

- **Prérequis.** État métier et preuves de M6, résultats des parcours M9 et contrats de restitution.
- **Livrable.** Rapports traçables avec références et versions des constats et preuves utilisés.
- **Validation.** L’utilisateur peut vérifier la provenance et les limites du rapport, ainsi que détecter les rapports obsolètes et les références non vérifiables.
- **Décisions ouvertes.** Formats de restitution et d’export à retenir selon les usages.

### M11 Backend API

Exposer les services métier communs via FastAPI, avec REST pour les requêtes et SSE pour les événements.

- **Prérequis.** Services métier à exposer et contrats d’accès, de concurrence et d’échange définis.
- **Livrable.** API documentée pour les capacités retenues.
- **Validation.** Les tests vérifient les contrats, les permissions et la cohérence des accès depuis le CLI et l’API.

### M12

Introduire l’interface React, TypeScript et Vite pour les parcours disponibles via l’API.

- **Prérequis.** Contrats API M11 et parcours utilisateurs définis.
- **Livrable.** Interface progressive pour les parcours retenus et leurs états de chargement, d’erreur et d’absence de données.
- **Validation.** Les parcours, les permissions, l’accessibilité et la restitution des limites sont vérifiés de bout en bout.
- **Décisions ouvertes.** Outillage de test frontend à qualifier selon le guide de développement.

### M13

Qualifier le système intégré et établir un bilan de référence sur les capacités annoncées.

- **Prérequis.** Incréments intégrés et corpus, protocoles et critères de validation définis pour le périmètre retenu.
- **Livrable.** Bilan reproductible de qualité logicielle, qualité des analyses, performance et sécurité, avec résultats, limites et cas non mesurés.
- **Validation.** Les contrôles obligatoires réussissent et les résultats publiables restent vérifiables dans leur périmètre, selon la stratégie d’évaluation de l’architecture.
