# M4.3d.0-A — Audit de l’observabilité et des données locales

Inspection du 28 novembre 2026 sur `feat/m4-recon-coverage` à partir de
`5540ed8`. Le code et ses contrats à ce SHA font foi. Les répertoires privés
ont été inspectés par métadonnées et, pour les deux baselines Recon, par
manifestes épinglés. Les qualifications déjà publiées restent dans leurs
documents. La [conception proposée](OBSERVABILITY_LIFECYCLE.md) répond aux
écarts ci-dessous.

## Arborescence actuelle

```text
argos/
├── cli.py, data_paths.py             Entrées locales et résolution des chemins
├── backend/
│   ├── core/                        Missions, mandats, politique, audit de décision
│   │   └── tool_registry.py         Identité et ressources des installations
│   ├── attack/
│   │   ├── pentest/                 Jobs, preuves natives, verrou et reprise
│   │   ├── recon/                   Plans, instantanés, projections et rapports
│   │   ├── web/                     Admission, tickets, reçus, navigation, W6
│   │   └── review/                  Snapshots, journaux, restitutions et Memory
│   ├── consultation/               Calculs de temps et contexte consultatif
│   ├── knowledge/                   Collections, versions et index dérivés
│   ├── intel/osint/                 Stockage et rapports propres au domaine
│   └── api/                         Adaptateurs de consultation locale
├── frontend/                        Interface de consultation
benchmarks/, scripts/                Référentiels versionnés et harnais locaux
data/                                Squelette Git, données privées ignorées
.argos/                              Archives et outils historiques hors Git
```

## Matrice de responsabilité et de changement

Les chemins des modules sont relatifs à `argos/backend/` sauf mention
contraire. « Retirer » désigne une décision future après les portes de
compatibilité. Les chemins et extensions indiqués dans ce tableau sont
des propriétaires actuels ou proposés, selon la colonne.

| Chemins et fonctionnalités | Responsabilité, dépendances et données | Garantie actuelle et limite | Action proposée |
| --- | --- | --- | --- |
| [`core/missions.py`](../../argos/backend/core/missions.py), [`core/mission_store.py`](../../argos/backend/core/mission_store.py), `core/{scope,policy,approvals}.py` | Dossier de mission, états, périmètre, actions, mandat et configuration web en SQLite. `MissionRecord` appelle actuellement la validation de `attack/web/config.py`. | Validation à l’écriture et états protégés. Les lignes d’état courant et de mandat ne constituent pas une chronologie complète des décisions. Le couplage Core → Web existe. | **Conserver** les contrats et transactions. **Modifier** en C la projection vers les références de mandat/configuration. **Déplacer** à terme l’adaptation de validation web à la frontière de composition, si une seconde famille le justifie et après test des configurations historiques. |
| [`core/decision_audit.py`](../../argos/backend/core/decision_audit.py) | Évalue la décision existante et enregistre ID, mission, cible IP, action, résultat, raison et date dans `pentest_decisions`. Dépend de MissionRecord et Policy. | Commit avant retour. Raison de politique, sans justification méthodologique systématique, empreinte de source ni liaison obligatoire au job ou reçu. Journal append-only par API, sans chaîne. | **Conserver** le chemin d’autorisation. **Modifier** la lecture pour exposer les références réellement disponibles. **Fusionner** la lecture chronologique avec les autres flux, sans fusionner ses écritures avec JobAudit. |
| [`attack/pentest/job_store.py`](../../argos/backend/attack/pentest/job_store.py), [`job_audit.py`](../../argos/backend/attack/pentest/job_audit.py) | Requête/plan, état courant, propriétaire, transitions, récupération et profil d’isolation. JobAudit peut partager la connexion de JobStore. | `BEGIN IMMEDIATE` lie transition terminale, reçu, profil, événement et récupération. Le journal ne reproduit pas le résultat natif. La reprise d’une exécution abandonnée conserve l’issue inconnue et ne la relance pas. | **Conserver** chaque transaction et chaque historique. **Modifier** la lecture en C pour corréler décisions et jobs selon preuves disponibles. Consolider les primitives de mesure seulement au point de supervision. |
| [`attack/pentest/evidence_store.py`](../../argos/backend/attack/pentest/evidence_store.py), `execution_manager.py`, `authorized_execution.py` | Commande native, temps, code retour, sorties XML/stderr bornées, observation et reçu. Liaison à JobStore et au profil selon le chemin d’exécution. | SHA-256 des sorties et de l’enregistrement. Les champs peuvent manquer après interruption, notamment la commande lors d’une récupération. L’intégrité locale n’est pas une preuve contre la réécriture intégrale de la base. | **Conserver** la preuve native et le vérificateur. **Modifier** la projection pour passer par des références, jamais par une copie des arguments ou sorties. |
| [`attack/pentest/runtime_lock.py`](../../argos/backend/attack/pentest/runtime_lock.py), `core/{isolated_worker,worker_guardian,network_guardian}.py` | Verrou de propriétaire et primitives d’isolation supervisée. Le verrou est utilisé par Pentest, Web et Recon. | Le verrou définit la reprise et la concurrence des propriétaires. Les registres de processus, le temps observé et le succès de restitution ont des périmètres différents. | **Conserver** le comportement. **Déplacer** éventuellement le verrou générique vers Core dans un lot distinct avec import compatible et essais concurrence/crash. Aucune modification de confinement prévue ici. |
| [`attack/recon/store.py`](../../argos/backend/attack/recon/store.py), `pipeline.py`, `network.py`, `context_{plan,execution}.py` | `recon_runs` contient un JSON haché par ID. Plans, phases, références de preuve et état courant. Les projections recoupent WebStore et les preuves réseau selon le run. | `save` fait un upsert et remplace l’ancien JSON. `reconcile` parcourt les runs et marque les travaux restés en cours. Certains marqueurs de fin subsistent, sans historique complet des révisions ni début natif par outil. | **Conserver** toutes les formes historiques. **Modifier** les nouvelles écritures pour lier, dans leur transaction, les transitions significatives à l’état courant. **Remplacer** à terme le parcours de reprise global par un accès borné après parité. |
| [`attack/recon/mapping_context.py`](../../argos/backend/attack/recon/mapping_context.py), `application_mapping.py`, `fingerprint.py` | Vues à partir de plans, décisions, tickets, reçus et sources du graphe. La carte historique et la vue contextuelle ont des responsabilités distinctes. | M4.3c relie les preuves par mission, méthode, URL, empreinte et réservation. Un reçu hors instantané ne donne pas de nœud. Les règles historiques de production restent utilisées au rejeu. | **Conserver** le graphe et les vues. **Fusionner** uniquement la navigation des références vers la chronologie commune, via adaptateur de lecture. |
| [`attack/web/store.py`](../../argos/backend/attack/web/store.py), [`receipts.py`](../../argos/backend/attack/web/receipts.py), `frontier.py`, `runtime.py` | Admissions, sessions, tickets, requêtes, événements, preuves et couverture. Reçus liés à la configuration et au profil. La frontière conserve les captures et l’état de découverte. | L’événement HTTP est chaîné par requête. Les transitions et leurs preuves partagent les transactions du runtime. Les refus d’admission sont un flux distinct, écrêté aux 1 000 dernières lignes **de la base**. | **Conserver** tickets, preuves, chaîne et lecteurs. **Remplacer** l’écrêtage des futurs refus par une conservation par mission. **Supprimer** uniquement le mécanisme d’écrêtage après qualification de la conservation, de la place disque et des états d’erreur. |
| [`attack/web/navigation_store.py`](../../argos/backend/attack/web/navigation_store.py), `navigation_evidence.py`, `redirect_checks.py`, `evidence_index.py` | Navigations et sous-ressources liées au runtime HTTP, preuves par saut, restauration des états et index W6. | Contrôles d’empreintes et de rattachement sur la connexion WebStore. W6 indexe le run de découverte, avec une portée inférieure au registre des reçus de la mission. | **Conserver** écritures atomiques, lecteurs et portée W6. **Modifier** la lecture d’audit pour référencer navigations et reçus à leurs propriétaires, en évitant le double comptage. |
| [`attack/review/journal.py`](../../argos/backend/attack/review/journal.py), [`workflow.py`](../../argos/backend/attack/review/workflow.py), `workflow_v2.py`, [`snapshot.py`](../../argos/backend/attack/review/snapshot.py) | Décision opérateur, événements de tentative, têtes de chaîne, snapshots de la base et restitutions V2 en SQLite. Les journaux ont un chemin explicite. | Décisions et événements ont des chaînes distinctes. V2 persiste restitution, événement `ready` et tête dans une transaction. Un ancrage externe est nécessaire pour détecter le retour à une ancienne copie cohérente. La lecture du journal vérifie sa chaîne, avec un coût croissant. | **Conserver** schémas, chaînes, récupération, lecteurs et limites. **Fusionner** seulement les pointeurs dans la vue d’audit. Réutiliser le principe de copie SQLite cohérente de `snapshot.py` pour qualifier la sauvegarde. |
| [`attack/review/memory.py`](../../argos/backend/attack/review/memory.py) | SQLite par UID et mission. Capture, focus et oubli consultatifs, liés au journal, à la revue et au snapshot, avec d’anciens chemins absolus. | Vérification de chaîne et de tête, contrôles UID/modes/liens. `forget` est logique et explicite, avec conservation d’événement. Une mémoire ne vaut ni preuve ni résultat de mission. | **Conserver** l’isolation et le sens de l’oubli. **Modifier** l’inventaire pour matérialiser les dépendances de preuve. **Migrer** seulement les groupes de copies dont ces références sont résolues. |
| [`knowledge/registry.py`](../../argos/backend/knowledge/registry.py), [`storage.py`](../../argos/backend/knowledge/storage.py), `maintenance.py`, `search_index.py`, `vector_index.py` | Catalogue, originaux, versions, projections, historique de maintenance et index texte/vecteurs par collection. Les revues peuvent citer une version et une empreinte. | Contraintes de collection, UID, chemins et transactions. Les suppressions SQL observées sur index/représentations dérivées servent leur reconstruction. Une citation à une version épinglée peut survivre à une réindexation. | **Conserver** originaux, versions, provenance et transactions. **Modifier** l’inventaire pour distinguer source, version et index reconstruisible. **Supprimer éventuellement** un dérivé reproductible après vérification des références signifiantes et validation de la politique. |
| [`core/tool_registry.py`](../../argos/backend/core/tool_registry.py) | TOML administré, `ARGOS_TOOL_REGISTRY` ou chemin explicite, identité/version/SHA-256 et ressources locales. | Vérification du fichier, type et ressources enregistrées. L’identité courante du registre ne suffit pas à déterminer ce qui a effectivement été utilisé dans une ancienne tentative. | **Conserver** le registre. **Modifier** la projection pour référencer une identité effectivement vérifiée au lancement quand elle existe. **Fusionner** la représentation de l’identité en lecture, sans dupliquer le catalogue. |
| [`argos/data_paths.py`](../../argos/data_paths.py), [`data/`](../../data), [`attack/web/cli.py`](../../argos/backend/attack/web/cli.py), `attack/review/cli*.py`, [`api/routes/results.py`](../../argos/backend/api/routes/results.py) | Racine commune des données, création des zones, base de mission par défaut et chemins explicites. `ARGOS_RESULT_SOURCES` configure les sources autorisées de l’API. | Répertoires privés préparés par le résolveur. Les chemins explicites restent autonomes. La coexistence de plusieurs racines et de copies anciennes demande une cartographie des références. | **Conserver** le résolveur, les valeurs explicites et les sources API. **Modifier** l’inventaire et le catalogue de dossiers sans redéfinir les priorités. |
| [`benchmarks/`](../../benchmarks), `scripts/recon_qualification.py`, `.argos/qualifications`, `data/qualification`, `data/backups` | Référentiels Git, archives privées, coûts, essais, copies et manifestes. Le banc valide les empreintes M2.7 et M2.7.1. | Le Git versionne les référentiels et la documentation. Les preuves et paramètres privés suivent leurs manifestes. Une copie identique peut avoir des références différentes. Les sauvegardes historiques ne forment pas un gestionnaire général de restauration. | **Conserver** baselines, originaux et jeux de reproductibilité. **Fusionner** l’inventaire logique et **migrer** uniquement sur plan validé. Aucun retrait de copie par simple égalité d’empreinte. |
| `argos/backend/intel/osint/storage.py`, `argos/backend/consultation/{analyst,context}.py` | Base et rapports OSINT séparés. Mesures de durée consultatives calculées dans les composants concernés. | Les mesures ont leurs propres périmètres. Les sorties OSINT ont des règles métier et des chemins distincts. | **Conserver** stockage et services domaine. Ajouter des adaptateurs de lecture seulement lorsqu’un autre domaine démontre le besoin. |

## Doublons et pertes observés

- **Refus HTTP.** `WebStore.deny` enregistre ID de requête, mission, code et
  date, puis supprime les lignes anciennes lors de cette même transaction.
  Une mission bruyante peut évincer les refus d’une autre mission partageant
  la base. Ce chemin ne stocke pas l’URL. Les lignes déjà évincées ne sont
  récupérables que depuis une sauvegarde qui les contient. Le compteur
  historique doit donc porter une indication de fenêtre ou d’indétermination.
- **Snapshots Recon.** Un SHA valide protège le contenu actuel, sans
  restaurer les révisions remplacées. La complétude des marqueurs
  intermédiaires dépend du run. Il faut distinguer l’état du rapport courant,
  les transitions conservées et celles que l’archive ne permet pas d’attester.
- **Journaux fragmentés.** Le même mot « décision » désigne la politique,
  l’éligibilité du plan, la décision opérateur ou la récupération d’un job.
  Les identifiants naturels se recoupent par mission, job, run ou reçu.
  Fusionner leurs tables perdrait la sémantique et déplacerait les transactions.
- **Commandes et preuves.** La preuve native peut fournir les arguments,
  l’empreinte et le code de sortie. Les reçus HTTP fournissent plutôt des
  références à une demande/configuration/profil et une représentation
  expurgée. L’export transverse doit porter leur nature et leur disponibilité.
- **Coûts.** Le banc historique mesure des phases et le CPU des enfants
  agrégé. Le RSS est un pic par processus observé. Les intervalles entre
  marqueurs de fin ne mesurent pas une durée native. Les chronomètres des
  lecteurs et de la consultation mesurent leurs propres opérations.
- **Suppressions métier.** L’oubli Memory est logique. Les opérations de
  reconstruction Knowledge retirent des dérivés sous transaction. L’écrêtage
  HTTP est une suppression de données d’audit primaires. L’inventaire doit
  représenter ces trois cas différemment.

## Inventaire local vérifié

| Emplacement présent | Observation et limite |
| --- | --- |
| `data/` | Environ 25 Gio alloués, dont 24 Gio sous `ollama/` et 1,3 Gio sous `qualification/`. Git suit le README et neuf fichiers de squelette. Un fichier de type base détecté sous `missions/` à la profondeur inspectée. La présence du répertoire de mission ne prouve pas que tous les consommateurs convergent vers un catalogue unique. |
| `.argos/` | Environ 4,1 Gio alloués, dont 3,8 Gio sous `benchmarks/` et 78 Mio sous `qualifications/`. Les sources historiques couvrent aussi des outils et configurations. |
| `data/qualification/recon/` et `.argos/qualifications/` | Les 135 fichiers M2.7 et 176 fichiers M2.7.1 vérifient **dans les deux emplacements** les mêmes manifestes épinglés par le corpus Recon V2. La vérification ne couvre pas les fichiers hors manifestes. |
| `data/backups/m351-migration/` | Dossier et inventaire privés présents. Le lot M3.5-C.1 documente 729 empreintes et 59 vérifications SQLite au moment de sa migration. Ce bilan est historique. Les restaurations de ces sauvegardes n’ont pas été rejouées pendant l’audit. |
| `~/.local/share/argos/` | Environ 18 Gio alloués. Installations Ollama, anciennes qualifications et outils réseau présents. La racine par défaut hors clone `~/.local/share/argos/data` n’a pas été observée sur cet hôte. La configuration effective d’un service peut pointer ailleurs. |

Les tailles sont des ordres de grandeur issus de `du -h -d 1` sur cet hôte,
sans addition des racines pour une estimation de migration. Les archives
privées n’ont pas été inscrites dans Git. Aucun accès aux cibles ni
vérification de contenu non nécessaire à ces contrôles.

Le [stockage M3.5-C.1](../product/M351_DATA_ARCHITECTURE.md) décrit les
copies et dépendances historiques. La [fiabilité M3.5.10](../product/M3510_WORKFLOW_RELIABILITY.md)
documente la restitution V2 atomique, les reprises et les trous des
anciennes tentatives. [Recon V2](../product/RECON_V2.md#m43c--restitution-et-traçabilité)
fixe la filiation, la couverture partielle et les mesures à préserver.
