# ARTEX — Revue comparative avant M4.3d.0-D

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les comparaisons et mesures attribuées à Argos, les jalons historiques et les
décisions proposées concernent V1.
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/artex/OBSERVABILITY_LIFECYCLE.md).

**Recommandation soumise à validation.** Conserver les transactions
propriétaires et la lecture fédérée de l’ADR 0008. En D, inventorier la
compatibilité des writers, distinguer les états vérifiables des états
indéterminés et protéger les données en conséquence. En E, éprouver la
restauration et la reprise sur copies avant toute bascule. En F, qualifier
le coût des écritures Recon et la couverture des mesures natives.

## Références et méthode

- **ARTEX** · dépôt `BaaRai/ARTEX`, état de `HEAD` relevé le 29 novembre 2026
  et lu depuis l’archive du commit
  [`becc47a58fa8859274a9fcd5cd9e599173f5445b`](https://github.com/BaaRai/ARTEX/commit/becc47a58fa8859274a9fcd5cd9e599173f5445b).
  Le fichier [LICENSE](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/LICENSE)
  contient la GNU Affero General Public License version 3 (AGPL-3.0).
  Sa section 13 prévoit une offre d’accès au code source correspondant
  pour les utilisateurs qui interagissent à distance avec une version
  modifiée, dans les conditions de la licence.
  L’étude décrit des concepts pour une conception indépendante dans Argos.
  Elle ne reprend aucun code et n’ajoute aucune dépendance à ARTEX.
- **Argos** · branche `feat/m4-recon-coverage`, commit
  `d3503bca05db6d93e2fa2ad3a339af907df0f8b0`. Le comparatif des writers
  prend pour base pré-C.2 `e0c9b99a2989ef1fbfae9bd8b2fc57f004c1c604`.
  C.2 est validé fonctionnellement selon le cadrage de la revue. La
  [roadmap au commit étudié](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/ROADMAP.md#objectif-et-prochaine-tâche)
  conserve la formulation « soumise à validation ». Les mesures et limites
  sont celles du [bilan C.2](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_C2_QUALIFICATION.md).
- **Niveaux de preuve.** Une annonce provient d’une documentation du projet.
  Une implémentation est étayée par un chemin de code lu. Des tests présents
  décrivent des assertions prévues. Une qualification rapportée identifie
  l’environnement, la méthode, le résultat et les limites documentés par
  le projet. La revue n’a reproduit aucune qualification et n’attribue
  aucun résultat de CI au SHA ARTEX. Les résultats d’Argos cités restent
  ceux de leurs campagnes d’origine.
- **Périmètre.** Lecture statique de sources et de documents publics, et
  inspection Git locale d’Argos. Aucun lancement d’ARTEX, aucune exécution
  de tests réseau, de benchmark ou de scan, aucun accès à une cible et
  aucune donnée de mission privée consultée.

## Niveau de preuve du corpus ARTEX

| Niveau | Ce que la revue retient |
| --- | --- |
| Annoncé | Le README présente une plateforme auto-hébergée et des constats reliés au trafic. La documentation d’exploitation annonce le stockage froid local ou S3, la restauration et la télémétrie de taille indépendante des corps LLM. |
| Implémenté | Les chemins inspectés lient les preuves aux constats, versionnent les rapports, projettent des métriques LLM distinctes de la capture et réconcilient les opérations d’archive. Les sections ci-dessous indiquent les fichiers et les limites de chaque mécanisme. |
| Qualification rapportée | L’amont décrit une fixture de composition LLM et des essais d’interruption avec PostgreSQL isolé et serveur S3 simulé. Les suites et cas de test lus étayent leur périmètre. Le bénéfice réel du cache LLM, les garanties après coupure matérielle, une restauration complète de l’installation et la compatibilité cloud réelle restent non établis dans ce corpus. |

[Présentation au SHA](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/README.md) ·
[Rapport de fixture LLM](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/context-telemetry.md#phase-a-baseline-report--recommendation-on-phases-b-and-c) ·
[Limites des essais d’archive](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/task-archive-storage.md#interruption-recovery)

## Comparaison par composant

> Les passages qui comparent les projets à Argos décrivent V1.

Les coûts sont des ordres de grandeur pour Argos, qualification comprise.
**Faible** correspond à une modification locale ou documentaire. **Moyen**
implique plusieurs contrats, lecteurs ou fixtures. **Élevé** implique une
migration, de nouvelles frontières de durabilité ou une exploitation
supplémentaire. Les priorités sont proposées dans le périmètre du
[lot Observability & Data Lifecycle](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#séquencement-et-validation-humaine).

### Organisation et séparation des responsabilités

- **ARTEX.** Le binaire Go assemble API et orchestration dans `server`,
  gouvernance des tâches dans `agent`, persistance PostgreSQL dans `db`,
  trafic et preuves dans des packages distincts, et stockage froid
  optionnel dans `archivestore`. L’UI Next.js peut être intégrée au binaire.
  Le découpage rend les frontières de fichiers et d’entrées lisibles.
  L’archive traverse toutefois le serveur, le schéma de plusieurs domaines
  et les fichiers, avec coordination à la restauration.
  [Carte des packages](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/ARCHITECTURE.md#2-package-map) ·
  [Orchestration des archives](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archives.go) ·
  [Écriture des archives](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_archives_restore.go).
- **Argos.** Monolithe modulaire Python, CLI et stores SQLite propriétaires.
  Le contrat et la pagination de l’audit sont dans Core, les projections
  dans les domaines. La parité sur archives est documentée pour C.1/C.2.
  Les dépendances entre domaines et chemins historiques restent à inventorier.
  **D, haute, faible à moyen.** Déclarer par source son propriétaire, son
  lecteur de référence, sa frontière de commit et son vérificateur. Garder
  la comparaison de topologies de stockage pour E.
  [Monolithe modulaire](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0001-modular-monolith.md) ·
  [Contrat](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/core/observability/contracts.py) ·
  [Lecteur fédéré](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/core/observability/journal.py).

### Observabilité et journalisation

- **ARTEX.** Le sink conserve stderr, un anneau de 3 000 lignes, des
  abonnements temps réel et une file asynchrone de 2 000 entrées vers
  PostgreSQL. Les clients lents et la file pleine peuvent perdre des lignes.
  La séquence en mémoire et l’identifiant SQL servent des lectures
  différentes. Une file bornée protège le chemin appelant, avec une
  visibilité limitée sur les omissions. L’outbox des activités traite
  certains échecs d’écriture, mais écarte les entrées illisibles ou qui
  épuisent leurs tentatives.
  [Sink](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/logsink.go#L47-L174) ·
  [Lecteur SQL](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/logs.go) ·
  [Outbox](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/activity_outbox.go).
- **Argos.** C.2 lie les mesures de supervision couvertes à la transaction
  terminale et qualifie les pannes d’écriture sur fixtures. La conception
  limite TRACE et DEBUG et réserve la persistance obligatoire à l’audit et
  à sa filiation. Les premières pages, la mémoire et la mesure des enfants
  natifs restent ouvertes. **F, haute, moyen.** Tester la perte comptabilisée
  sous saturation pour le diagnostic facultatif et vérifier séparément la
  complétude des faits obligatoires. Réserver une publication asynchrone
  aux projections reconstructibles ou adossées à un marqueur propriétaire.
  [Mesures Core](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/core/observability/metrics.py) ·
  [Audit, Trace, Metrics et Debug](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#audit-trace-metrics-et-debug) ·
  [Mesures C.1.1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_C11_PERFORMANCE.md).

### Persistance et intégrité des preuves

- **ARTEX.** Les preuves HTTP liées aux constats sont matérialisées en
  snapshots et en corps adressés par SHA-256. Les fichiers sont écrits et
  vérifiés avant le commit des références SQL. Un verrou global coordonne
  l’installation et la collecte des blobs. Les preuves restent lisibles
  après nettoyage du trafic courant. La fenêtre fichier–SQL peut laisser
  des orphelins, les opérations longues peuvent accroître la contention,
  et une empreinte vérifiée contre une référence locale n’atteste pas
  à elle seule l’authenticité de l’ensemble.
  [Store de preuves](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store.go) ·
  [Liaisons SQL](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go) ·
  [Contrat des preuves](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/vulnerability-traffic-evidence.md#storage-and-migration).
- **Argos.** Les reçus HTTP et révisions Recon portent des empreintes
  vérifiées par leurs lecteurs. C.2 lie révision, tête et snapshot Recon
  en SQL et rattache la mesure HTTP au reçu et à la mission. Une copie
  ancienne mais cohérente peut satisfaire les contrôles internes.
  **D, haute, moyen.** Décrire les groupes de dépendances et les références
  d’autorité. **E/F, moyenne, moyen.** Vérifier la fermeture du paquet et
  éprouver un ancrage hors base lorsque le modèle de menace inclut un
  retour silencieux à une ancienne copie. La déduplication de fichiers
  adressés par contenu demande une justification par les volumes en F.
  [Empreinte des reçus](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/web/receipts.py) ·
  [Store Recon](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/recon/store.py#L236) ·
  [Vérificateur des mesures HTTP](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/web/store.py#L736).

### Traçabilité des résultats

- **ARTEX.** Le graphe d’actifs et le graphe d’exploration sont reliés.
  La preuve peut être liée à un constat avec un rôle et un ordre.
  La version de preuve lue voyage jusqu’à l’écriture du rapport, qui
  rejette une version devenue obsolète. Le chemin historique sans version
  garde une portée de preuve limitée. Plusieurs identités de constat et
  d’exploration coexistent, ce qui exige des contrats explicites entre
  producteurs, lecteurs et exports.
  [Graphes](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/ARCHITECTURE.md#1-the-two-graphs) ·
  [Versions et rôles](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/vulnerability-traffic-evidence.md#agent-numbering-and-report-versions) ·
  [Contrôle de version à l’écriture](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L703-L723).
- **Argos.** M4.3c relie plan, carte et reçus. L’export de trois vues du
  rapport peut être contrôlé contre un même snapshot. Les références d’un
  paquet devront traverser bases et chemins explicites tout en gardant la
  distinction entre référence enregistrée et preuve vérifiée.
  **D, haute, faible à moyen.** Inventorier identité, rôle, portée,
  empreinte ou génération source, et état de résolution.
  **E, moyenne, moyen.** Tester qu’un export reste vérifiable dans
  l’instantané déclaré et qu’une preuve devenue obsolète est signalée.
  [M4.3c](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/RECON_V2.md#m43c--restitution-et-traçabilité) ·
  [Vérification des trois exports](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/WEB_CLIENT_REPORT.md#vérifier-les-trois-exports-dun-rapport) ·
  [Lecteur d’exports](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/web/report_files.py).

### Télémétrie LLM

- **ARTEX.** Le décorateur fournisseur sépare l’usage, la taille du
  contexte et la capture de contenu. La taille est activée par défaut,
  indépendamment de la capture des corps, et mesurée au départ
  des appels synchrones et en flux. Les champs sont des tailles de segments
  et compteurs, avec usage et dimensions modèle/rôle/tâche. Une attribution
  des tokens au prorata des octets reste une approximation. L’estimation
  publiée de l’ordre de 200 octets par ligne hors index et la fixture de
  composition ne qualifient ni le coût réel en charge ni un gain de cache.
  Le paquet de tâche inclut usage et enregistrements LLM. La table
  `llm_context` est absente de la sélection des tables du paquet v3 lue.
  [Décorateur](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/llmrec.go) ·
  [Contrat et fixture](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/context-telemetry.md) ·
  [Sélection des tables d’archive](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_archives.go#L600-L650).
- **Argos.** Les adaptateurs Ollama consultatifs exposent déjà des compteurs
  natifs disponibles et V2 estime le volume d’entrée. Le benchmark M3.2.1
  conserve des traces privées. Les mesures C.2 couvrent la supervision
  HTTP/Recon et ne fournissent pas de contrat LLM entre fournisseurs.
  **F / M3.2–M3.5, moyenne, moyen.** Partir des champs déjà exposés et
  distinguer provenance, disponibilité, consommation et coût de mesure.
  Évaluer séparément une télémétrie de taille sans contenu, privée et
  bornée. Déclarer sa présence ou son absence dans le manifeste d’archive.
  [Ollama](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/review/ollama.py#L53) ·
  [Sélecteur V2](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/review/ollama_v2.py#L76) ·
  [Benchmark M3.2.1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M321_LOCAL_LLM_BENCHMARK.md).

### Données sensibles

- **ARTEX.** Le code scelle des colonnes désignées en AES-256-GCM avec
  données associées par colonne ou clé de réglage. Le sink masque les
  mots de passe en URL. La capture détaillée LLM est désactivée par
  défaut dans le gestionnaire. Le stockage objet vérifie le chiffrement
  demandé via ses métadonnées. Les preuves détaillées et corps LLM peuvent
  contenir des valeurs sensibles. Le scellement sélectif et le masque URL
  ne couvrent pas l’ensemble des fichiers ni des champs. La restauration
  dépend aussi des clés et de l’accès au stockage.
  [Scellement](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets.go) ·
  [Réglage de capture LLM](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L602-L615) ·
  [Masquage](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/logsink.go#L122-L143) ·
  [Garde des clés](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/OPS.md#4-key-rotation) ·
  [Protection du stockage froid](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/task-archive-storage.md#encryption-and-permissions).
- **Argos.** Les permissions et racines privées, le cloisonnement par
  mission et les listes positives de projection protègent les données.
  C.2 documente les tests canaris sur ses fixtures. La garde et la rotation
  de clés d’un paquet chiffré, les opérateurs autorisés et les copies
  externes restent des décisions d’exploitation. **D, haute, faible.**
  Classer le contenu, les permissions et la dépendance à une clé sans
  inventorier sa valeur. **E/F, moyenne, moyen à élevé.** Tester
  restauration sans clé, mauvaise clé, permissions et canaris jusque
  dans les diagnostics. Reporter toute intégration de stockage distant
  à un besoin opérateur explicite.
  [Lecture privée fédérée](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/core/observability/journal.py#L60) ·
  [Politique des projections](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#mesures-et-protection-des-écritures) ·
  [ADR stockage local](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0005-local-data-home.md).

### Archivage, compression et restauration

- **ARTEX.** Le stockage froid v3 produit un `.tar.zst` avec snapshot
  versionné, pièces jointes et certaines lignes LLM en flux NDJSON.
  Le lecteur accepte v1 à v3, vérifie l’empreinte attendue, les types et
  chemins d’entrées et borne l’extraction. Le backend S3 optionnel relit
  les octets et vérifie taille, SHA-256 et métadonnées de chiffrement
  avant le commit. L’approche facilite le transport des données froides
  au prix du staging, de la relecture et d’un espace de restauration
  supplémentaire. Le plafond d’extraction interne de 128 Tio protège
  contre certains en-têtes corrompus et reste trop large pour constituer
  un quota opérateur. Les symlinks sont omis à la création. La sauvegarde
  d’installation repose sur un dump et éventuellement un tar distinct,
  avec clés et objets S3 à traiter à part. La restauration de tâche
  consomme le paquet froid après commit. La cohérence temporelle entre
  ces copies et une restauration complète indépendante restent à établir.
  [Format et snapshot](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_archives.go) ·
  [Paquet et extraction](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_package.go#L577-L775) ·
  [Backend S3](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/archivestore/s3.go) ·
  [Sauvegarde](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/backup.sh).
- **Argos.** Le snapshot de revue utilise l’API de sauvegarde SQLite
  et les chemins/migrations locales ont une procédure M3.5-C.1. Le
  paquet multi-source et la restauration E restent à qualifier.
  **D, haute, faible.** Inventorier séparément export, paquet et sauvegarde
  ainsi que leurs dépendances. **E, haute, moyen.** Tester sur copies
  version de format, manifeste par fichier, checksum du paquet, quotas
  avant et pendant extraction et contrôle métier après restauration.
  Comparer modes compressé et non compressé sur le même corpus avant
  de fixer un codec. Conserver une sauvegarde vérifiée après restauration.
  [Snapshot SQLite](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/review/snapshot.py#L35) ·
  [Procédure M3.5-C.1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M351_DATA_ARCHITECTURE.md#migration-et-restauration) ·
  [Contrats Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#contrats-dinventaire-et-dopération).

### Reprise après interruption

- **ARTEX.** Le job d’archive a un état SQL et des journaux de staging,
  restauration et nettoyage distant. Le démarrage réconcilie les
  journaux locaux et désactive le worker si la reprise locale échoue.
  Les chemins de reprise recoupent l’état commis avant de rendre les
  fichiers ou de finir leur nettoyage. Des tests statiquement inspectés
  reconstruisent des états interrompus et répètent la reprise. Le
  stockage distant ajoute un écart entre commit et nettoyage. Le
  journal ne conserve pas les IDs de version d’objet et un arrêt abrupt
  peut laisser des uploads multipart ou versions à traiter par la
  politique du bucket. Ces tests ne démontrent pas la durabilité à la
  coupure physique ni la compatibilité avec un bucket réel.
  [Worker](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archives.go#L51-L92) ·
  [Reprise distante](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_remote.go) ·
  [Tests d’interruption](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_interrupt_test.go) ·
  [Matrice amont](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/task-archive-storage.md#interruption-recovery).
- **Argos.** C.2 documente rollback, `SQLITE_FULL` et interruption
  synthétique. La restitution consultative V2 a son propre contrat de
  reprise. L’opération de cycle de vie à cheval sur SQLite et fichiers
  relève d’E. **D, haute, faible.** Décrire la protection des opérations
  incomplètes. **E/F, haute, moyen.** Spécifier les points de coupure,
  l’autorité qui prouve le commit et un nettoyage idempotent après commit.
  Vérifier sur deux reprises que la restauration ne lance aucune mission.
  [Tests C.2](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/tests/test_observability_persistence.py) ·
  [Fiabilité V2](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M3510_WORKFLOW_RELIABILITY.md) ·
  [Plan de retour](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#compatibilité-migration-et-retour-arrière).

### Politique de conservation

- **ARTEX.** Règles par sous-système. Le script garde 14 sauvegardes SQL
  par défaut et peut faire tourner les archives de données. Le GC des
  blobs sans références opère sous verrou et délai de grâce de 24 h.
  La documentation de télémétrie propose une purge manuelle temporelle.
  Les politiques d’objets multipart et versions sont opérées dans le
  bucket. Ces règles bornent quelques volumes, avec des autorités et
  durées différentes. La rotation trie les fichiers par âge, sans
  attestation de restauration des ensembles ni examen des dépendances.
  Une politique transversale d’épingles avec preuves de retrait n’a pas
  été établie dans les chemins étudiés.
  [Collecte des preuves](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store.go#L378-L449) ·
  [Rotation des sauvegardes](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/backup.sh) ·
  [Conservation LLM](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/context-telemetry.md#stopping-retention-and-write-cost).
- **Argos.** L’ADR sépare épingles d’autorité et catalogue reconstructible.
  Les 30 jours d’inactivité des missions de test déclenchent une
  suggestion dans la conception. Une dépendance inconnue, une mission
  interrompue ou une épingle bloque le retrait. **D, haute, moyen.**
  Expliquer dans la simulation la règle, le blocage, les copies et le
  dernier état de vérification. Reporter à E/F la qualification d’un
  retrait sur copie et l’éventuel GC de classes explicitement
  reconstructibles. Une baisse de capacité doit rester visible sans
  provoquer d’éviction automatique de preuves.
  [Politique proposée](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#politique-de-conservation-à-valider) ·
  [ADR 0008](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md).

### Tests, benchmarks et garanties

- **ARTEX.** La définition CI prévoit PostgreSQL 16, des suites Go
  sérialisées, une sélection de packages sous détecteur de courses et
  des tests du banc. Des fixtures de preuve couvrent intégrité,
  opérations concurrentes et orphelins. L’amont décrit des fixtures S3
  HTTP et PostgreSQL et signale la limite cloud réel. Le banc L3
  versionne vérité terrain, méthode, modèle évalué, juge et état
  terminal. Il garde les sorties pour revue humaine et documente le
  bruit des mesures ainsi que l’erreur possible du juge. Le protocole
  et les tests du banc établissent sa conception, pas un score
  opérationnel du SHA étudié.
  [CI déclarée](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.github/workflows/ci.yml) ·
  [Tests des preuves](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store_test.go) ·
  [Protocole L3](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/benchmark/README.md).
- **Argos.** C.2 rapporte la parité des lectures sur 12 missions
  archivées et des tests de panne ciblés. Le CPU médian des écritures
  Recon augmente de 47 % sur la fixture d’écriture, avec un résultat
  fonctionnel enrichi de 120 révisions. Les sept séries servent à la
  médiane et la qualification des queues relève de F. Les compteurs
  d’arbre natif restent indisponibles sur les chemins C.2.
  **F, haute, moyen.** Versionner lecteurs, corpus, configuration et
  attentes. Comparer des sorties équivalentes pour le coût, rapporter
  séparément toute variation de couverture, relever p95 chaud/froid,
  pic RSS, octets et motifs d’indisponibilité. Éprouver aussi une
  restauration indépendante et une extraction par mission.
  [Qualification et mesures C.2](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_C2_QUALIFICATION.md#mesures-avantaprès) ·
  [Qualification C.1.1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_C11_PERFORMANCE.md) ·
  [Portes F](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#portes-de-qualification-proposées).

## Retour aux writers pré-C.2

> Analyse historique des formats et writers d’Argos V1.

**Risque confirmé par inspection statique.** Les tables ajoutées en C.2
coexistent avec les schémas utilisés par les anciens writers. Les
vérifications ci-dessous portent sur la base post-C.2 rouverte en écriture
par le code antérieur, même après arrêt du runtime courant. La compatibilité
historique des lecteurs en lecture seule est un contrat différent.

| Scénario | Effet établi dans le code | Visibilité du problème |
| --- | --- | --- |
| HTTP, ancien `WebStore.deny()` | Après chaque insertion, la même transaction supprime tous les refus hormis les 1 000 plus récents de la base. La requête de suppression est globale. Un seul refus d’une autre mission peut donc effacer l’excédent accumulé, y compris des lignes post-C.2. | La borne d’adoption reste en place. Le lecteur courant calcule `post_retention` pour les lignes survivantes et ne contrôle pas le nombre ou la continuité globale des lignes postérieures. Le label ne certifie pas leur complétude. Un écart de séquence dans une seule mission peut provenir des insertions d’une autre. Un retour au writer courant n’a aucune source pour recréer les refus évincés. |
| HTTP, ancienne finalisation | Le chemin terminal sait écrire les structures historiques et n’alimente pas `web_http_measurements`. | Le reçu peut rester vérifiable avec une mesure absente. Cette absence seule ne permet pas d’attribuer la cause à un downgrade. |
| Recon, ancien `save()` ou `reconcile()` sur un run révisé | L’UPSERT réécrit `recon_runs` et son empreinte. L’API ancienne ne touche ni la chaîne ni sa tête. Si le snapshot change, l’empreinte finale de la chaîne diffère du snapshot valide. Une réécriture identique ne crée pas cet écart. | Le `get()` courant contrôle le snapshot seul et peut réussir. `revisions()` rejette le désaccord. Le prochain `save()` C.2 refuse la tête discordante avant d’ajouter une révision. Une réconciliation ancienne qui transforme `running` en `interrupted` peut produire ce cas au démarrage. |
| Recon, nouveau run créé par l’ancien writer | Seul le snapshot est créé. La projection C.2 découvre les runs depuis l’union de `recon_revisions` et `recon_revision_heads`. | Le run peut rester absent de l’audit des révisions. Un premier checkpoint C.2 peut établir un `legacy_anchor` à partir du snapshot présent. Les transitions historiques intermédiaires restent inconnues. |

Références Argos · [filtre HTTP de lecture](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/web/observability.py#L46),
[contrôle de tête à l’écriture](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/recon/store.py#L236),
[lecture des révisions et du snapshot](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/recon/store.py#L398),
[projection Recon](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/recon/observability.py#L86).
Le changement s’inspecte avec
`git diff e0c9b99 d3503bc -- argos/backend/attack/web/store.py argos/backend/attack/recon/store.py`.
La suppression HTTP est dans `web/store.py:398–417` et l’UPSERT Recon
dans `recon/store.py:31–37` au SHA pré-C.2.

**Proposition pour D.** L’inventaire doit exposer par source la génération
connue, le dernier écrivain attesté si disponible, et les divergences entre
snapshot et historique. Un run sans tête doit apparaître comme historique
non attesté si sa provenance reste inconnue. Pour HTTP, comparer la vue
globale à une référence de continuité fiable lorsque disponible et
rapporter une complétude indéterminée sans cette référence. Une borne
d’adoption et un compteur SQLite seuls ne prouvent pas le contenu de
chaque ligne. Protéger les bases ambiguës dans la simulation.

**Proposition pour E/F.** Qualifier sur copies synthétiques quatre cas
minimum. Faire écrire un refus ancien après plus de 1 000 refus C.2
répartis entre deux missions, terminer une requête avec l’ancien writer
HTTP, modifier un run Recon déjà révisé, puis créer un nouveau run sous
l’ancienne version. Inclure un retour actuel après chacun de ces cas,
et deux reprises pour les états interrompus. Le scénario de retour à
l’ancienne interface utilise une copie vérifiée en lecture seule.
L’interdiction d’écriture exige une vraie barrière d’ouverture ou
d’exploitation de la base. Un marqueur qu’un ancien binaire ignore ne
suffit pas. Préserver la branche de données C.2. Toute réconciliation
ultérieure doit garder l’écart et les preuves disponibles explicites.

## Décisions proposées pour validation

> Propositions historiques pour Argos V1.

| Décision | Évaluation de l’ADR 0008 et de la conception | Lot et porte proposée |
| --- | --- | --- |
| Maintenir l’autorité des stores propriétaires | La coordination fichier–SQL d’ARTEX illustre le coût d’une seconde frontière de commit. Garder l’audit obligatoire transactionnel et le catalogue reconstructible. Les états de protection restent des données d’autorité restaurables. | **D, haute, faible.** Chaque source a un propriétaire, un vérificateur et un statut explicite de dépendance et de compatibilité. |
| Expliciter la compatibilité en écriture après C.2 | Le retour arrière de la conception protège déjà les nouveaux faits lors d’une migration, mais ne décrit pas assez précisément la réouverture d’une base post-C.2 par un ancien writer. Le risque existe avant toute migration de topologie. | **D, haute, moyen.** Inventaire et simulation en lecture seule, avec état indéterminé bloquant. **E/F.** Vérifier la barrière effective et les cas mixtes sur copies. |
| Exiger un paquet vérifiable et une reprise sans rejeu | Formaliser preuve du commit, classes incluses ou exclues, fermeture des dépendances, espace maximal, étapes de restauration, et nettoyage indépendant après commit. La vérification du paquet et la restauration testée sont deux états distincts. | **E, haute, moyen.** Un paquet corrompu ou incomplet échoue avant installation. La reprise répétée préserve les sources et la parité des lecteurs. |
| Conserver deux topologies à mesurer | ARTEX montre la faisabilité d’une base partagée avec archives et fichiers séparés. Cela ne démontre aucun avantage pour Argos. Comparer le stockage actuel et la base par mission au regard des transactions, de la contention, des volumes et des dépendances traversant les missions. | **E/F, moyenne, élevé.** Même corpus, mesures de copie, restauration sélective, reconstruction du catalogue et retour arrière, avant décision de bascule. |
| Mesurer les coûts et la qualité avant les nouvelles collectes | Conserver les limites C.2 en F. Le découplage de la télémétrie LLM et du contenu est transférable. Son activation, sa durée et sa couverture d’archive exigent une décision propre. | **F, haute pour C.2, moyenne pour LLM, moyen.** Mesurer coût et complétude séparément avec les seuils proposés pour F. |

La validation avant D porte sur le périmètre de l’inventaire, les statuts
de compatibilité et les protections en présence d’une provenance inconnue.
Les options de compression, la topologie de stockage et les nouvelles
collectes restent des hypothèses à qualifier. L’ADR, la conception et les
capacités du runtime ne sont pas modifiés par cette étude.
