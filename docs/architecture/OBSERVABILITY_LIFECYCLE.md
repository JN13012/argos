# M4.3d.0-B — Observabilité, audit et cycle de vie des données

**Architecture validée.** Ce document fixe le contrat de conception
et les portes de qualification consolidés en R&D.7. L’[audit de l’existant](OBSERVABILITY_LIFECYCLE_AUDIT.md)
établit les sources canoniques, les limites et les changements envisagés.
L’[ADR accepté](adr/0008-observability-lifecycle.md) porte les arbitrages.
Les statuts de livraison sont dans la [roadmap](../product/ROADMAP.md).
Le [rapport C.1](OBSERVABILITY_C1_QUALIFICATION.md) porte la qualification
de la lecture fédérée et la première mesure de coût. Le [dossier E](OBSERVABILITY_E_QUALIFICATION.md)
décrit les commandes d’archive, les vérifications de restauration et
les limites observées du pilote SQLite par mission. Le
[bilan F](OBSERVABILITY_F_QUALIFICATION.md) consigne les contrôles de
réconciliation et la recommandation de maintenir SQLite partagé.

## Frontières et flux

L’observabilité restitue des faits produits par un composant. Une
justification méthodologique explique le choix d’une tâche, une décision
de politique enregistre son admission ou son refus. L’état d’exécution
établit sa progression effective. Le résultat natif, son interprétation
et sa restitution sont trois objets liés par des références vérifiables.
L’absence d’un objet ou d’un lien reste explicite. Le socle commun n’a
aucune autorité sur le périmètre, les budgets, les décisions ou la reprise.

```mermaid
flowchart LR
    A["Tâche et choix existants"] --> P["Policy Engine existant"]
    P --> W["Composant propriétaire"]
    W --> S["État, reçus et preuves canoniques"]
    P --> V["Adaptateurs de lecture"]
    S --> V
    W --> M["Mesures au point de supervision"]
    M --> V
    V --> J["Chronologie vérifiée et rapports"]
    S --> I["Inventaire et dépendances"]
    J --> I
    I --> L["Plan de cycle de vie"]
    L --> H["Validation opérateur"]
    H --> B["Archive, restauration ou suppression autorisée"]
```

Les flèches vers les lecteurs représentent des accès en lecture seule.
Un refus de politique peut terminer la chronologie avant toute exécution.
Une sortie présente avec une interprétation interrompue reste disponible
sous son type d’origine. Une absence de lien empêche d’affirmer la filiation.
Le CLI, l’API et le dashboard futurs consomment les mêmes services et
appliquent chacun leurs contrôles d’accès. Ils sont hors de A/B.

### Arborescence cible minimale

Organisation validée pour C à E. Chaque fichier a un critère d’introduction et
les extensions métier restent avec leurs propriétaires.

```text
argos/
├── data_paths.py                        Résolveur commun et zones privées existantes
└── backend/
    ├── core/
    │   ├── observability/
    │   │   ├── contracts.py             Enveloppe, références, disponibilité, unités
    │   │   ├── journal.py               Écriture additive si nécessaire, lecture typée
    │   │   └── reporting.py             Chronologie et projection expurgée
    │   └── lifecycle/
    │       ├── inventory.py             Lecteurs autorisés, taille et dépendances
    │       ├── policy.py                Épingles, règles et plan simulé déterministe
    │       └── archive.py               Manifestes, export et restauration en E
    ├── attack/{pentest,recon,web,review}/ Adaptateurs et extensions du domaine
    ├── knowledge/                        Versions, index et adaptateur d’inventaire
    └── api/                              Composition des services à terme
```

La corrélation réutilise d’abord les identifiants naturels, en mémoire et
dans la vue. Le format, l’expurgation et le calcul de métriques tiennent
dans les modules ci-dessus tant qu’un deuxième consommateur ne justifie
pas leur séparation. L’archivage et la migration partagent un format de
manifeste. L’application d’un plan destructif pourra recevoir un module
distinct quand les garde-fous seront qualifiés. Aucune dépendance Core →
adaptateur métier n’est introduite. Le couplage déjà constaté dans
MissionStore constitue une dette distincte du pilote.

## Contrats de données

La vérification distingue la pièce (occurrence, portée, empreinte,
génération, vérificateur et résolution), l’effet métier et l’export
lié au snapshot. Les lecteurs propriétaires attestent leurs invariants.
Une empreinte vérifie l’intégrité relativement à une référence de
confiance. L’effet conserve le verdict de son oracle. Une référence
indisponible, incohérente ou historique non attestée reste explicite.
L’export peut être obsolète ou incomplet. [Contrat W6](../product/WEB_CLIENT_REPORT.md)

### Événement v1

Une identité stable associe un événement à sa source. La séquence est
locale au flux du producteur. Les horloges UTC aident à la lecture, et les
liens parent/source établissent la causalité. Pour les anciens flux, un
ordre indisponible reste inconnu. Les lectures doivent être paginables.

| Champ | Type et règle proposée |
| --- | --- |
| `schema_version`, `event_type` | Version d’enveloppe et type fermé. Évolution additive dans v1, nouveau lecteur pour une rupture. |
| `event_id`, `source`, `sequence` | UUID pour une nouvelle écriture. Pour une projection historique, identité stable dérivée du type de source, de sa clé et de son emplacement logique, sans remplacer l’ID source. Séquence monotone par flux quand attestée. |
| `scope`, `mission_id`, `task_id`, `run_id`, `attempt_id`, `parent_event_id` | Identités existantes, typées par rôle. Le périmètre qualifie l’espace local autorisé. Mission obligatoire pour un fait de mission. Une opération globale utilise un périmètre distinct. Un identifiant historique manquant porte son motif. Une nouvelle tentative a une identité propre. |
| `component_id`, `agent_id` | Identifiant stable du producteur et identité d’agent attestée. Un composant déterministe peut déclarer l’agent non applicable. |
| `recorded_at`, `occurred_at` | Dates UTC distinctes selon la source. Aucune durée native déduite d’une projection tardive. Durée monotone mesurée localement si disponible. |
| `category`, `stage`, `state`, `reason_code` | Catégorie et stade, état observé et motif stable. Les états métier gardent leur vocabulaire dans l’extension. |
| `objective_ref`, `rationale_ref`, `policy_ref`, `observations`, `configuration_ref`, `budget_ref` | Références typées. L’objectif et la justification existent seulement si le composant les a écrits. La justification ne se déduit ni de l’action ni d’une réponse de modèle absente. |
| `execution_ref`, `tool_ref`, `arguments_ref`, `output_refs`, `receipt_refs`, `interpretation_ref`, `report_refs` | Références canoniques ou absence typée. Identité/version/empreinte issues de la tentative observée. Arguments effectivement préparés, soumis et confirmés au lancement distingués lorsque la source le permet. Code de sortie et erreur restent sur le résultat propriétaire. |
| `measurements`, `extension` | Mesures bornées et extension typée `{namespace, version, data}`. Métriques spécifiques déclarées par le composant. Aucun champ libre recopié depuis la cible. |

Une référence indique `kind`, périmètre, identifiant opaque, version du
vérificateur et SHA-256 lorsqu’il existe. Statuts possibles
`verified`, `recorded_unverified`, `unavailable` et `not_applicable`.
Un champ absent porte un motif parmi `historical_missing`,
`not_recorded`, `interrupted`, `redacted`, `outside_snapshot` ou
`unresolved_reference`. Une empreinte incohérente déclenche une erreur
d’intégrité. Une référence connue sans empreinte peut être présentée
comme enregistrée sans être annoncée vérifiée.

Pour les nouveaux flux, le minimum d’audit est défini par stade.
Une autorisation/refus a sa source de politique, un dispatch attesté a
l’identité d’exécution, et une fin attestée a son état et sa preuve ou un
motif d’absence. Une tentative interrompue peut n’avoir ni code retour ni
résultat natif. Une décision de cycle de vie possède son identité
d’opérateur vérifiée et le condensat du plan approuvé. Les événements
de consultation référencent les arguments d’analyse et la restitution
seulement dans le périmètre autorisé. Un lecteur plus ancien peut marquer
une extension inconnue et conserver la référence source.

Exemple de projection historique, condensée aux champs pertinents pour
une tentative interrompue.

```json
{
  "schema_version": 1,
  "event_type": "execution.transition",
  "category": "audit",
  "stage": "execution",
  "state": "interrupted",
  "reason_code": "runtime_lost",
  "mission_id": "5ff2b3b2-68cc-4061-9ab2-c30d090f7668",
  "run_id": "65b2026c-9768-44a5-a7d8-8ccfec441ab9",
  "source": {"kind": "job_event", "id": "42", "status": "recorded_unverified"},
  "rationale_ref": {"status": "unavailable", "reason": "historical_missing"},
  "output_refs": [{"status": "unavailable", "reason": "interrupted"}],
  "measurements": [
    {"name": "worker_duration", "unit": "ns", "scope": "worker",
     "status": "unavailable", "value": null, "reason": "interrupted"}
  ]
}
```

### Mesures et protection des écritures

Chaque mesure porte `name`, `value`, `unit`, `scope`, `source` et
`status`. Les unités communes sont nanosecondes monotones pour la durée,
microsecondes CPU utilisateur/système, octets pour la mémoire ou les
volumes, et compteurs entiers. Conserver la distinction attente/lancement/
supervision/traitement/restitution. Un CPU de processus, un CPU d’arbre
et un CPU de mission restent trois mesures différentes. Un pic RSS par
processus ne se somme pas en pic de mission. Une mesure indisponible ne
vaut jamais zéro. Les profils de mesure documentent l’horloge, la
plateforme, la granularité et l’instance de qualification.

Les adaptateurs projettent d’abord les événements déjà persistés. Ajouter
une ligne canonique seulement pour un fait absent, comme une transition
Recon non conservée. Pour un fait obligatoire, état et événement sont
validés dans la transaction propriétaire. Les lecteurs de preuve ne
valident jamais un second commit indépendant comme condition de
correction. À défaut d’une transaction commune, une projection est
reconstruisible, ou une publication idempotente s’appuie sur un marqueur
transactionnel existant. La panne d’un export ne déclenche pas de rejeu
de la tâche. Une panne de persistance des faits obligatoires remonte au
propriétaire avec ses mécanismes existants de dégradation et de reprise.
Les faits déjà enregistrés restent consultables même si une vue échoue.

| Moment où la persistance obligatoire échoue | Conduite attendue |
| --- | --- |
| Avant l’écriture préalable à un effet | Refuser l’admission et signaler l’indisponibilité sur le canal opérateur disponible. |
| Après un effet possible, avec commit indéterminé | Arrêter la voie concernée, signaler les inconnues et refuser un succès terminal non attesté. Réconcilier après rétablissement, sans rejeu implicite. |
| Après commit, avant accusé ou projection | Relire état et reçu par leur identité. Republier la projection de façon idempotente. |
| Échec d’une projection ou d’un diagnostic facultatif | Préserver les faits commis et signaler l’indisponibilité au consommateur. |

Le diagnostic opérateur est minimal et expurgé. Sa disponibilité est
distincte de celle de l’audit durable. Les portes E/F couvrent notamment
disque plein, lecture seule, erreur d’IO, contention et deux reprises.

Par défaut, la projection contient des codes, identifiants et empreintes
de preuve déjà autorisées. Arguments exacts, paramètres, valeurs de query,
en-têtes, corps, prompts, stderr et chemins clients restent dans leur
source privée si le domaine les conserve. Appliquer une liste de champs
autorisés à l’entrée et à l’export. Ne pas utiliser de SHA public d’un
secret de faible entropie comme substitut à l’expurgation. Les erreurs de
validation et de journalisation ne recopient pas la valeur rejetée.

### Audit, Trace, Metrics et Debug

| Catégorie | Politique proposée |
| --- | --- |
| Audit | Décisions et actions vérifiables. Obligatoire indépendamment du niveau de log, sans échantillonnage. |
| Trace | Étapes significatives et relations de workflow. La filiation nécessaire à l’audit est persistante. Les détails non probants sont bornés, avec pertes comptées. |
| Metrics | Mesures liées à la tentative et à leur périmètre. Pas de cible, URL, arguments ou identifiant à forte cardinalité dans un agrégat global. |
| Debug | Diagnostic technique ciblé, opt-in par composant et durée. Stockage privé borné. Aucun octet non expurgé par activation d’un niveau. |

`ERROR` signale un échec, `WARN` une dégradation, `INFO` un jalon
opérationnel bref. `DEBUG` ajoute le diagnostic ciblé. `TRACE` est réservé
à un écart précis non expliqué en DEBUG, sur un composant et une fenêtre
courte, avec quotas en octets et événements. L’interrupteur global ne
change ni les événements obligatoires ni les protections existantes.
L’arrêt d’une capture en cas de plafond enregistre un compteur de
détails omis. L’épuisement de l’espace déclenche une alerte locale et
le comportement de sûreté du propriétaire. Il ne lance aucun nettoyage
de preuves. CPU, pic mémoire et octets de debug sont mesurés séparément
avec et sans activation.

## Stockage et cycle de vie

Les bases SQLite et frontières transactionnelles existantes restent
la référence. Le pilote de séparation physique vient en E, sur copies et
missions synthétiques nouvelles. Le schéma représente cette hypothèse.
La topologie est arbitrée après F sur résultats équivalents, notamment
en contention, coût des auxiliaires et restauration sélective. Évaluer
les optimisations locales avant toute bascule. Un répertoire privé par mission isole
la manipulation opérationnelle d’une mission sur disque. L’isolation
entre utilisateurs exige aussi les contrôles d’identité et d’accès.
Le catalogue global ne contient aucun secret, cible détaillée ou contenu
client. Il est reconstructible, avec pagination et clé d’espace de
travail. S’il est absent, le lecteur peut retrouver une mission connue
par sa racine autorisée et vérifier sa base canonique.

```text
ARGOS_DATA_HOME/
├── missions/
│   ├── index.sqlite3             Catalogue reconstructible et versionné
│   ├── <uuid>/
│   │   ├── mission.sqlite3        État, preuves SQL, audit et mesures liées
│   │   └── artifacts/             Fichiers bornés et référencés si présents
│   └── missions.sqlite3          Base actuelle de référence
├── qualification/, backups/     Archives protégées, manifestes et sauvegardes
├── memory/, knowledge/            Stockages existants par UID ou collection
├── skills/, learning/, profiles/  Zones existantes
├── ollama/                        Runtime et modèles administrés
└── cache/, tmp/                   Zones facultatives et reconstructibles
```

Les rapports peuvent être des artefacts typés. Une base de métriques ou de
traces par mission ajouterait de la coordination de sauvegarde et des
frontières de crash. La base unique par mission est donc l’hypothèse à
tester. Les journaux de revue explicites, Memory et Knowledge gardent
leur séparation pendant le pilote. Les chemins explicites
`--db`, `--journal`, `ARGOS_MEMORY_HOME`, `ARGOS_LLM_HOME` et les
sources API restent valides. La correspondance d’un chemin externe doit
être déclarée, validée et résolue par adaptateur, sans parcours du disque
hors racines autorisées.

### Contrats d’inventaire et d’opération

- **Entrée d’inventaire.** ID opaque, racine autorisée, chemin relatif,
  classe, appartenance/UID, état, dernière activité métier, taille
  logique et allouée, format/version, identifiants de mission et de
  sauvegarde, état de vérification et références. Relever le propriétaire
  métier, le schéma, la génération ou la tête, le dernier writer attesté
  avec sa source, et deux verdicts de compatibilité, lecture et écriture,
  pour les versions examinées. Déclarer le périmètre et le motif des
  inconnues. Les liens et fichiers
  SQLite auxiliaires comptent dans la description. L’activité inconnue
  bloque le nettoyage. Un orphelin est un candidat à examiner quand
  l’inventaire des dépendances est incomplet.
- **Dépendance.** Source, destination, type et identifiant stable,
  empreinte attendue, portée, état de résolution et motif de blocage.
  Inclure les liens de mission à revue, mémoire et preuve, les citations
  Knowledge, les baselines et anomalies, les manifestes et le chemin
  historique. Une référence non résolue bloque le retrait.
- **Épingle.** Objet, raison, auteur, moment et, si justifié, événement
  de résolution. Les politiques par classe et épingles sont des
  métadonnées d’autorité, séparées du catalogue reconstructible. Elles
  doivent être sauvegardées et restaurées. Le manifeste privé par espace
  local reste un candidat. En D, inventaire et simulation lisent les
  protections disponibles. Leur persistance relève d’une opération
  distincte.
- **Plan versionné.** Identité, auteur, racines et génération d’inventaire,
  version de politique, entrées candidates, dépendances bloquantes,
  état actif/protégé, tailles estimées, effets et SHA-256 canonique.
  La simulation est en lecture seule. Un changement de preuve, de
  protection ou d’activité invalide le plan au moment de l’application.
- **Manifeste d’archive/import.** Identité, format, origine, versions et
  commit, liste des fichiers avec tailles/empreintes et identifiants
  canoniques, références internes et externes, états et vérificateurs
  requis. Un paquet compressé porte aussi les bornes de décompression.
  Une collision d’identité de contenu différent est explicite et
  bloquante. Une copie identique peut être rattachée à la même identité.

```mermaid
flowchart LR
    R["Racines et lecteurs autorisés"] --> I["Inventaire et références"]
    I --> P["Règles et épingles"]
    P --> D["Simulation et plan haché"]
    D --> A["Approbation liée au plan"]
    A --> V["Vérification des préconditions sous verrou"]
    V --> X["Opération explicite et journalisée"]
    X --> C["Contrôle ou restauration isolée"]
```

L’inventaire distingue export logique, paquet restaurable et sauvegarde.
Un export peut être expurgé et incomplet sur les preuves privées. Un
paquet restaurable doit fournir la fermeture déclarée de ses dépendances,
avec des références externes validées. Une sauvegarde est vérifiée, puis
rejouée dans une zone isolée avant d’être reconnue restaurable. Ne pas
suivre de liens symboliques ni franchir les racines. Un import valide
chemins relatifs, formats, tailles, empreintes et espace avant installation.
La sélection ou la copie d’un paquet n’active aucune mission.

Le catalogue de sauvegardes distingue `created`, `verified`,
`restore_tested` et `failed`, avec dates, emplacement autorisé et
empreinte du manifeste. Planification, destination, chiffrement et clé
de restauration relèvent du profil opérateur. La présence d’une copie
sur le même volume ne démontre pas la survie à la perte de ce volume.
Le mainteneur du domaine atteste identité et dépendances. L’opérateur
approuve le périmètre et porte la garde des copies et des clés. Pour une
copie hors du périmètre de confiance local, qualifier une protection
chiffrée et une garde de clé séparée avant de l’annoncer restaurable dans
ce profil. Tester les oublis Memory au rétablissement. Une copie dont les
oublis restent à concilier est maintenue hors usage de Memory.

### Politique de conservation à valider

| Classe | Règle |
| --- | --- |
| Missions clients | Conservation selon les engagements applicables. Suppression explicitement autorisée. Protection renforcée et inventaire des copies à examiner. |
| Missions de test | Suggestion après **30 jours d’inactivité**. Une mission active, interrompue, épinglée ou référencée est exclue du nettoyage. |
| Benchmarks de référence | Protection permanente par défaut, y compris leurs dépendances. |
| Décisions, commandes, observations, preuves et rapports probants | Conservation avec la mission, dans leurs stores canoniques. |
| Métriques | Conservation avec la mission et les qualifications qui s’y réfèrent. |
| DEBUG et TRACE diagnostiques | Durée configurable, sans effacement automatique par défaut. Une trace probante suit la mission. |
| Anomalies ouvertes | Protection jusqu’à résolution et validation humaine documentées. |
| Memory Engine | Oubli/suppression explicites suivant le contrat. La purge physique et le traitement des sauvegardes nécessitent une décision distincte. |
| Knowledge Engine | Versionnement et conservation contrôlée des originaux et versions, protection des versions citées. |
| Modèles IA | Suppression manuelle, après vérification des références et des besoins de reproductibilité. |
| Caches et temporaires reconstructibles | Automatisation envisageable seulement dans des zones désignées, avec qualification, activation explicite et verrou d’utilisation. Un fichier inconnu n’est pas un cache. |
| Sauvegardes | Aucune suppression automatique par défaut. Vérifier les dépendances et la restaurabilité avant retrait. |

L’application d’un plan destructif exige une autorisation explicite puis
une nouvelle vérification d’intégrité, d’activité et de dépendances sous
verrou. Les garde-fous prévalent sur l’âge et le manque de place. La
suppression d’un objet persistant utile doit rester une opération
manuelle. Les cas impossibles à classer sont protégés jusqu’à examen.

## Compatibilité, migration et retour arrière

D inventorie sans mutation. Une compatibilité d’écriture inconnue ou
une divergence bloque la réouverture en écriture et le retrait. L’ancien
processus utilise une copie vérifiée en lecture seule, séparée de la
génération récente. La protection dépend d’une barrière d’ouverture
effective à éprouver en E/F avec les binaires concernés et les accès
concurrents. Un marqueur coopératif seul ne fournit pas cette barrière.

E/F éprouve sur copies quatre cas de retour pré-C.2. Le corpus couvre
l’écrêtage HTTP global après plus de 1 000 refus répartis sur deux missions, ancienne
finalisation HTTP sans mesure, snapshot Recon modifié sans nouvelle
révision et création d’un run Recon sans tête. Revenir au lecteur courant
après chaque cas. Le label `post_retention` ne suffit pas à établir la
complétude. Sans référence fiable, elle reste indéterminée. La mesure
HTTP absente n’identifie pas à elle seule son writer. En Recon, vérifier
snapshot, révisions et tête et signaler les runs dont l’historique reste
non attesté. [Analyse statique](../research/references/artex/OBSERVABILITY_LIFECYCLE.md#retour-aux-writers-pré-c2)

1. **Déclarer les sources.** Partir de la cartographie
   [M3.5-C.1](../product/M351_DATA_ARCHITECTURE.md). Ajouter par racine
   les identifiants, permissions, périmètres, dépendances internes et
   externes, chemins historiques et manifestes. Identifier les journaux
   actifs et bloquer la migration si état ou référence sont indéterminés.
2. **Sauvegarder et préparer.** Suspendre les écritures pour la bascule
   et vérifier les propriétaires/verrous. Pour SQLite, réutiliser une
   copie cohérente via l’API de sauvegarde comme dans
   [la revue](../../argos/backend/attack/review/snapshot.py), ou copier
   une base fermée après contrôle des fichiers auxiliaires. Prévoir
   l’espace source, staging, archive et restauration sous quotas. Générer
   le manifeste avant tout changement de lecture. Les sources historiques
   restent disponibles.
3. **Copier, migrer les copies et comparer.** Transformer les copies avec
   une version de schéma précise, un journal de progression idempotent
   et une résolution stable des chemins. Conserver les IDs et empreintes
   métier même si la représentation physique change. Contrôler les
   fichiers immuables par SHA-256 et les bases par `integrity_check`,
   `foreign_key_check`, compatibilité des lecteurs, graphe des dépendances
   et comparaison des décisions, têtes, reçus, rapports et métriques.
   Ne pas réécrire les chaînes historiques pour remplacer un chemin.
   Pour une base multi-missions, définir une liste de tables par version
   et extraire la fermeture des relations d’une mission. Les relations
   implicites (champs JSON et chaînes partagées) sont vérifiées à part
   des clés étrangères SQL. Un journal qui chaîne plusieurs missions
   reste intact dans son unité d’archive et est référencé depuis les
   nouvelles vues. Un format inconnu reste importable comme archive
   opaque, sans présumer sa compatibilité d’exploitation.
4. **Tester la restauration puis basculer.** Restaurer dans une racine
   indépendante, vérifier les protections, lecteurs historiques et absence
   de rejeu. Piloter par sélection explicite de la racine. Renommer sur le
   même volume ou basculer le pointeur une fois les préconditions revérifiées.
   Documenter version active, manifeste et responsable d’acceptation.
5. **Revenir en arrière.** Avant nouvelle écriture, repointer sur la source
   vérifiée. Après écriture, figer et sauvegarder le nouvel état avant tout
   retour. Si les nouveaux événements ne sont pas intégrables à l’ancien
   format, préserver la branche de données et rouvrir l’ancienne vue en
   lecture seule jusqu’à décision. Simuler les coupures avant et après la
   bascule, y compris un espace disque insuffisant. Tout retrait d’un
   lecteur ou d’une copie survient dans une décision séparée après F.

### Continuité en cas de pause

Versionner dans Git l’ADR, les versions de contrats, la roadmap, les
résultats agrégés, les anomalies et leurs hypothèses. Pour chaque
qualification garder un manifeste privé associant commit, corpus,
environnement, commandes expurgées, versions, lecteurs et références de
preuves. Les mesures originales et les sauvegardes restent dans leurs
dossiers privés. Au redémarrage, vérifier le manifeste, les dépendances
et la liste d’anomalies avant tout nouvel essai. Les états interrompus
et les données historiques indisponibles restent explicites. La
documentation et les instruments existants portent ce dossier de
reprise sans nouveau moteur de mémoire.

## Risques techniques et dépendances

| Risque | Réponse et condition |
| --- | --- |
| Rupture d’atomicité par double écriture | Conserver les transactions propriétaires et vérifier contiguïté, crash et reprise avant de faire autorité. |
| Rupture de liaisons par chemin absolu, lien ou UID | Inventaire explicite, résolveurs versionnés et restauration isolée. Validation distincte des copies et de leurs références. |
| Charge disque après arrêt de l’écrêtage HTTP | Mesurer la croissance des refus sur données synthétiques, protéger la réservation d’espace et tester la panne disque. Aucune éviction silencieuse. |
| Faux rapprochement de missions ou exposition de secrets | Identité et mission obligatoires au rapprochement, chemins relatifs validés, expurgation par liste positive, fixtures à canaris et tests de collision. |
| Agrégats incomplets après crash, PID réutilisé ou comparaison de métriques incompatibles | Mesure au point de supervision propriétaire, tentative liée, unités et périmètre explicites, raisons d’indisponibilité. |
| Chaîne intérieure cohérente après retour à une ancienne copie | Manifeste vérifié et tête de référence hors de la base lorsque cette menace est couverte. Définir la garde et la rotation du support. |
| Croissance du temps de lecture des journaux ou du nombre de bases | Index paginé, isoler le coût de vérification de chaîne, limiter les fichiers ouverts et comparer l’index à la source sur corpus distribué et mission volumineuse. |
| Effacement prétendu de données encore dans une sauvegarde | Séparer oubli logique, retrait de stockage actif et obligations sur copies. Aucun mandat de purge déduit du calendrier. |

## Portes de qualification proposées

Les critères fonctionnels s’appliquent au périmètre annoncé. Les cibles
chiffrées de performance restent des hypothèses à valider en F. Mesurer
sur hôte documenté avec mêmes corpus, quotas, versions et garanties.
Consigner ressources du superviseur et de l’arbre natif, VRAM résidente
et de pointe si applicable, espace de pointe et contention. Fixer budgets
absolus, gain minimal et protocole après le pilote de mesure et avant
la comparaison décisionnelle.

Les 30 répétitions de référence permettent une description du p95. En
rang empirique supérieur le p95 est alors la 29e valeur. Avec des
observations indépendantes continues et stationnaires, le maximum reste
sous le vrai p95 avec une probabilité de `0,95^30`, environ 21,5 %.
Dimensionner la campagne selon la dispersion et l’incertitude requise.
Séparer froid et chaud, alterner les candidats, publier effectifs,
échecs et timeouts avec leur dénominateur, et préciser censure et
dépendances. Rapporter l’intervalle ou les limites d’inférence.
L’arbitrage reste ouvert si l’incertitude traverse la porte convenue.

| Dimension | Critère vérifiable |
| --- | --- |
| Événements obligatoires | 100 % des transitions attendues sur refus, succès, annulation, interruption et panne disque. Un événement manquant ou dupliqué dans le périmètre qualifié échoue. La conduite sur erreur distingue un état indéterminé d’un fait durable. Forcer plus de 1 000 refus répartis entre deux missions et vérifier l’intégralité des nouveaux refus. |
| Références et cohérence | 100 % des références déclarées vérifiées sont résolues et revalidées. Remplacement d’empreinte, inversion de tentative et association inter-mission sont refusés. État, autorisation et reçu restent cohérents sur tous les cas. |
| Confidentialité et isolation | Zéro canari dans audit exporté, métriques, debug, erreurs et vues non autorisées. Zéro ouverture hors racine ou lecture croisée sur fixtures d’UID, liens, collisions et permissions. |
| Récupération | Injecter une coupure avant, pendant et après les commits et la bascule. Aucune perte de fait obligatoire déjà commis, aucun lancement implicite et aucun état terminal sans son reçu ou motif attesté. Comparer les lectures après deux reprises. |
| Suppression | Zéro mutation en simulation et zéro retrait sans autorisation liée à un plan encore valide. Les actifs, interrompus, protégés, référencés et dépendances inconnues bloquent tous. Tester pression disque et restauration sur copie. |
| Compatibilité | 311 empreintes historiques conformes et parité des sorties de contrôle M3.5.10/M4.3c sur les mêmes archives. Les champs absents restent explicitement indisponibles. Tester les chemins explicites en lecture et rollback. |
| Coût de base | Cible de départ à négocier, p95 de durée et médiane CPU au plus +10 % sur traces obligatoires, pic RSS au plus +32 Mio par processus. Enregistrer octets par événement, croissance par mission et surcoût DEBUG/TRACE séparément. |
| Échelle | Charger 10 000 missions synthétiques et 1 million de références d’événement, avec une mission volumineuse à part. Évaluer la cible provisoire pour 100 dossiers à chaud (p95 ≤ 250 ms). Reconstruire l’index sans altérer les sources, et relever p95 à froid, mémoire, fichiers ouverts et espace par mission. |
| Réutilisation | Deux adaptateurs de familles différentes, Web/Pentest et revue consultative, passent le contrat commun avec leurs propres extensions. L’ajout de la seconde famille ne crée aucun nouveau store d’audit complet ni dépendance Core vers son domaine. |

## Séquencement et validation humaine

La [roadmap](../product/ROADMAP.md#séquence-de-consolidation-pentest) fixe
l’ordre des lots. Le [lot Recon V2](../product/RECON_V2.md#m43d0--observabilité-et-cycle-de-vie)
porte leurs livrables et critères de sortie. Le mainteneur prépare le
dossier reproductible. L’opérateur atteste la garde des données.
Le responsable produit accepte sur revue technique. L’opérateur valide
également la portée et la durée des traces, les accès, les exceptions
de conservation et les engagements applicables aux données client.
La qualification W8
ajoute une revue indépendante selon le
[plan Web](../product/WEB_PENTEST_PLAN.md#évaluation-et-portes-de-sortie).

Une référence indépendante gardée hors base peut couvrir la substitution
d’une ancienne copie intérieurement valide si cette menace est retenue.
Le choix du support, de la signature éventuelle et de la rotation dépend
du modèle de menace et des coûts d’exploitation. Une bascule, un retrait
d’original ou une opération destructive exige une décision explicite
distincte fondée sur les preuves du lot.
