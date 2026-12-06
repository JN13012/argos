# ARTEX — Architecture statique

> Étude de recherche comparative pour Argos V2, consolidant la revue historique, deux audits indépendants et deux audits croisés réalisés dans ChatGPT Browser, puis les vérifications statiques complémentaires de Codex (4 décembre 2026). Elle décrit les révisions épinglées. Les décisions d’architecture Argos V2 et la qualification de sécurité ou de production relèvent de leurs documents propres.

[Corpus, licences et index][readme-md] · [Inventaire et maturité][components-md] · [Étude Norma][norma-sdk-md]

## 1. Périmètre, méthode et niveau de preuve

| Corpus | Révision épinglée | Rôle dans l'étude |
| --- | --- | --- |
| ARTEX | [`becc47a58fa8859274a9fcd5cd9e599173f5445b`][artex-tree] | Source primaire du système étudié. |
| Norma | [`6f8b270a424f028cd4657b6a91dd92277b13163b`][norma-tree], tag `v0.4.12` | SDK effectivement référencé par ARTEX. |
| Argos | [`70b2b356d856475371d152fddc796966023a9bba`][argos-tree] | Document de départ : `docs/research/references/artex/ARCHITECTURE.md`, blob `cbe681787b3fc9ba13f171bb427ac1747ae887e8`. |
| Argos V1 | [`e28b135aeecbfc5b948efdd1457e7e5f4816ee68`][github-com-jn13012-argos-tree-e28b135aeecbfc5b948efdd1457e7e5f4816ee68] | Archive historique, sans portée normative pour V2. |

Le module Go d'ARTEX est `github.com/Autumn-27/artex`. Son `go.mod` déclare `github.com/Autumn-27/norma v0.4.11`, remplacé par `github.com/BaaRai/Norma v0.4.12`. Les imports conservent donc le chemin de module historique de Norma ; ils ne désignent pas une seconde version simultanément intégrée. Le [tag Norma v0.4.12][norma-tag] résout vers le commit épinglé ; le tag est déclaré non signé, sans chaîne de confiance jusqu'à l'auteur initial. Le `go.sum` contient les empreintes du module de remplacement.

Les arbres Git récursifs du [fork étudié][artex-api-tree] et du [dépôt amont][upstream-api-tree] correspondent au SHA étudié : même arbre, mêmes 1 382 entrées (1 251 blobs et 131 arbres), mêmes chemins, modes et SHA ; les réponses ne sont pas tronquées. Cela établit l'identité des snapshots comparés, pas leur innocuité ni l'authenticité d'une distribution binaire. Les 44 liens uniques du document Argos initial se répartissent en 38 références ARTEX, 3 références historiques Argos V1 et 3 renvois relatifs locaux ; les chemins ont été retrouvés dans les arbres respectifs. Voir [document initial][argos-original].

**Convention de lecture :**

- **Vérifié statiquement (V)** : mécanisme, import, manifeste, chemin ou configuration observé dans le corpus épinglé. Une valeur par défaut est une valeur de configuration, pas une mesure en production.
- **Interprétation (I)** : qualification architecturale ou regroupement fonctionnel déduit des sources. Les diagrammes logiques utilisent ce niveau.
- **Non démontré (ND)** : propriété qui nécessiterait une analyse supplémentaire, une résolution de build, l'inspection d'un artefact ou une validation dynamique. Une absence d'observation n'est pas une preuve d'absence.

**Audits Browser.** Les passes initiales combinent l’inventaire Git, l’inspection des en-têtes des 338 Go hors tests (généralement les 100 premières lignes) et la lecture ciblée de fichiers structurants, de manifestes, de configurations et de documents. L’audit indépendant Browser a aussi récupéré 201 fichiers frontend hors tests pour extraction textuelle et examiné les 19 migrations. Les audits croisés ont recontrôlé les comptages et des sources structurantes par échantillonnage.

**Audit et comparaison Codex.** L’audit a recalculé en mémoire les deux arbres Git et les SHA des 1 483 blobs, dont 17 ressources binaires ARTEX, via l’intégration GitHub. Les racines obtenues sont `64ded7a251142b5148d996f1cb2015f9665065ca` pour ARTEX et `7e6a10a1f7ba52c1fcc8952601fdde0c7674e9a1` pour Norma. Il a extrait lexicalement les imports de 834 Go ARTEX et 227 Go Norma et les références aux modules de 215 sources frontend. La comparaison et la correction ont recontrôlé les divergences significatives dans les blobs épinglés, notamment les écritures SQLite. Ces mesures complètent celles des passes Browser. Aucun parseur AST Go, compilateur, code du corpus, script, outil ou test du corpus n’a été exécuté. Les études spécialisées restent les références pour leurs questions propres.

Sources : [`go.mod`][gomod] · [`go.sum`][gosum] · [`Norma/go.mod`][norma-go-mod] · [`docs/ARCHITECTURE.md`][upstream-architecture] (carte amont, à confronter au code).

## 2. Vue système et qualification architecturale

**I —** ARTEX est un monolithe applicatif modulaire Go à orchestration agentique. Le serveur réunit l'administration, les API, le moteur de tâches et l'assemblage des composants. Les rôles s'appuient sur Norma comme bibliothèque embarquée, non comme service distant obligatoire. Le système déployé peut comporter PostgreSQL, des processus enfants, un navigateur, des connecteurs et des fournisseurs externes ; le terme monolithe concerne le plan de contrôle applicatif, pas la totalité de l'infrastructure.

**V —** L'interface Next.js peut être exportée statiquement et intégrée au binaire Go sous le build tag `embedui`. Le développement sans cet embarquement utilise un serveur frontend séparé. PostgreSQL est requis par le Manager pour l'état métier ; SQLite et les fichiers portent d'autres domaines de persistance.

| Plan logique (I) | Composants représentatifs |
| --- | --- |
| Présentation et intégrations | Console web, API HTTP, SSE, extension navigateur, chat bridge. |
| Contrôle | `server`, Manager, Engine, ordonnanceur, gestion des tâches et des politiques. |
| Exécution | `agent`, sessions Norma, catalogue d'outils, hooks, processus externes et MCP. |
| Données | PostgreSQL, SQLite pour les captures en ligne et leur index, fichiers privés, référentiels et archives. |
| Infrastructure | Configuration, identité de processus, conteneurs, hôte, réseau et services distants. |

Ce découpage est une vue d'analyse, non une liste de cinq services autonomes ou de couches Go strictement étanches.

```mermaid
flowchart LR
    UI["Console Next.js"] -->|HTTP / SSE| API["API et administration"]
    EXT["Extension navigateur"] -->|Ingestion| API
    subgraph APP["Processus serveur ARTEX"]
        API --> CTRL["Manager / Engine / Scheduler"]
        BR["Chat bridge / runner configuré"] -.-> CTRL
        CTRL --> AG["Rôles et contexte ARTEX"]
        AG -->|Options et contrats injectés| SDK["Sessions et harness Norma"]
        CTRL --> DATA["Stores métier et services de données"]
        CTRL --> NOTIF["Notifications"]
        SDK --> TOOLS["Catalogue / hooks / outils"]
    end
    MSG["Service conversationnel externe"] <--> BR
    DATA --> PG[("PostgreSQL")]
    DATA --> SQL[("SQLite : index et contenus en ligne")]
    DATA --> FS["Fichiers et blobs privés"]
    DATA -.-> OBJ["S3 facultatif"]
    SDK --> LLM["Fournisseur LLM"]
    TOOLS --> EXEC["Processus et services externes"]
    NOTIF --> CHANNEL["Canaux de notification"]
```

Les flèches représentent des interactions logiques, pas des imports ni des frontières de sécurité. Le chat bridge est intégré au serveur et ne nécessite pas un passage par l'API HTTP interne pour chaque action.

Sources : [`cmd/artex/main.go`][main] · [`server/server.go`][server] · [`server/manager.go`][manager] · [`server/webui_embed.go`][embed-ui] · [`web/next.config.mjs`][artex-web-next-config-mjs] · [`server/chatbridge.go`][chatbridge-server].

## 3. Cartographie des packages et composants

### 3.1. Répertoires Go

**V —** L'arbre non tronqué du commit contient 1 251 entrées hors répertoires, dont 834 fichiers `.go` : 496 fichiers `_test.go` et 338 autres fichiers Go, répartis en 23 répertoires. Le comptage inclut les variantes par plateforme et build tags, indépendamment de leur compilation effective. Les deux points d'entrée sont distincts.

| Répertoire | Go hors tests | Responsabilité principale |
| --- | ---: | --- |
| `agent/` | 65 | Rôles, sessions, outils métier, construction du contexte, adaptation des fournisseurs. |
| `archivestore/` | 1 | Adaptateur du stockage objet S3. |
| `chatbridge/` | 5 | Messagerie entrante, routage et configuration des canaux. |
| `cmd/artex/` | 1 | Point d'entrée du serveur, configuration, isolation et arrêt. |
| `cmd/artex-archive-check/` | 1 | Exécutable distinct de vérification du stockage objet. |
| `config/` | 2 | Résolution des chemins et paramètres de démarrage. |
| `db/` | 69 | Schéma, migrations et stores PostgreSQL du domaine. |
| `egress/` | 2 | Régulation des requêtes sur les chemins intégrés. |
| `enrich/` | 1 | Enrichissement automatique des actifs. |
| `evidence/` | 1 | Matérialisation et stockage des preuves associées aux constats. |
| `guard/` | 1 | Raccordement des décisions d'interception aux hooks Norma. |
| `intercept/` | 21 | Règles, décisions, contrôles d'action et Target Gate. |
| `knowledge/` | 1 | Chargement et consultation des référentiels embarqués. |
| `llmpool/` | 2 | Sélection, rotation et bascule des fournisseurs LLM. |
| `llmrec/` | 3 | Télémétrie, consommation et enregistrement des appels LLM. |
| `mcphttp/` | 2 | Transport client MCP distant HTTP/SSE. |
| `notify/` | 15 | Notifications sortantes, configuration et transports. |
| `report/` | 3 | Rendu et traitement des livrables issus des données métier. |
| `server/` | 111 | Composition, API, Manager, Engine, Scheduler et opérations administratives. |
| `sidequestion/` | 4 | Questions contextuelles adressées au LLM. |
| `traffic/` | 19 | Capture, proxy, indexation, import/export et traitement du trafic. |
| `traffic/hookvm/` | 3 | Interpréteur contraint des hooks de trafic. |
| `traffic/rewrite/` | 5 | Traitement des règles de réécriture du trafic. |
| **Total** | **338** | **23 répertoires**. |

Le tableau compte des répertoires Go hors tests. Le nombre de packages compilés dépend de la cible. `hardening/` possède des ressources et du code de test et n’entre pas dans les 23 répertoires de ce tableau. Ensemble, `server/`, `agent/` et `db/` regroupent 245 des 338 Go hors tests.

### 3.2. Composants hors de ce comptage

| Composant | Responsabilité |
| --- | --- |
| `web/` | Console Next.js / React, graphes, vues de gestion et d'observabilité. |
| `extension/` | Extension de navigateur distincte, capture et ingestion. |
| `skills/` | Définitions Markdown, scripts, références et autres ressources ; chargement par assemblage. |
| `knowledge/data/` | Jeux de données JSON embarqués et notices de provenance. |
| `egress-guard/` | Infrastructure de filtrage réseau facultative, distincte du processus Go. |
| `hardening/` | Règles d'interception additionnelles à installer volontairement. |
| `scripts/`, scripts racine | Installation, sauvegarde, maintenance et qualification. |
| `.github/workflows/` | Intégration continue et publication d'artefacts. |
| `docs/`, `screenshots/` | Documentation et ressources de présentation. |
| `Dockerfile`, fichiers Compose | Construction et variantes de déploiement. |

**Inventaire complémentaire Codex.** Les 1 251 blobs ARTEX se répartissent en 338 Go hors tests, 515 tests ou fixtures dont 496 Go, 216 sources ou ressources frontend, 23 SQL, 24 fichiers d’intégration ou de déploiement, 23 scripts ou utilitaires, 27 contenus ou supports de skills, 37 fichiers de documentation ou de texte, 10 configurations ou données, sept manifestes ou verrous, quatre fichiers de licence, 17 ressources binaires et 10 autres métadonnées ou ressources. Cette classification est exclusive. Le seul répertoire `web/`, toutes catégories confondues, contient 240 blobs. Norma contient 232 blobs : 110 Go hors tests, 117 Go de test et cinq autres fichiers.
Dans `server/` et `agent/`, certains sous-systèmes transversaux n'ont pas de package autonome : navigateur partagé, ordonnancement, budget hiérarchique, sélection lexicale des outils, enveloppes de données, confinement de fichiers, ingestion de scans, adaptation Bedrock et reprise des archives distantes. Leur existence n'implique pas qu'ils soient tous actifs par défaut.

Sources : [arbre Git récursif][artex-api-tree] · [`server/sharedbrowser.go`][browser] · [`server/scheduler.go`][scheduler] · [`agent/budget.go`][artex-agent-budget-go] · [`agent/toolrag.go`][artex-agent-toolrag-go] · [`agent/data_envelope.go`][data-envelope] · [`agent/filetools.go`][artex-agent-filetools-go] · [`agent/scan_ingest_tool.go`][artex-agent-scan-ingest-tool-go] · [`agent/bbot_ingest_tool.go`][artex-agent-bbot-ingest-tool-go] · [`agent/bedrock_gateway.go`][bedrock] · [`server/task_archive_remote.go`][archive-remote] · [`cmd/artex-archive-check/main.go`][archive-check]. Voir [COMPONENTS.md][components-md] pour le détail et la maturité.

### 3.3. Organisation du client Web

L’audit indépendant a ciblé 201 fichiers TS/TSX, JS, MJS et CSS hors tests sous `web/src/` (209 fichiers pour les mêmes extensions en incluant les huit fichiers de tests recensés dans ce périmètre). Ce périmètre n’inclut pas tous les scripts de build, fichiers JSON ni tests hors `web/src/`.

| Groupe | Fichiers | Rôle |
| --- | ---: | --- |
| `app/` | 67 | Pages, routes et layouts |
| `components/` | 81 | Composants métier et primitives d’interface |
| `lib/` | 35 | Client HTTP/SSE, types et utilitaires |
| `hooks/` | 5 | Adaptation React des opérations et de l’état |
| `stores/` | 3 | État client, préférences et entreprise active |
| Autres | 10 | Configuration, navigation, i18n, scripts, proxy et styles |
| **Total** | **201** | |

```mermaid
flowchart TD
    APP["App Router / pages / layouts"] --> COMP["Composants UI et métier"]
    APP --> H["Hooks React"]
    APP --> ST["Stores Zustand"]
    APP --> NAV["Navigation / configuration"]
    APP --> LIB["Bibliothèques internes"]
    COMP --> H
    COMP --> LIB
    H --> LIB
    ST --> LIB
    NAV --> I18N["Internationalisation"]
    COMP --> I18N
    LIB --> I18N
    LIB --> API["Client HTTP / SSE"]
    API -->|Modes avec backend| GO["Serveur Go"]
    API -.->|Mode démonstration| MOCK["Fixtures du navigateur"]
```

*Vue agrégée des principales responsabilités et dépendances. Le client HTTP/SSE constitue un zoom dans `lib`. Les imports relatifs, de type ou dynamiques et les dépendances du bundler ont un périmètre plus large.*

**Mesures Codex.** Sous tout `web/`, les 215 sources TS, TSX et MJS ont fourni 1 560 références lexicales aux modules, dont 1 117 internes. Les 29 fichiers `page.tsx` participent au routage App Router. Le dénominateur des passes Browser au §14 porte sur les sources hors tests sous `web/src`.

| Bibliothèque | Usage observé |
| --- | --- |
| XYFlow | Visualisation du graphe d’exploration ([source][ui-exploration]) |
| AntV G6 | Visualisation de couverture ([source][ui-coverage]) |
| Recharts | Graphiques statistiques ([source][ui-chart]) |
| Zustand | État client ([source][ui-stores]) |
| React Markdown / Remark GFM | Rendu Markdown ([source][ui-markdown]) |
| Radix UI / Base UI | Primitives UI ([source][ui-components]) |
| DnD Kit | Glisser-déposer ([source][ui-tasks]) |
| Tailwind CSS | Style ([source][ui-css]) |

**I —** Les graphes du frontend représentent des projections des données métier. XYFlow et AntV G6 ne sont pas les moteurs de persistance du double graphe. Les stores Zustand ne sont pas l’autorité transactionnelle des tâches ou des constats.

### 3.4. Modes frontend

| Mode | Comportement |
| --- | --- |
| Production embarquée | Export statique Next.js puis intégration dans le binaire Go (`embedui`) |
| Développement | Serveur Next.js séparé, reverse proxy `/api` vers le backend Go |
| Démonstration | Fixtures côté navigateur et parcours partiels, utilisables sans backend opérationnel. Certains téléchargements, imports, exports et rejeux sont indisponibles. |

Dans `next.config.mjs`, la branche export statique précède la branche mock, puis viennent les réécritures de développement. Le client lit son réglage mock indépendamment. Le binaire Go sans `embedui` répond 404 pour le service de l’interface.

Sources : [configuration Next][next-config] · [limites du mock][web-mock-limits] · [interface embarquée][embed-ui] · [stub Go][webui-stub] · [Dockerfile][dockerfile] · [développement][dev].

### 3.5. État et authentification côté navigateur

Le client utilise l’API HTTP et un transport SSE sur `fetch` permettant l’envoi d’un bearer token. Le jeton est conservé dans `localStorage` et un cookie écrit par JavaScript (`SameSite=Lax`, `Secure` si HTTPS, non HttpOnly puisque créé côté client). Des préférences peuvent être conservées côté navigateur. Ces mécanismes introduisent une frontière de confiance avec le contexte JavaScript du navigateur. Le frontend statique est publiquement servi ; les contrôles d’accès aux données relèvent notamment du middleware de l’API et de ses exceptions explicites.
Le client décode des données de session pour l’affichage et la navigation. La validation du jeton et l’autorisation des opérations relèvent du serveur Go.

Sources : [auth.ts][ui-auth], [sse.ts][ui-sse], [preferences-storage.ts][ui-prefs], [API serveur, L1117–1140][api-middleware].

### 3.6. Extension distincte

L’extension Manifest V3 déclare notamment les permissions `debugger`, `storage`, `tabs` et des autorisations d’hôtes `<all_urls>`. Elle capture des échanges depuis un onglet via les interfaces du navigateur et les transmet à l’API d’ingestion. Elle ne constitue ni le frontend Next.js ni le navigateur partagé du backend.

Sources : [manifest.json][extension-manifest], [background.js][extension-bg], [server/traffic_ingest.go][traffic-ingest].

## 4. Dépendances internes et assemblage

### 4.1. Matrice des imports directs observés

**V —** Une flèche `A → B` dans cette section signifie qu'un fichier Go hors tests de `A` importe `B` dans les sources inspectées. Les imports standards, Norma et les modules tiers ne sont pas inclus dans cette matrice. Les relations résultent de l'union des variantes de fichiers ; elles ne sont pas nécessairement présentes simultanément dans un build.

| Importateur | Packages ARTEX directement importés |
| --- | --- |
| `cmd/artex` | `agent`, `config`, `egress`, `server` |
| `cmd/artex-archive-check` | `archivestore` |
| `server` | `agent`, `archivestore`, `chatbridge`, `config`, `db`, `egress`, `enrich`, `evidence`, `guard`, `intercept`, `llmpool`, `llmrec`, `mcphttp`, `notify`, `report`, `sidequestion`, `traffic`, `traffic/rewrite` |
| `agent` | `db`, `egress`, `guard`, `intercept`, `knowledge`, `llmrec`, `sidequestion` |
| `db` | `config`, `notify`, `sidequestion` |
| `traffic` | `db`, `egress`, `intercept`, `traffic/hookvm`, `traffic/rewrite` |
| `evidence` | `db`, `traffic` |
| `enrich` | `db`, `egress`, `intercept` |
| `intercept` | `config`, `db` |
| `guard` | `intercept` |
| `egress` | `intercept` |
| `llmrec` | `db` |
| `report` | `db` |
| `chatbridge` | `notify` |
| `archivestore`, `config`, `knowledge`, `llmpool`, `mcphttp`, `notify`, `sidequestion`, `traffic/hookvm`, `traffic/rewrite` | Aucun import direct vers un autre package ARTEX observé. |

La dernière ligne n'exclut ni les dépendances externes, ni les appels via interfaces ou les effets runtime. Cette matrice synthétise l'extraction de la seconde passe ; la dernière vérification a recontrôlé les relations sensibles par échantillonnage ciblé, sans refaire les 338 lectures.

```mermaid
flowchart TD
    CMD["cmd/artex"] --> S["server"]
    CMD --> A["agent"]
    CMD --> C["config"]
    CMD --> EG["egress"]
    CHECK["cmd/artex-archive-check"] --> AR["archivestore"]
    S --> A
    S --> AR
    S --> CB["chatbridge"]
    S --> C
    S --> DB["db"]
    S --> EG
    S --> EN["enrich"]
    S --> E["evidence"]
    S --> G["guard"]
    S --> I["intercept"]
    S --> LP["llmpool"]
    S --> LR["llmrec"]
    S --> MCP["mcphttp"]
    S --> N["notify"]
    S --> R["report"]
    S --> SQ["sidequestion"]
    S --> T["traffic"]
    S --> RW["traffic/rewrite"]
    A --> DB
    A --> EG
    A --> G
    A --> I
    A --> K["knowledge"]
    A --> LR
    A --> SQ
    DB --> C
    DB --> N
    DB --> SQ
    T --> DB
    T --> EG
    T --> I
    T --> RW
    T --> VM["traffic/hookvm"]
    EN --> DB
    EN --> EG
    EN --> I
    E --> DB
    E --> T
    I --> C
    I --> DB
    G --> I
    EG --> I
    CB --> N
    LR --> DB
    R --> DB
```

Ce graphe comporte 23 nœuds et 50 relations distinctes, sans cycle relevé dans cette union textuelle. Codex a retrouvé exactement les mêmes arêtes. Les 253 occurrences d’imports internes hors tests comptent aussi les répétitions par fichier. Les interactions avec les services externes sont représentées ailleurs.

### 4.2. Interprétation et relations d'assemblage

**I —** `server` est le principal *composition root* applicatif. Il importe directement 18 packages ARTEX et assemble les services de domaine. Le couplage direct `agent → db` montre que le domaine agentique n'est pas entièrement indépendant des stores. `db → notify` et `db → sidequestion` témoignent également d'une dépendance à des structures ou services de domaine ; cela ne démontre ni une inversion de dépendance systématique ni un cycle d'import.

Le package `report` importe `db`, pas `evidence` directement dans la cartographie observée. Le serveur coordonne notamment les deux lors des exports. `evidence` utilise `db` et `traffic`. `chatbridge` réutilise `notify` ; ce sont néanmoins des responsabilités distinctes (interaction entrante et notifications sortantes).

Les appels via hooks, interfaces injectées et callbacks ne se déduisent pas toujours de la seule direction des imports. L'assemblage des outils par le serveur, par exemple, est injecté dans l'infrastructure des agents ; il ne signifie pas que `agent` importe `server`.

Sources : [`server/server.go`][server] · [`server/manager.go#L20-L29`][manager-imports] · [`server/assembly.go`][assembly] · [`agent/assembly.go`][artex-agent-assembly-go] · [`db/notification.go`][db-notify] · [`db/side_questions.go`][db-side] · [`chatbridge/config.go`][chatbridge-config] · [`report/findings.go`][report-findings] · [`server/finding_traffic_export.go`][artex-server-finding-traffic-export-go] · [`traffic/traffic.go#L34-L39`][artex-traffic-traffic-go-l34-l39] · [`traffic/rewrite_hooks.go`][rewrite-hooks].

**ND —** Pas de graphe transitif certifié par le compilateur, de résolution exhaustive des build tags, ni de mesure des couplages runtime dans cette étude.

## 5. Stack technique, dépendances et provenance

### 5.1. Socle technique

| Élément | Déclaration ou version au commit étudié | Usage |
| --- | --- | --- |
| Go | `1.26.11` dans ARTEX ; `1.26.3` dans Norma | Backend et SDK. |
| PostgreSQL | Image `16-alpine` dans les configurations Compose principales | Domaine relationnel. |
| SQLite | `modernc.org/sqlite v1.52.0` | Métadonnées et contenus de trafic en ligne, index FTS5 si disponible. |
| Next.js / React | `16.4.6` / `19.2.7` verrouillés | Console opérateur. |
| Node.js | Famille 22 dans le Dockerfile, installation runtime `22.23.4` | Construction web et scripts/outils externes. |
| Python | Image de base `3.12` | Outils et environnements de scripts. |
| Chromium / Playwright | Playwright `1.64.1` déclaré | Automatisation navigateur et intégrations. |
| S3 | AWS SDK Go v2 | Stockage d'archives facultatif. |

Sources : [`go.mod`][gomod] · [`Norma/go.mod`][norma-go-mod] · [`Dockerfile`][dockerfile] · [`docker-compose.yml`][compose] · [`web/package-lock.json`][web-lock].

### 5.2. Modules Go structurants

Le manifeste ARTEX contient 22 modules directs déclarés et 50 indirects. `go.sum` contient 198 entrées pour 95 chemins de modules distincts ; ce n'est pas un inventaire des modules effectivement liés dans un binaire.

| Module direct ou famille | Version | Licence principale identifiée | Usage observé |
| --- | --- | --- | --- |
| Norma (remplacement) | `0.4.12` | Apache-2.0 | Sessions, harness, outils, fournisseurs, hooks. |
| `jackc/pgx/v5` | `5.10.0` | MIT | Driver PostgreSQL. |
| `modernc.org/sqlite` | `1.52.0` | BSD-3-Clause | Driver du magasin SQLite de trafic. |
| `lqqyt2423/go-mitmproxy` | `1.9.2` | MIT | Proxy et capture HTTP(S). |
| `miekg/dns` | `1.1.72` | BSD-3-Clause | DNS. |
| `projectdiscovery/dnsx` | `1.2.3` | MIT | Enrichissement DNS intégré. |
| `mvdan.cc/sh/v3` | `3.14.1` | BSD-3-Clause | Analyse syntaxique shell. |
| `golang-jwt/jwt/v5` | `5.3.1` | MIT | JWT. |
| `gorilla/websocket` | `v1.5.4-0.20240701034025-d67f41855da4` | BSD-2-Clause | Communications navigateur. |
| `google/uuid` | `1.6.0` | BSD-3-Clause | Identifiants. |
| `andybalholm/brotli` | `1.2.7` | MIT | Décodage des corps. |
| `klauspost/compress` | `1.20.2` | BSD-3-Clause, dispositions complémentaires | Zstandard. |
| `golang.org/x/crypto` | `0.59.0` | BSD-3-Clause | bcrypt, fonctions cryptographiques. |
| `golang.org/x/net` | `0.62.0` | BSD-3-Clause | Réseau, domaines et IDNA. |
| `golang.org/x/text` | `0.44.0` | BSD-3-Clause | Encodages et normalisation. |
| `golang.org/x/sys` | `0.50.0` | BSD-3-Clause | Interfaces système Unix. |
| `aws/aws-sdk-go-v2` (six modules) | Voir ci-dessous | Apache-2.0 (voir provenance en annexe C) | S3 et protocole d'événements AWS. |

Modules AWS déclarés : racine `1.47.5`, `aws/protocol/eventstream 1.7.25`, `config 1.33.13`, `credentials 1.20.13`, `feature/s3/manager 1.23.19`, `service/s3 1.114.6`. L’audit indépendant Browser indique avoir consulté leurs licences Apache-2.0. Après la consolidation Browser, la comparaison Codex a contrôlé individuellement les six références amont reprises en annexe C.

Norma déclare notamment `creack/pty 1.1.24` (MIT), `hinshun/vt10x` (commit `5011da428d02`, MIT), `golang.org/x/net 0.55.0` (BSD-3-Clause) et `gopkg.in/yaml.v3 3.0.1` (MIT et Apache-2.0 selon les fichiers). La déclaration `x/net` d'ARTEX est supérieure à celle du SDK ; la résolution finale du module n'a pas été recalculée par Go.

**Transitifs Go structurants.** Les manifestes épinglés établissent notamment les liens `pgx → puddle 2.2.2`, `SQLite → libc 1.72.3 / mathutil 1.7.1`, `S3 → Smithy 1.28.7` et `dnsx → cdncheck 1.2.13 / retryabledns 1.0.111`. ARTEX déclare également `modernc.org/memory 1.11.0` comme indirect. Les licences exactes des trois transitives modernc restent à vérifier. Ces arêtes de manifestes documentent la résolution déclarée, avec sélection effective par le build non vérifiée. [Manifeste pgx][pgx-go-mod] · [Manifeste SQLite][sqlite-go-mod] · [Manifeste S3][aws-s3-go-mod] · [Manifeste dnsx][dnsx-go-mod].

Sources : [`go.mod`][gomod] · [`go.sum`][gosum] · [`Norma/go.mod`][norma-go-mod] · [`db/db.go`][db] · [`traffic/traffic.go`][traffic] · [`enrich/enrich.go`][enrich] · [`archivestore/s3.go`][s3] · [`agent/bedrock_gateway.go`][bedrock]. Voir l’annexe C pour les preuves de licence par version et la provenance des vérifications. Les licences principales ont été consultées aux versions concernées (exemples : [pgx][github-com-jackc-pgx-blob-v5-10-0-license], [SQLite][github-com-modernc-org-sqlite-blob-v1-52-0-license], [proxy MITM][github-com-lqqyt2423-go-mitmproxy-blob-v1-9-2-license], [compression][github-com-klauspost-compress-blob-v1-20-2-license], [AWS][github-com-aws-aws-sdk-go-v2-blob-v1-47-5-license-txt]).

### 5.3. Deux environnements npm distincts

**V —** Le frontend déclare 23 dépendances directes applicatives et **14** de développement ; son lockfile contient 753 entrées hors racine. Le skill `api-recon` possède son propre manifeste et son lockfile (85 entrées hors racine, `puppeteer-core 23.11.1`, licence Apache-2.0 déclarée). Ce n'est pas une dépendance du frontend principal.

| Frontend | Contrainte déclarée | Version verrouillée | Licence déclarée |
| --- | --- | --- | --- |
| Next.js | `^16.4.6` | `16.4.6` | MIT |
| React | `^19.2.7` | `19.2.7` | MIT |
| TypeScript | `^5.9.3` | `5.9.3` | Apache-2.0 |
| Tailwind CSS | `^4.1.5` | `4.3.2` | MIT |
| AntV G6 | `^5.1.1` | `5.1.1` | MIT |
| XYFlow | `^12.3.0` | `12.11.1` | MIT |
| Zustand | `^5.0.14` | `5.0.14` | MIT |
| Recharts | `^3.8.0` | `3.8.0` | MIT |
| Radix UI | `^1.6.0` | `1.6.0` | MIT |
| Lucide React | `^1.22.0` | `1.22.0` | ISC |
| Biome | `^2.5.1` | `2.5.1` | MIT OR Apache-2.0 |

Les deux lockfiles comportent 838/838 entrées hors racine avec une métadonnée de licence (753 + 85). Six entrées frontend sans champ `integrity` propre sont marquées `inBundle` ; ce n’est pas à lui seul un défaut d’intégrité. Les lockfiles incluent notamment des variantes de plateforme et des dépendances de développement. Des déclarations LGPL-3.0-or-later et MPL-2.0 y figurent ; leur présence ne démontre pas leur redistribution dans l'export statique. Les licences npm sont ici celles déclarées dans les manifestes, pas une vérification individuelle de toutes les archives distribuées.

Sources : [`web/package.json`][web-package] · [`web/package-lock.json`][web-lock] · [`skills/api-recon/scripts/package.json`][skill-package] · [`skills/api-recon/scripts/package-lock.json`][skill-lock].

**Transitifs npm structurants.** Le verrou frontend distingue SWC par plateforme, Zustand direct `5.0.14` et Zustand `4.5.7` imbriqué sous React Flow. Lightning CSS `1.32.0` déclare MPL-2.0. Le SDK MCP JavaScript `1.29.0` apparaît dans la chaîne de développement de `shadcn`. Le bundle effectivement livré et l’activation de composants ne se déduisent pas du seul verrou. [Verrou frontend][web-lock].
### 5.4. Exécutables, services et reproductibilité

Le Dockerfile prévoit notamment Nuclei `3.11.1`, HTTPX `1.12.0`, Subfinder `2.17.0`, Katana `1.8.0`, FFUF `2.3.0`, Dalfox `3.2.4`, SQLMap `1.9.9`, BBOT `3.0.2`, Nuclei Templates `10.5.1`, Playwright MCP `0.0.83`, Playwright CLI `0.1.22` et Nmap sans version individuellement épinglée dans ce fichier. Il faut distinguer bibliothèque Go intégrée, exécutable disponible, outil effectivement lié à un rôle, mécanisme d'ingestion métier et service externe.

Plusieurs images de base sont épinglées par digest ; des versions, empreintes ou commits sont fixés pour des outils, et le lockfile BBOT comporte 68 déclarations de paquets fixées et 2 517 occurrences de hashes SHA-256. Des dépendances système et certaines phases de résolution complémentaires ne sont pas individuellement verrouillées. La présence d'un outil dans l'image ne démontre ni son usage pendant une mission ni l'existence d'un orchestrateur spécialisé pour cet outil.

**ND —** La reproductibilité binaire intégrale, les licences de toutes les dépendances transitives et la composition exacte d'une image distribuée ne sont pas établies.

Sources : [`Dockerfile`][dockerfile] · [`requirements-bbot.lock`][bbot-lock] · [`agent/scan_ingest_tool.go`][artex-agent-scan-ingest-tool-go] · [`agent/bbot_ingest_tool.go`][artex-agent-bbot-ingest-tool-go] · [`server/customtool.go`][artex-server-customtool-go]. Inventaire opérationnel : [TOOLS.md][tools-md] ; qualification : [BENCHMARKS.md][benchmarks-md].

### 5.5. Licences et attribution

ARTEX contient une licence AGPL-3.0 ; Norma une licence Apache-2.0. `web/LICENSE` contient une licence MIT attribuée au projet frontend d'origine, ce qui ne suffit pas à déterminer la licence exclusive de chaque ajout frontend. La [notice de connaissance][knowledge-notice] exclut explicitement les données embarquées de l’AGPL d’ARTEX. Les référentiels embarqués conservent leurs propres conditions : WSTG (CC BY-SA 4.0), ATT&CK et CWE (conditions MITRE). BBOT relève de l'AGPL-3.0 ; les autres exécutables ont leurs conditions propres, notamment SQLMap (GPL-2.0 ou ultérieure avec clarifications et exceptions) et Nmap (licence de la distribution/version concernée à vérifier).

L'étude décrit des concepts et ne transfère ni code ni dépendance vers Argos. La conformité d'une redistribution et les conséquences juridiques d'une éventuelle intégration sont hors de ce constat architectural.

Sources : [`LICENSE`][artex-license] · [`Norma/LICENSE`][norma-license] · [`web/LICENSE`][artex-web-license] · [`knowledge/NOTICE`][knowledge-notice] · [`knowledge/data/sources.json`][knowledge-sources] · [BBOT][github-com-blacklanternsecurity-bbot-blob-v3-0-2-license] · [SQLMap][github-com-sqlmapproject-sqlmap-blob-cceda39208b5aad478de2c3f731df4239d9881f6-license].

## 6. Frontière ARTEX / Norma / tiers

### 6.1. Imports directs du SDK

| Package Norma | Importateurs ARTEX observés | Responsabilité générique |
| --- | --- | --- |
| `agentcore` | `agent` | Construction, options et cycle de vie des sessions. |
| `harness` | `agent`, `server`, `sidequestion` | Boucle agentique, événements et contrats de hooks. |
| `llm` | `agent`, `server`, `llmpool`, `llmrec`, `mcphttp`, `sidequestion` | Interfaces et clients de modèles. |
| `tool` | `agent`, `server`, `traffic`, `mcphttp` | Contrats et registre d'outils. |
| `permission` | `agent`, `server`, `traffic`, `mcphttp` | Infrastructure de permissions. |
| `hook` | `guard` | Registre des hooks. |
| `transcript` | `agent`, `server`, `llmrec` | Historique JSONL et identifiants de session. |
| `compaction` | `agent`, `sidequestion` | Gestion du contexte et résumés. |
| `noaadapter` | `agent` | Adaptation de la compression NOA. |
| `skill` | `server` | Chargement et registre de skills. |
| `mcp` | `server` | Client MCP, notamment stdio. |

Il s'agit des onze packages importés directement observés, pas de l'ensemble des dépendances transitives du SDK. L'usage du package `harness` par `sidequestion` pour des structures et la capture n'implique pas une boucle agentique dans `SideQuestionService`.

### 6.2. Répartition des responsabilités

| Fonction | ARTEX | Norma ou tiers |
| --- | --- | --- |
| Planification et orchestration | Objectifs, intentions, coordination, cycle de vie des tâches et intervention humaine. | Norma exécute les sessions ; il ne porte pas le domaine ARTEX. |
| Exécution | Choix du rôle, catalogue, visibilité, outils métier, contexte et politiques injectées. | Harness, registre, contrats d'outils, primitives de permission et hooks. |
| Fournisseurs | Profils, routage, pool, adaptation, instrumentation et enregistrement. | Interfaces et transports Norma, SDK AWS selon le chemin concerné. |
| Contexte | Projections métier, digests, leçons RSI, enveloppes de données et politique de sélection des outils. | Transcriptions, compaction et NOA lorsque configurés. |
| Fichiers et réseau | Confinement, remplacement/adaptation d'outils, interception, capture et contrôles du domaine. | Outils génériques Norma, bibliothèques réseau et primitives OS. |
| MCP et skills | Visibilité, assemblage, déverrouillage conditionnel et transport MCP HTTP/SSE. | Registry de skills et client stdio Norma. |
| Persistance | PostgreSQL, trafic, evidence, archivage, métadonnées et cycle de vie. | Transcripts Norma, drivers SQL, compression et SDK S3. |

Les options génériques `Plan` et `Memory` de Norma sont atteintes statiquement via `agentcore` et leur assemblage dépend des options de session. `subagent` et `coordinator` sont présents dans le SDK. Aucun import direct ARTEX vers ces quatre packages n’a été observé et leur activation dans les sessions étudiées reste non démontrée. Le Planner et les workers d’ARTEX portent une orchestration applicative distincte.

L’arbre Norma comprend 16 packages SDK hors tests et six packages de démonstration ou d’exemple. Dans le SDK, `agentcore` assemble la session autour de `harness`, qui s’appuie sur `llm`, `permission` et `tool`. `hook`, `plan`, `skill` et `mcp` exposent des extensions. `transcript` et `memory` portent des mécanismes de persistance génériques. `compaction`, `noa` et `noaadapter` gèrent le contexte. `coordinator` et `subagent` fournissent les primitives de coordination du SDK.

La fabrique de modèles Norma distingue Anthropic, Chat Completions et Responses. ARTEX complète cette base par ses profils et les adaptations Ollama et Bedrock Gateway. Dans Norma, le constructeur assigne un ID de session indépendamment du writer JSONL, dont le raccordement dépend du magasin fourni. Voir la divergence de commentaire au §13. [Fabrique Norma][norma-provider] · [Adaptation ARTEX][artex-provider] · [Identifiant de session][norma-session-id].

Sources : [`Norma/agentcore/agentcore.go#L85-L94`][norma-agentcore-agentcore-go-l85-l94] · [`Norma/agentcore/agentcore.go#L284-L365`][norma-agentcore-agentcore-go-l284-l365] · [`Norma/harness/query.go`][norma-query] · [`Norma/harness/tools.go`][norma-harness-tools-go] · [`Norma/memory/memory.go`][norma-memory-memory-go] · [`Norma/plan/plan.go`][norma-plan-plan-go] · [`agent/assembly.go`][artex-agent-assembly-go] · [`server/assembly.go`][assembly] · [`server/mcpdiscover.go`][mcpdiscover]. Étude détaillée : [NORMA_SDK.md][norma-sdk-md].

## 7. Architecture d'exécution

### 7.1. Démarrage et orchestration

**V —** Le point d’entrée résout la configuration et les privilèges, prépare l’identité d’exécution et applique la politique d’isolation selon l’autotest et la plateforme. Le Manager ouvre les stores. PostgreSQL est initialisé avec schéma et migrations sous verrou. `server.New` compose les services, lance certains traitements en arrière-plan et tente la reprise des tâches admises non terminales avant de rendre la main au point d’entrée. L’écoute HTTP s’ouvre ensuite.

```mermaid
flowchart TD
    BOOT["Entrée cmd/artex"] --> CFG["Configuration et préparation des privilèges"]
    CFG --> TEST["Autotest d’isolation si applicable"]
    TEST --> ISO{"Politique d'isolation"}
    ISO -->|Démarrage refusé| STOP["Arrêt"]
    ISO -->|Accepté ou dégradé| MGR["Manager : stores et services"]
    MGR --> SRV["Server.New : assemblage"]
    SRV --> REST["Tentative de reprise avant le retour de server.New"]
    SRV -.-> BG["Services de fond selon configuration"]
    REST --> HTTP["Ouverture HTTP : API et console"]
    HTTP -->|Signal d’arrêt| CLOSE["Fermeture de l’écoute"]
    CLOSE --> DRAIN["Drainage des tâches"]
    DRAIN --> FLUSH["Vidage des écritures de santé LLM"]
    FLUSH --> STORES["Fermeture des magasins"]
```

Le diagramme montre l’ordre de la tentative de reprise et de l’ouverture HTTP. Les services de fond restent asynchrones. À l’arrêt, le point d’entrée applique des délais de fermeture et de drainage, journalise leurs erreurs et vide les écritures de santé LLM avant la fermeture du gestionnaire. La réussite du drainage sous panne reste non démontrée.

Sources : [point d’entrée et arrêt][main-lifecycle] · [privilèges][execpriv] · [isolation][isolation] · [gestionnaire][manager] · [reprise dans le constructeur][artex-server-server-go-l334-l395] · [schéma et migrations][artex-db-db-go-l178-l225].

### 7.2. Deux boucles distinctes

L'Engine démarre une boucle Planner, une boucle de récupération des claims et un ensemble de workers (3 par défaut selon le Manager). Un coordinateur de délai intervient si un timeout est configuré. Le moteur, et non le rôle Worker seul, revendique une intention par `runWorkerStep`, puis la traite via `runIntent`. Le jeton de claim, le heartbeat et les écritures conditionnées par ce jeton participent au contrôle de concurrence. Une exécution détachée peut également rejoindre ce même chemin métier.

```mermaid
flowchart TD
    subgraph AR["ARTEX — boucle métier"]
        STATE["Objectifs / graphes / état métier"] --> PLAN["Planification et sélection des intentions"]
        PLAN --> CLAIM["Engine : claim et admission"]
        STATE -->|Intentions déjà disponibles| CLAIM
        CLAIM --> ROLE["Rôle et contexte de session"]
        OBS["Activité, observations et écritures métier"] --> STATE
    end
    subgraph NO["Norma — boucle de session"]
        INPUT["Contexte et catalogue"] --> LLM["Appel du modèle"]
        LLM --> DEC{"Proposition d'outil ?"}
        DEC -->|Oui| POLICY["Permissions et hooks configurés"]
        POLICY -->|Autorisé| TOOL["Exécution de l'outil"]
        POLICY -->|Refus| RES["Résultat ou erreur"]
        TOOL --> RES
        RES --> INPUT
        DEC -->|Non / terminaison| OUT["Événements et résultat de session"]
    end
    ROLE --> INPUT
    RES -.-> OBS
    OUT --> OBS
```

Le Planner ne précède pas obligatoirement chaque exécution : une intention déjà ouverte ou revendiquée peut être traitée directement par un worker, sans premier tour de planification. Les deux boucles sont des responsabilités imbriquées, non une séquence obligatoire. Le modèle ne possède pas l'autorité métier du store ; des outils ou des opérations du serveur effectuent les écritures. Les refus, fins de tour, reprises, pauses, annulations et délais dépendent du chemin d'exécution. Le schéma ne prétend pas décrire toutes les terminaisons possibles.

Sources : [`server/engine.go#L846-L876`][artex-server-engine-go-l846-l876] · [`server/engine.go#L1178-L1240`][artex-server-engine-go-l1178-l1240] · [`server/manager.go`][manager] · [`agent/capture.go#L18-L89`][artex-agent-capture-go-l18-l89] · [`Norma/harness/query.go`][norma-query] · [`Norma/harness/tools.go`][norma-harness-tools-go].

### 7.3. Rôles et catalogue

| Rôle ou configuration | Responsabilité et particularité |
| --- | --- |
| Goals | Décomposition et contraintes ; session au catalogue métier restreint. |
| Planner | Planification et évaluation du domaine ; sessions avec outils et contexte assemblés, notamment outils génériques de base et WebFetch sur le chemin étudié. |
| Worker | Traitement d'une intention, outils, observations et résultats sous orchestration de l'Engine. |
| Main Agent | Interface d'orchestration de tâche avec l'opérateur ; catalogue de base métier, sans outils génériques d'exécution directe. |
| Chat Agent | Infrastructure de conversation ; outils différents selon le rôle configuré. |
| Auto | Configuration orientée orchestration, sans outils SDK d'exécution directe ni exécution de skills/MCP dans l'assemblage étudié. |
| Retester | Rôle spécialisé de revalidation ; cycle métier dans le serveur. |

Le catalogue effectif combine outils de base, outils métier, visibilité, configuration, skills et MCP selon le rôle. La projection facultative Tool RAG intervient après résolution du catalogue et ne constitue pas un mécanisme d'autorisation. Le code de résolution peut revenir au catalogue par défaut si la lecture de la table des outils échoue : ne pas qualifier cette résolution seule de frontière systématiquement fail-closed.

Sources : [`agent/goals.go#L154-L197`][artex-agent-goals-go-l154-l197] · [`agent/planner.go`][artex-agent-planner-go] · [`agent/worker.go`][worker] · [`agent/mainagent.go`][artex-agent-mainagent-go] · [`agent/chat.go`][agent-chat] · [`server/finding_retests.go`][artex-server-finding-retests-go] · [`server/assembly.go#L44-L60`][artex-server-assembly-go-l44-l60] · [`server/assembly.go#L288-L299`][artex-server-assembly-go-l288-l299]. Détails : [AGENT_ARCHITECTURE.md][agent-architecture-md], [TOOLS.md][tools-md].

## 8. Architecture des données et autorités de persistance

### 8.1. Registre des autorités

**V —** PostgreSQL n'est pas l'unique support de persistance. Les données métier, les transcriptions, le trafic, les preuves et les paquets archivés n'ont pas les mêmes transactions ni le même cycle de vie.

| Domaine | Autorité / support principal | Frontière de cohérence |
| --- | --- | --- |
| Tâches, objectifs, intentions, contraintes, actifs, ancres, relations et couverture | PostgreSQL | Transactions des stores du domaine. |
| Constats et revalidation | PostgreSQL | État, versions, liens métier et workflow. |
| Activité d’exploration | PostgreSQL, `activity` et `activity_outbox` | L’outbox reprend certaines insertions échouées dans le contexte de l’exploration. |
| Autorisations, décisions, règles, configurations et usage LLM | PostgreSQL | Écritures métier distinctes des logs du serveur. Une partie des secrets est chiffrée. |
| Journaux du serveur | stderr, anneau mémoire, diffusion et PostgreSQL | Anneau de 3 000 lignes. La diffusion et la persistance asynchrone sont bornées et peuvent perdre des lignes. Le magasin PostgreSQL est raccordé séparément. |
| Conversations, déclenchements, notifications et approbations des chat bridges | PostgreSQL | Journaux, événements et opérations propres à ces domaines. |
| Captures de contexte des questions latérales | PostgreSQL | Snapshots et échanges du service. |
| Règles de transformation du trafic et versions des hooks | PostgreSQL | Configuration et historique distincts du contenu capturé. |
| Télémétrie de contexte LLM | PostgreSQL | Tailles, compteurs, usages et métadonnées ; distincte des captures de contenu. |
| Digests et relations de couverture | PostgreSQL | Objets dérivés reliés à leurs membres. |
| Préférences et état client | Navigateur, stores frontend | Non autorité transactionnelle du domaine. |
| Enregistrements détaillés LLM | PostgreSQL | Capture facultative, distincte des compteurs d'usage. |
| Trafic courant : métadonnées et recherche | SQLite en mode WAL, FTS5 si disponible | Métadonnées HTTP et TCP/UDP, traces de réécriture, empreintes et liens de blobs. FTS5 est un index de recherche dérivé. |
| Trafic courant : données en ligne | Colonnes BLOB de SQLite | Corps HTTP jusqu’à 256 Kio dans le chemin de capture standard. Messages WebSocket et événements SSE, ou aperçu, suivant leur limite propre. TCP/UDP brut : données capturées en ligne dans la limite de l’aperçu prévu. |
| Trafic courant : données déportées | Fichiers sous `traffic/_blobs/sha256/` | Au-delà du seuil applicable, octets conservés adressés par SHA‑256. SQLite conserve un aperçu ou un marqueur et l’empreinte lorsque l’écriture du fichier réussit. |
| Preuves rattachées aux constats | PostgreSQL et fichiers `evidence/` | PostgreSQL porte les liaisons et métadonnées. Le magasin de preuves matérialise des copies distinctes du trafic courant et vérifie leur taille et leur empreinte. |
| Transcriptions conversationnelles | JSONL (Norma) | Ajouts lorsque le magasin est raccordé et vidage du tampon. Durabilité après panne non démontrée. |
| Contexte NOA | Fichiers par session lors d’un raccordement réussi | Originaux archivés et état versionné `state.json`, avec des rôles différents. |
| Workspace et sorties volumineuses | Fichiers | ARTEX possède et raccorde les répertoires de spill. La capture Norma y écrit les sorties concernées. |
| Skills et connaissances | Fichiers Markdown, ressources, JSON embarqués ; visibilité en PostgreSQL | Séparer contenu et configuration d'accès. |
| Leçons RSI | PostgreSQL | Enseignements métier réutilisables. |
| Archives de tâches | PostgreSQL, paquets TAR.ZST, S3 éventuel | Métadonnées, staging, journaux de reprise et contenu. |
| Clés cryptographiques | Fichiers ou configuration de démarrage | Matériel de signature et de chiffrement, hors workspace ordinaire. |
| Budgets actifs | Mémoire et reconstitution partielle depuis PostgreSQL | Registre runtime, consommation persistée au périmètre défini. |

Les deux graphes résident dans PostgreSQL : le graphe d'actifs décrit ce qui existe ; le graphe d'exploration décrit ce qui a été envisagé, exécuté ou observé, avec relations et ancres vers les actifs. Les détails de modélisation relèvent de [DOUBLE_GRAPH.md][double-graph-md].

```mermaid
flowchart LR
    APP["Serveur ARTEX"] --> DOMAIN["Stores métier"]
    DOMAIN --> PG[("PostgreSQL")]
    APP -.->|Si le magasin est disponible| TRAF["Traffic Store"]
    TRAF --> IDX[("SQLite : métadonnées, BLOB en ligne et aperçus")]
    IDX -.->|Index dérivé si disponible| FTS[("FTS5")]
    TRAF -->|Contenus déportés| TB["Fichiers de trafic adressés par SHA-256"]
    IDX -.->|Empreinte et référence| TB
    APP --> EVID["Evidence Store"]
    EVID --> PG
    EVID --> EB["Blobs de preuves"]
    TRAF -.->|Matérialisation| EVID
    APP --> BUD["Registre budget en mémoire"]
    PG -.->|Reconstruction partielle| BUD
    APP --> SESS["Sessions Norma"]
    SESS --> TX["JSONL si magasin raccordé"]
    APP -->|Propriétaire et raccordement| SPILL["Spill et fichiers de run"]
    SESS -->|Écrit les sorties concernées| SPILL
    SESS -.->|Si raccordé| NOA["Originaux et état NOA"]
    APP --> LOG["Journaux serveur : stderr et anneau mémoire"]
    LOG -.->|Écriture asynchrone bornée| PG
    APP --> ARC["Gestionnaire d'archives"]
    ARC --> PG
    ARC --> PKG["Paquets TAR.ZST, staging et journaux"]
    ARC -.-> S3["S3 facultatif"]
```

Les flèches indiquent des usages et flux de données simplifiés. Elles n'impliquent pas une transaction distribuée unique ni que PostgreSQL pilote directement les autres supports.

Sources : [schéma PostgreSQL][schema] · [migrations][artex-db-migrate-go] · [schéma SQLite des captures][traffic-sqlite-schema] · [écriture des corps][traffic-inline-and-blobs] · [magasin de preuves][evidence] · [assemblage des preuves][artex-server-finding-traffic-go-l22-l23] · [transcriptions Norma][norma-transcript] · [reprise de session][session] · [spill][artex-agent-spill-go] · [NOA][noa] · [archives][archives] · [journaux serveur][log-sink].

### 8.2. Emplacements structurants

Exemple de disposition relative au répertoire de données configuré (certains chemins n'existent que lorsque le mécanisme correspondant est utilisé) :

```text
data/
├── tasks/
├── transcripts/
├── spill/
│   ├── tasks/
│   └── sessions/
├── traffic/
│   ├── _index/index.sqlite
│   ├── _blobs/sha256/
│   └── _ca/
├── evidence/
│   ├── blobs/
│   └── .staging/
├── noa/
└── archives/tasks/
    ├── .staging/
    ├── .restore/
    ├── .remote/
    └── task-*.tar.zst
keys/
├── jwt.key
└── secret.key
skills/
```

Le répertoire des clés et celui des skills sont résolus séparément. Les sorties de run peuvent aussi utiliser un répertoire `cmd-output` selon le chemin d’exécution ; les transcriptions, sorties et preuves ne sont pas interchangeables. Leurs emplacements réels dépendent de la configuration et du déploiement ; `keys/` correspond notamment à la disposition Docker. Les migrations numérotées sont suivies par version, nom et empreinte ; le corpus en contient 19 (voir §8.5). SQLite s'ouvre en mode WAL sur son chemin d'index. Le Manager tente d'initialiser le store si l'adresse de proxy est renseignée ; une erreur peut le rendre indisponible. Ce démarrage du store n'est pas le réglage de capture agentique, chargé séparément depuis PostgreSQL. L’usage du proxy et l’exposition des outils de trafic aux agents dépendent des conditions d’assemblage et de disponibilité correspondantes ; la désactivation de la capture agentique ne rend pas à elle seule le store indisponible. L'ingestion externe de l'extension requiert un store disponible ; le handler n'impose pas directement le réglage de capture agentique. Sources : [initialisation][manager-traffic] · [ingestion][traffic-ingest]. Le store de preuves matérialise des blobs distincts du trafic courant, avec des références en PostgreSQL.

**V — Stockage direct et matérialisation.** Dans `exchange_bodies`, `req_body` et `resp_body` contiennent les petits corps HTTP ou un aperçu du corps déporté. `req_blob`, `resp_blob` et `blob_refs` relient les fichiers quand ils existent. Les messages WebSocket et les événements SSE ont leur propre seuil en ligne dans `stream_messages`. Le code peut tronquer le payload conservé avant cette décision. Les enregistrements TCP/UDP bruts utilisent des colonnes et des seuils d’aperçu distincts. Un échec de matérialisation peut laisser un aperçu sans blob. `ex_fts` est un index FTS5 distinct des colonnes de corps et des fichiers. Les copies de preuve sont dans un autre magasin, avec leurs liaisons dans PostgreSQL. [Schéma SQLite][traffic-sqlite-schema] · [Seuil et écriture des corps][traffic-inline-and-blobs] · [Flux WebSocket et SSE][traffic-stream-store] · [TCP brut][traffic-raw-tcp-store] · [UDP brut][traffic-raw-udp-store] · [Preuves][evidence].

Sources : [`config/config.go`][config] · [`db/migrate.go`][artex-db-migrate-go] · [`db/migrations`][migrations] · [`traffic/traffic.go#L302-L325`][artex-traffic-traffic-go-l302-l325] · [`traffic/archive.go`][traffic-archive] · [`evidence/store.go`][evidence] · [`server/task_archive_package.go#L85-L130`][artex-server-task-archive-package-go-l85-l130].

### 8.3. Budgets : registre mémoire et consommation persistée

Les budgets de tâche et d'intention sont facultatifs. Le moteur crée un registre en mémoire, réserve une marge pour la clôture et utilise la consommation pour l'admission des travaux. Contrairement au commentaire de `.env.example` indiquant un redémarrage à zéro, `seedBudget` reconstruit les totaux d'un nouveau registre depuis `llm_usage`. La requête `TaskLLMSpend` retient les catégories `planner`, `worker`, `judge` et `compactor`, pas tous les appels associés à la tâche. Les moyennes par worker ne sont pas restaurées ; une erreur de lecture peut empêcher la reconstruction et les écritures d'usage sont best-effort.

**ND —** Ce mécanisme ne démontre pas une comptabilité exhaustive et atomique de tous les appels, ni un plafond financier strict. Les budgets ne sont donc ni entièrement volatils ni intégralement persistés dans tous leurs détails.

Sources : [`.env.example#L53-L55`][artex-env-example-l53-l55] · [`agent/budget.go#L95-L124`][artex-agent-budget-go-l95-l124] · [`server/engine_budget.go#L29-L49`][artex-server-engine-budget-go-l29-l49] · [`db/llm_usage.go#L37-L55`][artex-db-llm-usage-go-l37-l55] · [`llmrec/llmrec.go#L338-L365`][artex-llmrec-llmrec-go-l338-l365].

### 8.4. Archivage, sauvegarde et reprise

Le serveur coordonne la création et la restauration des paquets, les transitions SQL, le staging et les journaux de reprise. Les archives peuvent inclure fichiers de tâche, transcriptions, trafic, preuves et enregistrements LLM selon les chemins et données concernés. Pour l’option S3, l’envoi relit intégralement le paquet, vérifie la taille et le SHA‑256 et exige la confirmation du chiffrement côté serveur attendu (AES256 ou KMS) avant la transition PostgreSQL. À la restitution, la lecture revérifie la taille et l’empreinte du paquet. L’exigence de confirmation du chiffrement côté serveur s’applique à l’envoi. Une configuration S3 invalide empêche la création d’archive. Certains échecs de reprise locale empêchent le démarrage du worker. [Envoi et validation][s3-upload-verification] · [Restitution][s3-download-verification] · [Reprise du worker][archive-recovery] · [Transition PostgreSQL][archive-remote-commit].

`cmd/artex-archive-check` vérifie activement le stockage objet. Le contrôle utilise un échantillon temporaire pour vérifier écriture, lecture et suppression, sans intervenir sur les tâches existantes. Aucun résultat de ce contrôle n’est établi par cette étude statique. [Commande de contrôle][archive-check].

```mermaid
flowchart LR
    ACTIVE["Tâche et supports actifs"] --> STAGE["Préparation / staging local"]
    STAGE --> PACK["Paquet compressé et métadonnées"]
    PACK --> LOCAL["Stockage local"]
    PACK -. "si configuré" .-> REMOTE["S3 : envoi et vérification"]
    REMOTE -. "vérification réussie" .-> COMMIT["Transition d’archive par ARTEX"]
    COMMIT --> PG
    LOCAL --> RESTORE["Restauration et vérification"]
    REMOTE --> RESTORE
    RESTORE --> ACTIVE
    PG[("PostgreSQL : états et références")] <--> STAGE
    PG <--> RESTORE
    JOURNAL["Journaux locaux de reprise"] -. "coordination" .-> STAGE
    JOURNAL -. "coordination" .-> RESTORE
```

*Représentation du cycle logique, non d’une machine d’états exhaustive ; les transitions d’erreur, suppressions et cas intermédiaires ne sont pas tous représentés.*

Le script de sauvegarde fournit principalement un dump PostgreSQL, avec archivage facultatif du répertoire `data/` monté depuis l’hôte. Les volumes Desktop, les clés, la configuration, les skills modifiés et le stockage objet demandent une prise en compte adaptée. Le répertoire `.remote/` porte des journaux de nettoyage distant. `.restore/` et `.staging/` coordonnent des opérations locales.

Pour les fichiers d’une tâche, le collecteur sélectionne le workspace, le spill et les transcriptions correspondantes. Le répertoire global NOA est hors de ce périmètre. Une sauvegarde de l’ensemble de `data/`, lorsqu’elle est réalisée et couvre le répertoire concerné, suit un périmètre distinct. [Sélection des fichiers de tâche][archive-file-selection] · [Raccordement NOA][noa] · [Script de sauvegarde][backup].

La restauration nécessite les clés correspondant aux secrets déjà chiffrés. Le code refuse d’en générer une nouvelle lorsque ces secrets existent et que leur clé est indisponible. La cohérence d’une sauvegarde commune de PostgreSQL, SQLite/WAL, des fichiers et de S3 à un même instant reste non démontrée. [Chargement des clés][secrets].

Sources : [`server/task_archives.go`][archives] · [`server/task_archive_package.go`][archive-package] · [`server/task_archive_remote.go`][archive-remote] · [`archivestore/s3.go`][s3] · [`scripts/backup.sh`][backup] · [`docs/OPS.md`][ops]. Détails et qualification : [OBSERVABILITY_LIFECYCLE.md][observability-lifecycle-md].

### 8.5. PostgreSQL, migrations et outbox

Le [schéma SQL][schema] et ses 19 migrations contiennent 67 déclarations `CREATE TABLE`, dont 57 dans le socle et 10 dans les migrations. La table de suivi `schema_migrations` est déclarée en Go. Les tables ci-dessous sont représentatives. Les comptes décrivent les sources avant application du DDL.

| Domaine | Tables représentatives |
| --- | --- |
| Actifs et périmètre | `companies`, `assets`, `company_scope`, `task_scope` |
| Exploration | `explorations`, `exploration_nodes`, `exploration_edges`, `exploration_anchors` |
| Tâches | `tasks`, `task_constraints`, `task_templates`, `task_relations`, `task_asset_links` |
| Agents et assemblage | `agents`, `agent_prompts`, `agent_visibility`, `agent_skill_visibility`, `tools`, `mcp_servers`, `mcp_tools_cache` |
| Conversations et activités | `main_sessions`, `conversations`, `conversation_activities`, `activity`, `activity_outbox` |
| Journaux du serveur | `server_logs` |
| Contrôles | `intercept_rules`, `intercept_pending`, `target_pins`, `asset_intercept_rules`, `task_intercept_rules` |
| Constats et preuves | `findings`, `finding_retests`, `traffic_evidence_snapshots`, `finding_traffic_bindings` |
| LLM | `llm_profiles`, `llm_profile_health`, `task_llm_profiles`, `llm_records`, `llm_usage`, `llm_context` |
| Planification et communication | `agent_triggers`, `scheduler_state`, `notification_channels`, `notification_events`, `notification_deliveries`, `chat_bridges`, `chat_bridge_approvals` |
| Questions latérales | `side_question_sessions`, `side_question_requests` |
| Apprentissage et couverture | `rsi_lessons`, `rsi_lesson_evidence`, `rsi_lesson_usage`, `coverage_ledger`, `coverage_ledger_history` |
| Archives | `task_archives` |

Certaines tables résultent des migrations, notamment les tables LLM, l’outbox d’activité, les règles et hooks de trafic et les chat bridges. Les 19 fichiers SQL numérotés ont été examinés par l’audit indépendant ; leurs noms et le mécanisme de migration ont été recontrôlés lors des audits croisés :

| Migrations | Domaines couverts |
| --- | --- |
| `0001`–`0004` | Enregistrements et consommation LLM, index de périmètre et temporels |
| `0005`–`0008` | Transformations de trafic, outbox, état de rédaction des constats, provenance de transformations |
| `0009`–`0011` | Télémétrie de contexte, index du dashboard, hooks et versions |
| `0012`–`0014` | Retrait et historisation des preuves de leçons, profils Bedrock |
| `0015`–`0019` | Chat bridges, accès, réparation de provenance des faits historiques, partage de texte, approbations |

**V —** Le mécanisme de migration suit les versions, noms et empreintes des fichiers appliqués. Il refuse notamment une migration appliquée absente du binaire, modifiée ou dont le nom a changé, ainsi que l’insertion d’une migration antérieure à une migration déjà appliquée. Les transactions SQL ne couvrent pas par nature les écritures de fichiers ou les services externes.

L’outbox d’activité récupère certaines insertions échouées de l’activité d’exploration. L’insertion réussie et la suppression de l’entrée correspondante sont transactionnelles. Le code peut supprimer une entrée dont le contenu ne se décode pas ou qui atteint la limite de cinq tentatives infructueuses. La livraison exhaustive des événements reste non démontrée. [Outbox d’activité][activity-outbox].

Sources : [db/db.go][db], [db/schema.sql][schema], [db/migrate.go, L112–176][migrate], [migrations][migrations], [db/activity_outbox.go][activity-outbox].

## 9. Contexte, connaissances et mémoire

La gestion du contexte est distribuée entre ARTEX et Norma. Il ne faut pas réduire ces fonctions à un unique moteur Memory ou RAG.

| Mécanisme | Origine | Objet |
| --- | --- | --- |
| Knowledge Pack | ARTEX | Consultation de référentiels JSON embarqués (ATT&CK, CWE, WSTG). |
| Skills | Norma + ARTEX | Définitions, chargement, visibilité et invocation. |
| Tool RAG | ARTEX | Projection lexicale du catalogue déjà lié. |
| Compaction | Norma | Réduction du contexte conversationnel. |
| NOA | Norma + ARTEX | Compression expérimentale et facultative, avec décisions impliquant le modèle et repli local en cas de dépassement de contexte. |
| Digests métier | ARTEX | Synthèse et projection des données d'exploration. |
| Transcriptions | Norma | Historique conversationnel lorsque configuré. |
| RSI Lessons | ARTEX | Enseignements métier stockés et réinjectés. |
| Memory Markdown | Norma | Capacité générique ; activation dans les sessions ARTEX étudiées non démontrée. |

**V —** Tool RAG utilise BM25, désactivé par défaut, avec un Top K de 12 outils non essentiels et un seuil de catalogue de 20. Il intervient après `ToolResolve` et ne peut qu'en retirer des outils, sans ajouter de droit ni modifier les schémas. Il n'établit pas l'existence d'une base vectorielle. Aucun moteur vectoriel dédié n'a été identifié dans les mécanismes étudiés.

NOA est résolu par run ; lorsqu'il est activé avec succès, le compactor hôte remplace la compaction intégrée. En cas d'échec d'intégration, le code prévoit un retour à la compaction habituelle. Les résumés et digests sont des vues dérivées, non un remplacement de l'autorité métier. La compaction du graphe ARTEX (Cold Graph / Digest Compaction) est distincte de NOA et de la compaction conversationnelle Norma : elle combine maintenance synchrone et compression des nœuds éligibles, avec relations `covers` et versions persistées. L’extraction initiale RSI des leçons des tâches clôturées est déterministe ; elle n’entraîne pas le modèle et ne modifie pas elle-même les prompts. La télémétrie de contexte est distincte des captures normalisées ou brutes des appels LLM. Les originaux NOA sont conservés sous `<workDir>/noa/<sessionID>/` lorsque le mécanisme est actif. Les notices de provenance des connaissances déclarent 706 entrées ATT&CK, 133 WSTG et 956 CWE, avec dates et empreintes des sources. Sources : [compaction ARTEX][compaction] · [cold graph][coldgraph] · [digests][digest] · [leçons][lessons] · [télémétrie][llm-context] · [capture][llm-capture] · [provenance des données][knowledge-sources].

Lorsque le raccordement NOA réussit, le SDK ajoute aux originaux de compression un état de session versionné, `state.json`. Le magasin générique offre aussi une variante en mémoire. Le chemin ARTEX examiné fournit un répertoire d’archives. Dans le magasin de transcriptions JSONL, un ajout vide le tampon applicatif. Une ligne JSON malformée peut faire échouer la lecture. La normalisation des blocs à la reprise couvre un problème différent. [État NOA][norma-noa-state] · [Repli local][norma-noa-overflow] · [Transcriptions][norma-transcript] · [Reprise Norma][norma-agentcore].

Sources : [`knowledge/knowledge.go`][artex-knowledge-knowledge-go] · [`agent/knowledge_tool.go`][knowledge-tool] · [`agent/toolrag.go`][artex-agent-toolrag-go] · [`agent/assembly.go#L80-L91`][artex-agent-assembly-go-l80-l91] · [`agent/noa.go#L17-L64`][artex-agent-noa-go-l17-l64] · [`db/lessons.go`][lessons] · [`Norma/agentcore/agentcore.go`][norma-agentcore] · [`Norma/compaction/compaction.go`][norma-compaction-compaction-go]. Études : [KNOWLEDGE_AND_SKILLS.md][knowledge-and-skills-md], [MEMORY_AND_LESSONS.md][memory-and-lessons-md].

## 10. Interfaces et intégrations

### 10.1. Interfaces principales

| Interface | Composant et frontière |
| --- | --- |
| Console et API HTTP | `net/http` et frontend Next.js ; administration et accès aux ressources. |
| SSE | Diffusion des événements et mises à jour ; client web par flux `fetch`. |
| Fournisseurs LLM | Profils et adapters ARTEX/Norma, transports de modèle, éventuels services distants. |
| MCP stdio | Processus enfant via le client Norma, identité exécutante selon configuration. |
| MCP HTTP/SSE | Client `mcphttp` ARTEX, transport distant et paramètres associés. |
| Navigateur partagé | Service optionnel, profils, leases et contrôle CDP (WebSocket ou pipe). |
| Extension | Processus navigateur distinct, capture puis ingestion via API. |
| Messagerie entrante | `chatbridge` et runner serveur ; canal et autorisations propres. |
| Notifications sortantes | `notify` et service serveur ; transports SMTP/webhook et messageries. |
| Outils personnalisés | Exécution command/script/HTTP via les adaptateurs du serveur. |
| Stockage objet | `archivestore` (S3), facultatif. |
| ScopeSentry | Synchronisation d’actifs via le client MCP HTTP. |
| GitHub Releases | Vérification de nouvelles versions, opt-in. |
| DNS | Enrichissement et résolution sur les chemins concernés. |
| Diagnostics | `/api/health`, `/api/ready` ; readiness centrée sur la connectivité PostgreSQL. |

L'API est protégée par middleware JWT/CORS, avec exceptions explicites pour `/api/auth/*`, `/api/health` et `/api/ready`. Une exemption du middleware principal n’est pas une preuve d’accès anonyme : la modification du mot de passe possède son propre contrôle de session dans le handler ([auth.go][auth]). Les ressources statiques du frontend sont servies publiquement dans le build embarqué ; cette publicité n'est pas une autorisation d'accès aux ressources métier. La console seule n'est pas une frontière de contrôle d'accès. Le décompte exhaustif des routes et leur matrice d'autorisations relèvent d'une étude spécialisée.

**V — Deux mécanismes à ne pas confondre :**

- `SideQuestionService` effectue une réponse contextuelle LLM sans boucle harness, exécution d'outils, writer de transcription ni chaîne de failover propres à ce service. Le package possède néanmoins des types et mécanismes de capture de contexte ; une préparation et une reprise bornée sur overflow sont possibles.
- `ask_operator` est un outil métier du serveur qui sollicite l'opérateur humain, suspend l'intention et permet une reprise avec sa réponse.

Sources : [`server/server.go#L1117-L1129`][artex-server-server-go-l1117-l1129] · [`server/auth.go#L368-L393`][artex-server-auth-go-l368-l393] · [`web/src/lib/sse.ts`][ui-sse] · [`server/mcpdiscover.go#L24-L47`][artex-server-mcpdiscover-go-l24-l47] · [`mcphttp/client.go`][mcp-client] · [`server/sharedbrowser.go`][browser] · [`extension/manifest.json`][extension-manifest] · [`server/traffic_ingest.go`][traffic-ingest] · [`server/chatbridge.go`][chatbridge-server] · [`server/notifier.go`][notifier] · [`server/customtool.go`][artex-server-customtool-go] · [`server/ready.go`][artex-server-ready-go] · [`sidequestion/service.go#L11-L22`][artex-sidequestion-service-go-l11-l22] · [`sidequestion/capture.go`][artex-sidequestion-capture-go] · [`server/ask_operator.go#L27-L32`][artex-server-ask-operator-go-l27-l32].

### 10.2. Flux réseau et dépendances externes

```mermaid
flowchart LR
    OP["Opérateur"] <--> A["ARTEX"]
    EXT["Extension navigateur"] -->|Ingestion selon le canal| A
    CHAT["Services conversationnels"] <--> A
    A --> NOTIF["Canaux de notification"]
    A <--> LLM["Fournisseurs LLM"]
    A <--> DB[("PostgreSQL")]
    A <--> MCP["MCP distant"]
    A -. "facultatif, CDP" .-> CDP["Navigateur partagé"]
    A -. "facultatif" .-> S3["S3"]
    A -. "intégration configurée" .-> SYNC["ScopeSentry"]
    A -. "opt-in" .-> UPDATE["API GitHub / releases"]
    A --> DNS["Services DNS"]
    A --> PROC["Processus externes"]
    PROC --> NET["Réseau : contrôles selon le déploiement"]
```

**V —** ScopeSentry est une intégration de synchronisation d’actifs via le client MCP. La vérification de disponibilité de nouvelles versions via l’API GitHub est facultative et désactivée par défaut dans le code examiné. Les notifications sortantes sont distinctes des chat bridges. Le navigateur partagé utilise des transports CDP (WebSocket ou pipe) et des mécanismes de coordination, dont des profils et leases.

Sources : [sync_scopesentry.go][scopesentry], [update_check.go][update-check], [chatbridge][p-chatbridge], [server/chatbridge.go][chatbridge-server], [server/notifier.go][notifier], [sharedbrowser.go][browser], [sharedbrowser_cdp.go][browser-cdp], [sharedbrowser_guard.go][browser-guard], [mcphttp/client.go][mcp-client].

**ND —** Cette cartographie décrit les catégories d’interfaces attestées. Elle ne constitue pas un inventaire exhaustif des connexions sortantes, destinations dynamiques, appels transitifs, protocoles et chemins réseau des programmes tiers.

## 11. Configuration et déploiement

### 11.1. Autorités de configuration

| Paramètre | Résolution ou autorité observée |
| --- | --- |
| Fichier de configuration | `ARTEX_CONFIG` → fichier du répertoire courant → répertoire du binaire. |
| Connexion PostgreSQL | `ARTEX_PG_DSN` → paramètres PostgreSQL d'environnement → `database.dsn` → champs de configuration. |
| Skills | `ARTEX_SKILL_DIR` → champ `skill_dir` → `skills/` auprès du binaire. |
| Répertoire de clés | `ARTEX_JWT_KEY_DIR` → répertoire de base. |
| Clé des secrets | `ARTEX_SECRET_KEY` → `secret.key` → génération uniquement si les conditions le permettent (refus si secrets chiffrés préexistants sans clé). |
| Profil LLM au démarrage | Lecture du profil persisté utilisable, puis environnement si cette lecture ne fournit pas de configuration utilisable. L’échec d’application après chargement du profil prend une branche distincte. |
| Résolution LLM par rôle | Liaison du rôle, puis profil épinglé, puis repli géré par l’appelant. Les chaînes de profils de tâche ont un chemin de sélection propre. |
| Régulation réseau | Profil valide persisté → `ARTEX_NOISE_PROFILE`. |
| Visibilité et catalogue des outils | Configuration et assemblage métier, avec valeurs de repli selon les chemins. |
| Budgets | Variables d'environnement ; état runtime et usage persistant distincts. |
| État des tâches | PostgreSQL ; runtime reconstruit par le serveur. |

Il n'existe pas une seule règle universelle « environnement prioritaire sur PostgreSQL ». Le snapshot de démarrage et les paramètres dynamiques ont des rôles différents.

Sources LLM : [sélection au démarrage][artex-llm-startup] · [résolution par rôle][artex-llm-binding].
Sources : [`config/config.go#L91-L199`][artex-config-config-go-l91-l199] · [`config.example.json`][artex-config-example-json] · [`.env.example`][artex-env-example] · [`server/noise.go#L11-L25`][artex-server-noise-go-l11-l25] · [`server/server.go`][server] · [`db/secrets.go`][secrets] · [`docs/OPS.md`][ops].

### 11.2. Variantes disponibles

| Variante | Propriété structurante |
| --- | --- |
| Compose standard | Construction locale d'ARTEX, PostgreSQL séparé, image PostgreSQL épinglée par digest, montages `data`, `keys`, `skills`, option `no-new-privileges`. |
| GHCR | Image ARTEX distante, tag `latest` par défaut, PostgreSQL `16-alpine` sans digest explicite dans ce fichier ; skills embarqués sans montage hôte par défaut. |
| Desktop | Overlay remplaçant les montages `data`, `keys`, `skills` par des volumes Docker nommés pour préserver les permissions attendues par l'autotest. |
| SELinux | Overlay de montages avec labels privés pour les hôtes concernés. |
| Egress | Overlay réseau facultatif, distinct de la politique applicative. |
| Benchmark | Définition indépendante, mais `Dockerfile.bench` et répertoire `bench/` absents du snapshot ; variante de déploiement benchmark incomplète à ce SHA (un fichier .env peut normalement être généré localement). |
| Systemd local | Service `User=artex` / `Group=artex`, sans séparation d'identité serveur/exécuteur dans l'unité fournie. |
| Développement / exécution native | Frontend éventuellement séparé ; protections dépendantes de la plateforme et des privilèges. |

Le Compose standard déclare explicitement un paramétrage SCRAM à l'initialisation ; le fichier GHCR ne le déclare pas de manière identique. Cela ne démontre pas l'absence de SCRAM effectif dans GHCR. Un tag distant mutable ne prouve pas une correspondance avec le commit étudié. L'overlay Desktop conserve ses volumes entre reconstructions et le volume de skills initialisé ne suit pas automatiquement toutes les évolutions de l'image.

Sources : [`docker-compose.yml`][compose] · [`docker-compose.ghcr.yml`][compose-ghcr] · [`docker-compose.desktop.yml`][compose-desktop] · [`docker-compose.selinux.yml`][compose-selinux] · [`docker-compose.egress.yml`][compose-egress] · [`docker-compose.bench.yml`][compose-bench] · [`docs/examples/artex.service`][systemd] · [`docs/local-systemd-deployment.md#L111-L122`][artex-docs-local-systemd-deployment-md-l111-l122].

**V —** Le Compose local définit un service ARTEX construit depuis les sources et un service PostgreSQL 16 Alpine fixé par digest. La console exportée peut être incluse dans le binaire Go. Les répertoires `data`, `keys` et `skills` sont montés séparément ; PostgreSQL utilise un volume persistant. Le port API `8787` est publié sur l’adresse configurable (loopback par défaut), et le proxy `8788` est publié sur loopback dans le manifeste étudié.

```mermaid
flowchart TB
    OP["Opérateur"] --> API
    subgraph HOST["Hôte Docker"]
        subgraph ARTEX["Conteneur ARTEX"]
            API["Serveur Go / UI embarquée / API 8787"]
            PXY["Proxy 8788"]
            API --> PXY
            API -. "identité d’exécution distincte si disponible" .-> EXEC["Processus outils / MCP local"]
        end
        subgraph PGCTR["Conteneur PostgreSQL"]
            PG[("PostgreSQL 16")]
        end
        API --> PG
        API --> DATA["Montage data"]
        API --> KEYS["Montage keys"]
        API --> SKILLS["Montage skills"]
        PG --> PGDATA["Volume pgdata"]
        EG["egress-guard facultatif / Linux"]
    end
    EG -. "frontière réseau supplémentaire" .-> ARTEX
```

*Vue du Compose standard. Les overlays et le déploiement systemd modifient les supports ou les conditions d’isolation indiqués dans le tableau.*

Le serveur peut fonctionner sous une identité privilégiée tandis que les processus agents utilisent une identité restreinte. Ce mécanisme est conditionnel ; un conteneur ne prouve pas à lui seul l’isolation des agents. Voir section 12.

Sources : [Dockerfile][dockerfile], [docker-compose.yml][compose], [server/execpriv.go][execpriv], [docker-compose.egress.yml][compose-egress].

### 11.3. Capacités facultatives et valeurs initiales

| Fonctionnalité | État par défaut ou condition |
| --- | --- |
| Capture agentique de trafic | Désactivée par défaut ; distincte de l’initialisation du store et de l’ingestion externe (§8.2). |
| Enregistrement détaillé des appels LLM | Désactivé par défaut ; distinct du metering. |
| Web Search | Désactivé par défaut. |
| Pool de bascule LLM | Désactivé par défaut. |
| Limitation globale du nombre de tâches concurrentes | Désactivée par défaut. |
| Budgets hiérarchiques | Sans plafond si non configurés. |
| Tool RAG | Désactivé par défaut. |
| NOA | Désactivé par défaut, expérimental. |
| Target Gate | Opt-in par tâche. |
| Navigateur partagé | Désactivé par défaut. |
| SOCKS5 / UDP associé | Facultatif. |
| TCP transparent | Facultatif, support dépendant de la plateforme. |
| Hooks de réécriture contraints | Désactivés par défaut. |
| Noise profile | `off` par défaut en l'absence de valeur persistée/configurée. |
| Egress Guard | Overlay facultatif, `monitor` par défaut lorsqu'il est utilisé. |
| Règles `hardening/` | Non installées automatiquement. |
| Encadrement Norma des sorties non fiables | Activé par défaut dans les sessions qui le configurent ; désactivable. |
| Stockage objet | Facultatif, selon la configuration S3. |
| Vérification des mises à jour GitHub | Désactivée par défaut ([update_check.go][update-check]). |
| Workers | 3 par runtime de tâche par défaut, configurables. Le plafond global des tâches concurrentes relève d’un réglage distinct. [Gestionnaire][artex-worker-count] · [Lancement du runtime][artex-worker-runtime]. |

Les fonctionnalités présentes dans le code ne doivent pas être représentées comme simultanément actives sur une installation standard.

Sources : [`server/manager.go#L274-L353`][artex-server-manager-go-l274-l353] · [`server/manager.go#L530-L560`][artex-server-manager-go-l530-l560] · [`db/tasks.go`][artex-db-tasks-go] · [`agent/toolrag.go`][artex-agent-toolrag-go] · [`agent/noa.go`][noa] · [`traffic/socks5.go`][artex-traffic-socks5-go] · [`traffic/transparent.go`][artex-traffic-transparent-go] · [`traffic/rewrite_hooks.go`][rewrite-hooks] · [`server/sharedbrowser.go`][browser] · [`hardening/README.md`][hardening-doc] · [`egress-guard/README.md`][egress-doc].

## 12. Frontières de confiance et garanties conditionnelles

### 12.1. Vue logique

```mermaid
flowchart LR
    O["Opérateur"] --> AUTH["Authentification / API"]
    AUTH --> STATE["État et périmètre métier"]
    UN["Données externes et dérivées"] --> FRAME["Encadrement des données"]
    FRAME --> CTX["Contexte présenté au modèle"]
    STATE --> CTX
    CTX --> MODEL["Fournisseur LLM"]
    MODEL -.->|Proposition sans autorité propre| CAT["Catalogue et permissions"]
    STATE --> POL["Contrôles ARTEX configurés"]
    CAT --> POL
    POL -->|Selon le chemin| EXEC["Outils et processus"]
    EXEC --> NET["Contrôles réseau applicables"]
    EXEC -.-> LOG["Activité, télémétrie, preuves"]
    NET -.-> LOG
```

**I —** Ce diagramme sépare accès opérateur, traitement des données, proposition du modèle, autorisation et confinement. Il ne démontre pas que tous les chemins traversent les mêmes contrôles, ni que tout résultat est capturé.

### 12.2. Permissions et rôles

Norma applique les refus absolus (`Disallowed` et décision de refus propre à l'outil) avant le court-circuit `ModeBypass`. ARTEX configure `ModeBypass` dans les sessions Goals, Planner, Worker, Main Agent et Chat Agent étudiées. Cela ne supprime pas automatiquement les hooks ARTEX, qui interviennent ensuite dans le harness lorsqu'ils sont configurés.

| Chemin | Contrôle observé et nuance |
| --- | --- |
| Worker | Hooks fournis à la session selon le chemin ; Guard principal avec Pre/PostToolUse, règles et attribution lorsqu'ils sont raccordés. |
| Planner / Main Agent | `NewTargetOnly` : refus intégrés et Target Gate, sans étendre les règles utilisateur, le juge de repli ni l'audit des appels autorisés du Guard principal. |
| Chat | Guard optionnel selon la configuration et le rôle. |
| Goals | Catalogue métier explicitement restreint, `ModeBypass`, sans configuration explicite des hooks ou de `UntrustedOutputBoundary` dans la construction observée. |
| Autres chemins | Contrôles propres aux outils et services ; ne pas supposer une couverture universelle des hooks. |

Sources : [`Norma/permission/permission.go#L86-L120`][norma-permission-permission-go-l86-l120] · [`Norma/harness/tools.go`][norma-harness-tools-go] · [`guard/guard.go#L34-L82`][artex-guard-guard-go-l34-l82] · [`agent/goals.go#L184-L195`][artex-agent-goals-go-l184-l195] · [`agent/worker.go#L663-L724`][artex-agent-worker-go-l663-l724] · [`agent/planner.go`][artex-agent-planner-go] · [`agent/mainagent.go`][artex-agent-mainagent-go] · [`agent/chat.go`][agent-chat].

### 12.3. Contenus non fiables

Trois mécanismes distincts sont observés :

| Couche | Origine | Fonction |
| --- | --- | --- |
| Untrusted Output Boundary | Norma | Encadrement des résultats d'outils avec marqueurs ; activé par défaut par ARTEX dans les sessions concernées. |
| Untrusted Prompt | ARTEX | Consignes code-owned de traitement des contenus non fiables. |
| Data Envelope | ARTEX | Encadrement par nonce des données métier dérivées, faits, digests, leçons et autres contenus concernés. |

Le code de `Data Envelope` précise explicitement sa nature consultative pour le modèle. Aucun de ces mécanismes ne constitue une isolation sémantique absolue ou une autorisation d'action. Les contrôles d'accès au moment de l'utilisation restent distincts.

Sources : [`agent/untrusted_boundary.go`][untrusted] · [`agent/untrusted_prompt.go`][artex-agent-untrusted-prompt-go] · [`agent/data_envelope.go#L10-L15`][artex-agent-data-envelope-go-l10-l15] · [`Norma/harness/untrusted.go`][norma-untrusted].

### 12.4. Identité, processus, secrets et réseau

| Frontière | Contrôle architectural (V) | Limite / garantie non démontrée |
| --- | --- | --- |
| Opérateur → API | JWT émis en HS256, sujet `ARTEX`, durée de sept jours, version du mot de passe, contrôles d'origine pour certaines requêtes mutantes par cookie. | RBAC/multi-tenancy non démontrés ; le vérificateur contrôle la famille HMAC, pas explicitement le seul algorithme HS256. Ne pas confondre émission et vérification. |
| Modèle → outils | Catalogue, permissions, hooks et contrôles propres aux rôles. | Couverture variable ; catalogue et prompts ne suffisent pas seuls. |
| Serveur → processus exécutants | Séparation UID/GID lorsque applicable, préparation des répertoires, protections système et autotest de démarrage. | Pas de sandbox indépendante par agent démontrée ; même identité en mode systemd fourni. |
| Exécuteur → fichiers | Confinement logique des chemins, contrôles API workspace et, sous Linux si configurée, identité filesystem restreinte sur thread système dédié pour certains outils internes (distincte des UID/GID des processus enfants). | Garantie conditionnelle au déploiement et au chemin ; pas une sandbox universelle. |
| Outils → réseau | Interception, Target Gate facultatif, contrôles de connexion/redirect sur les clients concernés. | La décision n'est pas universellement appliquée à tous les chemins ; via proxy, l'IP de destination n'est pas garantie par le pin de nom. |
| Régulation réseau | Gouverneur `egress` et profil de bruit sur les chemins intégrés. | Ce n'est pas un pare-feu ni une régulation universelle des exécutables externes. |
| Hôte → réseau | Egress Guard facultatif ; `monitor` par défaut ne bloque pas. | Restrictions documentées de couverture réseau ; aucune garantie générale d'anti-exfiltration. |
| Secrets → persistance et processus | AES-256-GCM et AAD pour les champs concernés. Au démarrage, le code contrôle le déchiffrement d’une valeur chiffrée échantillonnée par colonne. Le répertoire de clés, le nettoyage de l’environnement et la protection du bloc d’environnement sous Linux ont leurs contrôles propres. | Le contrôle n’établit pas le déchiffrement de toutes les lignes ni la protection de tous les supports. [Contrôle de démarrage][artex-secrets-sample]. |
| ARTEX → fournisseurs LLM / MCP | Profils, transport, configuration et visibilité selon le service. | Transmission de contexte et confiance dans les services externes ; choix d'un fournisseur ≠ filtrage de données. |
| ARTEX → MCP distant / notifications | Protections ciblées des transports contre certaines destinations locales ; exceptions de configuration. | Ne bloquent pas tous les réseaux privés ; pas de garantie SSRF exhaustive. |
| Navigateur partagé → opérateur / agents | Profils, leases, coordination CDP. | Isolation universelle des sessions non démontrée. |
| Navigateur → stockage client | JWT dans localStorage et cookie JavaScript ; protections côté API. | Frontière de confiance avec le contexte JavaScript. |
| Extension / messagerie → ARTEX | Ingestion authentifiée et contrôles propres au canal. | Provenance externe ; autorisation distincte des décisions agentiques. |
| ARTEX → S3 | Chiffrement côté serveur configuré et vérification d'intégrité des paquets. | Dépend de la configuration du service distant et de la disponibilité des clés. |

Le mode Docker Linux avec serveur root et identité exécutante distincte prévoit un refus du démarrage en cas d'échec de l'autotest, sauf dérogation de développement. Le service systemd fourni exécute le serveur en non-root et ne peut pas appliquer cette même séparation par changement d'identité ; la documentation amont le qualifie explicitement de dégradé. Les overlays Desktop/SELinux traitent des particularités d'hébergement, non des garanties universelles.

Sources complémentaires : [identité filesystem][file-id] · [implémentation Linux][file-id-linux] · [confinement][pathconfine] · [transport MCP][mcp-ssrf] · [notifications][notify-http] · [authentification web][ui-auth] · [navigateur][browser-guard].

Les clés de signature et de chiffrement ont un cycle de vie distinct des preuves, captures et journaux. Le masquage du journal serveur traite des identifiants dans les URL, avec un périmètre différent du nettoyage de l’environnement et du confinement du workspace. La conservation, la lecture et la restauration des données sensibles relèvent des études spécialisées. [Masquage du journal][log-sink].

Sources : [`server/auth.go#L188-L218`][artex-server-auth-go-l188-l218] · [`server/auth.go#L368-L393`][artex-server-auth-go-l368-l393] · [`server/execpriv.go#L47-L77`][artex-server-execpriv-go-l47-l77] · [`server/isolation.go#L63-L85`][artex-server-isolation-go-l63-l85] · [`server/isolation_unix.go`][isolation-unix] · [`docs/local-systemd-deployment.md#L111-L122`][artex-docs-local-systemd-deployment-md-l111-l122] · [`server/workspace.go`][artex-server-workspace-go] · [`server/envseal.go`][envseal] · [`server/env_scrub.go`][env-scrub] · [`intercept/target_gate.go#L92-L104`][artex-intercept-target-gate-go-l92-l104] · [`intercept/target_dial.go`][artex-intercept-target-dial-go] · [`egress/egress.go`][egress] · [`egress-guard/README.md`][egress-doc] · [`hardening/README.md`][hardening-doc] · [`db/secrets.go`][secrets] · [`archivestore/s3.go`][s3]. Étude spécialisée : [EXECUTION_AND_TRUST.md][execution-and-trust-md].

## 13. Contradictions documentaires et arbitrages

Le code épinglé prévaut lorsque les commentaires, exemples de configuration ou documents amont divergent du comportement observé. Les divergences ci-dessous n'impliquent pas une vulnérabilité confirmée.

| Source ou affirmation | Clarification retenue |
| --- | --- |
| Carte amont, `db` = toute la persistance | PostgreSQL est le store métier. SQLite contient aussi des corps et payloads en ligne. Les fichiers de trafic déportés, copies de preuve, transcriptions et archives ont leurs supports propres. |
| Carte amont, `sidequestion` = sollicitation humaine suspendant l'intention | `SideQuestionService` effectue une réponse contextuelle LLM ; `ask_operator` porte l'intervention humaine. |
| Carte amont, Worker revendique une intention | Le chemin examiné est `Engine.runWorkerStep` → claim → `runIntent` → rôle Worker. |
| Carte amont, appels shell/HTTP via proxy d'enregistrement | Capture et proxy dépendent de la configuration et du chemin ; pas de couverture universelle démontrée. |
| `.env.example`, budgets remis à zéro après redémarrage | Reconstitution de la consommation du registre à partir de catégories précises de `llm_usage` ; moyennes workers non restaurées. |
| Commentaire de `verifyJWT`, vérification HS256 | L'émission est HS256 ; le test explicite du vérificateur porte sur `SigningMethodHMAC`. |
| Carte initiale Argos, `report → evidence` | Ambiguïté de niveau de représentation, pas erreur factuelle certaine : le graphe historique décrivait des responsabilités et données. Pas d’import direct observé ; le serveur coordonne les exports. |
| Registre précédent, 13 dépendances de développement frontend | 14 dépendances directes de développement dans le lockfile, pour 23 applicatives et 753 entrées hors racine. |
| Diagrammes de démarrage | L’autotest applicable et la décision d’isolation précèdent le Manager et le serveur. La tentative de reprise dans `server.New` précède l’écoute HTTP. Voir §7.1. |
| Diagramme de boucle métier | Les intents préexistants peuvent être traités sans premier tour Planner. |
| Capture inactive = store absent | Store initialisé selon adresse du proxy et succès d’ouverture ; capture agentique et ingestion externe distinctes. |
| Routes exemptées = accès anonyme | Certaines routes exemptées contrôlent elles-mêmes la session. |
| Licence MIT du frontend = licence exclusive de toutes ses modifications | Non démontré. |
| Graphe de confiance initial, contrôles uniformes | Les protections varient selon le rôle, l'option, la plateforme et le chemin. |
| Références initiales vers BaaRai/ARTEX | Les 38 chemins ARTEX (sur 44 liens uniques tous périmètres) existent et correspondent au fork au SHA étudié. La normalisation vers le fork est un choix de traçabilité, pas la correction d'une divergence de code. |
| Configuration Next : le site entier peut fonctionner en mock | Le client de démonstration exclut explicitement certaines opérations. [Configuration][next-config] · [Exclusions][web-mock-limits]. |
| Commentaire Norma : `SessionID` est vide sans persistance | Le constructeur assigne toujours l’identifiant. Le writer dépend du magasin configuré. [Constructeur et commentaire][norma-session-id]. |
| Commentaire du Compose GHCR : même service PostgreSQL que le Compose standard | Même famille PostgreSQL 16 Alpine. Le Compose standard fixe un digest. La variante GHCR conserve un tag de base et utilise `latest` par défaut pour ARTEX. Voir §11.2. [Compose standard][compose] · [GHCR][compose-ghcr]. |

Sources principales : [`docs/ARCHITECTURE.md`][upstream-architecture] · [`.env.example#L53-L55`][artex-env-example-l53-l55] · [`server/engine_budget.go`][artex-server-engine-budget-go] · [`sidequestion/service.go`][side-service] · [`server/ask_operator.go`][ask-operator] · [`server/engine.go#L1178-L1240`][artex-server-engine-go-l1178-l1240] · [`server/manager.go#L530-L560`][artex-server-manager-go-l530-l560] · [`server/auth.go#L188-L218`][artex-server-auth-go-l188-l218] · [`web/package-lock.json`][web-lock] · [version initiale du document Argos][argos-original].

## 14. Limites de couverture et navigation

| Vérification | État |
| --- | --- |
| Corpus épinglé, arborescence et concordance des arbres ARTEX | Browser : inventaire et comparaison. Codex : racines recalculées et SHA de 1 483/1 483 blobs contrôlés en mémoire, dont 17 binaires ARTEX. |
| Inventaire 23 répertoires / 338 fichiers Go hors tests | Vérifié dans les passes Browser et confirmé par Codex. |
| Imports Go | Browser : en-têtes des 338 Go ARTEX hors tests. Codex : extraction lexicale de 834/834 Go ARTEX et 227/227 Go Norma. ARTEX compte 2 487 occurrences hors tests, dont 253 internes, et 3 213 dans les tests. Norma en compte 514 hors tests et 597 dans les tests. |
| Graphe de build validé par AST, build tags et plateformes | Non réalisé. La matrice représente l’union textuelle des variantes. |
| Lecture sémantique du code et des tests | Lecture ciblée des points d’assemblage, conditions et assertions. Aucun audit sémantique exhaustif des fichiers. |
| Frontend | Browser : 201 fichiers hors tests ciblés sur 209 sous `web/src` pour TS, TSX, JS, MJS et CSS. Codex : 215 TS, TSX et MJS sous tout `web/`, 1 560 références lexicales aux modules. |
| Tests déclarés | 496 fichiers Go de test ARTEX et 117 Norma, inventoriés. La CI déclare des tests Go sur PostgreSQL et un sous-ensemble avec détecteur de courses. Le job web invoque 12 des 16 suites `.test.mjs` recensées. Des cas Go comportent `t.Skip` sous certaines conditions. Aucune exécution réalisée dans cette étude. [CI][artex-ci] · [Exemple de skip][artex-test-skip]. |
| Modules Go et npm | 22 directs et 50 indirects déclarés ; 198 entrées go.sum pour 95 chemins ; 838/838 entrées npm avec métadonnées de licence. |
| Migrations PostgreSQL | 19 fichiers examinés par l’audit indépendant ; noms et invariants recontrôlés, pas d’application sur une base réelle. |
| Document original | 44 liens uniques : 38 ARTEX, 3 historiques, 3 locaux ; chemins retrouvés, ancres non systématiquement contrôlées. |
| Manifestes, lockfiles, versions et licences structurantes | Inspectés ; pas de SBOM transitive certifiée ni de vérification des binaires distribués. |
| Références et diagrammes | Contrôle des définitions et usages Markdown, cibles épinglées et bornes des ancres. Contrôle textuel des dix blocs Mermaid et des 50 arêtes de la matrice. Rendu par un parseur Mermaid et pertinence sémantique de chaque ancre non certifiés. |
| Configurations principales de déploiement | Six Compose et exemple systemd inspectés ; pas de déploiement réel. |
| Autorités de persistance | Établies au niveau architectural ; cohérence après panne et restauration non qualifiée. |
| Interfaces et frontières de confiance | Cartographiées au niveau système ; exhaustivité des routes, contrôles et flux non démontrée. |
| Absence de backdoor, prompt injection, fuite ou contournement | Non démontrée ; hors périmètre d'une étude architecturale statique. |
| Benchmarks, performance, robustesse et production | Aucune exécution ni qualification dynamique dans cette étude. |

Les lectures GitHub individuelles ont permis aux passes Browser de récupérer les en-têtes et fichiers ciblés après l’échec d’une récupération directe des dépôts. Les extractions n’ont pas été converties en registre exhaustif fichier/ligne. Un audit croisé Browser a signalé un lot interrompu pour certaines licences secondaires de Norma. La comparaison Codex a contrôlé les références directes Norma et les six licences AWS citées en annexe C.

Sur la version Browser, la comparaison Codex a contrôlé 34 tableaux et 243 définitions Markdown. Elle a vérifié 195 références aux corpus épinglés, dont 45 ancres de ligne, 33 références externes et trois références API. Les 12 renvois vers les études et documents frères sont relatifs au dossier de recherche ARTEX. Leurs cibles ont été vérifiées dans le dépôt. Les références aux sources primaires et historiques restent épinglées. Les contrôles finaux ont revérifié les 279 définitions et leurs usages dans cette version, les 36 tableaux, les dix blocs Mermaid, le graphe d’imports et les registres de l’annexe B. Les études spécialisées restent des renvois de périmètre, sans reprise de leur audit.

Les versions historiques [COMPONENTS_V0.md](https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/COMPONENTS_V0.md), `README_V0.md` et `RECOMMENDATIONS_V0.md` demeurent distinctes. Les renvois ne constituent pas une validation anticipée de leur contenu.

**Renvois spécialisés :**

| Étude | Périmètre à approfondir séparément |
| --- | --- |
| [COMPONENTS.md][components-md] | Inventaire détaillé et maturité. |
| [NORMA_SDK.md][norma-sdk-md] | Architecture du SDK et fonctions effectivement activées. |
| [AGENT_ARCHITECTURE.md][agent-architecture-md] | Rôles, coordination, cycle agentique. |
| [DOUBLE_GRAPH.md][double-graph-md] | Modèle relationnel, graphes et couverture. |
| [TOOLS.md][tools-md] | Catalogue, intégrations, MCP et chaîne d'approvisionnement opérationnelle. |
| [KNOWLEDGE_AND_SKILLS.md][knowledge-and-skills-md] | Sources, ressources, visibilité et procédures. |
| [MEMORY_AND_LESSONS.md][memory-and-lessons-md] | Contexte, mémoire, compaction, RSI. |
| [EXECUTION_AND_TRUST.md][execution-and-trust-md] | Autorisations, isolation, sécurité et interfaces. |
| [OBSERVABILITY_LIFECYCLE.md][observability-lifecycle-md] | Activité, preuves, archives, cohérence et rétention. |
| [BENCHMARKS.md][benchmarks-md] | Tests, qualification et reproductibilité. |
| [RECOMMENDATIONS.md][recommendations-md] | Propositions distinctes pour Argos V2, à valider séparément. |

## Annexe A — Comparaison historique avec Argos V1

La revue historique a été conservée depuis le tag `archive/argos-v1-architecture-review-v2`. Les constats ci-dessous décrivent Argos V1 au moment de cette revue, pas l'architecture cible V2.

ARTEX concentre son plan de contrôle dans un serveur et ses entités relationnelles dans PostgreSQL. SQLite porte l’index et les métadonnées de trafic ainsi que les corps et payloads conservés en ligne. Les contenus déportés, transcriptions et copies de preuve occupent des fichiers privés distincts. Argos V1 part du CLI et d’un monolithe modulaire avec stores propriétaires locaux. L’audit fédéré vise une lecture commune depuis ces propriétaires, avec ajout éventuel de faits manquants dans leurs transactions existantes. La comparaison part donc du propriétaire de chaque fait, de la transaction, des fichiers associés et du mode de reprise. Les noms `Context`, `Memory`, `Skill` et `Learning` regroupent chez ARTEX plusieurs fonctions intégrées et bibliothèques. Leurs responsabilités se lisent dans leurs contrats et assemblages.

Sources historiques : [document archivé][historique-artex] · [architecture Argos V1][historique-architecture] · [ADR 0008][historique-adr].

Aucune décision d'adoption, de migration ou de modification d'Argos V2 ne découle automatiquement de cette comparaison.

## Annexe B — Réconciliation des registres ARCH et CMP

Les identifiants `ARCH-01` à `ARCH-36` conservent la numérotation du registre de base ; `ARCH-37` à `ARCH-48` proviennent du premier audit croisé. Les 25 actions `CMP` du second audit croisé (dont les lettres A/B étaient inversées par rapport au premier) sont des actions de consolidation, non 25 corrections additionnelles. Le registre de 42 entrées du document indépendant est référencé sous le préfixe `IND-` dans la correspondance ci-dessous pour éviter les collisions ; les identifiants originaux ne sont pas réécrits dans les rapports sources. « Intégré » signifie traité au niveau de cette vue architecturale, avec les réserves de la section 14 ; cela ne clôt pas les audits spécialisés. P1 = structurant ; P2 = complément technique ; P3 = amélioration documentaire.

| ID | Priorité | Correction conservée | Intégration |
| --- | --- | --- | --- |
| ARCH-01 | P1 | Qualifier le monolithe modulaire. | §2 |
| ARCH-02 | P1 | Compléter l'inventaire Go et non-Go. | §3 |
| ARCH-03 | P1 | Reconstruire la cartographie des imports. | §4 |
| ARCH-04 | P1 | Séparer imports, injection et interactions runtime. | §2, §4 |
| ARCH-05 | P1 | Préciser les responsabilités ARTEX / Norma. | §6 |
| ARCH-06 | P1 | Distinguer les deux boucles d'exécution. | §7 |
| ARCH-07 | P1 | Ajouter SQLite, FTS5 et les blobs de trafic. | §8 |
| ARCH-08 | P1 | Représenter les autorités de persistance. | §8 |
| ARCH-09 | P1 | Présenter les variantes de déploiement. | §11 |
| ARCH-10 | P1 | Expliciter l'isolation dégradée systemd. | §11, §12 |
| ARCH-11 | P1 | Documenter ModeBypass et les guards propres aux rôles. | §12 |
| ARCH-12 | P1 | Préciser le Target Gate opt-in. | §11, §12 |
| ARCH-13 | P1 | Séparer capture, autorisation, régulation et filtrage réseau. | §8, §12 |
| ARCH-14 | P1 | Ajouter le registre des fonctionnalités optionnelles. | §11 |
| ARCH-15 | P1 | Corriger la persistance des budgets. | §8.3, §13 |
| ARCH-16 | P2 | Ajouter modules Go, versions et licences structurantes. | §5 |
| ARCH-17 | P2 | Séparer contraintes npm et versions verrouillées. | §5.3 |
| ARCH-18 | P2 | Identifier l'environnement npm du skill api-recon. | §5.3 |
| ARCH-19 | P2 | Distinguer bibliothèques, exécutables et services. | §5.4, §10 |
| ARCH-20 | P2 | Préciser les limites de reproductibilité. | §5.4, §14 |
| ARCH-21 | P2 | Documenter démarrage et composition root. | §4, §7 |
| ARCH-22 | P2 | Distinguer rôles d'exécution et conversationnels. | §7.3 |
| ARCH-23 | P2 | Cartographier interfaces et protocoles. | §10 |
| ARCH-24 | P2 | Distinguer Side Question et Ask Operator. | §10, §13 |
| ARCH-25 | P2 | Ajouter Tool RAG / BM25. | §9 |
| ARCH-26 | P2 | Distinguer contexte, connaissances et mémoire. | §9 |
| ARCH-27 | P2 | Documenter les trois couches d'encadrement. | §12.3 |
| ARCH-28 | P2 | Ajouter les protections de l'environnement. | §12.4 |
| ARCH-29 | P2 | Préciser identité opérateur et limites du RBAC. | §12.4 |
| ARCH-30 | P2 | Ajouter les frontières des intégrations externes. | §10, §12 |
| ARCH-31 | P2 | Préciser la cohérence non démontrée des sauvegardes. | §8.4 |
| ARCH-32 | P2 | Signaler les fichiers de benchmark manquants. | §11.2 |
| ARCH-33 | P2 | Distinguer licences du projet, SDK, données et tiers. | §5.5 |
| ARCH-34 | P3 | Normaliser les liens vers le corpus épinglé. | Ensemble du document |
| ARCH-35 | P3 | Isoler la comparaison historique Argos V1. | Annexe A |
| ARCH-36 | P3 | Renvoyer vers les études spécialisées. | §14 et sections concernées |
| ARCH-37 | P2 | Architecture frontend : inventaire et diagramme. | §3.3 |
| ARCH-38 | P2 | Mode de démonstration mock. | §3.4 |
| ARCH-39 | P1 | Distinguer Cold Graph, digests, NOA et compaction conversationnelle. | §6, §9 |
| ARCH-40 | P2 | Classification et invariants des 19 migrations. | §8.5 |
| ARCH-41 | P2 | Activity Outbox et limites de récupération. | §8.1, §8.5 |
| ARCH-42 | P2 | ScopeSentry : synchronisation d’actifs. | §10 |
| ARCH-43 | P2 | GitHub Update Check facultatif. | §10, §11.3 |
| ARCH-44 | P1 | Distinguer confinement, identité filesystem et processus. | §12.4 |
| ARCH-45 | P2 | Contrôles des transports MCP et notifications. | §12.4 |
| ARCH-46 | P2 | État client, localStorage et cookie JWT. | §3.5, §12.4 |
| ARCH-47 | P2 | Traçabilité des dépendances et licences. | §5, annexe C |
| ARCH-48 | P3 | Centraliser les références et harmoniser les diagrammes. | Ensemble du document |

### B.1. Correspondance des 25 actions du second audit croisé

Les actions sont toutes traitées au niveau architectural ; les numéros dans la colonne ARCH renvoient au registre ci-dessus. « Traité » ne signifie pas qualification dynamique.

| Action | Objet | ARCH correspondants | Sections |
| --- | --- | --- | --- |
| CMP-01 | Séparer boucle métier et Norma | ARCH-06, ARCH-22 | 7.2–7.3 |
| CMP-02 | Corriger ordre du démarrage et autotest | ARCH-21 | 7.1 |
| CMP-03 | Permissions et Guards par rôle | ARCH-11, ARCH-12, ARCH-27 | 12.2 |
| CMP-04 | Reconstruction partielle des budgets | ARCH-15, ARCH-08 | 8.3, 13 |
| CMP-05 | Initialisation du trafic, capture agentique, ingestion externe | ARCH-07, ARCH-13 | 8.2, 11.3, 13 |
| CMP-06 | Repli du catalogue en cas d’erreur SQL | ARCH-11, ARCH-22, ARCH-25 | 7.3 |
| CMP-07 | Fonctions facultatives | ARCH-14, ARCH-43 | 11.3 |
| CMP-08 | Émission JWT, HMAC, exemptions et contrôles locaux | ARCH-29, ARCH-46 | 10, 12.4, 13 |
| CMP-09 | Frontend et mock | ARCH-37, ARCH-38 | 3.3–3.4 |
| CMP-10 | localStorage et cookie JWT | ARCH-46, ARCH-29 | 3.5, 12.4 |
| CMP-11 | Tool RAG et limites | ARCH-25 | 7.3, 9 |
| CMP-12 | Autorités de persistance, budgets, NOA | ARCH-07, ARCH-08, ARCH-15, ARCH-26, ARCH-39 | 8.1–8.3 |
| CMP-13 | Outbox et limites | ARCH-41 | 8.5 |
| CMP-14 | Compactions, digests et RSI | ARCH-26, ARCH-39 | 9 |
| CMP-15 | Télémétrie distincte des captures LLM | ARCH-08, ARCH-26 | 8.1, 9 |
| CMP-16 | ScopeSentry, GitHub, flux externes | ARCH-23, ARCH-30, ARCH-42, ARCH-43 | 10, 11.3 |
| CMP-17 | Frontières MCP, notifications, filesystem | ARCH-28, ARCH-30, ARCH-44, ARCH-45 | 12.4 |
| CMP-18 | Variantes et valeurs initiales | ARCH-09, ARCH-10, ARCH-14, ARCH-32 | 11 |
| CMP-19 | Archives, journaux et restauration des clés | ARCH-08, ARCH-28, ARCH-31 | 8.2, 8.4, 11.1 |
| CMP-20 | Licences et dépendances | ARCH-16, ARCH-17, ARCH-18, ARCH-19, ARCH-20, ARCH-33, ARCH-47 | 5, annexe C |
| CMP-21 | Imports, interactions, injection | ARCH-03, ARCH-04, ARCH-21 | 2, 4, 7 |
| CMP-22 | Contradictions documentaires | ARCH-07, ARCH-13, ARCH-15, ARCH-21, ARCH-24, ARCH-29, ARCH-34, ARCH-48 | 13 |
| CMP-23 | Couverture quantitative | ARCH-02, ARCH-03, ARCH-16, ARCH-17, ARCH-34, ARCH-37, ARCH-40, ARCH-47 | 1, 3, 5, 8.5, 14 |
| CMP-24 | Réconcilier registres sans collisions | ARCH-48 | Annexe B |
| CMP-25 | Réduire redondances spécialisées | ARCH-36 | 14 et renvois |

### B.2. Correspondance du registre indépendant (42 entrées)

`IND-nn` désigne `ARCH-nn` dans le document indépendant. La colonne « ARCH » utilise la numérotation consolidée (les plages sont inclusives).

| ID indépendant | Sujet historique | ARCH |
| --- | --- | --- |
| IND-01 | SQLite | 07 |
| IND-02 | Packages manquants | 02 |
| IND-03 | Attribution ARTEX / Norma | 05 |
| IND-04 | Graphe des imports Go | 03,04 |
| IND-05 | Isolation conditionnelle | 10,11,44 |
| IND-06 | Egress-guard facultatif | 12,13,14 |
| IND-07 | Autorités de persistance | 08 |
| IND-08 | Manager, Engine, Scheduler | 21,06 |
| IND-09 | Interfaces | 23 |
| IND-10 | Navigateur partagé | 23,30 |
| IND-11 | Confiance de l’extension | 30,46 |
| IND-12 | Variantes de déploiement | 09,10 |
| IND-13 | Modes frontend | 38 |
| IND-14 | Dépendances externes | 16–20,47 |
| IND-15 | Permissions et encadrement du contexte | 11,27 |
| IND-16 | Rewrite et hookvm | 02,03 |
| IND-17 | Chat bridges et notifications | 23,30 |
| IND-18 | Références benchmark absentes | 32 |
| IND-19 | Utilitaire archive-check | 02,08 |
| IND-20 | Tag et commit Norma | 05,34 |
| IND-21 | Références figées | 34,48 |
| IND-22 | Frontières éditoriales | 36 |
| IND-23 | Compactions et NOA | 26,39 |
| IND-24 | Confinement filesystem | 44,28 |
| IND-25 | Sidequestion / ask_operator | 24 |
| IND-26 | Limites sauvegarde inter-stores | 31 |
| IND-27 | Modules Norma présents / importés | 05 |
| IND-28 | MCP, notifications, services distants | 30,45 |
| IND-29 | Sorties volumineuses | 08 |
| IND-30 | Coordination PostgreSQL / S3 | 08,31 |
| IND-31 | Cartographie frontend | 37 |
| IND-32 | État client et JWT | 29,46 |
| IND-33 | Capture LLM / métriques | 08,26 |
| IND-34 | Outbox et limites | 41 |
| IND-35 | Priorités de configuration | 09,14 |
| IND-36 | Reproductibilité | 20 |
| IND-37 | Licences code / connaissances | 33 |
| IND-38 | ScopeSentry et GitHub | 42,43 |
| IND-39 | Licences transitives particulières | 33,47 |
| IND-40 | Identité des snapshots | 34 |
| IND-41 | Mode frontend de démonstration | 38 |
| IND-42 | Imports statiques / injection de dépendances | 04,21 |

Les corrections communes ne sont pas additionnées : le registre de référence conserve 48 entrées, et les 25 actions CMP et 42 entrées IND sont reliées à ce registre. Les quatre sources d’audit restent distinctes : document de base (36 corrections), document indépendant (42), premier rapport croisé (12 compléments), second rapport croisé (25 actions).

### B.3. Registre complémentaire Codex

Les entrées suivantes correspondent aux 14 recommandations du rapport comparatif validé. Elles complètent les 48 entrées ARCH et leurs correspondances CMP et IND. La comparaison a vérifié la cohérence interne de ces correspondances. Les quatre registres Browser séparés n’étaient pas disponibles pour vérifier leur attribution historique détaillée. `ARCH-01` et `ARCH-35` sont traités au §2 et en annexe A. Les tables CMP et IND ne contiennent aucun renvoi vers ces deux entrées.

| ID | Priorité | Corrections intégrées | Emplacement et liens |
| --- | --- | --- | --- |
| CODEX-01 | P1 | Ordonner reprise et écoute HTTP. Décrire le drainage, le vidage de la santé LLM et la fermeture. | §7.1, ARCH-21, CMP-02. [Cycle de vie][main-lifecycle]. |
| CODEX-02 | P1 | Distinguer vérifications d’envoi et de restitution S3, état PostgreSQL et blocages de création ou de reprise. | §8.4, ARCH-08/31, CMP-19. [Envoi][s3-upload-verification] · [Restitution][s3-download-verification] · [Reprise][archive-recovery]. |
| CODEX-03 | P1 | Isoler les logs serveur, rattacher l’outbox à l’activité d’exploration et documenter les pertes possibles. | §8.1 et §8.5, ARCH-08/41, CMP-13/15. [Logs][log-sink] · [Outbox][activity-outbox]. |
| CODEX-04 | P1 | Séparer résolution du profil LLM au démarrage et résolution par rôle. | §11.1, ARCH-09/14. [Démarrage][artex-llm-startup] · [Rôle][artex-llm-binding]. |
| CODEX-05 | P2 | Ajouter inventaires, contrôles des SHA et extractions Codex avec leurs dénominateurs. | §1, §3 et §14, ARCH-02/03/37, CMP-23. [Arbre ARTEX][artex-api-tree] · [Arbre Norma][norma-api-tree]. |
| CODEX-06 | P2 | Borner la démonstration mock, préciser les branches Next et l’absence de service UI dans le build Go sans embarquement. | §3.3–3.5 et §13, ARCH-37/38/46, CMP-09/10. [Mock][web-mock-limits] · [Stub][webui-stub]. |
| CODEX-07 | P2 | Cartographier les packages Norma, préciser la transitivité, les fournisseurs et la divergence sur `SessionID`. | §6 et §13, ARCH-05/39, IND-27. [Fabrique][norma-provider] · [Session][norma-session-id]. |
| CODEX-08 | P2 | Distinguer SQLite en ligne et fichiers déportés, préciser le spill, l’état NOA et le périmètre du paquet de tâche. | §8.1–8.4 et §9, ARCH-08/26/39, CMP-12/14. [Corps HTTP][traffic-inline-and-blobs] · [État NOA][norma-noa-state] · [Collecteur][archive-file-selection]. |
| CODEX-09 | P2 | Qualifier `artex-archive-check` de vérification active du stockage objet. | §3.1 et §8.4, IND-19. [Commande][archive-check]. |
| CODEX-10 | P2 | Étayer les dépendances transitives structurantes et compléter la provenance des licences Norma et AWS. | §5 et annexe C, ARCH-16/33/47, CMP-20. [pgx][pgx-go-mod] · [SQLite][sqlite-go-mod] · [S3][aws-s3-go-mod]. |
| CODEX-11 | P2 | Séparer opérateur et extension dans la figure, signaler le navigateur partagé facultatif, borner workers et contrôle des secrets. | §10.2, §11.3 et §12, ARCH-14/30/44–46. [Runtime][artex-worker-runtime] · [Contrôle des secrets][artex-secrets-sample]. |
| CODEX-12 | P2 | Donner les comptes des tests présents et branchés, et distinguer assertions lues, skips et exécution. | §14, ARCH-36/47, CMP-23. [CI][artex-ci] · [Exemple de skip][artex-test-skip]. |
| CODEX-13 | P3 | Quantifier les occurrences d’imports et la concentration du code. Préciser le stockage dans la comparaison historique V1. | §3, §4 et annexe A, ARCH-03/35. [Trafic][traffic-sqlite-schema] · [ADR V1][historique-adr]. |
| CODEX-14 | P3 | Vérifier les renvois, rendre la copie autonome navigable et expliciter la provenance et les limites des registres. | §14 et annexes B/C, ARCH-34/48, CMP-24. [Dossier d’origine][argos-artex-folder]. |

## Annexe C — Références de licences et versions externes

Les références initiales proviennent des deux audits Browser, en particulier de l’annexe de l’audit indépendant. La comparaison Codex a contrôlé les 37 sources de cette annexe, dont les six licences des sous-modules AWS, puis ajouté les références des dépendances directes de Norma. Les tableaux indiquent les licences principales ou notices identifiées aux références consultées. Ils ne constituent pas un inventaire de redistribution. Les versions d’exécutables sont celles déclarées par le [Dockerfile][dockerfile].

| Dépendance Go directe | Source de licence à la référence examinée |
| --- | --- |
| Norma | [LICENSE][norma-license] |
| pgx | [LICENSE][github-com-jackc-pgx-blob-v5-10-0-license] |
| modernc SQLite | [LICENSE][github-com-modernc-org-sqlite-blob-v1-52-0-license] |
| go-mitmproxy | [LICENSE][github-com-lqqyt2423-go-mitmproxy-blob-v1-9-2-license] |
| JWT | [LICENSE][github-com-golang-jwt-jwt-blob-v5-3-1-license] |
| UUID | [LICENSE][github-com-google-uuid-blob-v1-6-0-license] |
| Gorilla WebSocket | [LICENSE][github-com-gorilla-websocket-blob-d67f41855da4-license] |
| AWS SDK | [LICENSE][github-com-aws-aws-sdk-go-v2-blob-v1-47-5-license-txt] |
| AWS config | [LICENSE][github-com-aws-aws-sdk-go-v2-blob-config-v1-33-13-config-license-txt] |
| AWS credentials | [LICENSE][github-com-aws-aws-sdk-go-v2-blob-credentials-v1-20-13-credentials-license-txt] |
| AWS S3 | [LICENSE][github-com-aws-aws-sdk-go-v2-blob-service-s3-v1-114-6-service-s3-license-txt] |
| AWS S3 Manager | [LICENSE][github-com-aws-aws-sdk-go-v2-blob-feature-s3-manager-v1-23-19-feature-s3-manager-license-txt] |
| AWS Eventstream | [LICENSE][github-com-aws-aws-sdk-go-v2-blob-aws-protocol-eventstream-v1-7-25-aws-protocol-eventstream-license-txt] |
| Compress | [LICENSE][github-com-klauspost-compress-blob-v1-20-2-license] |
| Brotli | [LICENSE][github-com-andybalholm-brotli-blob-v1-2-7-license] |
| mvdan/sh | [LICENSE][github-com-mvdan-sh-blob-v3-14-1-license] |
| miekg/dns | [LICENSE][github-com-miekg-dns-blob-v1-1-72-license] |
| dnsx | [LICENSE][github-com-projectdiscovery-dnsx-blob-v1-2-3-license-md] |
| x/crypto | [LICENSE][github-com-golang-crypto-blob-v0-59-0-license] |
| x/net | [LICENSE][github-com-golang-net-blob-v0-62-0-license] |
| x/text | [LICENSE][github-com-golang-text-blob-v0-44-0-license] |
| x/sys | [LICENSE][github-com-golang-sys-blob-v0-50-0-license] |

| Dépendance directe de Norma | Version ou commit | Licence et preuve |
| --- | --- | --- |
| `creack/pty` | `1.1.24` | [MIT][norma-pty-license] |
| `hinshun/vt10x` | `5011da428d02` | [MIT][norma-vt10x-license] |
| `golang.org/x/net` | `0.55.0` | [BSD-3-Clause][norma-net-license] |
| `gopkg.in/yaml.v3` | `3.0.1` | [MIT et Apache-2.0 selon les fichiers][norma-yaml-license] |

| Programme ou ressource | Version / commit déclaré | Licence principale identifiée et source |
| --- | --- | --- |
| BBOT | `3.0.2` | [AGPL-3.0][github-com-blacklanternsecurity-bbot-blob-v3-0-2-license] |
| Nuclei | `v3.11.1` | [MIT][github-com-projectdiscovery-nuclei-blob-v3-11-1-license-md] |
| Nuclei Templates | `79fb682760ab3d5b0e22afbb44709353cbebf023` | [MIT][github-com-projectdiscovery-nuclei-templates-blob-79fb682760ab3d5b0e22afbb44709353cbebf023-license-md] |
| HTTPX | `v1.12.0` | [MIT][github-com-projectdiscovery-httpx-blob-v1-12-0-license-md] |
| Subfinder | `v2.17.0` | [MIT][github-com-projectdiscovery-subfinder-blob-v2-17-0-license-md] |
| Katana | `v1.8.0` | [MIT][github-com-projectdiscovery-katana-blob-v1-8-0-license-md] |
| FFUF | `v2.3.0` | [MIT][github-com-ffuf-ffuf-blob-v2-3-0-license] |
| Dalfox | `v3.2.4` | [MIT][github-com-hahwul-dalfox-blob-v3-2-4-license-txt] |
| SQLMap | `cceda39208b5aad478de2c3f731df4239d9881f6` | [GPL v2 ou ultérieure avec clarifications propres au projet][github-com-sqlmapproject-sqlmap-blob-cceda39208b5aad478de2c3f731df4239d9881f6-license] |
| Playwright | `1.64.1` | [Apache-2.0][github-com-microsoft-playwright-blob-v1-64-1-license] |
| Playwright MCP | `0.0.83` | [Apache-2.0][github-com-microsoft-playwright-mcp-blob-v0-0-83-license] |
| Playwright CLI | `0.1.22` | [Apache-2.0][github-com-microsoft-playwright-cli-blob-v0-1-22-license] |

| Connaissance embarquée | Source des conditions dans ARTEX |
| --- | --- |
| MITRE ATT&CK | [ATTACK-LICENSE.txt][attack-license] |
| MITRE CWE | [CWE-TERMS.txt][cwe-license] |
| OWASP WSTG | [WSTG-LICENSE.txt][wstg-license] |

Nmap n’est pas épinglé individuellement par le Dockerfile. La licence de la version effectivement installée reste à vérifier. Les vérifications Codex des quatre dépendances directes Norma complètent les passes Browser. Les tags des tiers peuvent changer. L’identité des binaires distribués reste non vérifiée.

[Retour à l’index ARTEX][readme-md] · [Composants][components-md] · [Recommandations][recommendations-md]

## Références Markdown

<!-- Références centralisées, SHA complets pour les corpus étudiés. Les tags des tiers sont signalés en annexe C. -->

[activity-outbox]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/activity_outbox.go
[agent-architecture-md]: AGENT_ARCHITECTURE.md
[agent-chat]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/chat.go
[api-middleware]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L1117-L1140
[archive-check]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/cmd/artex-archive-check/main.go
[archive-package]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_package.go
[archive-remote]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_remote.go
[archives]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archives.go
[argos-original]: https://github.com/JN13012/argos/blob/70b2b356d856475371d152fddc796966023a9bba/docs/research/references/artex/ARCHITECTURE.md
[argos-tree]: https://github.com/JN13012/argos/tree/70b2b356d856475371d152fddc796966023a9bba
[artex-agent-assembly-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/assembly.go
[artex-agent-assembly-go-l80-l91]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/assembly.go#L80-L91
[artex-agent-bbot-ingest-tool-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/bbot_ingest_tool.go
[artex-agent-budget-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/budget.go
[artex-agent-budget-go-l95-l124]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/budget.go#L95-L124
[artex-agent-capture-go-l18-l89]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/capture.go#L18-L89
[artex-agent-data-envelope-go-l10-l15]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/data_envelope.go#L10-L15
[artex-agent-filetools-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/filetools.go
[artex-agent-goals-go-l154-l197]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/goals.go#L154-L197
[artex-agent-goals-go-l184-l195]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/goals.go#L184-L195
[artex-agent-mainagent-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/mainagent.go
[artex-agent-noa-go-l17-l64]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/noa.go#L17-L64
[artex-agent-planner-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/planner.go
[artex-agent-scan-ingest-tool-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/scan_ingest_tool.go
[artex-agent-spill-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/spill.go
[artex-agent-toolrag-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolrag.go
[artex-agent-untrusted-prompt-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/untrusted_prompt.go
[artex-agent-worker-go-l663-l724]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/worker.go#L663-L724
[artex-api-tree]: https://api.github.com/repos/JN13012/ARTEX/git/trees/becc47a58fa8859274a9fcd5cd9e599173f5445b?recursive=1
[artex-config-config-go-l91-l199]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/config/config.go#L91-L199
[artex-config-example-json]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/config.example.json
[artex-db-db-go-l178-l225]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/db.go#L178-L225
[artex-db-llm-usage-go-l37-l55]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/llm_usage.go#L37-L55
[artex-db-migrate-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrate.go
[artex-db-tasks-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/tasks.go
[artex-docs-local-systemd-deployment-md-l111-l122]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/local-systemd-deployment.md#L111-L122
[artex-env-example]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.env.example
[artex-env-example-l53-l55]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.env.example#L53-L55
[artex-guard-guard-go-l34-l82]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/guard/guard.go#L34-L82
[artex-intercept-target-dial-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/target_dial.go
[artex-intercept-target-gate-go-l92-l104]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/target_gate.go#L92-L104
[artex-knowledge-knowledge-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/knowledge.go
[artex-license]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/LICENSE
[artex-llmrec-llmrec-go-l338-l365]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/llmrec.go#L338-L365
[artex-server-ask-operator-go-l27-l32]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/ask_operator.go#L27-L32
[artex-server-assembly-go-l288-l299]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/assembly.go#L288-L299
[artex-server-assembly-go-l44-l60]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/assembly.go#L44-L60
[artex-server-auth-go-l188-l218]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/auth.go#L188-L218
[artex-server-auth-go-l368-l393]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/auth.go#L368-L393
[artex-server-customtool-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/customtool.go
[artex-server-engine-budget-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_budget.go
[artex-server-engine-budget-go-l29-l49]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_budget.go#L29-L49
[artex-server-engine-go-l1178-l1240]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L1178-L1240
[artex-server-engine-go-l846-l876]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L846-L876
[artex-server-execpriv-go-l47-l77]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/execpriv.go#L47-L77
[artex-server-finding-retests-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/finding_retests.go
[artex-server-finding-traffic-export-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/finding_traffic_export.go
[artex-server-finding-traffic-go-l22-l23]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/finding_traffic.go#L22-L23
[artex-server-isolation-go-l63-l85]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation.go#L63-L85
[artex-server-manager-go-l274-l353]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L274-L353
[artex-server-manager-go-l530-l560]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L530-L560
[artex-server-mcpdiscover-go-l24-l47]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/mcpdiscover.go#L24-L47
[artex-server-noise-go-l11-l25]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/noise.go#L11-L25
[artex-server-ready-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/ready.go
[artex-server-server-go-l1117-l1129]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L1117-L1129
[artex-server-server-go-l334-l395]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L334-L395
[artex-server-task-archive-package-go-l85-l130]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_package.go#L85-L130
[artex-server-workspace-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/workspace.go
[artex-sidequestion-capture-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/capture.go
[artex-sidequestion-service-go-l11-l22]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/service.go#L11-L22
[artex-traffic-socks5-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/socks5.go
[artex-traffic-traffic-go-l302-l325]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/traffic.go#L302-L325
[artex-traffic-traffic-go-l34-l39]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/traffic.go#L34-L39
[artex-traffic-transparent-go]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/transparent.go
[artex-tree]: https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b
[artex-web-license]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/LICENSE
[artex-web-next-config-mjs]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/next.config.mjs
[ask-operator]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/ask_operator.go
[assembly]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/assembly.go
[attack-license]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/licenses/ATTACK-LICENSE.txt
[auth]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/auth.go
[backup]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/backup.sh
[bbot-lock]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/requirements-bbot.lock
[bedrock]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/bedrock_gateway.go
[benchmarks-md]: BENCHMARKS.md
[browser]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sharedbrowser.go
[browser-cdp]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sharedbrowser_cdp.go
[browser-guard]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sharedbrowser_guard.go
[chatbridge-config]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/chatbridge/config.go
[chatbridge-server]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chatbridge.go
[coldgraph]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/coldgraph.go
[compaction]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/compaction.go
[components-md]: COMPONENTS.md
[compose]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.yml
[compose-bench]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.bench.yml
[compose-desktop]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.desktop.yml
[compose-egress]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.egress.yml
[compose-ghcr]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.ghcr.yml
[compose-selinux]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.selinux.yml
[config]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/config/config.go
[cwe-license]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/licenses/CWE-TERMS.txt
[data-envelope]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/data_envelope.go
[db]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/db.go
[db-notify]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/notification.go
[db-side]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/side_questions.go
[dev]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/dev.sh
[digest]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/digest.go
[dockerfile]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/Dockerfile
[double-graph-md]: DOUBLE_GRAPH.md
[egress]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/egress/egress.go
[egress-doc]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/egress-guard/README.md
[embed-ui]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/webui_embed.go
[enrich]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/enrich/enrich.go
[env-scrub]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/env_scrub.go
[envseal]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/envseal.go
[evidence]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store.go
[execpriv]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/execpriv.go
[execution-and-trust-md]: EXECUTION_AND_TRUST.md
[extension-bg]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/extension/background.js
[extension-manifest]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/extension/manifest.json
[file-id]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/filetools_identity.go
[file-id-linux]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/filetools_identity_linux.go
[github-com-andybalholm-brotli-blob-v1-2-7-license]: https://github.com/andybalholm/brotli/blob/v1.2.7/LICENSE
[github-com-aws-aws-sdk-go-v2-blob-aws-protocol-eventstream-v1-7-25-aws-protocol-eventstream-license-txt]: https://github.com/aws/aws-sdk-go-v2/blob/aws/protocol/eventstream/v1.7.25/aws/protocol/eventstream/LICENSE.txt
[github-com-aws-aws-sdk-go-v2-blob-config-v1-33-13-config-license-txt]: https://github.com/aws/aws-sdk-go-v2/blob/config/v1.33.13/config/LICENSE.txt
[github-com-aws-aws-sdk-go-v2-blob-credentials-v1-20-13-credentials-license-txt]: https://github.com/aws/aws-sdk-go-v2/blob/credentials/v1.20.13/credentials/LICENSE.txt
[github-com-aws-aws-sdk-go-v2-blob-feature-s3-manager-v1-23-19-feature-s3-manager-license-txt]: https://github.com/aws/aws-sdk-go-v2/blob/feature/s3/manager/v1.23.19/feature/s3/manager/LICENSE.txt
[github-com-aws-aws-sdk-go-v2-blob-service-s3-v1-114-6-service-s3-license-txt]: https://github.com/aws/aws-sdk-go-v2/blob/service/s3/v1.114.6/service/s3/LICENSE.txt
[github-com-aws-aws-sdk-go-v2-blob-v1-47-5-license-txt]: https://github.com/aws/aws-sdk-go-v2/blob/v1.47.5/LICENSE.txt
[github-com-blacklanternsecurity-bbot-blob-v3-0-2-license]: https://github.com/blacklanternsecurity/bbot/blob/v3.0.2/LICENSE
[github-com-ffuf-ffuf-blob-v2-3-0-license]: https://github.com/ffuf/ffuf/blob/v2.3.0/LICENSE
[github-com-golang-crypto-blob-v0-59-0-license]: https://github.com/golang/crypto/blob/v0.59.0/LICENSE
[github-com-golang-jwt-jwt-blob-v5-3-1-license]: https://github.com/golang-jwt/jwt/blob/v5.3.1/LICENSE
[github-com-golang-net-blob-v0-62-0-license]: https://github.com/golang/net/blob/v0.62.0/LICENSE
[github-com-golang-sys-blob-v0-50-0-license]: https://github.com/golang/sys/blob/v0.50.0/LICENSE
[github-com-golang-text-blob-v0-44-0-license]: https://github.com/golang/text/blob/v0.44.0/LICENSE
[github-com-google-uuid-blob-v1-6-0-license]: https://github.com/google/uuid/blob/v1.6.0/LICENSE
[github-com-gorilla-websocket-blob-d67f41855da4-license]: https://github.com/gorilla/websocket/blob/d67f41855da4/LICENSE
[github-com-hahwul-dalfox-blob-v3-2-4-license-txt]: https://github.com/hahwul/dalfox/blob/v3.2.4/LICENSE.txt
[github-com-jackc-pgx-blob-v5-10-0-license]: https://github.com/jackc/pgx/blob/v5.10.0/LICENSE
[github-com-jn13012-argos-tree-e28b135aeecbfc5b948efdd1457e7e5f4816ee68]: https://github.com/JN13012/argos/tree/e28b135aeecbfc5b948efdd1457e7e5f4816ee68
[github-com-klauspost-compress-blob-v1-20-2-license]: https://github.com/klauspost/compress/blob/v1.20.2/LICENSE
[github-com-lqqyt2423-go-mitmproxy-blob-v1-9-2-license]: https://github.com/lqqyt2423/go-mitmproxy/blob/v1.9.2/LICENSE
[github-com-microsoft-playwright-blob-v1-64-1-license]: https://github.com/microsoft/playwright/blob/v1.64.1/LICENSE
[github-com-microsoft-playwright-cli-blob-v0-1-22-license]: https://github.com/microsoft/playwright-cli/blob/v0.1.22/LICENSE
[github-com-microsoft-playwright-mcp-blob-v0-0-83-license]: https://github.com/microsoft/playwright-mcp/blob/v0.0.83/LICENSE
[github-com-miekg-dns-blob-v1-1-72-license]: https://github.com/miekg/dns/blob/v1.1.72/LICENSE
[github-com-modernc-org-sqlite-blob-v1-52-0-license]: https://github.com/modernc-org/sqlite/blob/v1.52.0/LICENSE
[github-com-mvdan-sh-blob-v3-14-1-license]: https://github.com/mvdan/sh/blob/v3.14.1/LICENSE
[github-com-projectdiscovery-dnsx-blob-v1-2-3-license-md]: https://github.com/projectdiscovery/dnsx/blob/v1.2.3/LICENSE.md
[github-com-projectdiscovery-httpx-blob-v1-12-0-license-md]: https://github.com/projectdiscovery/httpx/blob/v1.12.0/LICENSE.md
[github-com-projectdiscovery-katana-blob-v1-8-0-license-md]: https://github.com/projectdiscovery/katana/blob/v1.8.0/LICENSE.md
[github-com-projectdiscovery-nuclei-blob-v3-11-1-license-md]: https://github.com/projectdiscovery/nuclei/blob/v3.11.1/LICENSE.md
[github-com-projectdiscovery-nuclei-templates-blob-79fb682760ab3d5b0e22afbb44709353cbebf023-license-md]: https://github.com/projectdiscovery/nuclei-templates/blob/79fb682760ab3d5b0e22afbb44709353cbebf023/LICENSE.md
[github-com-projectdiscovery-subfinder-blob-v2-17-0-license-md]: https://github.com/projectdiscovery/subfinder/blob/v2.17.0/LICENSE.md
[github-com-sqlmapproject-sqlmap-blob-cceda39208b5aad478de2c3f731df4239d9881f6-license]: https://github.com/sqlmapproject/sqlmap/blob/cceda39208b5aad478de2c3f731df4239d9881f6/LICENSE
[gomod]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/go.mod
[gosum]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/go.sum
[hardening-doc]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/hardening/README.md
[historique-adr]: https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md
[historique-architecture]: https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/ARCHITECTURE.md
[historique-artex]: https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/artex/ARCHITECTURE.md
[isolation]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation.go
[isolation-unix]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation_unix.go
[knowledge-and-skills-md]: KNOWLEDGE_AND_SKILLS.md
[knowledge-notice]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/NOTICE
[knowledge-sources]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/data/sources.json
[knowledge-tool]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/knowledge_tool.go
[lessons]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/lessons.go
[llm-capture]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/capture.go
[llm-context]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/llm_context.go
[main]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/cmd/artex/main.go
[manager]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go
[manager-imports]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L20-L29
[manager-traffic]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L479-L480
[mcp-client]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/mcphttp/client.go
[mcp-ssrf]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/mcphttp/ssrf.go
[mcpdiscover]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/mcpdiscover.go
[memory-and-lessons-md]: MEMORY_AND_LESSONS.md
[migrate]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrate.go#L112-L176
[migrations]: https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrations
[next-config]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/next.config.mjs#L3-L39
[noa]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/noa.go
[norma-agentcore]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go
[norma-agentcore-agentcore-go-l284-l365]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L284-L365
[norma-agentcore-agentcore-go-l85-l94]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L85-L94
[norma-compaction-compaction-go]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/compaction/compaction.go
[norma-go-mod]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/go.mod
[norma-harness-tools-go]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go
[norma-license]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/LICENSE
[norma-memory-memory-go]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/memory.go
[norma-permission-permission-go-l86-l120]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/permission/permission.go#L86-L120
[norma-plan-plan-go]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/plan/plan.go
[norma-query]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go
[norma-sdk-md]: NORMA_SDK.md
[norma-tag]: https://api.github.com/repos/BaaRai/Norma/git/tags/3211ccc39b107c515c5e63757ccf71dad0b3d385
[norma-transcript]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/transcript/transcript.go
[norma-tree]: https://github.com/BaaRai/Norma/tree/6f8b270a424f028cd4657b6a91dd92277b13163b
[norma-untrusted]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/untrusted.go
[notifier]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/notifier.go
[notify-http]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/notify/http.go
[observability-lifecycle-md]: OBSERVABILITY_LIFECYCLE.md
[ops]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/OPS.md
[p-chatbridge]: https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/chatbridge
[pathconfine]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/pathconfine.go
[readme-md]: README.md
[recommendations-md]: RECOMMENDATIONS.md
[report-findings]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/report/findings.go
[rewrite-hooks]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/rewrite_hooks.go
[s3]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/archivestore/s3.go
[scheduler]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/scheduler.go
[schema]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/schema.sql
[scopesentry]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sync_scopesentry.go
[secrets]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets.go
[server]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go
[session]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/session.go
[side-service]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/service.go
[skill-lock]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/skills/api-recon/scripts/package-lock.json
[skill-package]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/skills/api-recon/scripts/package.json
[systemd]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/examples/artex.service
[tools-md]: TOOLS.md
[traffic]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/traffic.go
[traffic-archive]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/archive.go
[traffic-ingest]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/traffic_ingest.go
[ui-auth]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/auth.ts
[ui-chart]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/components/ui/chart.tsx
[ui-components]: https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/components/ui
[ui-coverage]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/tasks/detail/_tabs/coverage-graph-tab.tsx
[ui-css]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/globals.css
[ui-exploration]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/components/exploration-graph.tsx
[ui-markdown]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/components/markdown.tsx
[ui-prefs]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/preferences/preferences-storage.ts
[ui-sse]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/sse.ts
[ui-stores]: https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/stores
[ui-tasks]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/tasks/page.tsx
[untrusted]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/untrusted_boundary.go
[update-check]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/update_check.go
[upstream-api-tree]: https://api.github.com/repos/BaaRai/ARTEX/git/trees/becc47a58fa8859274a9fcd5cd9e599173f5445b?recursive=1
[upstream-architecture]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/ARCHITECTURE.md
[web-lock]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/package-lock.json
[web-package]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/package.json
[worker]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/worker.go
[wstg-license]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/licenses/WSTG-LICENSE.txt

<!-- Références ajoutées par la comparaison et la correction Codex. -->
[archive-file-selection]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_package.go#L120-L152
[archive-recovery]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archives.go#L39-L74
[archive-remote-commit]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archives.go#L247-L293
[argos-artex-folder]: https://github.com/JN13012/argos/tree/70b2b356d856475371d152fddc796966023a9bba/docs/research/references/artex
[artex-ci]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.github/workflows/ci.yml#L51-L223
[artex-llm-binding]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L653-L680
[artex-llm-startup]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L319-L332
[artex-provider]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/provider.go#L383-L441
[artex-secrets-sample]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets.go#L285-L310
[artex-test-skip]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/capture_approval_test.go#L19-L27
[artex-worker-count]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L385-L396
[artex-worker-runtime]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L846-L869
[aws-s3-go-mod]: https://github.com/aws/aws-sdk-go-v2/blob/service/s3/v1.114.6/service/s3/go.mod#L6-L15
[dnsx-go-mod]: https://github.com/projectdiscovery/dnsx/blob/v1.2.3/go.mod
[log-sink]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/logsink.go#L47-L173
[main-lifecycle]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/cmd/artex/main.go#L216-L269
[norma-api-tree]: https://api.github.com/repos/BaaRai/Norma/git/trees/7e6a10a1f7ba52c1fcc8952601fdde0c7674e9a1?recursive=1
[norma-net-license]: https://github.com/golang/net/blob/v0.55.0/LICENSE
[norma-noa-overflow]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/compactor.go#L51-L80
[norma-noa-state]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L102-L132
[norma-provider]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/provider.go#L180-L227
[norma-pty-license]: https://github.com/creack/pty/blob/v1.1.24/LICENSE
[norma-session-id]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L339-L392
[norma-vt10x-license]: https://github.com/hinshun/vt10x/blob/5011da428d02/LICENSE
[norma-yaml-license]: https://github.com/go-yaml/yaml/blob/v3.0.1/LICENSE
[pgx-go-mod]: https://github.com/jackc/pgx/blob/v5.10.0/go.mod#L5-L11
[s3-download-verification]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/archivestore/s3.go#L341-L362
[s3-upload-verification]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/archivestore/s3.go#L165-L270
[sqlite-go-mod]: https://github.com/modernc-org/sqlite/blob/v1.52.0/go.mod#L6-L19
[traffic-inline-and-blobs]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/traffic.go#L927-L974
[traffic-raw-tcp-store]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/raw_tcp.go#L47-L83
[traffic-raw-udp-store]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/raw_udp.go#L39-L84
[traffic-sqlite-schema]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/traffic.go#L43-L182
[traffic-stream-store]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/stream.go#L375-L450
[web-mock-limits]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/api.ts#L931-L971
[webui-stub]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/webui_stub.go#L14-L16
