# R&D.6 — Consolidation de l’architecture cible

La [revue V2](ARCHITECTURE_REVIEW_V2.md#architecture-cible) reprend cette
cible historique et propose une architecture pérenne livrée par incréments.
Les [arbitrages proposés](ARCHITECTURE_REVIEW_V2.md#décisions-historiques-à-conserver-ou-réviser)
réexaminent notamment D06-05 à D06-07.

## Statut et périmètre

Dossier de décision soumis à validation. Le code a été examiné à
`e914cb1ea2b6adaa1c6727016f6a6833a278a7ea` sur `feat/m4-recon-coverage`.
Les références externes sont celles des études R&D.1 à R&D.3 déjà épinglées.
R&D.4 et R&D.5 fournissent les 17 domaines et les 19 écarts de contrôle.
Après validation, les décisions retenues rejoindront les documents
responsables. Ce dossier restera le relevé historique des arbitrages.
[Comparaison](COMPARISON.md) · [Écarts](GAP_ANALYSIS.md) ·
[ARTEX](../references/artex/RECOMMENDATIONS.md) ·
[Strix](../references/strix/RECOMMENDATIONS.md) ·
[Hermes](../references/hermes/RECOMMENDATIONS.md) ·
[Transfert documentaire](RECOMMENDATIONS.md#documents-officiels-à-actualiser)

La priorité est le pentest Web/API en boîte noire externe depuis le CLI.
Les extensions SOC, Forensic et Incident Response sont reportées. La
cible conserve le monolithe modulaire local-first et les contrats par
domaine. L’ADR 0008 reste applicable. La fragilité du retour aux writers
pré-C.2 précise la compatibilité opérationnelle à qualifier, en cohérence
avec sa séparation des autorités et projections.
[Scope](../../product/SCOPE.md) ·
[ADR 0001](../../architecture/adr/0001-modular-monolith.md) ·
[ADR 0008](../../architecture/adr/0008-observability-lifecycle.md)

## Architecture logique

Les blocs représentent des frontières logiques. Le CLI, les domaines et
les adaptateurs partagent le dépôt et les contrats du monolithe. Certains
workers et Ollama sont des processus séparés. Les flèches en pointillés
désignent le périmètre à concevoir ou à qualifier pour D/E. La boucle
générale W7 reste la cible produit du document agentique. Cette proposition
consolide les frontières de données et d’autorité autour des parcours
existants. [Architecture actuelle](../../architecture/ARCHITECTURE.md#architecture-actuelle) ·
[Cible agentique](../../architecture/AGENTIC_CORE.md)

```mermaid
flowchart TB
    CLI["CLI mission, revue et vérification"]
    UI["API de consultation et frontend"]
    CLI --> Run["Parcours Web, Recon et Pentest"]
    Run --> Policy["Contrôles de mandat par chemin"]
    Policy --> Tools["Adaptateurs typés et workers"]
    Run --> Stores["États et preuves propriétaires"]
    CLI --> Review["Revue consultative V1/V2"]
    Review --> Ctx["Contexte borné et expurgé"]
    Ctx --> Readers["Lecteurs et vérificateurs métier"]
    Ctx --> Knowledge["Knowledge · corpus versionnés"]
    Ctx --> Memory["Memory · opt-in et portée locale"]
    Review --> LLM["Fournisseur Ollama local"]
    Review --> Journal["Journal et restitution de revue"]
    Readers --> Stores
    CLI --> Reports["Rapports et vérification W6"]
    Reports --> Readers
    UI --> Readers
    CLI --> Audit["Lecture fédérée d’audit"]
    Audit --> Readers
    Audit --> Journal
    Life["Inventaire, protection et restauration D/E"] -.-> Readers
```

## Dépendances logicielles

Core définit les types, les règles communes et le contrat de projection.
Les adaptateurs de domaine connaissent leurs stores. La composition CLI
et les lecteurs appellent ces adaptateurs. La qualification utilise les
interfaces publiques et des corpus séparés. Une flèche indique que le bloc
de départ utilise un contrat ou service du bloc d’arrivée.

```mermaid
flowchart LR
    Entrypoints["Composition CLI et API"] --> Domains["Domaines Web, Recon, Pentest et revue"]
    Domains --> Core["Contrats Core, politique et types"]
    Domains --> Infra["Adaptateurs et stores propriétaires"]
    Infra --> Core
    Reader["Composition des lecteurs et projections"] --> Core
    Reader --> Infra
    Lifecycle["Administration locale D/E"] -.-> Reader
    Lifecycle -.-> Infra
    Review["Revue consultative"] --> Context["Assemblage de contexte"]
    Context --> Reader
    Context --> KM["Lecteurs Knowledge et Memory"]
    Eval["Évaluateur isolé"] --> Entrypoints
    Eval --> Truth["Corpus et oracles privés"]
```

## Composants et exigences transversales

**Implémenté** désigne une interface présente dans son périmètre livré.
**Partiel** signifie qu’une capacité existe et que sa cible ou sa
qualification reste ouverte. **À concevoir** désigne une capacité ou un
contrat D/E restant à détailler. **Reporté** signifie hors du chemin
critique. Ces statuts portent sur les responsabilités, indépendamment
de l’existence d’un répertoire ou de la réussite de tests historiques.

### Composants logiciels

| Domaine, état et GAP | Responsabilité et frontière logique | Interfaces, dépendances et données physiques | Garantie du périmètre et qualification à préserver ou obtenir |
| --- | --- | --- | --- |
| 1. Orchestration · **partiel** · [001](GAP_ANALYSIS.md#gap-001) | Les parcours déterministes portent leur cycle respectif. La revue est consultative. La continuité W7 reste à qualifier et la délégation multi-agent est reportée. | Pipeline et orchestrateur utilisent des contrats typés, des états propriétaires SQLite et des motifs de fin. [Recon](../../../argos/backend/attack/recon/pipeline.py) · [P1](../../../argos/backend/attack/pentest/adaptive_orchestrator.py) | Relecture des états et motifs sur deux reprises, aucun rejeu implicite. Qualification W8 par périmètre. |
| 2. Politique · **partiel** · [002](GAP_ANALYSIS.md#gap-002) | Core, Web et réseau appliquent les contrôles du mandat par chemin. Les droits viennent de la configuration vérifiée et du runtime. | Objets typés de politique, configuration et registres propriétaires. [Core](../../../argos/backend/core/policy.py) · [Web](../../../argos/backend/attack/web/policy.py) · [Réseau](../../../argos/backend/core/network_policy.py) | Zéro effet hors mandat sur fixtures. Couvrir chaque chemin annoncé, dont révocation et borne d’arrêt mesurée. |
| 3. Adaptateurs d’outils · **partiel** · [003](GAP_ANALYSIS.md#gap-003) | Le registre contrôle l’identité des outils. Chaque adaptateur reste responsable de ses préconditions et de sa sortie. L’isolation effective est qualifiée par chemin et hôte. | Registre et exécutables identifiés par empreinte, workers isolés et résultats structurés remis à leurs domaines. [Registre](../../../argos/backend/core/tool_registry.py) · [Worker](../../../argos/backend/core/network_worker.py) · [Navigateur](../../../argos/backend/core/browser_sandbox.py) | Échec explicite et zéro repli sous précondition manquante. Essais hôte par variante annoncée. |
| 4. État · **partiel** · [004](GAP_ANALYSIS.md#gap-004) | Les domaines possèdent état et transactions. La provenance et les droits d’ouverture de la génération restent à détailler. | SQLite et chemins explicites. Recon lie instantané, révision et tête. Revue V2 lie restitution, tentative et état du journal. [Store Recon](../../../argos/backend/attack/recon/store.py) · [Journal](../../../argos/backend/attack/review/journal.py) · [V2](../../../argos/backend/attack/review/workflow_v2.py) | Pas d’état terminal attesté sans faits obligatoires commis. Tester les quatre cas pré-C.2 en E/F et la barrière de retour. |
| 5. Preuves · **partiel** · [005](GAP_ANALYSIS.md#gap-005) | Les producteurs gardent pièces, relations et lecteurs. Le rapport présente leurs verdicts. | Reçus et payloads typés, empreintes SHA-256 et identités liées au domaine. [Pentest](../../../argos/backend/attack/pentest/evidence_store.py) · [Web](../../../argos/backend/attack/web/receipts.py) | 100 % des références revendiquées vérifiées revalidées sur copie. Rejet des altérations et associations croisant les missions. |
| 6. Contexte · **partiel** · [006](GAP_ANALYSIS.md#gap-006) | Assemble les unités utiles pour un objectif et un budget. La sélection et la restitution sont des étapes observables. | Unités typées bornées, candidates issues de lecteurs de preuve, versions Knowledge et mémoire explicite. Restitution V2 privée avec références. [V2](../../../argos/backend/attack/review/context_v2.py) · [Contrat](../../../argos/backend/consultation/context.py) | Zéro citation hors paquet accepté ou fuite de portée. Mesurer rappel et omissions par étape, ordre et coût sur corpus indépendant. |
| 7. Knowledge · **implémenté** pour le corpus local · [007](GAP_ANALYSIS.md#gap-007) | Possède corpus, versions et repères citables. Fournit des candidats à la revue. | Collections privées SQLite/FTS5, voie vectorielle SQLite et vues NumPy selon configuration. [Store](../../../argos/backend/knowledge/storage.py) · [Routeur](../../../argos/backend/knowledge/router.py) | Résoudre les versions citées après restauration, vérifier isolation et retrait, mesurer le gain par rapport à FTS5. Pilote génératif non qualifié. |
| 8. Memory · **implémenté** pour l’usage consultatif · [008](GAP_ANALYSIS.md#gap-008) | Historique d’observations admissibles par UID et mission, consulté sur demande. | Lecteur explicite, SQLite privée par UID/mission, sources de snapshot et contrat d’oubli. [Mémoire](../../../argos/backend/attack/review/memory.py) · [M3.4](../../product/M34_MEMORY_ENGINE.md) | Zéro lecture croisée. Traitement des oublis à démontrer après restauration. Gain marginal non établi. |
| 9. Skills · **reporté** · [009](GAP_ANALYSIS.md#gap-009) | Un référentiel de méthodes approuvées ne serait justifié que par une réutilisation mesurée. Le CLI continue de fournir les capacités actuelles. | Aucun contrat de stockage de skills opérationnels retenu. Témoin possible, documents de méthode versionnés. [CLI](../../../argos/cli.py) · [Roadmap](../../product/ROADMAP.md#objectif-et-prochaine-tâche) | Réouverture après besoin récurrent indépendant. Auteur, source, version et retour à la version antérieure exigés pour tout futur essai. |
| 10. Learning · **reporté** · [010](GAP_ANALYSIS.md#gap-010) | Évaluer une évolution de méthode resterait une responsabilité distincte de la maintenance Knowledge, de la mémoire et de l’entraînement. | Aucun store d’acquis ou flux de promotion retenu. La maintenance documentaire conserve son propre contrat. [Maintenance Knowledge](../../../argos/backend/knowledge/maintenance.py) · [Cible](../../architecture/AGENTIC_CORE.md) | Si rouvert, aucune promotion sans source vérifiée, diff, revue humaine et résultat indépendant. Rétractation traçable. |
| 11. Adaptateurs LLM · **partiel** · [011](GAP_ANALYSIS.md#gap-011) | L’inférence reçoit uniquement les unités autorisées. L’adaptateur distingue réponse, utilisation, erreurs et limites. | Contrats de revue, Ollama local via HTTP et modèle local identifié. Les restitutions relèvent du journal de revue. [Contrats](../../../argos/backend/attack/review/llm.py) · [Ollama](../../../argos/backend/attack/review/ollama.py) · [Sélecteur](../../../argos/backend/attack/review/ollama_v2.py) | Compteurs sourcés ou indisponibles. Zéro transmission interdite. Qualification du fournisseur distincte de celle de la mission. |
| 12. Lecture d’observabilité · **partiel** · [012](GAP_ANALYSIS.md#gap-012), [018](GAP_ANALYSIS.md#gap-018) | Fédère et expurge les faits via des adaptateurs. L’exigence d’observabilité traverse les domaines. | Contrat Core et projection paginée depuis les stores. Mesures C.2 liées aux transactions concernées. [Lecture](../../../argos/backend/core/observability/journal.py) · [Contrat](../../../argos/backend/core/observability/contracts.py) · [Mesures](../../../argos/backend/core/observability/metrics.py) | Parité C.1–C.2, événements obligatoires, confidentialité et unités. Échelle et processus natifs restent à qualifier. |
| 13. Cycle de vie · **à concevoir pour D/E** · [013](GAP_ANALYSIS.md#gap-013), [019](GAP_ANALYSIS.md#gap-019) | Inventorie, applique les protections et prépare les opérations explicites de copie. L’autorité métier reste chez les propriétaires. | Résolution privée existante, futurs inventaire, métadonnées d’autorité et manifestes sous racine locale. Format de conteneur et chiffrement à éprouver. [Racines](../../../argos/data_paths.py) · [Conception B](../../architecture/OBSERVABILITY_LIFECYCLE.md#contrats-dinventaire-et-dopération) | Zéro mutation en simulation. Fermeture, restauration isolée et répétable avec parité métier. Données utiles protégées. |
| 14. Rapports · **implémenté** pour W6 livré · [014](GAP_ANALYSIS.md#gap-014) | Présente couverture, constats, preuves et recontrôle à partir d’un snapshot. | Markdown et JSON versionnés, index et vérificateurs CLI, lectures propriétaires. [CLI W6](../../../argos/backend/attack/web/cli.py) · [Contrat W6](../../product/WEB_CLIENT_REPORT.md) | Parité groupée des trois exports sur le même snapshot, états non testés et motifs préservés. Valider sur copie en E. |
| 15. Surfaces · **partiel** · [015](GAP_ANALYSIS.md#gap-015) | Le CLI porte l’opération. L’API et le frontend consultent les sources configurées et présentent des vues filtrées. | Entrées CLI et routes FastAPI, sources d’archives explicitement autorisées. [CLI](../../../argos/cli.py) · [API](../../../argos/backend/api/main.py) · [Lecteurs](../../../argos/backend/api/routes/results.py) | Parité des champs métier partagés, zéro fuite ou écriture de mission par les voies de consultation testées. |
| 16. Configuration et installation · **partiel** · [016](GAP_ANALYSIS.md#gap-016) | La composition résout versions, racines et préconditions. Les diagnostics propres à chaque domaine restent chez lui. | `pyproject.toml`, verrous et registre, `ARGOS_DATA_HOME` et chemins explicites. [Projet](../../../pyproject.toml) · [Résolveur](../../../argos/data_paths.py) · [Contrats locaux](../../product/M351_DATA_ARCHITECTURE.md) | Reproductibilité par hôte, Python 3.12 et 3.14 selon la voie. Vérifier racine explicite et défaut, versions et aptitudes manquantes. |
| 17. Outillage de qualification · **partiel** · [017](GAP_ANALYSIS.md#gap-017) | Les scripts vérifient le corpus ou mesurent un contrat. L’évaluateur porte la vérité terrain et la notation. | Benchmarks, fixtures, manifestes privés et scripts de contrôle séparés des entrées de mission. [Vérificateur](../../../scripts/check_web_benchmarks.py) · [Corpus](../../../benchmarks/web/README.md) | Préserver les témoins au SHA documenté. Revue indépendante et portes W8 encore à obtenir selon les chemins livrés. |

### Exigences transversales

| Exigence | Responsable d’application et preuve |
| --- | --- |
| Autorisation, révocation, budgets et isolation | Runtime et adaptateur en charge de l’effet. L’évaluateur contrôle chaque chemin et ses préconditions. |
| Intégrité, atomicité, idempotence et états partiels | Transaction du domaine et vérification par son lecteur. Le dossier de restauration vérifie les relations entre magasins. |
| Données sensibles et destinations | Le producteur limite la capture. Les lecteurs, sorties de diagnostic, exports et contexte filtrent selon leur destinataire. Tester par canaris et contrôles de portée. |
| Capacité matérielle et observabilité | Le propriétaire collecte au périmètre effectif. F définit le protocole hôte, évalue coûts et inconnues et publie les limites. |
| Conservation et protection | Opérateur de l’espace privé et responsables métier valident les épingles et opérations. Les règles traversent stores, versions citées et copies. |
| Qualification | Les propriétaires fournissent les contrats et traces. Le réviseur indépendant valide le corpus, les preuves et les résultats dans leur périmètre. |

## Stockage et autorités

```mermaid
flowchart TB
    Root["ARGOS_DATA_HOME et chemins explicites"]
    Root --> Mission["SQLite Web et Recon · DB multi-missions par défaut"]
    Root --> Pentest["Store SQLite Pentest · périmètre propriétaire"]
    Root --> Review["SQLite revue V2 · journal et restitution"]
    Root --> Memory["SQLite mémoire · UID et mission"]
    Root --> Knowledge["SQLite par collection · FTS5 et données vectorielles"]
    Root --> Local["Modèles, corpus privés et sauvegardes"]
    Mission --> Projection["Lecteurs fédérés et rapports dérivés"]
    Pentest --> Projection
    Review --> Projection
    Protect["Règles et épingles d’autorité D"] -.-> Inventory["Inventaire et catalogue reconstructible"]
    Projection -.-> Inventory
    Inventory -.-> Stage["Staging E · manifeste et validation sur copie"]
    Candidate["Base par mission · candidat E sur copies"] -.-> Stage
```

| Donnée | Autorité et frontière de commit | Représentations secondaires |
| --- | --- | --- |
| Mandat, parcours et preuves | Store métier qui connaît identité et effet. C.2 rattache snapshot/révisions/tête Recon et certaines mesures HTTP/Recon à leurs transactions propriétaires. Les reçus restent vérifiés par le domaine. | Vue d’audit, export et index W6. |
| Avis, décision opérateur et restitution V2 | Journal de revue distinct de l’archive source. V2 valide restitution, événement et tête dans sa transaction et recontrôle les références. | Affichage et export consultatif. Une restitution historique absente reste déclarée indisponible. |
| Documents et fragments | Collection Knowledge et versions citées. Le plan D doit en relever les dépendances y compris lorsqu’une mission est isolée physiquement. | FTS et vues numériques liées à leur source et génération. |
| Observations de mémoire | SQLite privée avec UID/mission et référence à la source. Les conditions de portée sont contrôlées lors de la consultation. | Unités sélectionnées pour un paquet de contexte. |
| Épingles, règles et attestation de sauvegarde · cible | Opérateur de la racine et autorité métier. Manifeste privé versionné comme candidat en D. | Catalogue, inventaire et simulation reconstruisibles. |

[Chemins actuels](../../product/M351_DATA_ARCHITECTURE.md#configuration-des-composants) ·
[C.2](../../architecture/OBSERVABILITY_C2_QUALIFICATION.md#écritures-et-frontières) ·
[V2](../../product/M3510_WORKFLOW_RELIABILITY.md#restitution-v2-récupérable)

## Frontières de confiance

```mermaid
flowchart LR
    Operator["Opérateur et mandat"]
    External["Données de cible et résultats natifs"]
    LLM["Processus LLM local"]
    Consumer["Destinataire du rapport"]
    Evaluator["Évaluateur et oracles séparés"]
    subgraph Argos["Autorité Argos"]
        Control["Contrôles du runtime et de chaque adaptateur"]
        Input["Validation des observations non fiables"]
        Context["Filtrage par audience et contexte"]
        Store["Stores privés et vérificateurs propriétaires"]
    end
    Operator -->|"Configuration autorisée"| Control
    Control -->|"Effets bornés"| External
    External -->|"Observations"| Input
    Input --> Store
    Store --> Context
    Context -->|"Données nécessaires et expurgées"| LLM
    LLM -->|"Sortie consultative à valider"| Context
    Context -->|"Projection autorisée"| Consumer
    Evaluator -->|"Lecture séparée des résultats à noter"| Store
```

Un profil, un plugin éventuel, une réponse de modèle, une donnée de
cible et une archive importée ne confèrent aucun droit supplémentaire.
Les garanties de permissions de fichiers et de portée UID concernent
l’espace local pris en charge. Les essais d’isolation hôte attestent
seulement les configurations essayées. Les éléments de vérité terrain
restent dans la voie d’évaluation. [Mandat et périmètre](../../product/SCOPE.md) ·
[Contrôles HTTP](../../product/WEB_HTTP_POLICY.md) ·
[Worker isolé](../../product/WORKER_ISOLATION.md)

## Choix par composant

Les références éclairent des concepts et leurs compromis. Les bibliothèques,
services et mécanismes d’exécution des projets étudiés restent hors du
périmètre de cette consolidation. Les décisions D06-01 à D06-07 renvoient
aux arbitrages détaillés ci-dessous.

| Domaine | Concept retenu et origine | Alternative écartée du périmètre et raison | Décision |
| --- | --- | --- | --- |
| 1. Orchestration | Attribution des fins et reprise explicite, Strix et Hermes. | Harness tiers ou délégation générale. Aucun besoin établi pour la continuité actuelle et une frontière supplémentaire à qualifier. | D06-05, D06-07 |
| 2. Politique | Contrôles par frontière, ARTEX. Autorité déterministe Argos. | Autorisation confiée au modèle. Elle rendrait le mandat dépendant de l’inférence. | D06-05 |
| 3. Outils | Préconditions et diagnostics par backend, Hermes et ARTEX. | Backend universel. Il masquerait les préconditions des transports et doublerait les essais hôte. | D06-05, D06-07 |
| 4. État | Provenance, checkpoints et générations, Hermes et ARTEX. | Journal central dupliqué ou service partagé. Seconde autorité et reprise à coordonner. | D06-01, D06-03 |
| 5. Preuves | Liaisons empreinte, pièce et état de disponibilité, ARTEX et Strix. | Référence de proxy seule ou blob global obligatoire. La première laisse l’autorité hors du paquet, le second augmente copie et confidentialité. | D06-02, D06-04 |
| 6. Contexte | Étapes et budgets lisibles, Strix et Hermes. | Compaction systématique opaque. Elle complique la vérification de la perte de provenance. | D06-06 |
| 7. Knowledge | Sources locales versionnées et références, ARTEX et Hermes. | Service vectoriel obligatoire. Pas de gain établi face au témoin local et dépendance nouvelle. | D06-02, D06-06 |
| 8. Memory | Portées explicites de profils, Hermes. | Mémoire globale implicite. Risques de contamination et d’oubli ambigu. | D06-02, D06-06 |
| 9. Skills | Provenance et rollback de méthodes, Hermes. | Hub et découverte de plugins. Besoin opérateur et bénéfice indépendant à établir. | D06-06 |
| 10. Learning | Proposition rétractable et validation indépendante, ARTEX et Hermes. | Promotion automatique et entraînement. Coûts et effets distincts pour lesquels le pilote n’a pas de besoin démontré. | D06-06, D06-07 |
| 11. LLM | Contrats par fournisseur et mesures par tentative, Hermes et Strix. | Passerelle externe obligatoire et facturation estimée comme source d’autorité. Destinations et unités changeraient sans gain établi. | D06-03, D06-05 |
| 12. Observabilité | Provenance des mesures et disponibilité explicite, ARTEX et Strix. | Trace intégrale généralisée ou second journal métier. Risques de volume, de fuite et de divergence. | D06-01, D06-03 |
| 13. Cycle de vie | Staging, validation des copies et distinction entre export et reprise, ARTEX, Strix et Hermes. | Stockage objet, compression obligatoire ou nettoyage automatique des données utiles. Gain non mesuré et garde accrue. | D06-01, D06-02, D06-03 |
| 14. Rapports | Découplage résultat, preuve et artefact exporté, ARTEX et Strix. | Nouvelle autorité de preuve dans le rapport ou conversion SARIF obligatoire. Perte de sémantique possible et besoin d’interopérabilité à démontrer. | D06-04 |
| 15. Surfaces | Contrats stables entre surfaces, Hermes et Strix. | Administration multi-tenant ou wrapper public du CLI. Périmètre de confiance supplémentaire pour la première offre. | D06-04, D06-05 |
| 16. Installation | Identité des versions et préconditions par plateforme, ARTEX et Hermes. | Image unique obligatoire. Les garanties hôte et dépendances effectives exigeraient encore leurs contrôles. | D06-03, D06-05, D06-07 |
| 17. Qualification | Voies séparées pour contrôles, hôte et évaluation métier, ARTEX, Strix et Hermes. | Score externe transposé ou CI seule. Les corpus, états et résultats n’ont pas la même portée. | D06-07 |

[Origine des concepts](COMPARISON.md#concepts-réutilisables-et-alternatives) ·
[Qualification des références](COMPARISON.md#périmètres-de-qualification-par-domaine)

## Arbitrages proposés

### D06-01 — Autorité et retour

**À approuver.** Chaque store garde un propriétaire métier et un writer
autorisé pour la génération visée. En D, l’inventaire relève l’identité
de source, la racine, le schéma, la génération ou la tête, le dernier
writer attestable et la source de cette attestation. Il donne deux
verdicts distincts pour les versions examinées, compatibilité de lecture
et compatibilité d’écriture. Une information manquante ou une divergence
rend la complétude indéterminée, protège l’original et bloque une
réouverture en écriture de compatibilité inconnue. D reste en lecture
seule.

**À qualifier.** Garder la génération récente et séparer physiquement
les copies de retour. Exposer à l’ancien processus une copie vérifiée
en lecture seule sous une barrière d’ouverture effective, avec réglages
et identité opérateur éprouvés. Un mode de lecture passé à un lecteur
coopératif ou un marqueur de version ignoré par le binaire antérieur ne
bloque pas un autre chemin d’ouverture. Tester aussi les ouvertures
concurrentes et la substitution de chemins. Comparer confinement par
droits sous identité distincte et présentation en montage lecture seule
sur l’hôte pris en charge, selon la faisabilité d’exploitation. Avant
preuve de la barrière, garder le retour en écriture fermé.

Le plan E/F vérifie les quatre cas Q1, sur copies distinctes. Un ancien
writer HTTP peut rétablir un écrêtage global. Un compteur et la borne
`post_retention` ne suffisent pas à attester la complétude des refus
sans référence fiable. Un commit terminal HTTP ancien peut aussi
laisser un reçu intact sans mesure. En Recon, confronter snapshot,
révisions et tête, puis inventorier les runs sans tête. Les deux reprises
des états interrompus doivent préserver les inconnues et tout fait
commis. L’ADR 0008 reste la décision d’autorité et de lecture fédérée.
[Q1 et ses quatre cas](GAP_ANALYSIS.md#q1-autorité-et-compatibilité-des-writers) ·
[Code pré-C.2](../references/artex/OBSERVABILITY_LIFECYCLE.md#retour-aux-writers-pré-c2)

### D06-02 — Conservation et paquet

**À approuver.** L’opérateur de la racine porte l’approbation et la
garde des copies. Le domaine atteste identité et fermeture de ses
dépendances. L’inventaire protège actifs, interrompus, épingles,
benchmarks, preuves, versions citées et éléments indéterminés. Les
règles et épingles d’autorité sont sauvegardées. Les seuils d’âge
peuvent produire des suggestions. Les données persistantes utiles
restent sous décision explicite de l’opérateur.

| Objet | Contenu et garantie recherchée |
| --- | --- |
| Export de restitution | Projection expurgée, version, génération, références et omissions. Vérification de présentation contre une source désignée. |
| Paquet restaurable | Manifeste privé avec identités, versions, fichiers, tailles, empreintes, règles/épingles applicables, fermeture et exclusions. Inclure ou résoudre les stores du périmètre, preuves, têtes, journaux et versions citées. Une dépendance obligatoire absente empêche l’attestation de restauration. |
| Sauvegarde d’autorité | Copie cohérente pour le périmètre du propriétaire, y compris bases partagées et journal chaîné si requis. La reprise à partir d’une destination indépendante et la disponibilité des clés demandent une preuve dédiée. |

**À qualifier.** En E, aller de copie créée à vérifiée, puis restaurée
sur copie isolée avec versions, manifeste, date, permissions, lecteurs
propriétaires et parité W6/M4.3c/V2. Tester validation du chemin,
collision, corruption, saturation et coupures. Conserver les chaînes
partagées intactes tant qu’une extraction sûre reste à démontrer.
Évaluer la compression avec plafond d’espace décompressé, coût CPU,
temps et espace de pointe. Définir destination privée, profil de
chiffrement au repos, garde de clé et traitement des oublis selon
le scénario opérateur avant d’attester une sauvegarde. Le candidat
par défaut pour une copie qui quitte le périmètre local de confiance
est une protection chiffrée avec clé gardée séparément, à éprouver.
Une copie contenant un oubli non concilié reste hors usage de Memory.
[Q2](GAP_ANALYSIS.md#q2-paquet-archivage-et-restauration) ·
[Contrats et conservation B](../../architecture/OBSERVABILITY_LIFECYCLE.md#politique-de-conservation-à-valider)

### D06-03 — Topologie, charge et erreurs de persistance

**À approuver.** Garder la topologie SQLite actuelle comme témoin et
autorité, y compris les chemins explicites, le cloisonnement de Memory
et Knowledge et les transactions existantes. Le pilote E d’une base
canonique par mission concerne les données de mission dont la fermeture
peut être démontrée. La base pilote et son catalogue reconstructible
restent sur copies. Le stockage actuel simplifie la lecture historique.
Le pilote vise une contention moindre et une restauration sélective,
à vérifier. L’extraction des données partagées, la multiplication
des fichiers et auxiliaires SQLite, la sauvegarde coordonnée et les
protections font partie du coût. Éprouver les améliorations locales de requête, index et parcours
avant un changement de topologie. La base par famille et mission
multiplierait les frontières de reprise. Un moteur partagé de type
serveur introduirait une dépendance d’exploitation sans besoin établi.

**À mesurer.** Comparer les candidats sur les mêmes garanties, avec
parité des faits, vérifications et révisions. Mesurer contention et
attentes, première page froide/chaude, débit d’écriture, nombre de
fichiers ouverts, ressources du superviseur et des descendants,
croissance et espace de pointe de restauration. Pour Ollama,
distinguer résidence et pic VRAM. Documenter hôte, charge mixte,
marge RAM/VRAM, quota disque, fenêtres d’IO et versions. La référence
pré-C.2 est utile pour décomposer le coût historique, dont +47 % CPU
médian sur la fixture de 120 révisions avec sept répétitions. Les
deux candidats de topologie doivent fournir la même histoire. Les
objectifs provisoires de B et le volume F restent la base de
discussion. Utiliser les mesures exploratoires pour proposer les
budgets absolus et le gain minimal décisif. Les geler avant la
campagne comparative de décision. Bascule seulement si restauration, compatibilité,
confidentialité et retour sont qualifiés et si le bénéfice excède
les coûts et la variabilité convenus.
[C.2](../../architecture/OBSERVABILITY_C2_QUALIFICATION.md#mesures-avantaprès) ·
[Portes proposées](../../architecture/OBSERVABILITY_LIFECYCLE.md#portes-de-qualification-proposées) ·
[Q3](GAP_ANALYSIS.md#q3-enveloppe-matérielle)

**Limite p95.** Avec le rang empirique supérieur, 30 observations
placent le p95 au 29e rang. Sous l’hypothèse d’observations indépendantes
d’une distribution continue stationnaire, la probabilité que même
le maximum soit sous le vrai p95 est `0,95^30 ≈ 21,5 %`. Une série
de 30 est un minimum descriptif issu de B. Elle ne certifie ni une
queue stable ni une marge de non-régression. Préenregistrer pour F
le scénario, l’unité répétée, le niveau d’incertitude et la marge
nécessaire à l’arbitrage, puis dimensionner les séries en fonction
de la dispersion pilote. Publier rang, effectif, estimé et intervalle
par statistiques d’ordre si les hypothèses tiennent. En cas de séries
dépendantes, analyser par blocs indépendants documentés ou déclarer
la preuve insuffisante. Séparer froid/chaud et contention, alterner
les candidats, compter à part les erreurs et timeouts avec leur
dénominateur et préciser toute censure. Une décision reste ouverte si
l’incertitude traverse le seuil. [Protocole C.1.1](../../architecture/OBSERVABILITY_C11_PERFORMANCE.md#comparaisons-et-protocole)

**Persistance impossible.** Dans le chemin HTTP étudié, le runtime
marque sa voie défaillante, déclenche l’arrêt et rejette de nouveaux
travaux. Recon lie ses écritures obligatoires dans une transaction.
Ces comportements servent de témoins. Les règles suivantes sont
des invariants proposés pour les domaines concernés.

| Moment de la panne | Conduite proposée et preuve en E/F |
| --- | --- |
| Avant une écriture préalable obligatoire | Refuser l’admission et produire un diagnostic minimal sur le canal opérateur disponible. Le cas reste non admis tant que le store ne permet pas de vérifier l’autorité. Vérifier zéro nouvel effet. |
| Après un effet possible, avant confirmation du commit | Arrêter la voie concernée, signaler l’effet et le commit indéterminés selon ce qui est observable. Aucun succès terminal attesté, aucune tentative répétée implicitement. Réconcilier à partir du store et des vérificateurs après rétablissement. |
| Après commit, avant l’accusé ou la projection | Rechercher la décision et le reçu déjà commis par leur identité. Republier une projection idempotente si nécessaire. Tester absence de doublon et de rejeu. |
| Échec de projection ou diagnostic facultatif | Préserver les faits commis. Signaler la projection indisponible et borner le diagnostic. L’échec d’un export ne détermine pas l’état d’un effet. |

Le diagnostic opérateur sur erreur est expurgé et peut être lui-même
indisponible. Il ne remplace pas un audit durable. Aucun second
commit indépendant n’atteste des faits obligatoires. Couvrir sur
fixtures disque plein, lecture seule, erreur d’IO, contention,
arrêt en frontière de commit et deux reprises, avec zéro faux
succès et zéro perte de faits obligatoires déjà commis dans le
périmètre qualifié. Une erreur physique hors du dispositif reste
hors preuve. [Traitement HTTP](../../../argos/backend/attack/web/runtime.py) ·
[Transaction Recon](../../../argos/backend/attack/recon/store.py) ·
[Protection des écritures](../../architecture/OBSERVABILITY_LIFECYCLE.md#mesures-et-protection-des-écritures)

### D06-04 — Portée des preuves

**À approuver.** Séparer résolution de la pièce et sa portée,
état de l’effet et état de l’export. La preuve liée porte identité,
occurrence, snapshot ou génération, vérificateur, empreinte et
raison d’indisponibilité éventuelle. Les producteurs et leurs
lecteurs qualifient cette relation. W6 et les archives dérivées
rapportent l’état constaté, y compris absence, état obsolète et
contrôle partiel, tout en préservant les libellés de métier.
Les états d’un effet ne se déduisent pas d’un reçu ni d’une
empreinte seule.

**À qualifier.** Rejouer les vérificateurs sur les cas altérés,
intermissions, inversés, manquants et historiques, avec parité des
sorties réelles. Une tête ou un manifeste gardé hors base est
pertinent si l’opérateur doit détecter la substitution par une
ancienne copie intérieurement valide. Ce scénario requiert une
référence indépendante, une garde et un protocole de rotation.
Une signature ajoute une identité et une clé de confiance selon le
modèle retenu. L’arbitrage reste conditionnel à cette menace et au
coût d’exploitation, sans faire passer une empreinte pour une
preuve d’authenticité ou de complétude. [Q4](GAP_ANALYSIS.md#q4-portée-et-intégrité-des-preuves) ·
[Vérification W6](../../product/WEB_CLIENT_REPORT.md#vérifier-les-trois-exports-dun-rapport)

### D06-05 — Interfaces et dépendances

**À approuver.** Garder propriétaires les contrats d’identité,
mandat, état, preuve, filtrage de contexte et conservation. CLI
d’abord et consultation séparée. Garder par défaut Ollama local,
ses compteurs avec source et raison d’absence, et les adaptateurs
existants. Un type partagé se justifie par un invariant commun et
plusieurs usages réels. Conserver des lecteurs spécifiques si leurs
garanties divergent.

**À qualifier sur besoin établi.** L’essai d’une bibliothèque compare
au témoin local sur le même contrat avec licences et transitives,
portabilité, maintenance, coût et préconditions. Exiger disponibilité
au profil annoncé, réversibilité, conservation de l’autorité et
zéro effet ou transmission non autorisée. Vérifier les chemins
d’isolation par hôte et le refus sans repli en cas d’indisponibilité.
Une dépendance cloud, un registre généraliste et un SDK de harness
restent reportés. [Q5](GAP_ANALYSIS.md#q5-interfaces-et-dépendances)

### D06-06 — Contexte, mémoire et acquis

**À approuver.** Le contexte construit un paquet d’usage et de budget
définis. Knowledge porte le corpus et ses versions citables. Memory
garde les observations de mission admissibles, sur demande et sous
sa portée. La revue garde la restitution et sa provenance. Une
méthode promue relèverait d’une décision versionnée séparée.
Préserver versions citées, identité de source et limites, sans
fusionner les stores ni désigner la mémoire comme source d’un effet
vérifié. Skills et Learning restent reportés au-delà des portes de
la première offre. L’entraînement du modèle est un chantier distinct.

**À mesurer.** Garder archive et sélection extractive en témoins.
Utiliser ablations de récupération et mémoire à sélection constante,
puis variations de sélection et de position à paquet constant.
Geler corpus indépendant, erreurs admissibles, rappel, seuil de gain
et coût avant mesure. La reprise des lots P3/P4 exige besoin
récurrent, résultat comparatif indépendant, provenance et retrait
réversible. La revue humaine décide de toute éventuelle promotion.
[Q6](GAP_ANALYSIS.md#q6-contexte-mémoire-et-acquis) ·
[Diagnostic V2](../../product/M3510_WORKFLOW_RELIABILITY.md#diagnostic-de-sélection)

### D06-07 — Qualification et responsabilité d’acceptation

**À approuver.** Le mainteneur du lot est responsable du dossier
reproductible. L’opérateur des données atteste la garde, les copies
et l’autorisation d’exploitation. Le responsable produit accepte
la tranche sur la base d’une revue technique et d’un réviseur
indépendant pour W8. Les personnes restent à désigner avant
campagne. Conserver preuves, versions, commandes expurgées,
dénominateurs, échecs et états non mesurés.

**À qualifier.** D vérifie inventaire et confidentialité en lecture
seule. E vérifie restauration, parité et retour sur copies. F mesure
compatibilité, charge et transversalité. Préserver les 311
empreintes par emplacement, la parité C.2 sur 12 missions, W6/M4.3c,
les 133 reçus vérifiés de M3.5.9 et les 24 nouvelles restitutions V2
de M3.5.10. W8 conserve son corpus réservé, témoins corrigés et
oracles indépendants. Une divergence d’intégrité ou de mandat,
une fuite, un effet rejoué, une restauration non démontrée ou un
dépassement d’enveloppe approuvée bloque le chemin concerné. Un
résultat ignoré, incomplet ou statistiquement indéterminé conserve
ce statut. Les résultats historiques documentent leur périmètre.
[Q7](GAP_ANALYSIS.md#q7-plan-de-qualification) ·
[Protocole W8](../../product/WEB_PENTEST_PLAN.md#évaluation-et-portes-de-sortie)
