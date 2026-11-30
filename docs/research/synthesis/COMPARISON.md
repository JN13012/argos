# R&D.4 — Comparaison architecturale globale

## Périmètre et méthode

La comparaison porte sur Argos à `ae96abc425de9f72fc7f7b72ac61414843225ccc`
sur `feat/m4-recon-coverage`, et sur les trois revues documentaires validées.

| Projet | Corpus et licence | Positionnement |
| --- | --- | --- |
| [ARTEX](../references/artex/README.md) | `becc47a58fa8859274a9fcd5cd9e599173f5445b`, AGPL-3.0 | Serveur de pentest avec orchestration, état partagé et gestion des preuves. |
| [Strix](../references/strix/README.md) | `aa66dc203809235d11a3d117a9f8d524a1d741ee`, Apache-2.0 | Pentest centré sur le run local, SDK d’agents et environnement Docker. |
| [Hermes](../references/hermes/README.md) | `3408c521e7f27cf40785dcf46a26e35142b26c02`, MIT pour le dépôt principal | Harness généraliste à plusieurs surfaces, extensible par plugins et fournisseurs. |
| [Argos](../../architecture/ARCHITECTURE.md#architecture-actuelle) | `ae96abc`, état du code et des lots au point de départ | CLI de mission et revue consultative locale. La boucle autonome générale appartient à la [cible](../../architecture/AGENTIC_CORE.md). |

Un mécanisme **implémenté** est rattaché à un chemin et à un support de
données. **Délégué** identifie une responsabilité confiée à une bibliothèque
ou à un service. Une **qualification** est toujours attribuée à un corpus,
une version, un protocole et ses limites. Les comparaisons de coût non
chiffrées décrivent des facteurs de charge et d’exploitation. La revue
ne mesure ni performance comparative ni aptitude au pentest client.
Elle utilise les études épinglées et vérifie le code Argos en lecture
statique. Aucun projet, outil ou test d’exécution n’a été lancé.

### Principes de décision pour Argos

- **Indépendance et local-first.** L’identité, le mandat, le cycle de
  mission et les preuves restent sous autorité Argos. Les données
  nécessaires à l’opérateur restent utilisables localement. Un service
  externe éventuel doit être évalué comme dépendance et destination de données.
- **Modularité et sobriété.** Privilégier les interfaces déjà utilisées,
  les formats vérifiables et les dépendances qualifiées. Évaluer CPU,
  RSS, VRAM, espace et coûts de maintenance sur un hôte documenté.
- **Sécurité et preuves.** Appliquer permissions, durée, effets, périmètre
  et arrêt hors du modèle. Préserver portée, intégrité, références,
  inconnues et résultats de non-régression. Un export dérivé ne devient
  pas propriétaire de la preuve.
- **Priorité produit.** La première offre reste le pentest web/API depuis
  le CLI. SOC, Forensic et Incident Response relèvent de priorités
  ultérieures. La consultation existante, les preuves et les qualifications
  acquises restent utilisables.
  [Scope](../../product/SCOPE.md) · [ADR 0008](../../architecture/adr/0008-observability-lifecycle.md)

## Matrice comparative

Les 17 lignes suivent l’ordre des inventaires
[ARTEX](../references/artex/COMPONENTS.md), [Strix](../references/strix/COMPONENTS.md)
et [Hermes](../references/hermes/COMPONENTS.md). Les éléments « cible » ou
« reporté » ne décrivent aucune capacité active d’Argos.

| Domaine | ARTEX | Strix | Hermes | Argos actuel et cible |
| --- | --- | --- | --- | --- |
| [Harness et multi-agents](#1-harness-et-multi-agents) | Orchestrateur Go et rôles métier, sessions Norma. | Coordination par run Python, cycle modèle et outils en partie délégués à Agents SDK. | Noyau Python généraliste, délégation et adaptateurs multi-surface. | Orchestration déterministe et revue V1/V2 consultative. Boucle LLM de mission et délégation générale à l’état de cible. |
| [Policy Engine](#2-policy-engine) | Règles, hooks, approbations et contrôles de destination. | Hooks de budget, garde LLM facultatif sur appels sélectionnés, périmètre présenté au modèle. | Admission du canal, contrôles d’action et identités runtime selon la surface. | Mandat et politiques Core/Web/Network appliqués par le code sur les parcours intégrés. Politique exhaustive de la mission autonome à qualifier. |
| [Interfaces outils et isolation](#3-interfaces-outils-et-isolation) | Catalogue de rôles, SDK, MCP, séparation de privilèges et frontière réseau de déploiement. | Schémas d’outils, SDK, MCP et Docker, sandbox et capture Caido distincts. | Registres d’outils/plugins et backends locaux, conteneurs ou distants. | Registre administrateur, adaptateurs et workers distincts HTTP, navigateur et réseau. Qualification dépendante de l’hôte et de la capacité. |
| [State Engine](#4-state-engine) | PostgreSQL relationnel et JSONB, graphes et migrations, transcriptions séparées. | Graphe JSON, sessions SQLite du SDK et autres fichiers du run. | SQLite par profil, lignées, routage et reçus worker, miroir historique facultatif. | SQLite propriétaire par domaine, transactions et chaînes vérifiables. Base canonique par mission envisagée en E. |
| [Evidence Engine](#5-evidence-engine) | Snapshots SQL, blobs SHA-256 et preuve de constat versionnée. | Métadonnées JSON, références Caido vérifiées sous condition et capture déléguée. | Reçus techniques de tour et publication, sans moteur de preuve de cible établi. | Reçus HTTP, preuves Pentest, références Recon et vérification W6. Couverture probante limitée aux capacités exercées. |
| [Context Engine](#6-context-engine) | Prompts et projections intégrés, digests du graphe et compaction via SDK. | Jinja, contexte compacté, session SQLite et sorties auxiliaires dans le sandbox. | Interface de contexte extensible, compaction et projections de session. | Préparation V1/V2 bornée sur preuves, mémoire et sources permises. Contexte d’une boucle de mission à l’état de cible. |
| [Knowledge Engine](#7-knowledge-engine) | Pack embarqué JSON de taxonomies traçables. | Skills et recherches déléguées, corpus documentaire canonique absent du périmètre. | Références de skills et recherche FTS5 d’historique, ingestion documentaire canonique non établie. | Collections et fragments versionnés, SQLite/FTS5, embeddings et vue NumPy. Pilote génératif non qualifié. |
| [Memory Engine](#8-memory-engine) | Transcripts JSONL, activité SQL et leçons contextualisées. | Historique intra-run SQLite/JSON et notes, service inter-missions gouverné non établi. | Notes Markdown par profil, historique SQLite/FTS5 et fournisseurs externes optionnels. | SQLite par UID/mission, capture vérifiée et contexte consultatif facultatif. |
| [Skill Engine](#9-skill-engine) | Fichiers Markdown, registre Norma, import et suivi d’usage SQL. | Registre local, Markdown/front matter et usage du run. | Registre, hub, édition, provenance et journal de curation. | Reporté. Les workflows et capacités typées existants restent les points d’entrée livrés. |
| [Learning Engine](#10-learning-engine) | Leçons déterministes, preuves rétractables et observation facultative. | Télémétrie et évaluation produit, moteur inter-runs non établi. | Revue et curation de notes/skills, journal JSONL et blobs, trajectoires séparées. | Cible soumise à évaluation indépendante et promotion humaine réversible. |
| [Fournisseurs LLM](#11-fournisseurs-llm) | Adaptateurs et pool, profils SQL, usage, taille et capture distincts. | Clients natifs/LiteLLM et SDK, télémétrie par tentative et usage JSON. | Registres et transports distincts, auxiliaires et compteurs SQL. | Ollama local pour revue et embeddings. Aucun routage de mission entre fournisseurs qualifié. |
| [Observabilité](#12-observabilité) | Logs asynchrones, activité, métriques et vues distinctes. | Journal par run, projections bornées et analytique produit optionnelle. | Logs rotatifs par profil, usage SQL et export OTLP facultatif. | Audit fédéré en lecture, refus, révisions et métriques de supervision C.2. Coût et périmètre des mesures à qualifier. |
| [Gestion du cycle de vie](#13-gestion-du-cycle-de-vie) | Paquet froid versionné, journaux et restauration SQL/fichiers, S3 optionnel. | Reprise de session, nettoyage au mieux du conteneur, ZIP de transfert de sources distinct. | Rétention de sessions, ZIP et snapshots SQLite, restauration et curation. | Racines privées, procédures locales et reprises par domaine. Inventaire transversal, paquet et pilote D–F à construire. |
| [Rapports](#14-rapports) | Markdown, JSON, CSV, ZIP et vérification de version des preuves. | Markdown, JSON, CSV, SARIF et PDF, écritures distinctes. | Exports de session et rapports de maintenance, livrable de pentest absent du corpus. | W6 Markdown et exports JSON versionnés vérifiés sur un snapshot. Couverture globale de capacité à étendre. |
| [API, CLI et frontend](#15-api-cli-et-frontend) | API et console Next.js, binaire serveur. | CLI, sidecar TUI Go et viewer local. Client cloud séparé. | CLI, gateway, dashboard, TUI, Desktop et ACP. | CLI métier. API FastAPI et frontend de consultation d’archives, sans lancement de mission. |
| [Configuration, installation et maintenance](#16-configuration-installation-et-maintenance) | Config, Compose/PostgreSQL, sauvegarde, clés et release. | Configuration typée, verrous, wheel et image à dépendances partiellement rolling. | `HERMES_HOME`, YAML, verrous, extensions et procédures de sauvegarde/upgrade. | `ARGOS_DATA_HOME`, catalogue administrateur, doctor, Python verrouillé et hôte Linux selon le worker. |
| [Tests et méthodologie de qualification](#17-tests-et-méthodologie-de-qualification) | CI déclarée, fixtures de stockage et protocole L3. | CI déclarée, tests ciblés et résultat XBEN historique de `v0.4.0`. | Contrats, lanes hôte et canaris, évaluations A/B bornées. | Suites déclarées, fixtures, archives et certains essais hôte historiques. Campagne autonome end-to-end et utilité humaine indépendante ouvertes. |

## Synthèse par composant

### 1. Harness et multi-agents

**Frontières et coûts.** ARTEX concentre la coordination dans son serveur
et réutilise Norma. Strix concentre l’état d’une exécution dans un dossier
et réutilise Agents SDK. Hermes propose davantage d’extensions et de
surfaces, avec une matrice de compatibilité plus grande. Ces approches
simplifient chacune l’assemblage dans leur domaine et ajoutent des
dépendances de cycle de vie. Un orchestrateur déterministe garde un coût
plus prévisible, avec un périmètre de décision plus étroit.

**Argos et qualification.** Le code appelle des capacités typées depuis
des parcours déterministes. La sélection V2 examine des références en
lecture consultative. La campagne A–F n’exerce aucune boucle LLM de
mission. Une interface indépendante reste une option à évaluer suivant
les mêmes critères pour tous les candidats. Les cas d’annulation,
révocation, état partiel et interruption doivent être attribués à un
propriétaire et à une frontière de commit.
[Pipeline Argos](../../../argos/backend/attack/recon/pipeline.py) ·
[Orchestration P1](../../../argos/backend/attack/pentest/adaptive_orchestrator.py) ·
[Revue V2](../../../argos/backend/attack/review/workflow_v2.py) ·
[Qualification M3.5.9](../../product/M359_WORKFLOW_QUALIFICATION.md#campagne-sur-archives)

### 2. Policy Engine

**Frontières et coûts.** ARTEX superpose contrôles applicatifs, règles de
destination et configuration d’hébergement. Strix ajoute un jugement
facultatif au chemin de certains appels, avec latence et confiance au
modèle en conséquence. Hermes distribue l’autorisation entre surfaces et
backends. Plus les points de contrôle se multiplient, plus leur couverture
et leurs incohérences potentielles doivent être vérifiées.

**Argos et qualification.** Les décisions Core et Web et le filtrage
réseau sont déterministes sur leurs périmètres. Les tests de politique
et de transport existants ont des conditions distinctes. Un périmètre
montré dans le contexte, un avis utilisateur ou une approbation de canal
n’a pas la même autorité que la permission appliquée au moment de l’effet.
Comparer les raisons de refus, la portée et les conditions de révocation.
[Politique Core](../../../argos/backend/core/policy.py) ·
[Politique Web](../../../argos/backend/attack/web/policy.py) ·
[Politique réseau](../../../argos/backend/core/network_policy.py) ·
[Contrat W2.1](../../product/WEB_HTTP_POLICY.md)

### 3. Interfaces outils et isolation

**Frontières et coûts.** ARTEX compose catalogue, transports et
déploiement. Strix s’appuie sur Docker et des interfaces du SDK, avec
permissions et montages dépendants du profil. Hermes accroît l’extension
par registres et runners. Le chemin local du compte utilisateur et une
isolation de processus de plugin exposent des droits différents. Ces
approches ajoutent versions de binaires, images, transports ou services
à maintenir. Le choix pertinent dépend du périmètre effectif de chaque
capacité.

**Argos et qualification.** Le registre d’installations administrateur et
les adaptateurs des workers existent. Les mécanismes Linux employés
déplacent l’exploitation vers les préconditions de l’hôte. Les essais
sans réseau, réseau de mission et navigateur qualifient des chemins
spécifiques. Un nouveau connecteur nécessiterait sa propre preuve de
capacité, d’isolement et de dégradation explicite.
[Registre](../../../argos/backend/core/tool_registry.py) ·
[Worker](../../../argos/backend/core/network_worker.py) ·
[Contrôles navigateur](../../../argos/backend/core/browser_sandbox.py) ·
[Essais hôte](../../product/WORKER_ISOLATION.md#qualification-exécutée) ·
[Réseau de mission](../../product/MISSION_NETWORK.md)

### 4. State Engine

**Frontières et coûts.** PostgreSQL facilite les jointures centrales
d’ARTEX et impose une exploitation SQL et des sauvegardes coordonnées.
Strix facilite l’inspection par run, avec une cohérence à établir entre
fichiers. Hermes explicite ses contrats de store et de filiation dans
une base par profil, avec migrations et index. Un store local réduit les
services et déplace le risque vers contention, compatibilité de writer,
copie de base active et coordination des fichiers annexes.

**Argos et qualification.** La restitution V2, son événement `ready`
et la tête du journal sont commis ensemble. C.2 rattache les révisions
Recon à leur instantané et les événements HTTP à leurs transactions.
Les bases séparées gardent des autorités et lecteurs distincts.
La topologie par mission reste une hypothèse à comparer sur copies.
[Journal](../../../argos/backend/attack/review/journal.py) ·
[Restitution V2](../../../argos/backend/attack/review/workflow_v2.py) ·
[Store Recon](../../../argos/backend/attack/recon/store.py) ·
[Fiabilité M3.5.10](../../product/M3510_WORKFLOW_RELIABILITY.md#qualification) ·
[Décision de stockage](../../architecture/adr/0008-observability-lifecycle.md)

### 5. Evidence Engine

**Frontières et coûts.** ARTEX matérialise les pièces associées au constat
avec vérification de contenu, au coût d’un store de blobs et d’une collecte
d’orphelins. Strix allège le paquet local par référence au projet Caido, ce
qui rend sa résolution dépendante du producteur. Hermes démontre des
reçus internes d’état et de génération. Ces reçus ont une utilité pour
la fiabilité d’une publication, avec une portée différente d’une preuve
portant sur la cible.

**Argos et qualification.** Les vérificateurs relisent des métadonnées et
contenus SHA-256 liés à leur store. Le contrôle d’empreinte ne prouve pas
la protection contre un writer qui peut réécrire l’ensemble. Une
référence résolue ne démontre pas l’effet à elle seule. Les campagnes
d’archives qualifient l’intégrité sur les entrées conservées, avec des
limites de couverture métier. Conserver la distinction entre observation,
effet vérifié, référence manquante et constat.
[Preuves Pentest](../../../argos/backend/attack/pentest/evidence_store.py) ·
[Reçus Web](../../../argos/backend/attack/web/receipts.py) ·
[Preuves ARTEX](../references/artex/OBSERVABILITY_LIFECYCLE.md#persistance-et-intégrité-des-preuves) ·
[Preuves Strix](../references/strix/OBSERVABILITY_LIFECYCLE.md#persistance-et-intégrité-des-preuves) ·
[Reçus Hermes](../references/hermes/OBSERVABILITY_LIFECYCLE.md#persistance-et-intégrité-des-preuves)

### 6. Context Engine

**Frontières et coûts.** ARTEX associe digests et graphe d’exploration.
Strix adapte l’historique des sessions et peut déplacer des sorties
longues vers le workspace du run. Hermes rend sélection et compaction
extensibles. Les trois réduisent ou réorganisent le contexte de travail
et ajoutent le risque d’omettre un fait nécessaire. Le coût comprend
les appels de synthèse, la mémoire, les références et la disponibilité
du contexte après reprise.

**Argos et qualification.** V2 borne les unités et revalide leurs
références avant restitution. La campagne documente des fragments
pertinents inclus puis omis par le sélecteur. Un diagnostic d’ordre
a été observé sur trois paquets. La compaction n’est donc pertinente à
évaluer qu’avec un oracle de rappel, des omissions et la provenance du
contenu restitué. Les mesures ne qualifient pas le contexte dynamique
d’une mission autonome.
[Contexte V2](../../../argos/backend/attack/review/context_v2.py) ·
[Contrat consultatif](../../../argos/backend/consultation/context.py) ·
[Qualification et diagnostic](../../product/M3510_WORKFLOW_RELIABILITY.md#qualification)

### 7. Knowledge Engine

**Frontières et coûts.** Le pack embarqué d’ARTEX est léger et
reproductible à version fixée, avec un périmètre taxonomique limité.
Strix délègue des recherches et Hermes distille des références de skills
ou interroge son historique. Ces sources facilitent l’accès au contexte,
avec des garanties de licence, fraîcheur, permissions et disponibilité
propres. L’ingestion versionnée améliore la vérifiabilité au prix d’un
coût d’indexation et de maintenance.

**Argos et qualification.** Collections, provenance et index par espace
sont implémentés. FTS5 fournit un chemin lexical local et NumPy est
disponible pour la recherche vectorielle, avec fournisseur d’embeddings
et maintenance supplémentaires. Les mesures documentent coûts et
recherche sur les corpus donnés. Les essais du pilote génératif ont
manqué des portes de qualité. Préserver la possibilité de relire la
source et de signaler citation invalide, document obsolète ou abstention.
[Stockage](../../../argos/backend/knowledge/storage.py) ·
[Routage](../../../argos/backend/knowledge/router.py) ·
[Maintenance](../../../argos/backend/knowledge/maintenance.py) ·
[Banc de récupération](../../product/M35_RETRIEVAL_BENCHMARK.md) ·
[Qualification du pilote](../../product/ROADMAP.md#m35--connaissances-et-rag)

### 8. Memory Engine

**Frontières et coûts.** ARTEX combine historique et leçons contextualisées.
Strix restaure le contexte intra-run sans établir un index inter-missions
gouverné. Hermes sépare notes de profil, recherche d’historique et
fournisseurs optionnels. Une mémoire plus large augmente relectures,
état à protéger et coût d’effacement sur les copies. Un profil de chemins
ou un identifiant n’établit pas une isolation du compte système.

**Argos et qualification.** Le moteur consultatif SQLite n’admet que
des observations vérifiées selon son contrat, borne le contexte et le
cloisonne par UID et mission. Les fixtures et archives qualifient les
chemins documentés, sans établir une multi-tenance web ni un gain propre
de la mémoire après déduplication sur les relectures comparées.
L’oubli logique garde une sémantique différente d’un effacement physique.
[Implémentation](../../../argos/backend/attack/review/memory.py) ·
[Qualification M3.4](../../product/M34_MEMORY_ENGINE.md#qualification-hors-ligne) ·
[Comparaison A–F](../../product/M359_WORKFLOW_QUALIFICATION.md#contribution-par-composant)

### 9. Skill Engine

**Frontières et coûts.** ARTEX utilise un catalogue de fichiers et
un registre Norma avec suivi d’usage. Strix garde un registre éditable
et des dépendances de contenu correspondant aux modes. Hermes ajoute
un hub, des approbations configurables et une provenance de mutations.
La réutilisation de contenu réduit la duplication de méthodes. Hub,
chargement, édition et rollback augmentent la surface de confiance
et les coûts de revue, de versionnement et de qualification.

**Argos et qualification.** Le moteur est reporté. Les parcours CLI
déterministes et leurs tests restent la référence. Si un catalogue
devient pertinent, comparer un registre local versionné et des recettes
maintenues dans les workflows existants. Séparer documentation,
capacité typée autorisée et méthode promue. Évaluer sur un usage
consultatif reproductible avant une nouvelle intégration.
[Points d’entrée](../../../argos/cli.py) ·
[Statut P3](../../product/ROADMAP.md#dépendances-m3-et-w0w9) ·
[Versionnement Hermes](../references/hermes/COMPONENTS.md#connaissances-acquises-et-versionnement)

### 10. Learning Engine

**Frontières et coûts.** ARTEX extrait des leçons déterministes
avec rétractation liée aux preuves. Strix rapporte l’usage et les
évaluations de produit. Hermes réécrit ou propose des notes/skills
et peut superviser leur curation. Cette maintenance produit du
contenu réutilisable, avec un coût d’appels auxiliaires et un risque
de persister une généralisation erronée. L’usage et le support mesuré
d’une leçon n’établissent pas un gain causal. La génération de skill,
la mémoire persistante et l’entraînement des poids sont distincts.

**Argos et qualification.** Capture de mémoire et maintenance
documentaire existent dans leurs propres domaines. L’adaptation
des méthodes relève de la cible et de P4. Évaluer en priorité la
provenance, l’évaluation indépendante, la rétractation et la promotion
humaine réversible, en gardant une référence sans apprentissage.
Les résultats intégrés actuels ne qualifient pas l’apprentissage.
[Maintenance documentaire](../../../argos/backend/knowledge/maintenance.py) ·
[Modèle cible](../../architecture/AGENTIC_CORE.md#memory-context-and-learning) ·
[Statut P4](../../product/ROADMAP.md#dépendances-m3-et-w0w9)

### 11. Fournisseurs LLM

**Frontières et coûts.** ARTEX apporte des profils et un pool.
Strix sépare métriques par tentative et agrégats avec plusieurs voies.
Hermes distingue registre, transport et rôles auxiliaires. Ces
approches ajoutent de la souplesse et des cas d’erreur. Le repli peut
changer modèle, coût, disponibilité des compteurs et destinataire
des données. Un appel accepté n’atteste pas une parité de comportement.

**Argos et qualification.** Les adaptateurs de revue Ollama
fonctionnent localement et la sélection V2 s’appuie sur une identité
de modèle. Les performances varient avec la résidence du modèle et
le contexte. La mesure locale disponible porte sur des tâches
consultatives. Garder l’appel facultatif, la provenance des compteurs
et les raisons d’absence. Une abstraction multiprovider exige un
besoin distinct et une comparaison sur le même objectif et budget.
[Adaptateur Ollama](../../../argos/backend/attack/review/ollama.py) ·
[Sélecteur V2](../../../argos/backend/attack/review/ollama_v2.py) ·
[Banc local M3.2.1](../../product/M321_LOCAL_LLM_BENCHMARK.md#qualification-du-25-novembre-2026)

### 12. Observabilité

**Frontières et coûts.** L’asynchronisme d’ARTEX découple les logs
de l’exécution avec pertes possibles. Strix offre un diagnostic et
une projection de tentatives faciles à lire dans le run, avec croissance
et publication distinctes. Hermes route les logs par profil et
propose OTLP en option. Une extension d’export ajoute une destination,
un coût et une politique de confidentialité. Aucun de ces diagnostics
ne remplace la persistance des faits d’autorité.

**Argos et qualification.** C.1/C.1.1 fédèrent la lecture. C.2 persiste
refus, révisions et métriques couvertes. Les 311 empreintes par
emplacement et la parité d’export sur 12 missions constituent une
preuve de non-régression de lecture à ce périmètre. Le coût CPU médian
de 120 écritures Recon a augmenté de 47 % sur la fixture C.2, avec
120 révisions supplémentaires. Le p95 à grande échelle et les mesures
natives non couvertes restent ouverts en F. Distinguer audit obligatoire,
diagnostic borné et indicateur de données omises.
[Contrat](../../../argos/backend/core/observability/contracts.py) ·
[Journal](../../../argos/backend/core/observability/journal.py) ·
[Mesures C.2](../../architecture/OBSERVABILITY_C2_QUALIFICATION.md#mesures-avantaprès) ·
[Non-régression C.2](../../architecture/OBSERVABILITY_C2_QUALIFICATION.md#non-régression-sur-archives)

### 13. Gestion du cycle de vie

**Frontières et coûts.** ARTEX fournit un paquet froid et une
réconciliation SQL/fichiers avec stockage objet possible. Strix
sépare reprise des sessions, nettoyage du sandbox et transfert de
sources. Hermes distingue ZIP de sauvegarde, snapshots SQLite,
archives de skills et rétention de sessions. La portabilité augmente
avec le manifestage et les lecteurs de versions. La validation, le
stockage temporaire, le nettoyage et le rapprochement des clés
augmentent le coût. Le CRC ou la présence d’un fichier attestent
des propriétés plus étroites que la restauration complète.

**Argos et qualification.** Les racines de données, copies locales
et reprises par domaine existent. La conception D–F prévoit
inventaire, sauvegarde et restauration transversale. C.2 ne couvre
pas la coupure physique et le retour aux anciens writers sur des
bases modifiées présente des risques distincts. Une restauration
devrait préciser ce qui peut être repris, ce qui reste lisible et
les effets externes dont l’état demeure inconnu.
[Racines privées](../../../argos/data_paths.py) ·
[Migration locale](../../product/M351_DATA_ARCHITECTURE.md) ·
[Conception D–F](../../architecture/OBSERVABILITY_LIFECYCLE.md#séquencement-et-validation-humaine) ·
[Anciens writers](../references/artex/OBSERVABILITY_LIFECYCLE.md#retour-aux-writers-pré-c2)

### 14. Rapports

**Frontières et coûts.** ARTEX valorise la version de la preuve et
les pièces associées. Strix privilégie l’intégration par plusieurs
formats, dont SARIF, avec possibilité de sorties partielles. Hermes
valorise le transcript et les rapports d’opérations. Le nombre de
formats augmente le coût de rendu, de vérification et de compatibilité.
Un état de succès et une génération unique d’export demandent des
contrats distincts.

**Argos et qualification.** W6 expose un rapport Markdown et les
exports JSON couverture, constats et index de preuves. Leur
vérification groupée porte sur le même snapshot. La matrice présente
aussi les familles non testées. Les preuves sur archives attestent
la parité et la lecture, avec le périmètre des constats produits.
Une projection future doit préserver état du run, état du rapport,
preuve et inconnues.
[CLI W6](../../../argos/backend/attack/web/cli.py) ·
[Rendu](../../../argos/backend/attack/web/reporting.py) ·
[Vérification des trois exports](../../product/WEB_CLIENT_REPORT.md#vérifier-les-trois-exports-dun-rapport)

### 15. API, CLI et frontend

**Frontières et coûts.** ARTEX facilite l’administration via serveur
et console, avec un périmètre d’authentification et de déploiement.
Strix garde le CLI et des projections locales, avec un sidecar et
un viewer à maintenir. Hermes couvre davantage de transports et de
clients, avec des exigences de cohérence et de droits par surface.
La consultation en lecture seule préserve une frontière simple,
avec moins de capacités opérateur à distance.

**Argos et qualification.** Le CLI compose les commandes métier.
FastAPI monte santé et résultats sur des sources configurées et
ne lance pas d’exécution. Les tests frontend couvrent la consultation
de l’application. Ils sont distincts de la qualification du worker
navigateur et d’une politique multi-utilisateur. Prioriser la
vérification depuis le CLI et limiter les surfaces d’écriture
jusqu’à un besoin et un périmètre attestés.
[CLI](../../../argos/cli.py) · [Composition API](../../../argos/backend/api/main.py) ·
[Lecteurs d’archives](../../../argos/backend/api/routes/results.py) ·
[CI déclarée](../../../.github/workflows/pentest-validation.yml)

### 16. Configuration, installation et maintenance

**Frontières et coûts.** ARTEX combine binaires, image et
PostgreSQL. Strix sépare les verrous applicatifs de la composition
de l’image, dont certains composants sont rolling. Hermes
accumule profils, extensions et voies d’installation, avec un
outillage de diagnostics et de sauvegarde. Les dépendances à figer
incluent les exécutables, services et fichiers de données au-delà
d’un verrou de paquets.

**Argos et qualification.** Python est verrouillé, le frontend a
son verrou et les travailleurs ont des préconditions hôte distinctes.
`doctor`, le registre et les racines privées rendent explicites des
dépendances de fonctionnement. Les qualifications historiques
ne couvrent pas toutes les variantes d’hôte, ni un upgrade ou une
restauration transversale. Le profil mesuré localement utilisait
WSL, 15 Gio de RAM, 16 processeurs logiques et une RTX 4060 Laptop
avec 8 188 Mio de VRAM. Cette référence ne constitue pas un nouvel
inventaire matériel. Les choix de budget doivent rester conditionnés
à un relevé futur et conserver un chemin CPU pour la restitution.
[Dépendances](../../../pyproject.toml) · [Chemins](../../../argos/data_paths.py) ·
[Registre](../../../argos/backend/core/tool_registry.py) ·
[Profil matériel mesuré](../../product/M321_LOCAL_LLM_BENCHMARK.md#qualification-du-25-novembre-2026)

### 17. Tests et méthodologie de qualification

**Frontières et coûts.** ARTEX combine contrats de stockage et
protocole L3. Strix rapporte 100/104 défis XBEN sur `v0.4.0`, sans
résultat équivalent pour son SHA étudié. Hermes documente notamment
un A/B de visibilité des outils sur des révisions différentes et
un protocole de rappel. Ces travaux abordent des objectifs distincts.
Le coût d’évaluation dépend des fixtures, des répétitions, de l’hôte,
du modèle, du juge et de la disponibilité d’un référentiel indépendant.
Les tests présents, les canaris et les benchmarks rapportés ont
des périmètres et préconditions propres.

**Argos et qualification.** M3.5.9 rapporte 150 essais sur trois
archives, dont 90 analyses B–F avec Ollama local, avec reçus et
exports vérifiés. M3.5.10 rapporte la relecture de 24 nouvelles
restitutions V2, sans validation humaine indépendante.
M4.3a/b qualifie partiellement la couverture Recon. La CI
déclarée n’active pas tous les essais hôte. Une qualification
comparable devrait garder les mêmes surfaces, versions, corpus et
dénominateurs, isoler le référentiel de l’évaluateur, et rendre
visibles les abstentions, omissions et cas ignorés.
[ARTEX](../references/artex/OBSERVABILITY_LIFECYCLE.md#tests-benchmarks-et-garanties) ·
[Strix](../references/strix/OBSERVABILITY_LIFECYCLE.md#tests-benchmarks-et-garanties) ·
[Hermes](../references/hermes/OBSERVABILITY_LIFECYCLE.md#tests-benchmarks-et-garanties) ·
[M3.5.9](../../product/M359_WORKFLOW_QUALIFICATION.md#campagne-sur-archives) ·
[M3.5.10](../../product/M3510_WORKFLOW_RELIABILITY.md#qualification) ·
[M4.3a/b](../../product/RECON_V2.md#m43ab--qualification-quantitative-de-la-couverture)

## Périmètres de qualification par domaine

« Tests lus » désigne des assertions présentes au SHA de l’étude.
« Résultat rapporté » désigne une campagne attribuée par les documents
sources, sans reproduction dans cette revue. « Non établi » borne le
corpus étudié. Aucune cellule n’établit un classement opérationnel.

| Domaine | ARTEX | Strix | Hermes | Argos |
| --- | --- | --- | --- | --- |
| Harness et multi-agents | Tests de session lus. | Tests de reprise et cycle de budget lus. | Contrats de session et délégation lus. Expériences partielles de comportement. | Orchestration déterministe et 150 essais consultatifs sur archives. Boucle autonome générale ouverte. |
| Policy Engine | Frontières d’admission documentées et tests ciblés. | Tests d’approbation et d’interruption lus. | Contrats de refus et de portée lisibles. | Politique/transport qualifiés par lots sur chemins bornés. Qualification générale ouverte. |
| Interfaces outils et isolation | Tests d’autotest et MCP lus. | Tests de contrat Docker et proxy lus. | Suites backend et lanes hôte déclarées. | Essais hôte pour des variantes précises. Périmètre global actuel à compléter. |
| State Engine | Tests d’état et fixtures d’archive dans le périmètre lu. | Tests de session et writer lus. Cohérence multi-fichiers ouverte. | Contrats de store et de worker lus. | V2 relu sur archives et reprise sur fixtures, C.2 sur lectures et écritures couvertes. |
| Evidence Engine | Tests d’intégrité et de concurrence lus, portée pièce et liaison. | Assertions de résolution et indisponibilité Caido. | Tests de reçus de publication, sans qualification de preuve de cible. | 133 reçus distincts sur les archives M3.5.9 et parité d’exports. |
| Context Engine | Fixture de composition et limites rapportées, fidélité non établie. | Tests de budget et compaction lus. | Protocole de rappel et tests de contrats, résultats dépendants du périmètre. | Sélection bornée et diagnostic limité à trois paquets. Fidélité générale ouverte. |
| Knowledge Engine | Assertions de recherche sur pack local. | Qualification documentaire non établie. | Qualification d’un moteur documentaire canonique non établie. | Recherche et citations qualifiées localement par lots, pilote génératif non accepté. |
| Memory Engine | Tests des transitions de leçons lus. | Tests de sessions et relecture intra-run. | Tests de portées et d’extensions lus. | Fixtures et archives M3.4. Gain propre non établi dans A–F. |
| Skill Engine | Contrôles d’import et de chemin lisibles. | Tests d’extension et de registre lus. | Tests de provenance, verrouillage et rollback lus. | Reporté, sans qualification du moteur. |
| Learning Engine | Assertions de rétractation et rollback, gain causal non établi. | Moteur et qualification non établis. | Tests de la revue arrière-plan et du curateur lus, gain causal non établi. | Cible, sans qualification du moteur. |
| Fournisseurs LLM | Fixture de contexte rapportée. Compatibilité réelle inter-fournisseurs ouverte. | Tests des voies et compteurs lus. | Canaris fournisseurs séparés des suites régulières. | Banc Ollama local et mesures de récupération, pas de comparaison multiprovider de mission. |
| Observabilité | Tests de logs et fixture de télémétrie dans le corpus. | Assertions de traces, d’événements et de reprise lues. | Mécanismes de redaction et traces visibles, audit de mission non établi. | C.1/C.2 sur archives et écritures couvertes. Grande échelle et mesures natives ouvertes. |
| Gestion du cycle de vie | Fixtures d’interruption PostgreSQL et service S3 simulé rapportées. | Tests de nettoyage et reprise lus, restauration complète non établie. | Tests de backup et relance lus, durabilité de déploiement non établie. | Migration locale documentée. Inventaire, restauration transversale et retour en écriture restent à qualifier. |
| Rapports | Tests de qualité et obsolescence lus. | Tests de formats et d’erreurs du writer lus. | Chemins d’export de session établis, pas de rapport métier équivalent. | Vérification groupée W6 sur archives, couverture de la première offre ouverte. |
| API, CLI et frontend | Contrats d’authentification et vues documentés. | Tests viewer/TUI et build déclarés. | Lanes par surface et contrats déclarés. | Tests de consultation distincts des tests du worker navigateur. |
| Configuration, installation et maintenance | Recettes et release déclarées, déploiement exact-SHA non attesté. | Tests de wheel/image déclarés selon la voie. | Lanes par plateforme et upgrade déclarées. | Verrous et diagnostics, qualifications hôte bornées. |
| Tests et méthodologie de qualification | Protocole L3 et fixtures documentés. | XBEN historique et suites, pas de résultat de ce score au SHA épinglé. | A/B historique, contrats et canaris, sans score de mission commun. | Archives, fixtures et essais hôte datés. Évaluation humaine indépendante et pentest complet ouverts. |

[Inventaire ARTEX](../references/artex/COMPONENTS.md) ·
[Inventaire Strix](../references/strix/COMPONENTS.md) ·
[Inventaire Hermes](../references/hermes/COMPONENTS.md) ·
[Lots et limites Argos](../../product/ROADMAP.md#capacités-disponibles-et-limites)

## Avantages et limites des approches

| Approche | Atout pour son périmètre | Charge et limite déterminante |
| --- | --- | --- |
| ARTEX · serveur et état relationnel partagé | Liaisons tâches–actifs–preuves et archivage de pièces gérés par le produit. | PostgreSQL, SDK, blobs et archive forment des frontières d’exploitation et de reprise. Les fixtures ne démontrent pas les garanties d’un déploiement complet. |
| Strix · dossier de run et SDK | Artefacts inspectables localement, surfaces de restitution variées et observabilité par tentative. | Cohérence entre fichiers et reprise du sandbox à établir. Une référence de proxy peut survivre au projet qui en détenait le contenu. |
| Hermes · harness et profils extensibles | Contrats de session et de fournisseurs, plugins spécialisés et provenance de skills. | Multiplicité des surfaces, profils et ACL effectives. La reprise et l’isolation restent spécifiques aux stores et backends. |
| Argos · domaines et preuve locale | Mandat sous contrôle du code sur les parcours livrés, lecteurs vérifiants et limites conservées. | Coordonne plusieurs magasins et hôtes. Le coût des écritures et des lectures croît avec l’historique. Le harness autonome général, la restauration transversale et plusieurs capacités de pentest restent ouverts. |

## Contradictions et incertitudes

| Cas | Lecture retenue | Limite de la conclusion |
| --- | --- | --- |
| Documentation Argos, restitution | Le tableau de capacités de la roadmap résume un premier rapport. Les sections W6 et le code CLI détaillent déjà plusieurs exports vérifiables. Les 20 familles du catalogue sont une grille de couverture et peuvent être non testées. | La présence d’un export n’étend pas les capacités des oracles. [Roadmap](../../product/ROADMAP.md#capacités-disponibles-et-limites) · [W6](../../product/WEB_CLIENT_REPORT.md#matrice-de-couverture-w51) · [CLI](../../../argos/backend/attack/web/cli.py) |
| Qualification locale et statut C.2 | Le bilan rapporte persistance et non-régression sur fixtures et archives. La roadmap au SHA étudié conserve la mention « soumise à validation ». Le périmètre fonctionnel historique et les portes de performance F doivent rester distincts. | Ce dossier déclare les résultats documentés et ne requalifie ni le statut officiel ni les mesures natives. [Bilan C.2](../../architecture/OBSERVABILITY_C2_QUALIFICATION.md#limites-et-reprise-en-f) · [Roadmap](../../product/ROADMAP.md#objectif-et-prochaine-tâche) |
| Preuve et authenticité | ARTEX vérifie des blobs, Strix peut conserver une référence non vérifiée, Hermes atteste certaines publications internes et Argos vérifie des reçus propriétaires. Ils attestent des objets différents. | L’intégrité par empreinte requiert une référence de confiance. La preuve d’un effet demande des observations et un vérificateur adaptés. [Contrats Argos](../../architecture/OBSERVABILITY_LIFECYCLE.md#contrats-de-données) |
| Reprise, restauration et effets | Strix reprend une conversation à partir d’un run, Hermes restaure une session ou un backup, ARTEX restaure un paquet de tâche. Argos récupère les domaines et restitutions couverts. | Les états de processus, de capture et de cible ne suivent pas forcément les données restaurées. Les preuves et effets incertains restent explicites. [Reprise ARTEX](../references/artex/OBSERVABILITY_LIFECYCLE.md#reprise-après-interruption) · [Reprise Strix](../references/strix/OBSERVABILITY_LIFECYCLE.md#reprise-après-interruption) · [Reprise Hermes](../references/hermes/OBSERVABILITY_LIFECYCLE.md#reprise-après-interruption) |
| Permissions et profils | Le profil sélectionne des données et réglages. Docker, les workers natifs, les hooks et les contrôles réseau ont chacun un périmètre observable. | Aucun benchmark commun ne compare l’application de la politique sur tous les chemins. [Frontières ARTEX](../references/artex/ARCHITECTURE.md#frontières-de-confiance) · [Frontières Strix](../references/strix/ARCHITECTURE.md#frontières-de-confiance) · [Frontières Hermes](../references/hermes/ARCHITECTURE.md#frontières-de-confiance) |
| Qualité, coût et versions | XBEN teste des défis, L3 est un protocole de qualification métier, les essais Hermes mesurent des comportements ciblés et A–F relit des archives. | Pas de gagnant global, de p95 commun, ni de preuve d’utilité humaine indépendante transférable. Les versions, corpus et coûts sont à garder avec chaque résultat. [Méthode A–F](../../product/M359_WORKFLOW_QUALIFICATION.md#campagne-sur-archives) |

## Concepts réutilisables et alternatives

Les coûts désignent l’effort probable dans Argos. **Faible** couvre la
clarification ou un contrat local. **Moyen** implique plusieurs lecteurs,
stores ou fixtures. **Élevé** implique migration, service ou changement
de frontière d’autorité. Les lots cités servent de repères documentaires.

| Concept et origine | Alternatives | Compromis et conditions |
| --- | --- | --- |
| Conserver **lecteurs et writers propriétaires**, inventaire d’autorité et provenance par génération. Argos et contrats de dépôts Hermes. | Stores actuels fédérés, pilote par mission, ou relationnel partagé de type ARTEX. | Garder la parité et la reprise des archives existantes. Comparer contention, intégrité, portabilité, espace et charge opérateur avant de déplacer une autorité. **D/E/F · moyen à élevé.** |
| Améliorer **indisponibilité explicite** de preuve, reçu partiel et état obsolète. Hermes, Strix et ARTEX. | Référence conditionnelle, matériau probant conservé ou export reconstruisible. | Une copie probante peut augmenter les données sensibles et la charge disque. Un lien seul hérite du cycle de son producteur. Distinguer occurrence, octets, effet et version du rapport. **D/E/W6 · moyen.** |
| Ajouter à l’évaluation **staging et reprise sur copies**. ARTEX, Hermes et transfert de sources Strix. | Copie d’autorité vérifiée, paquet portable ou export minimal. | Déclarer fermeture, état des dépendances et niveau réel de vérification. Tester un échec après commit, le retour d’un ancien writer et les répétitions sans rejeu implicite. **E/F · moyen.** |
| Améliorer **télémétrie bornée** et provenance des compteurs. ARTEX, Strix et Hermes. | Compteurs déjà disponibles, collecte séparée par tentative ou traces externes. | Distinguer mesure absente et zéro, suivi et audit. Mesurer CPU, taille, première page et canaris avant extension. Un export externe ajoute une destination et un risque de fuite. **F/M3 · moyen.** |
| Comparer **interfaces minimalistes de contexte et de session**. Hermes, SDK d’ARTEX/Strix et Argos V2. | Garder les contrats en place, adapter une bibliothèque sur fixtures hors ligne ou isoler un prototype déterministe. | Minimiser la surface à maintenir. Exiger mêmes unités, preuve, permissions, sorties et métriques de rappel. L’écart de coût se mesure sur l’hôte de référence. **M3/W8 · moyen à élevé.** |
| Reporter **réutilisation et apprentissage de méthodes** jusqu’à besoin et évaluation. ARTEX et Hermes. | Workflow versionné maintenu à la main, registre local de skills, propositions en observation sans promotion. | Plus d’extension implique provenance, révision et retrait des acquis. Exiger justification, oracle indépendant, approbation et retour réversible. Pas de dépendance à un hub ni à un entraînement pour le pilote. **P3/P4 · moyen à élevé.** |

[ADR 0008](../../architecture/adr/0008-observability-lifecycle.md) ·
[Conception Argos](../../architecture/OBSERVABILITY_LIFECYCLE.md) ·
[Recommandations ARTEX](../references/artex/RECOMMENDATIONS.md) ·
[Recommandations Strix](../references/strix/RECOMMENDATIONS.md) ·
[Recommandations Hermes](../references/hermes/RECOMMENDATIONS.md)

## Questions à résoudre en R&D.5

1. **Autorité et compatibilité.** Quel contrat minimal permet
   d’attester le writer, la génération et la compatibilité de lecture
   ou d’écriture d’une archive, avec un état inconnu explicite ?
2. **Paquet et reprise.** Quelles pièces, dépendances et exclusions
   permettent d’attester une restauration sur copie ? Quelle preuve
   améliore la confiance au-delà d’une vérification structurelle ?
3. **Enveloppe matérielle.** Quels plafonds de CPU, RSS, VRAM, disque
   et durée retiendra-t-on par scénario ? Quelles données font
   basculer la comparaison entre stockage actuel et pilote par mission ?
4. **Portée et preuves.** Quels états de preuve, d’export et d’effet
   faut-il conserver pour la continuité et la non-régression W6 ?
   Quels lecteurs vérifient l’invariant et sous quelle autorité ?
5. **Interfaces et dépendances.** Quels contrats doivent rester propres
   à Argos et lesquels méritent un essai de bibliothèque ? Quels
   critères de disponibilité, de licence, d’isolation et de maintenance
   conditionnent l’évaluation d’un fournisseur ou d’un harness ?
6. **Contexte, mémoire et acquis.** Quel corpus et quelles mesures de
   rappel, omission, citation, coût et traçabilité permettent de
   distinguer bénéfice de récupération et bénéfice de sélection ?
   Quel signal justifierait de rouvrir les lots Skill et Learning ?
7. **Plan de qualification.** Quels résultats historiques servent de
   témoins, quelles régressions bloquent une décision et quelles
   évaluations indépendantes manquent pour la première offre pentest ?

R&D.4 s’arrête à cette comparaison. Ces questions restent ouvertes avant
validation. Les décisions d’architecture et la roadmap restent dans leurs
documents de référence.
