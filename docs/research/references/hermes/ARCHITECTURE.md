# Architecture statique de Hermes Agent

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les comparaisons avec Argos décrivent V1 au moment de la revue.
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/hermes/ARCHITECTURE.md).

[Corpus, licences et index](README.md) · [Inventaire des composants](COMPONENTS.md)

Hermes est un harness généraliste. Le noyau Python assemble `AIAgent`,
son état de tour, le contexte, les modèles et les outils. Le CLI, le
gateway, le TUI, Desktop et l’adaptateur ACP exposent différents modes
de pilotage. Les frontières d’extension sont réelles. La compatibilité
d’une extension dépend toutefois du registre, du profil courant et des
données ou services que l’extension reçoit.

## Arborescence et responsabilités

| Chemin | Responsabilité et dépendance principale |
| --- | --- |
| [`run_agent.py`](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/run_agent.py), [`agent/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/agent) | Assemblage d’`AIAgent`, boucle de conversation, cycle du tour, prompts, contexte, transports et mémoire. |
| [`hermes_cli/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/hermes_cli), [`cli.py`](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/cli.py) | Entrées locales, administration, sélection de configuration, profils, découverte des plugins, sauvegarde et reprise. |
| [`gateway/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/gateway), [`cron/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/cron), [`acp_adapter/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/acp_adapter) | Adapte le dialogue et la planification aux surfaces hôtes. Gère routage de session, identité d’appel et raccordement aux workers. |
| [`persistence/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence), [`persistence_assembly.py`](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence_assembly.py) | Contrats de dépôt et d’autorité, assemblage par profil, implémentation SQLite et opérations d’administration. `hermes_state.py` reste une façade de compatibilité. |
| [`tools/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/tools), [`tools/environments/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/tools/environments) | Registre typé et fonctions intégrées. Les environnements gèrent les effets locaux ou distants et leur propre isolation. |
| [`plugins/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/plugins), [`plugin-catalog/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/plugin-catalog), [`hermes_cli/plugins.py`](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/hermes_cli/plugins.py) | Découverte, admission et enregistrement des extensions. Le catalogue décrit des offres distinctes des plugins livrés ou réellement chargés. |
| [`skills/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/skills), [`optional-skills/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/optional-skills) | Documents procéduraux et ressources, chargés au besoin. Les canaux de distribution ont leurs scopes et leur provenance. |
| [`ui-tui/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/ui-tui), [`tui_gateway/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/tui_gateway), [`apps/desktop/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/apps/desktop), [`web/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/web) | Projections client du dialogue, de l’historique, du statut et des réglages. Les services et magasins restent côté hôte. |
| [`tests/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/tests), [`evals/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/evals), [`scripts/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/scripts), [`pm/`](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/pm) | Contrats et tests d’intégration, expérimentations, distribution et maintenance. |

[Carte amont](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/developer-guide/architecture.md) ·
[Boucle](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/agent/conversation_loop.py) · [Registre d’outils](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/tools/registry.py)

## Dépendances et autorités

```mermaid
flowchart LR
    HOST["CLI, Gateway, ACP et interfaces"] --> SESSION["Autorité et routage de session"]
    HOST --> AGENT["AIAgent et cycle du tour"]
    AGENT --> CONTEXT["Construction et sélection de contexte"]
    AGENT --> MODELS["Résolution et transports LLM"]
    AGENT --> REG["Registre des outils"]
    CONTEXT --> MEM["Mémoire de profil et fournisseurs"]
    CONTEXT --> SK["Catalogue de skills"]
    SESSION --> STORE[("Dépôts SQLite par profil")]
    AGENT --> STORE
    REG --> ENV["Environnements et connecteurs"]
    PLUG["Gestionnaire de plugins"] --> REG
    PLUG --> CONTEXT
    PLUG --> MODELS
    PLUG --> MEM
    AGENT --> REVIEW["Revue des acquis"]
    REVIEW --> MEM
    REVIEW --> SK
```

| Autorité | Supports et frontière de cohérence |
| --- | --- |
| Session et routage | `state.db` par profil porte conversations, filiation, routage gateway, exécutions et certains reçus. Les adaptateurs utilisent des dépôts spécialisés. Le miroir JSON historique de routage reste facultatif. |
| Contexte et mémoire | Les projections du tour et les notes de mémoire ont des états distincts. La compression et la recherche d’historique s’appuient sur les sessions. Les fournisseurs externes possèdent leurs données et leur propre disponibilité. |
| Méthodes acquises | Skills Markdown et ressources, provenance et suivi d’usage. La revue, les approbations proposées et le journal de curation ont des frontières distinctes. Le registre ne rend pas l’activation d’une méthode équivalente à une qualification. |
| Opérations et archives | Logs, traces, sauvegardes ZIP, snapshots et données d’extensions ont des cycles séparés. Une archive de profil peut contenir des secrets et dépasse le périmètre d’un export de session. |

[Schéma SQLite](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence/sqlite/_schema_ddl.py) ·
[Sessions](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/sessions.md) ·
[Hooks mémoire](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/agent/memory_provider.py) ·
[Journal de skills](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/tools/skill_ledger.py)

## Frontières de confiance

```mermaid
flowchart LR
    OP["Identité de l’opérateur ou du canal"] --> BIND["Portée de profil ou de session"]
    BIND --> CORE["Runtime et contexte du tour"]
    CORE --> CHECK["Contrôles et approbations applicables"]
    CHECK --> TOOLS["Outils et connecteurs"]
    TOOLS --> ENV["Backend local, conteneur ou service distant"]
    CORE --> DATA["Données privées du profil"]
    CORE --> LLM["Fournisseur LLM"]
    PLUG["Code de plugin admis"] --> CORE
```

- **Identité et portée.** Les profils séparent les données Hermes par
  `HERMES_HOME`. Le compte système et l’environnement des programmes
  externes forment une autre frontière. Le backend local dispose des
  droits du compte hôte. Certains chemins hébergés imposent une portée
  d’identité explicite sur leurs handles. Ces contrôles ne démontrent
  pas une isolation multi-locataire équivalente sur tous les déploiements.
  [Profils](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/profiles.md#profiles-vs-workspaces-vs-sandboxing) ·
  [Types de portée](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/hermes_scope.py) · [Handles hébergés](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/tools/environments/sandbox_scope.py)
- **Plugins et fournisseurs.** Les registrars séparent interface et
  implémentation. Le mode par défaut charge les plugins tiers dans le
  processus. Une option hôte exécute les plugins Python non embarqués
  concernés dans un processus par profil. La documentation indique
  également un hôte dédié pour les plugins de dashboard d’un profil
  secondaire du gateway multiplexé. Certaines interfaces ne sont pas
  portables vers cet hôte. Le processus, ses droits système et les
  capacités qu’il reçoit doivent être qualifiés séparément.
  [Chargeur](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/hermes_cli/plugins_loader.py) ·
  [Contrat d’isolation des plugins](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/features/plugins.md#running-plugins-out-of-process-pluginsisolation)
- **Actions et données.** Admission du canal, approbation d’outil,
  filtrage des entrées, sécurité des chemins et isolation dépendent
  de contrôles différents. Les mémoires externes, outils distants,
  modèles et exports sont autant de frontières de données.
  [Sécurité amont](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/security.md) ·
  [Gestionnaire mémoire](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/agent/memory_manager.py)

## Implications pour Argos

> Comparaison historique avec Argos V1.

Hermes démontre la valeur d’interfaces explicites de portée, de session et
de fournisseurs dans un produit multi-surface. Ses extensions, réglages
ambiants et nombreux cycles de vie augmentent les coûts de qualification.
ARTEX compose un serveur métier et Norma, Strix assemble un run et Agents
SDK. Argos doit conserver la politique et les preuves dans ses domaines
propriétaires quel que soit le harness évalué.
[ARTEX](../artex/ARCHITECTURE.md) · [Strix](../strix/ARCHITECTURE.md) ·
[Architecture cible Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/AGENTIC_CORE.md) ·
[ADR 0008](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md)
