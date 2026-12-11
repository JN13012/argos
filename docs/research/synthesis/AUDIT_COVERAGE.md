# ARTEX / Norma — Registre de couverture des audits

**Version initiale :** 2026-12-04 — après validation de l'étude 01/13.  
**Statut :** registre descriptif, non prescriptif, évolutif et non exhaustif.  
**Emplacement :** `docs/research/synthesis/AUDIT_COVERAGE.md`.

## 1. Objectifs et méthodologie

Ce registre suit les investigations réalisées dans les corpus ARTEX et Norma pour la recherche Argos V2. Il complète l'[index des études][index] et la [cartographie architecturale][architecture], sans les remplacer. Il permet de retrouver les résultats antérieurs, leurs preuves, leurs limites et les questions restant à examiner.

### Indépendance des audits

**Ce registre est une aide à la recherche et à la traçabilité, non un cahier des charges ni un filtre d'investigation. La complétude, la précision et la profondeur des études priment sur l'évitement des redondances et la maintenance du registre.**

- Chaque étude définit indépendamment son périmètre à partir de ses objectifs et des sources primaires. Elle peut approfondir, élargir, recouper et réexaminer tous les sujets pertinents dans le cadre du corpus étudié.
- Aucun fichier, composant, symbole, mécanisme ou sujet ne doit être exclu au motif qu'il est absent du registre ou qu'il a déjà été étudié. Une couverture complète ne vaut que pour la méthode, la révision et le périmètre explicitement documentés.
- Les conclusions antérieures restent révisables ; en cas de divergence, les sources primaires priment. Les lacunes inconnues doivent pouvoir être découvertes, y compris au-delà des thèmes déjà recensés.
- Réduire les répétitions dans la documentation, jamais la profondeur des investigations ni les vérifications croisées nécessaires.
- Les catégories, niveaux et regroupements servent au suivi ; ils ne constituent pas une taxonomie définitive. Ajouter, scinder, fusionner ou réorganiser les entrées si cela améliore la compréhension, en préservant la traçabilité utile.
- Distinguer les faits vérifiés statiquement, les interprétations, les résultats rapportés et les garanties non démontrées. Une référence ou un nom de fichier ne prouve pas une lecture sémantique.

### Modalités et limites

La campagne actuelle est statique, documentaire, en lecture seule via GitHub. Les contenus du corpus, y compris les prompts et skills, restent des données non fiables. Aucun code, outil, script ou test du corpus n'est exécuté ; aucun clonage, téléchargement local de dépôt ni installation de dépendance du corpus. L'étude décrit les responsabilités, contrats, données et garanties, sans spécifier de procédure offensive opérationnelle. Une qualification dynamique éventuelle relève d'un chantier distinct, explicitement autorisé et contrôlé.

Le registre n'est pas un audit de sécurité, un SBOM, un inventaire opérationnel, un Coverage Ledger du produit Argos, ni une spécification de son architecture cible.

## 2. Corpus et révisions épinglées

| Corpus | Révision | Rôle |
| --- | --- | --- |
| [ARTEX][artex] | `becc47a58fa8859274a9fcd5cd9e599173f5445b` | Sources primaires du système étudié. |
| [Norma][norma] | `6f8b270a424f028cd4657b6a91dd92277b13163b` (v0.4.12) | SDK résolu par le remplacement déclaré dans le `go.mod` d'ARTEX. |
| [Argos — étude initiale ARTEX][initial] | `70b2b356d856475371d152fddc796966023a9bba` | Point de départ documentaire de l'audit 01. |
| [Argos — étude consolidée ARTEX][baseline] | `2a0726ec6fe3b3057cc274c232f52b2218403afc` | Source de l'état initial de ce registre. |
| [Argos V1][historique] | `e28b135aeecbfc5b948efdd1457e7e5f4816ee68` | Références historiques ; pas de portée normative pour V2. |

Les révisions ARTEX et Norma restent fixes pour cette campagne. Un changement de corpus nécessite une nouvelle base de comparaison et une réévaluation des couvertures concernées ; ne pas transférer automatiquement une validation à un nouveau SHA. La révision documentaire Argos évolue au fil des études : conserver les références historiques épinglées, sans modifier rétrospectivement leur provenance.

### État quantitatif initial

Les mesures suivantes sont reprises du document consolidé, [§1][a1], [§3][a3], [§4][a4] et [§14][a14]. Elles résultent des audits Browser et Codex rapportés dans ce document ; elles ne sont pas de nouveaux calculs indépendants réalisés pour ce registre.

| Indicateur | ARTEX | Norma | Portée / réserve |
| --- | ---: | ---: | --- |
| Blobs versionnés | 1 251 | 232 | 1 483/1 483 SHA de blobs contrôlés en mémoire selon Codex, dont 17 binaires ARTEX. |
| Fichiers Go hors tests | 338 | 110 | Inventaire, pas comptage des unités compilées. |
| Fichiers Go de test | 496 | 117 | Présence des fichiers, pas résultat des tests. |
| Fichiers Go avec extraction lexicale des imports | 834/834 | 227/227 | Pas de graphe AST ou de build validé. |
| Arêtes internes Go ARTEX hors tests | 50 | — | Graphe textuel de 23 répertoires ; 253 occurrences d'imports internes. |
| Migrations PostgreSQL ARTEX examinées | 19 | — | Examen statique ; pas d'application réelle. |
| Sources frontend ciblées par Browser | 201 | — | Hors tests sous `web/src/`, extensions TS, TSX, JS, MJS et CSS. |
| Sources frontend avec extraction lexicale Codex | 215 | — | TS, TSX, MJS sous tout `web/` ; périmètre différent du précédent. |
| Suites `.test.mjs` déclarées / invoquées dans le job web | 16 / 12 | — | Déclaration de CI, pas résultat d'exécution. |

Racines Git recalculées rapportées : ARTEX `64ded7a251142b5148d996f1cb2015f9665065ca` ; Norma `7e6a10a1f7ba52c1fcc8952601fdde0c7674e9a1`.

L'inventaire des blobs est complet sur les arbres épinglés selon l'étude consolidée. L'identité des arbres ou des empreintes ne démontre ni l'innocuité des sources ni la complétude de leur analyse sémantique. Les comptages qui se recouvrent ne s'additionnent pas.

### Bilan de l’étude 02

La cartographie consolidée décrit **140 responsabilités**, dont 101 pour ARTEX et 39 pour Norma, et documente 21 questions à approfondir. Les mesures comparent les lectures A/B et leur rapprochement avec les investigations historiques. Le détail des unités et des conventions figure dans [AB-01.02](../references/artex/COMPONENTS.md#ab-01-02).

| Niveau | Portée établie dans l’étude 02 |
| --- | --- |
| L1 | C pour l’inventaire des 1 638 entrées versionnées, dont 1 483 blobs et 155 sous-arbres hors racines. Le rattachement fonctionnel est suivi séparément dans la matrice COV. |
| L2 | Sur 1 483 blobs, 903 P pour les preuves structurelles de l’union normalisée et 580 NE. Les 155 objets d’arbre sont C sur leurs seules métadonnées Git. |
| L3 | Sur 1 483 blobs, 561 P pour les lectures sémantiques créditées et 922 NE. |
| L4 | Sur 648 candidats et supports, 261 P pour les lectures statiques d’assertions et 387 NE. La population comprend 636 tests nommés, trois validateurs A/B et neuf autres candidats ou supports historiques. Les 990 autres entrées Git sont NA, hors de cette population. |
| L5 | NE sur tout le périmètre. Aucune qualification dynamique nouvelle. |

Le socle initial A/B crédite 720 chemins en L2 P sur les blobs, 445 en L3 P et 122 en L4 P. Le rapprochement historique conserve les qualifications natives et la provenance des lectures. Les compteurs mesurent des chemins examinés sur une portée définie. Les extractions lexicales, preuves structurelles, lectures sémantiques et assertions de tests restent distinctes. Les lectures partielles réunies gardent leur portée partielle.

### Bilan de l’étude 03

L’étude 03 clôture le périmètre documentaire statique du SDK Norma et de son intégration dans ARTEX. Elle couvre la référence native F, les contrats de consommation de l’hôte et les différences avec les révisions C, O et P. Les lectures restent bornées aux révisions, fichiers, symboles et assertions explicitement cités.

| Niveau | Portée établie dans l’étude 03 |
| --- | --- |
| L1 | P pour l’inventaire des sources et révisions utiles au périmètre déclaré ; aucune exhaustivité globale du corpus n’est revendiquée. |
| L2 | P pour les interfaces, structures, dépendances et variantes examinées ; aucun build ou graphe résolu n’est ajouté. |
| L3 | P pour les comportements, responsabilités, limites et frontières de confiance étudiés ; les réserves sur les chaînes de délégation et les voies d’archives hôtes restent explicites. |
| L4 | P pour les assertions de tests effectivement lues ; les réserves sur la fixture HTTP 503 en C/F/P et la parité conditionnelle des consignes avec une source tierce restent explicites. |
| L5 | NE. Aucun test, benchmark ou qualification dynamique du corpus n’a été exécuté. |

Le diagramme de reconstruction est contrôlé par lecture du flux et des branches. Son rendu Mermaid reste NE. Le support d’archive en mémoire reste sans oracle autonome.

## 3. Niveaux de couverture

| Niveau | Objet mesuré | Critère de complétude sur le périmètre déclaré |
| --- | --- | --- |
| L1 | Inventaire | Ensemble de chemins ou objets identifié, dénominateur explicite, exclusions documentées. |
| L2 | Extraction structurelle | Structures, interfaces, signatures, dépendances ou autres éléments définis par le protocole, extraits et vérifiés sur le périmètre annoncé. Préciser si l'extraction est lexicale, syntaxique ou issue d'une résolution de build. |
| L3 | Lecture sémantique | Comportements, responsabilités, conditions, données, erreurs et invariants pertinents examinés dans les sources, avec limites explicites. |
| L4 | Analyse statique des tests | Cas, assertions, fixtures, conditions et limites des tests effectivement lus ; distinguer présence, sélection par la CI et couverture des garanties. |
| L5 | Qualification dynamique | Protocole, environnement, critères, exécutions, résultats et exclusions documentés. Aucune exécution dans cette campagne statique. |

Ces dimensions sont indépendantes : L4 n'implique pas L3, L2 lexical n'implique pas L2 syntaxique ou build, et une lecture de tests ne vaut pas réussite des tests. Un niveau élevé ne vaut pas certification du composant.

| Code | Signification |
| --- | --- |
| C | Complet sur un périmètre explicitement borné et justifié. |
| P | Partiel : des éléments ont été examinés, mais la couverture complète n'est pas établie. |
| NE | Non évalué ou niveau non établi par les preuves disponibles dans ce registre. Ne signifie pas nécessairement qu'aucune lecture n'a eu lieu. |
| NA | Non applicable, avec justification. |

Les codes qualifient la couverture des investigations, pas la qualité du logiciel. Pour une qualification exécutée, le résultat (réussi, échoué, inconclusif, non exécuté) doit être consigné séparément. Un test échoué peut avoir été étudié complètement ; une garantie reste non validée s'il échoue.

Ne pas calculer de pourcentage de couverture sémantique sans définir et vérifier le dénominateur et les unités d'analyse. Le nombre de documents clôturés mesure l'avancement documentaire, non la couverture du code.

## 4. Avancement des 13 études

Ordre de travail retenu pour la campagne, ajustable selon les découvertes. Les documents déjà présents mais non clôturés peuvent contenir des recherches historiques pertinentes ; leur statut ne signifie pas qu'ils sont vierges ou incorrects.

| Nº | Document | Statut | Objet principal |
| ---: | --- | --- | --- |
| 01 | [ARCHITECTURE.md][architecture] | Clôturé — `2a0726e` | Architecture générale, corpus, dépendances et autorités. |
| 02 | [COMPONENTS.md][components] | Clôturé sur le plan documentaire — étude statique ([publication][publication-components]) | Inventaire transversal, responsabilités, contrats et maturité. |
| 03 | [NORMA_SDK.md][sdk], [NORMA_SDK_INTEGRATION.md][sdk-integration] et [NORMA_SDK_DIFF.md][sdk-diff] | Clôturé sur le plan documentaire — étude statique | SDK natif, intégration ARTEX, différences de révisions et limites de preuve. |
| 04 | [AGENT_ARCHITECTURE.md][agents] | À auditer | Responsabilités agentiques, interfaces et cycle de vie. |
| 05 | [DOUBLE_GRAPH.md][graph] | À auditer | Modèle relationnel, intégrité des relations et couverture. |
| 06 | [TOOLS.md][tools] | À auditer | Interfaces, métadonnées, formats, provenance et intégrations. |
| 07 | [KNOWLEDGE_AND_SKILLS.md][knowledge] | À auditer | Référentiels, consultation, formats et ressources documentaires. |
| 08 | [MEMORY_AND_LESSONS.md][memory] | À auditer | Contexte, mémoire, persistance, compaction et enseignements. |
| 09 | [EXECUTION_AND_TRUST.md][trust] | À auditer | Autorisation, isolation, confidentialité et frontières de confiance. |
| 10 | [OBSERVABILITY_LIFECYCLE.md][obs] | À auditer | Activité, preuves, archives, cohérence et rétention. |
| 11 | [BENCHMARKS.md][bench] | À auditer | Tests, assertions, protocoles et limites des résultats. |
| 12 | [RECOMMENDATIONS.md][reco] | À consolider après les études | Enseignements pour Argos V2, décisions proposées et limites. |
| 13 | [README.md][index] | À consolider en dernier | Index, cohérence et traçabilité du corpus. |

**Avancement : 3/13 documents clôturés.** La [copie historique COMPONENTS_V0.md][components-v0] et la [synthèse V2 antérieure][components-pre02] restent accessibles à leur révision Git. [README_V0.md][index-v0] et [RECOMMENDATIONS_V0.md][reco-v0] restent dans le dépôt jusqu’à la clôture de leurs études respectives. Ces documents de provenance sont hors du décompte des 13 études.

L'audit 01 inclut les deux audits indépendants Browser, les audits croisés, leur consolidation et les vérifications Codex. Les registres ARCH, CMP, IND et CODEX demeurent dans [ARCHITECTURE.md — annexe B][aB] ; ne pas les recopier ici. La clôture ne signifie pas qualification opérationnelle. La clôture de l’étude 02 couvre sa cartographie statique et son rapprochement historique. La clôture de l’étude 03 couvre son périmètre statique sans qualifier l’exécution. L’exécution et la sécurité des composants ne sont pas certifiées.

## 5. Matrice cumulative de couverture

### 5.1. Lecture de la matrice

Les qualifications et preuves initiales proviennent de l’étude 01. Les renvois de l’étude 02 complètent ces preuves sans requalifier les niveaux thématiques. Les chemins ci-dessous sont relatifs à la racine du corpus indiqué (A = ARTEX, N = Norma). Ce sont des groupes de repérage, pas une liste exhaustive de sources à lire. Un fichier peut concerner plusieurs responsabilités ; les groupes se recouvrent et leurs nombres ne doivent pas être sommés.

L1 = C pour l'inventaire global des arbres épinglés. Dans les lignes thématiques, L1 = P indique que l'association exhaustive des fichiers à la responsabilité n'est pas encore établie. L2 = P indique une cartographie ou une extraction structurelle partielle sur le thème, même si certaines opérations lexicales sont globalement complètes. L3 = P signifie que le document consolidé établit des constats sémantiques ciblés ; aucune exhaustivité fichier/ligne n'est revendiquée. L4 = NE lorsque la couverture des assertions du thème n'est pas individualisée dans les éléments disponibles ; les tests peuvent néanmoins avoir été inventoriés ou partiellement lus. L5 = NE partout dans cette campagne.

### 5.2. État initial et renvois par responsabilité

| ID | Composant / responsabilité et chemins de repérage | L1 | L2 | L3 | L4 | L5 | Preuve initiale | Étude(s) de référence pour approfondissement | Renvois de l’étude 02 |
| --- | --- | :---: | :---: | :---: | :---: | :---: | --- | --- | --- |
| COV-001 | Arbres Git et blobs A/N | C | NE | NE | NE | NE | [§1][a1], [§3][a3], [§14][a14] : inventaires et SHA rapportés. | COMPONENTS, README | [AB-01.02](../references/artex/COMPONENTS.md#ab-01-02) — inventaire et types d’objets. |
| COV-002 | Imports Go A/N, cartographie des répertoires | C | P | NE | NE | NE | [§4][a4], [§14][a14] : extraction lexicale complète des 834 + 227 Go ; pas de build résolu. | COMPONENTS, NORMA_SDK | [AB-01.02](../references/artex/COMPONENTS.md#ab-01-02) et [AB-01.03](../references/artex/COMPONENTS.md#ab-01-03) — périmètre des imports directs et limites de résolution. |
| COV-003 | Assemblage et configuration : A `cmd/`, `config/`, `server/` | P | P | P | NE | NE | [§7.1][a7], [§11][a11] : responsabilités, démarrage et configuration. | COMPONENTS, AGENT_ARCHITECTURE | [AB-02](../references/artex/COMPONENTS.md#ab-02) et [AB-03.02](../references/artex/COMPONENTS.md#ab-03-02) — assemblage, runtime et admission. |
| COV-004 | SDK et frontière hôte : N packages SDK, exemples ; A `agent/`, `server/` | P | P | P | NE | NE | [§6][a6] : onze imports directs, répartition des responsabilités, activation conditionnelle. | NORMA_SDK, COMPONENTS | [AB-06](../references/artex/COMPONENTS.md#ab-06) et [AB-09](../references/artex/COMPONENTS.md#ab-09) — rôles de l’hôte et primitives du SDK. |
| COV-005 | Sessions, services agentiques et modèles : A `agent/`, `server/`, `llmpool/`, `sidequestion/` ; N `agentcore/`, `harness/`, `llm/` | P | P | P | NE | NE | [§6][a6], [§7][a7], [§10][a10] : séparation des responsabilités et interfaces. | AGENT_ARCHITECTURE, NORMA_SDK | [AB-03](../references/artex/COMPONENTS.md#ab-03), [AB-06](../references/artex/COMPONENTS.md#ab-06) et [AB-09](../references/artex/COMPONENTS.md#ab-09) — cycle des engagements, services opérateur, sessions et fournisseurs. |
| COV-006 | État métier et couverture : A `db/`, `server/`, `agent/`, `enrich/` | P | P | P | NE | NE | [§8][a8] : autorités, tables représentatives et 19 migrations examinées. | DOUBLE_GRAPH | [AB-04](../references/artex/COMPONENTS.md#ab-04), [AX-LEDGER](../references/artex/COMPONENTS.md#ax-ledger) et [AX-TASK-OUTCOME](../references/artex/COMPONENTS.md#ax-task-outcome) — populations, provenance, mesure et politique d’accès. |
| COV-007 | Interfaces d'outils, ressources et MCP : A `agent/`, `server/`, `mcphttp/`, manifestes ; N `tool/`, `mcp/` | P | P | P | NE | NE | [§5][a5], [§6][a6], [§10][a10] : contrats génériques et intégrations identifiés. | TOOLS, NORMA_SDK | [AB-06.02](../references/artex/COMPONENTS.md#ab-06-02) et [AB-09](../references/artex/COMPONENTS.md#ab-09) — interfaces hôtes, catalogue et primitives du SDK. |
| COV-008 | Connaissances et skills : A `knowledge/`, `skills/`, fichiers associés dans `agent/`, `server/`, `db/`, `scripts/` ; N `skill/` | P | P | P | NE | NE | [§9][a9] : référentiels, mécanismes de consultation et provenance. | KNOWLEDGE_AND_SKILLS | [AX-KNOW](../references/artex/COMPONENTS.md#ax-know), [AX-LESSONS](../references/artex/COMPONENTS.md#ax-lessons) et [AB-09](../references/artex/COMPONENTS.md#ab-09) — référentiels, enseignements et primitives de consultation. |
| COV-009 | Contexte, mémoire, transcripts et enseignements : A `agent/`, `db/`, `server/` ; N `memory/`, `transcript/`, `compaction/`, `noa/`, `noaadapter/` | P | P | P | NE | NE | [§6][a6], [§8][a8], [§9][a9] : mécanismes distincts, stockage et limites. | MEMORY_AND_LESSONS, NORMA_SDK | [AX-CONTEXT](../references/artex/COMPONENTS.md#ax-context), [AB-09](../references/artex/COMPONENTS.md#ab-09), [AB-10](../references/artex/COMPONENTS.md#ab-10) et [AX-LESSONS](../references/artex/COMPONENTS.md#ax-lessons) — contexte, mémoire, transcripts et reprise. |
| COV-010 | Autorisation et frontières de confiance : A `guard/`, `intercept/`, `egress/`, `egress-guard/`, `hardening/`, `server/`, `agent/` ; N `permission/`, `hook/`, `harness/` | P | P | P | NE | NE | [§12][a12] : contrôles observés et garanties conditionnelles. | EXECUTION_AND_TRUST | [AB-07.01](../references/artex/COMPONENTS.md#ab-07-01), [AB-02.02](../references/artex/COMPONENTS.md#ab-02-02), [AB-07.03](../references/artex/COMPONENTS.md#ab-07-03) et [NX-PERM](../references/artex/COMPONENTS.md#nx-perm) — contrôles applicatifs et réseau, activation, permissions SDK et préconditions de plateforme. |
| COV-011 | Trafic, données en ligne et fichiers : A `traffic/` (dont `hookvm/`, `rewrite/`), `db/`, `server/` | P | P | P | NE | NE | [§8][a8] : SQLite, index, contenus et blobs distincts. | OBSERVABILITY_LIFECYCLE, EXECUTION_AND_TRUST | [AB-07.03](../references/artex/COMPONENTS.md#ab-07-03) et [AX-FTS](../references/artex/COMPONENTS.md#ax-fts) — capture, stockage et indexation. |
| COV-012 | Evidence, constats et rapports : A `evidence/`, `report/`, `db/`, `server/` | P | P | P | NE | NE | [§8][a8] : autorités et références de preuve. | OBSERVABILITY_LIFECYCLE | [AB-05.02](../references/artex/COMPONENTS.md#ab-05-02) — liaisons de preuve, vérification, recontrôle et rapport. |
| COV-013 | Journaux, activité et télémétrie : A `llmrec/`, `db/`, `server/` | P | P | P | NE | NE | [§8][a8], [§9][a9] : distinction activité, métriques, captures et journaux. | OBSERVABILITY_LIFECYCLE | [AB-06.04](../references/artex/COMPONENTS.md#ab-06-04) — journaux, télémétrie et traces. |
| COV-014 | Archives, sauvegarde et restauration : A `archivestore/`, `cmd/artex-archive-check/`, `server/`, `db/`, scripts associés | P | P | P | NE | NE | [§8.4][a84], [§11][a11] : autorités, intégrité et limites de qualification. | OBSERVABILITY_LIFECYCLE | [AB-04.01](../references/artex/COMPONENTS.md#ab-04-01) — archives, sauvegarde et restauration. |
| COV-015 | Interfaces opérateur et intégrations : A `web/`, `extension/`, `chatbridge/`, `notify/`, `server/` | P | P | P | NE | NE | [§3][a3], [§10][a10], [§12][a12] : composants UI, échanges et frontières. | COMPONENTS, EXECUTION_AND_TRUST | [AB-07.02](../references/artex/COMPONENTS.md#ab-07-02) et [AB-08](../references/artex/COMPONENTS.md#ab-08) — projections opérateur, notifications et intégrations. |
| COV-016 | Déploiement, distribution et dépendances : A/N manifestes, lockfiles, scripts, Compose, workflows, licences et notices | P | P | P | NE | NE | [§5][a5], [§11][a11], [§14][a14] : versions, licences structurantes et variantes. | COMPONENTS, TOOLS, BENCHMARKS | [AB-02.02](../references/artex/COMPONENTS.md#ab-02-02) et [AB-11](../references/artex/COMPONENTS.md#ab-11) — conditions de build et distribution. |
| COV-017 | Tests et qualification : A/N fichiers de test, fixtures, CI et protocoles | C | P | NE | P | NE | [§14][a14] : inventaire des tests Go et suites web ; lectures ciblées d'assertions, sans registre exhaustif. L1 C limité aux fichiers Go et suites `.test.mjs` recensés. | BENCHMARKS et toutes les études concernées | [AB-02.03](../references/artex/COMPONENTS.md#ab-02-03) et [AB-11](../references/artex/COMPONENTS.md#ab-11) — validateurs, fixtures et évaluations. |
| COV-018 | Documentation, ressources, binaires et autres blobs non associés aux lignes précédentes : A/N | P | NE | NE | NE | NE | [§1][a1], [§3.2][a3] : inventaire global ; rattachement fonctionnel à compléter. | COMPONENTS, README | [AB-02.03](../references/artex/COMPONENTS.md#ab-02-03) et [AB-11](../references/artex/COMPONENTS.md#ab-11) — ressources auxiliaires et maturité des artefacts. |

La colonne « Étude(s) de référence » indique des pistes de rattachement documentaire, sans exclusivité ni obligation de report. Aucun thème pertinent ne doit être laissé de côté au motif qu’il est associé à une autre étude. Les preuves peuvent être affinées jusqu'aux fichiers, lignes, symboles et assertions réellement étudiés. Les sources primaires référencées dans les sections épinglées restent accessibles ; les futures analyses ajouteront leurs preuves directes lorsque nécessaire.

## 6. Lacunes, vérifications restantes et maintenance

### 6.1. Lacunes initiales ouvertes

| ID | Lacune ou limite | Traitement prévu |
| --- | --- | --- |
| GAP-001 | Pas de registre exhaustif des lectures sémantiques par fichier, symbole et ligne. | Préciser les périmètres et références au fil des audits ; ne pas déduire une lecture complète d'une récupération de blob. [AB-01.02](../references/artex/COMPONENTS.md#ab-01-02) précise l’inventaire, les lectures et leurs limites d’exhaustivité. |
| GAP-002 | Cartographie lexicale des imports, sans résolution AST/build par plateforme et build tags. | Conserver la limite ; approfondir statiquement les éléments nécessaires à chaque étude. [AB-01.03](../references/artex/COMPONENTS.md#ab-01-03) borne la lecture aux imports directs de production étudiés. La résolution du build reste non évaluée. |
| GAP-003 | Inventaire fonctionnel et contrats détaillés non exhaustifs. | COMPONENTS puis études spécialisées ; examiner aussi les responsabilités non répertoriées. [L’index des responsabilités](../references/artex/COMPONENTS.md#index-responsabilites) donne accès à la taxonomie publiée et aux contrats délimités. |
| GAP-004 | Activation effective des primitives SDK et garanties des intégrations non toutes établies. | NORMA_SDK et études concernées ; distinguer présence, assemblage, configuration et activation. L’assemblage hôte et SDK est décrit en [AB-01.03](../references/artex/COMPONENTS.md#ab-01-03). Les conditions d’activation restent propres aux mécanismes. |
| GAP-005 | Assertions de tests non analysées exhaustivement, couverture des garanties inconnue. | Lire les tests pertinents dans chaque étude, puis consolider dans BENCHMARKS. [AB-01.02](../references/artex/COMPONENTS.md#ab-01-02) et [AB-11](../references/artex/COMPONENTS.md#ab-11) précisent les lectures statiques et la portée des oracles. |
| GAP-006 | Cohérence inter-stores, durabilité, rétention et restauration non qualifiées dynamiquement. | Étude statique OBSERVABILITY_LIFECYCLE ; conserver les limites opérationnelles. [AB-04.01](../references/artex/COMPONENTS.md#ab-04-01) et [AB-07.03](../references/artex/COMPONENTS.md#ab-07-03) situent les autorités et les limites de cohérence causale. La qualification reste ouverte. |
| GAP-007 | Exhaustivité des surfaces, contrôles et flux non démontrée ; absence de backdoor, d'injection ou de fuite non établie. | EXECUTION_AND_TRUST et, si nécessaire, audits de sécurité distincts. Ne pas convertir la cartographie en certification. [AB-07.01](../references/artex/COMPONENTS.md#ab-07-01) et [AB-07.03](../references/artex/COMPONENTS.md#ab-07-03) distinguent autorité, contrôles et préconditions. Les garanties restent à qualifier. |
| GAP-008 | Dépendances et licences transitives non intégralement qualifiées ; aucun SBOM certifié ni contrôle des artefacts distribués. | Études concernées ; conserver la provenance et les réserves. [AB-02.02](../references/artex/COMPONENTS.md#ab-02-02) et [AB-11](../references/artex/COMPONENTS.md#ab-11) précisent les conditions de distribution et la portée de l’examen. |
| GAP-009 | Diagrammes Mermaid de l'étude 01 contrôlés textuellement, sans rendu certifié. | Conserver la limite ; validation de rendu ultérieure si nécessaire. La syntaxe des six diagrammes de [l’étude 02][components] a été contrôlée avec Mermaid 11.15.0. |
| GAP-010 | Aucune qualification dynamique réalisée dans cette campagne. | L5 reste NE ; les résultats historiques rapportés gardent leur provenance. Tout chantier dynamique distinct nécessite un périmètre et des critères propres. |

Les [questions Q-01 à Q-21](../references/artex/COMPONENTS.md#questions-specialisees) de l’étude 02 indiquent les destinations spécialisées et la portée des approfondissements.

Cette liste est ouverte. Une lacune non identifiée n'est pas une garantie satisfaite. Une étude peut révéler de nouvelles lacunes ou rouvrir des constats déjà clôturés.

### 6.2. Mise à jour après chaque étude validée

Après validation d'une étude, actualiser les informations utiles : statut du document, couverture réellement établie, preuves, limites et nouvelles lacunes. Ajouter ou réorganiser les lignes selon les découvertes, sans obligation de remplir toutes les cases ni de relire des sources uniquement pour alimenter le registre.

Conserver les détails dans les études spécialisées et privilégier les renvois précis vers leurs révisions et preuves. Les identifiants COV/GAP facilitent le suivi ; lorsqu'une entrée est remplacée, conserver un lien historique si nécessaire. Toute affirmation de couverture peut être corrigée, y compris à la baisse.

Vérifier la cohérence des statuts, références et dénominateurs modifiés. Le registre peut être actualisé avec le document validé ou dans un commit documentaire distinct. Git conserve l'historique des mises à jour ; un journal manuel supplémentaire n'est pas nécessaire.

La tenue du registre ne constitue pas un critère bloquant de recherche. La clôture d'une étude ne nécessite pas que tous les niveaux soient complets. La qualification de l'étude et ses limites restent évaluées dans son propre document.

[Retour à l'index ARTEX][index] · [Questions de conception Argos V2](QUESTIONS_DE_CONCEPTION.md)

[architecture]: ../references/artex/ARCHITECTURE.md
[components]: ../references/artex/COMPONENTS.md
[publication-components]: https://github.com/JN13012/argos/blob/6a4d6c3d94b5847ce9f54f5bb558dddd2c4de9a1/docs/research/references/artex/COMPONENTS.md
[components-v0]: https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/COMPONENTS_V0.md
[components-pre02]: https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/COMPONENTS.md
[index-v0]: ../references/artex/README_V0.md
[reco-v0]: ../references/artex/RECOMMENDATIONS_V0.md
[sdk]: ../references/artex/NORMA_SDK.md
[sdk-integration]: ../references/artex/NORMA_SDK_INTEGRATION.md
[sdk-diff]: ../references/artex/NORMA_SDK_DIFF.md
[agents]: ../references/artex/AGENT_ARCHITECTURE.md
[graph]: ../references/artex/DOUBLE_GRAPH.md
[tools]: ../references/artex/TOOLS.md
[knowledge]: ../references/artex/KNOWLEDGE_AND_SKILLS.md
[memory]: ../references/artex/MEMORY_AND_LESSONS.md
[trust]: ../references/artex/EXECUTION_AND_TRUST.md
[obs]: ../references/artex/OBSERVABILITY_LIFECYCLE.md
[bench]: ../references/artex/BENCHMARKS.md
[reco]: ../references/artex/RECOMMENDATIONS.md
[index]: ../references/artex/README.md
[artex]: https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b
[norma]: https://github.com/BaaRai/Norma/tree/6f8b270a424f028cd4657b6a91dd92277b13163b
[initial]: https://github.com/JN13012/argos/blob/70b2b356d856475371d152fddc796966023a9bba/docs/research/references/artex/ARCHITECTURE.md
[baseline]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md
[historique]: https://github.com/JN13012/argos/tree/e28b135aeecbfc5b948efdd1457e7e5f4816ee68
[a1]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L7-L30
[a3]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L75-L204
[a4]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L205-L298
[a5]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L299-L388
[a6]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L389-L428
[a7]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L429-L503
[a8]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L504-L683
[a84]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L615-L647
[a9]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L684-L707
[a10]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L708-L764
[a11]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L765-L864
[a12]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L865-L942
[a14]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L970-L1013
[aB]: https://github.com/JN13012/argos/blob/2a0726ec6fe3b3057cc274c232f52b2218403afc/docs/research/references/artex/ARCHITECTURE.md#L1024-L1182
