# Architecture statique d’ARTEX

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les comparaisons avec Argos décrivent V1 au moment de la revue.
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/artex/ARCHITECTURE.md).

[Corpus, licence et index](README.md) · [Inventaire des composants](COMPONENTS.md)

ARTEX assemble un serveur Go, une console Next.js et une base PostgreSQL
partagée. Une partie des données reste dans des répertoires privés. Des
packages spécialisés isolent certaines responsabilités dans le code.
Le démarrage, l’administration et l’orchestration partagent le processus
serveur. Le SDK Norma fournit des interfaces de session, de modèles et
d’outils. Au SHA étudié, `go.mod` substitue le fork
`BaaRai/Norma v0.4.12` au module déclaré.

## Arborescence et responsabilités

| Chemin | Responsabilité et dépendance principale |
| --- | --- |
| [`cmd/artex/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/cmd/artex) | Entrée du serveur, chargement de la configuration, vérification d’isolation, cycle de vie du processus. |
| [`server/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/server) | Assemblage des services, API, sessions opérateur, orchestration des tâches et opérations administratives. Dépend notamment de `agent`, `db`, `evidence`, `traffic` et `archivestore`. |
| [`agent/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent) | Rôles et sessions, construction du contexte, catalogue d’outils, adaptation des fournisseurs. Dépend de Norma, de stores métier et de bibliothèques ARTEX. |
| [`guard/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/guard), [`intercept/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept), [`egress/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/egress), [`egress-guard/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/egress-guard) | Points de contrôle applicatifs et réseau. `guard` raccorde les contrôles aux appels. `egress-guard` relève du déploiement et d’une frontière distincte du processus Go. |
| [`db/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/db) | Schéma PostgreSQL, migrations et stores spécialisés. Porte les transactions qui font autorité pour les états métier. |
| [`traffic/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic), [`evidence/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence) | Capture et stockage de trafic d’un côté, preuves rattachées aux constats de l’autre. Le store de preuves dépend du trafic pour la matérialisation initiale et de PostgreSQL pour les références. |
| [`knowledge/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge), [`skills/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/skills) | Référentiels JSON embarqués pour le premier. Définitions Markdown et ressources de skills lues par l’assemblage de l’autre. Autorités et cycles de vie distincts. |
| [`llmpool/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmpool), [`llmrec/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec), [`mcphttp/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/mcphttp) | Bibliothèques de sélection de fournisseurs, journalisation des appels LLM et transport de connecteurs HTTP. Leurs instances sont assemblées par ARTEX. |
| [`report/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/report), [`archivestore/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/archivestore) | Rendu des livrables fondés sur les stores métier et adaptateur de stockage froid distant. Le serveur pilote les opérations de paquet et les transactions. |
| [`web/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/web), [`extension/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/extension) | Console opérateur qui consomme l’API et extension de capture distincte. La console peut être distribuée avec le binaire. |
| [`config/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/config), [`scripts/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts), [`.github/workflows/`](https://github.com/BaaRai/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/.github/workflows) | Configuration, entretien, sauvegarde, génération de référentiels, qualification et publication d’artefacts. |

[Carte amont](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/ARCHITECTURE.md) · [Dépendances Go](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/go.mod) ·
[Assemblage](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/assembly.go) · [Point d’entrée](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/cmd/artex/main.go)

## Dépendances et autorités

Les flèches indiquent des dépendances entre composants, avec un niveau de
détail centré sur les responsabilités et les données.

```mermaid
flowchart LR
    UI["Console Next.js"] --> API["API et administration"]
    CMD["Entrée du serveur"] --> API
    API --> ENG["Orchestration de tâche"]
    API --> REP["Rapports et exports"]
    API --> ARC["Gestion des archives"]
    ENG --> ROLE["Rôles et sessions ARTEX"]
    ROLE --> SDK["SDK Norma"]
    ROLE --> POL["Contrôles applicatifs"]
    ROLE --> CTX["Contexte et projections"]
    CTX --> KB["Référentiels JSON embarqués"]
    CTX --> DB[("PostgreSQL")]
    ENG --> DB
    ROLE --> TRANS["Transcriptions privées"]
    REP --> DB
    REP --> EVID["Store de preuves"]
    EVID --> DB
    EVID --> BLOBS["Blobs de preuve"]
    ARC --> DB
    ARC --> FILES["Paquet et staging privés"]
    ARC --> OBJ["Stockage objet facultatif"]
```

| Autorité | Supports et frontière de cohérence |
| --- | --- |
| État, configuration et résultats | PostgreSQL contient le registre des tâches, le graphe d’actifs, le graphe d’exploration, l’activité et les constats. Les ancres et relations relient les graphes. Certaines colonnes désignées sont chiffrées. Les migrations numérotées sont suivies par nom et empreinte. |
| Session et contexte dérivé | Les transcriptions Norma sont des fichiers JSONL privés. Les vues de contexte joignent état métier, historiques, référentiels et éventuellement des résumés reliés à leurs sources. La restauration d’une session et celle du domaine métier ont des supports différents. |
| Justification d’un constat | PostgreSQL associe les références et versions aux constats. Les blobs privés adressés par empreinte portent le contenu matérialisé des preuves. Le trafic courant a son propre cycle de vie. |
| Archives et sauvegardes | Le serveur prépare les fichiers et valide les transitions SQL. Paquets compressés, journaux de reprise, base, clés et stockage objet éventuel forment des unités de récupération distinctes. |

[Schéma](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/schema.sql) · [Migrations](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrate.go) ·
[Transcriptions](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/session.go) · [Cycle de vie détaillé](OBSERVABILITY_LIFECYCLE.md)

## Frontières de confiance

```mermaid
flowchart LR
    OPS["Opérateur"] --> AUTH["Authentification et administration"]
    AUTH --> TASK["État et périmètre persistés"]
    EXT["Données externes"] --> FILTER["Encadrement du contenu"]
    FILTER --> VIEW["Contexte présenté au modèle"]
    TASK --> VIEW
    VIEW --> LLM["Fournisseur LLM"]
    TASK --> POLICY["Contrôles de politique"]
    LLM -. "proposition sans autorité" .-> POLICY
    POLICY --> BOUNDARY["Frontières de processus et réseau"]
    BOUNDARY --> LOG["Activité et preuves privées"]
```

- **Opérateur et modèle.** L’authentification de l’API et l’autorisation
  d’une action relèvent de couches différentes. Les contrôles dépendent du
  chemin traversé. L’encadrement d’une donnée pour le modèle est distinct
  du contrôle d’accès au moment de son utilisation. [Authentification](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/auth.go) ·
  [Contrôles raccordés](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/guard/guard.go) · [Encadrement des données](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/untrusted_boundary.go)
- **Processus et hébergement.** Le serveur applique une politique de
  démarrage selon le résultat de l’autotest et la plateforme. Les
  protections de processus, la passerelle réseau optionnelle et les
  contrôles applicatifs ont des périmètres différents. Leur présence dans
  le code ne démontre pas leur couverture sur un hôte donné. [Contrat d’isolation](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation.go) ·
  [Autotest hôte](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation_unix.go) ·
  [Architecture réseau documentée](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/egress-guard/README.md)
- **Fournisseur et données privées.** La politique de sélection de profil
  et le format des appels sont distincts du filtrage des données.
  Les captures de contenu, preuves, archives, journaux et clés ont des
  exigences de rétention et de lecture propres. [Fournisseurs](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/provider.go) ·
  [Enregistrement](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/llmrec.go) · [Secrets](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets.go)

## Implications pour Argos

> Comparaison historique avec Argos V1.

ARTEX concentre son plan de contrôle dans un serveur et ses entités
relationnelles dans PostgreSQL. Argos part du CLI et d’un monolithe modulaire
avec stores propriétaires locaux. L’audit fédéré vise une lecture commune
sans seconde écriture d’autorité. Une comparaison valide doit donc partir
du propriétaire de chaque fait, de la transaction, des fichiers associés
et du mode de reprise. Les noms `Context`, `Memory`, `Skill` et
`Learning` regroupent chez ARTEX plusieurs fonctions intégrées et
quelques bibliothèques. L’[inventaire](COMPONENTS.md) précise leurs
frontières. [Architecture Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/ARCHITECTURE.md) ·
[ADR 0008](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md)
