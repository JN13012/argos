# Strix — Observabilité, preuves et cycle de vie

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les comparaisons et mesures attribuées à Argos, les jalons historiques et les
décisions proposées concernent V1.
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/strix/OBSERVABILITY_LIFECYCLE.md).

## Références et méthode

La comparaison statique s’appuie sur les [sources épinglées](README.md), la
[revue ARTEX validée](../artex/OBSERVABILITY_LIFECYCLE.md), l’[ADR 0008](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md)
et les [résultats C.2](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_C2_QUALIFICATION.md).
Les coûts et priorités sont des estimations pour Argos. **Faible** correspond
à un changement local ou documentaire, **moyen** implique plusieurs contrats
ou fixtures, et **élevé** implique une migration, des frontières de durabilité
supplémentaires ou une nouvelle exploitation.

## Niveau de preuve du corpus Strix

| Niveau | Observations |
| --- | --- |
| Annoncé | Orchestration à plusieurs agents, validation active, rapports et intégration CI. |
| Implémenté | Conventions de dossier par run, reprise du graphe et des sessions, projection de résultats, contrôles de format, vérification conditionnelle des identifiants d’échange et instrumentation LLM. |
| Qualification rapportée | XBEN mesure un résultat CTF historique de `v0.4.0`. Les sources contiennent des tests de reprise, d’approbation et de writer. Leur résultat pour le SHA étudié, la restauration complète et la durabilité physique ne sont pas établis par la revue. |

[Présentation amont](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/README.md) · [Résultats rapportés](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/benchmarks/README.md) ·
[CI déclarée](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/.github/workflows/ci.yml)

## Comparaison par composant

> Les passages qui comparent les projets à Argos décrivent V1.

### Organisation et séparation des responsabilités

- **Strix.** L’état métier du run est partagé entre le coordinateur,
  les sessions SDK, les auxiliaires et le module de restitution. Le
  dossier par run a un coût d’exploitation faible et facilite la lecture
  locale. Les dépendances entre fichiers et le workspace doivent rester
  visibles pour établir une reprise cohérente. La mise en forme et les
  écritures sont séparées dans le code, malgré un point d’agrégation
  dans `ReportState`. [Coordinateur](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/core/agents.py) ·
  [État de restitution](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/state.py) · [Writer](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/writer.py)
- **ARTEX / Argos.** ARTEX centralise son état en SQL et garde des
  fichiers privés par rôle de données. Argos sépare les stores et les
  transactions propriétaires. **D, haute, faible.** Reprendre la lisibilité
  du regroupement physique par run comme propriété de l’inventaire et
  déclarer l’autorité, le lecteur et la génération de chaque source.
  [Autorités ARTEX](../artex/ARCHITECTURE.md#dépendances-et-autorités) ·
  [Inventaire Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#contrats-dinventaire-et-dopération)

### Observabilité et journalisation

- **Strix.** Le journal local `strix.log` est ouvert en ajout avec
  niveau DEBUG dans le fichier. Le niveau de stderr est réglé séparément.
  Le TUI présente des collections bornées et l’historique de certaines
  décisions opérateur est conservé à part. Le diagnostic est accessible
  par run au prix d’une croissance du journal local. La rotation des logs
  Docker a sa propre configuration. Ni les projections bornées ni la
  rotation Docker n’établissent la complétude du journal de mission.
  [Journal](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/telemetry/logging.py) ·
  [Collections TUI](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/tui/backend/server.py) ·
  [Rotation Docker](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/runtime/docker_client.py) ·
  [Historique des approbations](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/tui/approval_history.py)
- **ARTEX / Argos.** ARTEX borne anneau et file asynchrone. Argos distingue
  audit obligatoire et diagnostic facultatif. **F, haute, moyen.** Qualifier
  la perte comptabilisée et les effets de la saturation par classe de
  données. Garder une référence privée vers le run et l’opération plutôt
  que répliquer tout le diagnostic dans l’audit.
  [Contrat Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#audit-trace-metrics-et-debug)

### Persistance et intégrité des preuves

- **Strix.** Le module de rapport valide la forme et la présence des
  identifiants dans le projet Caido courant quand il répond. Les identifiants
  inconnus sont rejetés. Si le proxy est indisponible, les références
  peuvent rester avec avertissement au résultat de l’opération. Le JSON
  de constat porte les identifiants, pas une copie immuable de leurs octets
  avec vérificateur. La présence dans un projet n’atteste pas l’effet.
  Le chemin de repli du proxy peut maintenir la connectivité sans capture.
  Les références dépendent donc de la durée de vie du projet et de son
  espace d’identifiants. [Validation et avertissement](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/tools/reporting/tool.py) ·
  [Capture et repli](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/runtime/session_manager.py) ·
  [Tests](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/tests/test_reporting_fields.py)
- **ARTEX / Argos.** ARTEX découple les preuves liées de la capture
  courante en matérialisant des blobs. Argos conserve les reçus et des
  références vérifiées par les lecteurs propriétaires. **D/E, haute,
  moyen.** Décrire la dépendance d’une référence au producteur et à son
  instantané. Distinguer preuve vérifiée, référence sans preuve résolue
  et capture indisponible dans les rapports et manifestes.
  [Preuves ARTEX](../artex/OBSERVABILITY_LIFECYCLE.md#persistance-et-intégrité-des-preuves) ·
  [Reçus Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/web/receipts.py)

### Traçabilité des résultats

- **Strix.** Le rapport de constat porte l’auteur si disponible,
  contre-preuves, confiance et historique de révision ou de retrait.
  Le module de rapport assume une frontière de confiance commune
  aux agents du run. SARIF 2.1.0 fournit des empreintes de corrélation
  et peut inclure le contexte de dépôt. `coverage.json` rassemble
  résultats, écarts et raisons de fin. Ces artefacts facilitent la revue
  mais sont publiés séparément. L’empreinte de corrélation ne vérifie pas
  les octets d’une preuve ni la cohérence entre exports. [État et retrait](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/state.py) ·
  [Rapport SARIF](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/sarif.py) · [Couverture](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/coverage.py)
- **ARTEX / Argos.** ARTEX permet de détecter l’obsolescence du rapport
  quand la version de preuve change. Argos vérifie plusieurs exports
  sur le même snapshot. **W6/E, moyenne, moyen.** Rendre visibles les
  dépendances de génération et conserver les écarts. Si SARIF est
  évalué, garder l’état non testé séparé d’un état corrigé ou sans constat.
  [Vérification Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/WEB_CLIENT_REPORT.md#vérifier-les-trois-exports-dun-rapport)

### Télémétrie LLM

- **Strix.** Couche par tentative pour voies LiteLLM et native. Le
  `run.json` reçoit une projection de la tentative, avec fournisseur,
  issue, latence, premier token et compteurs disponibles. Le journal
  technique et les événements internes peuvent porter d’autres champs.
  Les détails des événements incluent des métadonnées d’en-têtes et
  d’erreurs bornées. Un champ borné requiert toujours son propre contrôle
  de confidentialité. La taille des requêtes sérialisées est une mesure
  distincte du trafic transporté. [Instrumentation](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/llm/request_log.py) ·
  [Projection](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/state.py) · [Registre d’usage](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/usage.py)
- **ARTEX / Argos.** ARTEX sépare taille/contexte, usage et capture de
  contenu. Argos expose déjà de l’usage sur le parcours consultatif.
  **F, moyenne, moyen.** Évaluer la télémétrie par tentative avec champs
  autorisés, raison d’absence, unité et provenance. Mesurer le coût du
  suivi et vérifier un repli ou une reprise sur fixtures, sans activer
  la capture de contenu. [Télémétrie ARTEX](../artex/OBSERVABILITY_LIFECYCLE.md#télémétrie-llm) ·
  [Ollama Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/review/ollama.py)

### Données sensibles

- **Strix.** Les justificatifs d’approbation TUI sont rangés hors
  workspace et peuvent contenir commandes et corps. Leur création
  spécifie `0600`, avec répertoire demandé en `0700`. Le viewer
  utilise une capacité de session, et certains jetons sont écrits via
  un helper privé. Les rapports, logs, sessions et workspaces restent
  des surfaces distinctes. L’analytique produit est activée par défaut
  et désactivable, avec liste de catégories documentée. Les appels LLM
  et le transfert cloud relèvent d’autres contrats. Un mode de fichier
  appliqué à un secret désigné n’établit pas le chiffrement ni la
  confidentialité de tout le dossier. [Historique](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/tui/approval_history.py) ·
  [Fichiers de secrets](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/utils/secret_files.py) ·
  [Accès viewer](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/viewer/server.py) ·
  [Politique télémétrie](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/telemetry/README.md)
- **ARTEX / Argos.** ARTEX scelle des champs SQL sélectionnés. Argos
  projette par liste positive et préserve les données privées hors
  publication. **D/F, haute, faible à moyen.** Inventorier destinataire,
  permissions, racine, horizon de rétention et besoin de clé par sortie.
  Qualifier les canaris dans logs, métadonnées, rapports et erreurs.
  [Politique Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#mesures-et-protection-des-écritures)

### Archivage, compression et restauration

- **Strix.** Le client cloud prépare un ZIP temporaire borné de sources
  sélectionnées et peut lier l’accord de transfert au SHA-256 obtenu
  à la simulation. Le manifestage et le contrôle d’identité du transfert
  sont des atouts. Ce chemin ne transporte pas la fermeture d’un run,
  les preuves Caido, les identités d’opérateur et l’état hôte. Aucun
  paquet de mission complet ni restauration locale de ce paquet n’a
  été établi. [Sélection et ZIP](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/cloud/source_upload.py) ·
  [Validation avant transfert](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/cloud/source_scan.py)
- **ARTEX / Argos.** ARTEX a un paquet froid versionné et un chemin de
  restauration d’archive distinct de la sauvegarde d’installation.
  Argos prévoit un plan avec génération, manifeste et références
  externes. **D/E, haute, moyen.** Reprendre l’idée d’une simulation
  liée au contenu, définir la fermeture déclarée et tester ensuite la
  restauration privée sur copie. [Archives ARTEX](../artex/OBSERVABILITY_LIFECYCLE.md#archivage-compression-et-restauration) ·
  [Plan et manifeste Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#contrats-dinventaire-et-dopération)

### Reprise après interruption

- **Strix.** Le graphe persisté et la base de sessions permettent de
  reprendre un run. Le lecteur refuse plusieurs cas d’état incohérent,
  dont un graphe illisible ou une base absente. Le cache de sandbox
  est en processus, le provisionnement peut recréer le conteneur et
  le nettoyage peut échouer. Le proxy initialise alors un projet
  distinct. L’historique du modèle ne constitue donc pas une restauration
  du workspace ni de toutes les preuves. Aucun journal coordonné avec
  le commit des effets externes n’a été établi. [Runner](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/core/runner.py) ·
  [Sandbox](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/runtime/session_manager.py) ·
  [Projet de capture](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/runtime/caido_bootstrap.py)
- **ARTEX / Argos.** ARTEX réconcilie les journaux d’archive avec le commit
  SQL. C.2 rattache les transitions qualifiées à leurs propriétaires.
  **E/F, haute, moyen.** Vérifier séparément reprise du lecteur, reprise
  de traitement local et conservation de l’effet externe. Un état
  externe inconnu doit rester explicite, sans rejeu implicite. Tester
  l’échec du nettoyage après commit et la répétition de la récupération.
  [Portes Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#portes-de-qualification-proposées)

### Politique de conservation

- **Strix.** Nettoyage de conteneur, rotation des logs de conteneur et
  durée de vie du ZIP temporaire relèvent de sous-systèmes distincts.
  Les dossiers de runs et l’historique d’approbation sont utilisés par
  les lecteurs d’historique. Aucun registre transversal d’épingles, plan
  de retrait ni règle de conservation des copies de preuve n’a été
  établi dans le chemin local. La rétention du service distant est hors
  du corpus. [Nettoyage](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/runtime/session_manager.py) ·
  [Inventaire des runs](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/runs.py) ·
  [Historique opérateur](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/tui/approval_history.py)
- **ARTEX / Argos.** ARTEX combine GC de preuves et rotation de
  sauvegardes. Argos protège les dépendances et épingles d’autorité.
  **D, haute, moyen.** Identifier les classes effaçables et leurs lecteurs,
  et distinguer retrait, perte d’une copie et purge prouvée. Maintenir une
  simulation explicite avant toute décision de retrait.
  [Conservation Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_LIFECYCLE.md#politique-de-conservation-à-valider)

### Tests, benchmarks et garanties

- **Strix.** La CI déclarée vérifie Python 3.12 et 3.14, TUI Go sous
  détecteur de courses, reproductibilité du bundle viewer dans son
  environnement de build et contenu du wheel. Des tests ciblent
  l’approbation, le rejet des références inconnues et le writer. Les
  100/104 défis XBEN, soit 96 % arrondi, sont rapportés pour `v0.4.0`.
  Une réussite de défi CTF ne mesure pas la complétude d’un rapport,
  la stabilité des faux positifs ni la sécurité d’un déploiement.
  [CI](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/.github/workflows/ci.yml) · [Approbations](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/tests/test_action_approvals.py) ·
  [Writer](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/tests/test_report_writer.py) · [XBEN](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/benchmarks/README.md)
- **ARTEX / Argos.** ARTEX distingue protocole L3 et fixtures d’archive.
  Argos sépare résultats d’archives, tests locaux et qualification hôte.
  **F/W8, haute, moyen.** Réutiliser le manifeste de qualification en
  fixant environnement, dépendances, méthode, versions, sorties, échecs
  et coûts. Reporter p95 et couverture sur périmètres comparables.
  [Corpus Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/benchmarks/web/README.md) · [Mesures C.2](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_C2_QUALIFICATION.md)

## Compatibilité, cohérence et retour arrière

L’atomicité du remplacement d’un fichier Strix réduit le risque d’un JSON
partiellement réécrit. Le writer ne publie pas en un seul commit le JSON de
run, la base de sessions et les formats de restitution. Le résumé exécutif
est écrit directement. Les échecs de couverture ou de SARIF peuvent être
signalés sans arrêter les autres sorties. Le retrait d’un constat a sa
propre compensation en cas d’échec et distingue un échec de cette
compensation. Une mise à jour réussie d’un rapport, l’existence d’un
export et sa cohérence avec les preuves sont ainsi trois états distincts.
Le chemin de création sans `ReportState` illustre cette distinction.
Il répond avec succès et avertit que le constat n’a pas été persisté.
[Writer](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/writer.py) ·
[Sauvegarde et retrait](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/report/state.py) ·
[Création sans persistance](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/tools/reporting/tool.py#L863-L873)

Pour Argos, une migration doit préserver les frontières de commit et les
statuts des writers C.2. L’ancien writer HTTP peut écrêter des refus et
l’ancien writer Recon peut laisser un snapshot qui contredit sa tête de
révision. La revue Strix ne change ni ce diagnostic ni les preuves
disponibles. Avant D, la recommandation reste de déclarer le dernier writer
attesté et de protéger une provenance indéterminée. E/F doivent éprouver
la barrière d’écriture, la fermeture du paquet et la parité des lecteurs.
[Analyse C.2 conservée](../artex/OBSERVABILITY_LIFECYCLE.md#retour-aux-writers-pré-c2)

## Décisions proposées pour validation

> Propositions historiques pour Argos V1.

Conserver l’ADR 0008. Prioriser les références vérifiables, l’autorité des
états, les limites de persistance et les essais de restauration sur copies.
Les autres possibilités sont classées dans les [recommandations R&D.2](RECOMMENDATIONS.md).
