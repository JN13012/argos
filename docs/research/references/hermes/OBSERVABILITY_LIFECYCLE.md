# Hermes Agent — Observabilité, intégrité et cycle de vie

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les comparaisons et mesures attribuées à Argos, les jalons historiques et les
décisions proposées concernent V1.
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/hermes/OBSERVABILITY_LIFECYCLE.md).

## Références et méthode

Revue statique des [sources épinglées](README.md), des [études ARTEX](../artex/OBSERVABILITY_LIFECYCLE.md)
et [Strix](../strix/OBSERVABILITY_LIFECYCLE.md), et des contrats
[Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md) à `c8287bf).
Les coûts sont estimés pour Argos. **Faible** désigne un changement local
ou documentaire. **Moyen** implique plusieurs contrats ou fixtures.
**Élevé** implique une migration ou de nouvelles frontières d’exploitation.

## Niveau de preuve du corpus Hermes

| Niveau | Observations |
| --- | --- |
| Annoncé | Agent généraliste multi-surface, mémoire persistante, apprentissage par création et amélioration de skills, modèles et environnements interchangeables. |
| Implémenté | Noyau et transports, rôles de profil, dépôts SQLite, reprise de sessions, registres d’extensions, mémoire locale, hooks externes, revue et curation de skills, opérations de restauration. |
| Qualification rapportée | Résultats publiés d’expériences bornées, dont l’A/B de visibilité d’outils sur plusieurs modèles. Les tests lus établissent des assertions de conservation et d’isolation par contrat. La qualification d’un déploiement, des services externes et d’une durabilité complète pour ce SHA n’est pas établie. |

[Présentation](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/README.md) · [Résultats A/B amont](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/evals/core_tool_deferral/results/SUMMARY.md) ·
[CI déclarée](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/.github/workflows/tests.yml)

## Comparaison par composant

> Les passages qui comparent les projets à Argos décrivent V1.

### Organisation et séparation des responsabilités

- **Hermes.** `AIAgent` compose les services et les mixins du tour.
  Le stockage expose des contrats par autorité et des implémentations
  SQLite. Certaines surfaces passent par le gateway qui possède le
  routage et les workers, pendant que d’autres appellent le noyau. Cette
  séparation rend visibles les points d’assemblage. Les dépendances
  de compatibilité, registres et variables ambiantes demandent de
  tracer la portée effective à chaque appel. [Noyau](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/run_agent.py) ·
  [Assemblage de persistance](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence_assembly.py) ·
  [Schéma de dépendances](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/developer-guide/architecture.md)
- **ARTEX / Strix / Argos.** ARTEX recentre l’état métier dans SQL,
  Strix agrège un run dans un dossier, Argos conserve des lecteurs
  propriétaires. **D, haute, faible.** Associer une identité et une
  racine à chaque store et mapper les lecteurs et writers effectifs.
  Les contrats de dépôt sont réutilisables sans adopter la forme
  d’assemblage de `AIAgent`. [Autorités Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md)

### Observabilité et journalisation

- **Hermes.** Les logs rotatifs sont associés à un profil, avec
  formateur de redaction et file d’écriture. Le code distingue les
  routes et permissions de logs et comporte des traitements propres
  à la contention de rotation. Des événements de santé et l’export
  OTLP optionnel ajoutent une vue transversale. Cette séparation
  protège le chemin appelant de certaines E/S lentes. Elle ne donne
  pas une garantie transactionnelle sur l’audit et l’envoi.
  [Logs](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/hermes_logging.py) · [Export OTLP](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/agent/monitoring/otlp_exporter.py)
- **ARTEX / Strix / Argos.** ARTEX borne anneau et file asynchrone,
  Strix attache le diagnostic à un run. Argos sépare audit obligatoire
  et TRACE/DEBUG. **F, haute, moyen.** Évaluer un diagnostic corrélé
  profil–mission–tentative, avec pertes et délais mesurés, journal
  d’autorité indépendant et visibilité explicite des projections
  incomplètes. [Contrat Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#audit-trace-metrics-et-debug)

### Persistance et intégrité des preuves

- **Hermes.** Le reçu de tour expose des identifiants commis dans
  le store et peut rester partiel. Sur les mutations worker couvertes,
  le dépôt reconnaît la séquence, l’exécution et la génération et
  rattache l’empreinte au reçu. Ces mécanismes protègent la
  publication d’état interne et son rattachement. Ils ne valident
  pas l’effet d’une action externe. Le journal de skills conserve
  des empreintes et blobs pour la restauration locale, avec une
  politique de collecte. Il n’atteste pas l’intégrité d’un constat
  de mission. [Reçu de tour](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/agent/persisted_turn_receipt.py) ·
  [Mutation worker](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence/sqlite/workers/_receipt.py) ·
  [Journal de skills](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/tools/skill_ledger.py)
- **ARTEX / Strix / Argos.** ARTEX matérialise des pièces de preuve,
  Strix conserve des identifiants Caido conditionnellement vérifiés.
  Argos rattache les reçus et révisions aux frontières propriétaires.
  **D/E, haute, moyen.** Réutiliser la notion de reçu partiel et
  la distinction entre mutation attestée, référence résolue et effet
  vérifié. Qualifier les états incomplets avec les lecteurs d’Argos.
  [Preuves ARTEX](../artex/OBSERVABILITY_LIFECYCLE.md#persistance-et-intégrité-des-preuves) ·
  [Preuves Strix](../strix/OBSERVABILITY_LIFECYCLE.md#persistance-et-intégrité-des-preuves) ·
  [C.2 Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_C2_QUALIFICATION.md)

### Traçabilité des résultats

- **Hermes.** La filiation documente les sessions apparentées et
  les rotations de compression. La sélection de contexte expose
  une identité de message. Les exports rendent l’historique
  consultable et les rapports du curateur consignent les changements
  de bibliothèque. Un transcript ou une synthèse peut être filtré,
  incomplet ou expurgé. La lecture peut donc expliquer le
  déroulement sans établir la preuve de chaque résultat.
  [Filiation](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence/conversation/lineage.py) ·
  [Identité des messages](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/developer-guide/context-engine-plugin.md#stable-message-identity-message_uid) ·
  [Exports](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/hermes_cli/session_export.py)
- **ARTEX / Strix / Argos.** ARTEX versionne la preuve associée
  au rapport, Strix projette constats et références dans plusieurs
  formats, Argos vérifie ses exports contre un même instantané.
  **W6/E, moyenne, moyen.** Garder génération, filiation et statut de la
  source dans les rapports. Tester séparément la projection, l’existence
  de la source et la cohérence des exports.
  [Vérification Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/WEB_CLIENT_REPORT.md#vérifier-les-trois-exports-dun-rapport)

### Télémétrie LLM

- **Hermes.** Le schéma porte des agrégats d’usage par session et
  modèle. Des tâches auxiliaires, dont la revue arrière-plan, ont une
  dimension d’attribution. La mesure de l’usage rencontre des formats,
  fenêtres et comportements fournisseurs différents. Un relevé agrégé
  peut servir à analyser le coût sans capturer le contenu du prompt.
  Les trajectoires, dumps et exports de traces constituent des flux
  séparés avec un accès et des destinataires différents.
  [Usage](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence/conversation/usage.py) ·
  [Schéma](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence/sqlite/_schema_ddl.py) ·
  [Attribution de revue](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/features/memory.md#running-the-review-on-a-cheaper-model-auxiliarybackground_review)
- **ARTEX / Strix / Argos.** ARTEX sépare taille de contexte, usage
  et capture, Strix isole les tentatives fournisseur des agrégats.
  **F/M3.2–M3.5, moyenne, moyen.** Ajouter à l’évaluation Argos le
  coût des tâches auxiliaires s’il existe une collecte autorisée.
  Distinguer compteur natif, coût estimé, et valeur indisponible.
  [Analyste Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M32_LOCAL_LLM_ANALYST.md)

### Données sensibles

- **Hermes.** `HERMES_HOME` sélectionne les données de profil.
  En local, l’environnement d’outils peut partager l’identité du
  compte système et ses fichiers. Les couches de secret,
  redaction des logs et transfert mémoire disposent de contrôles
  distincts. Certains exports de trace prévoient une redaction
  par défaut et une destination externe. Les sauvegardes complètes
  peuvent contenir des jetons et les archives ne fournissent pas
  une garantie générale de chiffrement. [Profils](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/profiles.md) ·
  [Redaction](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/agent/redact.py) · [Envoi de traces](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/agent/trace_upload.py) ·
  [Sauvegarde](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/backup-and-transfer.md)
- **ARTEX / Strix / Argos.** ARTEX scelle certaines colonnes, Strix
  isole certains fichiers et distingue l’analytique des traces
  locales. **D/F, haute, moyen.** Déclarer identité de lecture,
  destination, classes de secrets et présence dans une sauvegarde.
  Garder listes positives et canaris aux frontières Argos.
  [Politique Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#mesures-et-protection-des-écritures)

### Archivage, compression et restauration

- **Hermes.** Les opérations distinguent export de session, backup
  ZIP, snapshot rapide et archives de skills. La création d’un ZIP
  passe par un chemin temporaire. L’import vérifie la décompression
  et le CRC des membres concernés avant publication, puis utilise
  des opérations adaptées à SQLite et aux fichiers. La vérification
  SQLite peut se limiter à une sonde structurelle au-delà d’un seuil.
  Des snapshots rapides et les backups du curateur ont leurs
  propres exclusions. Une archive valide ne suffit pas à démontrer
  l’authenticité ni la restauration complète des extensions.
  [Backup et préflight](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/hermes_cli/backup.py) ·
  [Restauration](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/hermes_cli/backup_restore.py) ·
  [Vérification SQLite](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/hermes_cli/backup_integrity.py) ·
  [Snapshot skills](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/agent/curator_backup.py)
- **ARTEX / Strix / Argos.** ARTEX lie l’archive de tâche à ses
  pièces et journaux. Le ZIP Strix sert au transfert de sources.
  **E, haute, moyen.** Reprendre le niveau de vérification déclaré
  et le staging avant publication. Tester une archive illisible,
  des dépendances manquantes, sources actives et volume élevé dans
  une restauration Argos sur copie.
  [Paquets Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#contrats-dinventaire-et-dopération)

### Reprise après interruption

- **Hermes.** Le routage du gateway s’appuie sur une identité
  durable, la dernière activité et les frontières de reset.
  Les workers couverts distinguent génération et reçu, et la
  procédure d’import protège certaines bases ouvertes. Les
  outils de réparation documentent aussi la réconciliation d’un
  état croisé entre profils. Ces chemins couvrent la conversation
  et la publication d’état. Une session retrouvée peut encore
  dépendre d’un processus, d’une ressource distante ou d’un effet
  dont l’état reste inconnu. [Continuité](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/sessions.md#continuity-after-crashes-and-restarts) ·
  [Dépôt de reçus](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence/workers/receipts.py) ·
  [Réparation de profils](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence/sqlite/admin/profile_repair.py)
- **ARTEX / Strix / Argos.** ARTEX réconcilie ses archives avec SQL,
  Strix peut restaurer la conversation sans retrouver le sandbox.
  **E/F, haute, moyen.** Qualifier séparément reprise de lecteur,
  récupération du workflow local et classement d’un effet externe
  inconnu. Une génération périmée doit rester détectable après
  reprise et l’action ne doit pas être rejouée implicitement.
  [Portes Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#portes-de-qualification-proposées)

### Politique de conservation

- **Hermes.** Sessions actives, épingles, masquage par archivage et
  purge suivent des règles différentes. La purge par âge est
  désactivée par défaut. Le retrait de fichiers et des références
  restantes relève d’un travail post-commit. Les copies de
  skills, leurs blobs et leurs journaux ont d’autres horizons.
  Une purge d’historique ne démontre pas le retrait dans un
  fournisseur externe, une exportation antérieure ou une copie privée.
  [Conservation](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/session_retention.py) ·
  [Politique de sessions](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/sessions.md#session-expiry-and-cleanup) ·
  [Journal du curateur](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/features/curator.md#audit-ledger-and-single-edit-rollback)
- **ARTEX / Strix / Argos.** ARTEX applique des règles par sous-système,
  Strix distingue nettoyage du conteneur et historique du run. Argos
  sépare épingles et catalogue reconstructible. **D, haute, moyen.**
  Inventorier dépendances, épingles, copies et opérations post-commit.
  Préserver l’état indéterminé dans la simulation avant décision.
  [Conservation Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#politique-de-conservation-à-valider)

### Tests, benchmarks et garanties

- **Hermes.** Les contrats de worker et de contexte, l’isolation de
  profils et les sauvegardes ont des tests ciblés. Des lanes distinctes
  couvrent des backends réels et canaris fournisseurs, avec des
  préconditions différentes. Le protocole de compaction mesure le
  rappel sur un contexte réduit. L’A/B de visibilité d’outils
  rapporte 288 exécutions et des compromis selon le modèle, dont
  une baisse de recours à une clarification structurée. Les deux
  bras ont leurs propres révisions. Cette expérience ne qualifie ni
  le SHA étudié ni la pertinence pour un audit client.
  [Contrats worker](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/tests/contracts/workers/test_worker_receipt_contract.py) ·
  [Isolation des profils](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/tests/gateway/test_profile_isolation_runtime.py) ·
  [Préflight backup](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/tests/hermes_cli/test_backup_preflight.py) ·
  [Backends réels](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/.github/workflows/remote-backends.yml) ·
  [Canaris fournisseurs](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/.github/workflows/live-providers.yml) ·
  [Rappel](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/evals/compaction/README.md) ·
  [Résultats A/B](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/evals/core_tool_deferral/results/SUMMARY.md)
- **ARTEX / Strix / Argos.** ARTEX documente des validations bornées
  de stockage et un protocole métier, Strix rapporte un score
  sur corpus historique. **F/W8, haute, moyen.** Reprendre la
  séparation entre tests de contrat, qualifications de plateforme
  et mesures A/B. Mesurer rappel utile, erreurs, coût, latence et
  répétabilité. Laisser les résultats d’un juge et les artefacts
  privés vérifiables par l’évaluateur autorisé.
  [Qualification Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M359_WORKFLOW_QUALIFICATION.md)

## Compatibilité, cohérence et retour arrière

Hermes documente un retour à partir d’un snapshot pré-mise à jour,
et des protections de schéma ciblées contre certaines écritures
d’anciennes versions. Le snapshot rapide a des exclusions et une
sauvegarde pré-mise à jour peut échouer avec un avertissement.
Le retour du code et la restauration des données doivent donc
être contrôlés séparément. La protection entre versions du schéma
ne rend pas tous les anciens writers compatibles.
[Retour documenté](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/getting-started/updating.md#rolling-back-to-an-older-release) ·
[Protections SQLite](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence/sqlite/_schema_ddl.py)

Pour Argos, la conclusion pré-C.2 demeure. L’ancien writer HTTP peut
écrêter des refus et Recon peut dissocier snapshot et historique.
D doit rendre ces états visibles, E/F doit éprouver la barrière réelle
d’écriture et la restauration de copies avec les lecteurs propriétaires.
[Analyse conservée](../artex/OBSERVABILITY_LIFECYCLE.md#retour-aux-writers-pré-c2)

## Décisions proposées pour validation

> Propositions historiques pour Argos V1.

Conserver l’ADR 0008. Utiliser l’identité de store, le reçu partiel, la
provenance des acquis et la restauration testée comme axes de conception
et de qualification. Les choix d’implémentation sont soumis aux
[recommandations R&D.3](RECOMMENDATIONS.md).
