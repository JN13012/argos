# Architecture statique de Strix

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les comparaisons avec Argos décrivent V1 au moment de la revue.
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/strix/ARCHITECTURE.md).

[Corpus, licence et index](README.md) · [Inventaire des composants](COMPONENTS.md)

Strix assemble un CLI Python, un orchestrateur par exécution, un sandbox
Docker, des sorties sur fichiers et deux surfaces de visualisation locales.
Le chemin cloud est un client distinct. L’OpenAI Agents SDK fournit le
runner de modèles, les interfaces d’outils et la base de session SQLite.
Strix possède la coordination de ses rôles, ses conventions de persistance,
les adaptations du SDK et les formats des rapports.

Le verrou Python fixe Agents SDK à `0.19.0`, LiteLLM à `1.101.0` et
le client Caido à `0.2.0`. L’adaptateur Docker surcharge des interfaces
internes du SDK et documente un corps de méthode dérivé d’une version
antérieure. Ce couplage justifie des tests de compatibilité quand le SDK
évolue, indépendamment des tests du runtime Strix.
[Verrou Python](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/uv.lock) ·
[Adaptateur Docker](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/runtime/docker_client.py#L196-L249)

## Arborescence et responsabilités

| Chemin | Responsabilité et dépendance principale |
| --- | --- |
| [`strix/interface/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface) | Entrée CLI, préparation, rendu non interactif et sélection de reprise. Appelle Core et Report sur le chemin local. |
| [`strix/core/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/core), [`strix/agents/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/agents) | Cycle du run, coordination et graphe, états de session, assemblage par rôle. Dépendent d’Agents SDK, des outils et adaptateurs Strix. |
| [`strix/runtime/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/runtime), [`containers/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/containers) | Provisionnement, stockage de travail, durée de vie du conteneur et intégration du proxy. Dépendent du SDK, de Docker et, pour la capture, de Caido. |
| [`strix/tools/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/tools), [`strix/skills/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/skills) | Outils intégrés, connecteurs MCP et registre local de documents de skills. Certains outils de sandbox sont fournis par le SDK. |
| [`strix/llm/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/llm), [`strix/config/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/config) | Interface fournisseurs et réglages, budget de contexte, compaction et instrumentation. Agents SDK et LiteLLM portent une partie de l’adaptation de protocole. |
| [`strix/report/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report), [`strix/telemetry/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/telemetry) | État de restitution, couvertures, exports, usage LLM, journal local et télémétrie produit distincte. |
| [`strix/interface/tui/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/tui), [`strix/interface/viewer/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/viewer) | TUI Go avec backend Python, et viewer HTTP local avec frontend React/Vite livré compilé. Consomment les projections du run et les fichiers locaux. |
| [`strix/interface/cloud/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/cloud) | Client de l’offre distante, identité, requêtes et transfert des sources. Le serveur distant ne fait pas partie de ce corpus. |
| [`scripts/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/scripts), [`tests/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/tests), [`benchmarks/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/benchmarks), [`.github/workflows/`](https://github.com/usestrix/strix/tree/aa66dc203809235d11a3d117a9f8d524a1d741ee/.github/workflows) | Construction, installation, suites automatisées, descriptif de benchmark et distribution. |

[Entrée CLI](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/main.py) · [Runner](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/core/runner.py) ·
[Assemblage des rôles](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/agents/factory.py) · [Dépendances](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/pyproject.toml)

## Dépendances et autorités

```mermaid
flowchart LR
    CLI["CLI Python"] --> RUN["Orchestration d’un run"]
    CLI --> CLOUD["Client cloud"]
    CLOUD --> REMOTE["Service distant hors corpus"]
    RUN --> ROLE["Rôles et coordination"]
    ROLE --> SDK["OpenAI Agents SDK"]
    SDK --> MODELS["Clients LLM et LiteLLM"]
    ROLE --> LOCAL["État du graphe et sessions locales"]
    RUN --> BOX["Adaptateur de sandbox"]
    BOX --> DOCKER["Docker et espace de travail"]
    BOX --> CAP["Caido et capture facultative"]
    RUN --> REP["État et fichiers de restitution"]
    REP -. "références d’échanges" .-> CAP
    TUI["TUI Go et backend Python"] --> RUN
    VIEWER["Viewer HTTP et frontend React"] --> REP
    VIEWER --> LOCAL
```

| Autorité | Supports et frontière de cohérence |
| --- | --- |
| Graphe et sessions | Le coordinateur conserve les tâches et métadonnées d’agents, et remplace son snapshot `.state/agents.json`. Les conversations sont dans `.state/agents.db` via le SDK. Ces écritures ont des frontières distinctes. |
| Suivi et restitution | `run.json`, état auxiliaire JSON et exports du dossier `strix_runs/<run>`. Un fichier peut être remplacé atomiquement. Les exports et le snapshot multi-fichiers ne partagent pas une transaction. |
| Sources et capture | Le runtime possède le sandbox, les montages et la session de proxy. Les échanges restent dans le projet Caido. Le rapport peut mémoriser les identifiants d’échanges sans transporter leur contenu. |
| Configuration et identité | Paramètres typés et configuration locale, clés fournies par l’opérateur, identités stockées par les clients locaux. Les flux vers un modèle ou vers le cloud obéissent à des contrats distincts. |

[Chemins](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/core/paths.py) · [Snapshot](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/core/agents.py) ·
[Session SQLite](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/core/sessions.py) · [Écritures de rapports](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/writer.py)

## Frontières de confiance

```mermaid
flowchart LR
    OP["Opérateur et configuration locale"] --> HOST["CLI et processus hôte"]
    HOST --> GATE["Budget et contrôle d’approbation optionnel"]
    LLM["Propositions et données de modèle"] -.-> GATE
    GATE --> BOX["Sandbox Docker"]
    HOST --> CONNECT["Connecteurs externes et LLM"]
    BOX --> MOUNTS["Périmètre des montages et du réseau"]
    BOX --> CAP["Capture de trafic facultative"]
    HOST --> PRIV["État et restitutions privés"]
    PRIV --> VIEW["Viewer avec jeton de session"]
```

- **Autorisation.** Le périmètre présenté aux rôles, le garde
  d’approbation sur certains appels, l’isolation par conteneur et l’accès
  du viewer ont des contrats différents. Le garde est désactivé par défaut.
  Lorsqu’il est activé, l’évaluation fait intervenir un modèle et peut
  dépendre d’une décision opérateur. Les hooks de budget et d’arrêt
  relèvent de Core. [Approbations](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/core/action_approvals.py) ·
  [Réglages](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/config/settings.py) · [Hooks](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/core/hooks.py)
- **Hôte et conteneur.** Le backend Docker monte certaines sources avec
  des droits qui dépendent de leur rôle. Il ajoute des capacités réseau
  et un accès adressable à la passerelle hôte. Le proxy peut être absent
  ou remplacé par un chemin sans capture. La segmentation et les effets
  permis dépendent donc du profil et des contrôles autour du conteneur.
  Le Docker local est le seul backend enregistré dans le corpus.
  [Client Docker](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/runtime/docker_client.py) ·
  [Gestion des sessions](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/runtime/session_manager.py) ·
  [Registre](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/runtime/backends.py)
- **Affichage et transferts.** Le viewer écoute sur loopback par défaut
  et protège ses données par une capacité de session propre au processus.
  Le client cloud prépare et transfère des sources sélectionnées. Les
  appels LLM et l’analytique produit constituent d’autres flux sortants.
  [Viewer](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/viewer/server.py) ·
  [Transfert de sources](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/cloud/source_scan.py) ·
  [Télémétrie](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/telemetry/README.md)

## Implications pour Argos

> Comparaison historique avec Argos V1.

Strix et Argos partagent le CLI et le stockage local comme points d’entrée.
Le dossier de run Strix groupe les fichiers de travail mais ne leur donne
pas une génération de commit commune. ARTEX centralise l’état métier en
PostgreSQL et coordonne ses morceaux sur disque. Argos fait autorité dans
les transactions propriétaires et fédère la lecture. La comparaison doit
donc distinguer regroupement physique, sauvegarde de session, atomicité de
preuve et remise d’un rapport. [Architecture ARTEX](../artex/ARCHITECTURE.md) ·
[Architecture Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/ARCHITECTURE.md) ·
[ADR 0008](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md)
