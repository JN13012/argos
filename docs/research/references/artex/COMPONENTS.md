# Argos V2 — Étude 02 — Cartographie consolidée des composants

**ARTEX et Norma · Version consolidée · 6 décembre 2026**

Cette cartographie présente 140 responsabilités, dont 101 pour ARTEX et 39 pour Norma. Elle décrit leurs propriétaires, états, interfaces et interactions aux révisions étudiées. Elle conserve les 139 unités et 86 décisions du rapprochement A/B et y intègre les résultats de la réconciliation historique. Les références épinglées et les questions de qualification figurent en fin de document.

## Sommaire

- [AB-01 — Mandat, preuves et intégration](#ab-01)
- [AB-02 — Socle, runtime et distribution](#ab-02)
- [AB-03 — Cycle des engagements et activité](#ab-03)
- [AB-04 — Données, persistance et graphes](#ab-04)
- [AB-05 — Constats et rapports](#ab-05)
- [AB-06 — Agents, outils et contexte ARTEX](#ab-06)
- [AB-07 — Politiques, canaux et trafic](#ab-07)
- [AB-08 — Interfaces et navigateur](#ab-08)
- [AB-09 — Primitives Norma](#ab-09)
- [AB-10 — Contexte SDK et NOA](#ab-10)
- [AB-11 — Évaluation et distribution auxiliaire](#ab-11)
- [AB-12 — Index et questions ouvertes](#ab-12)
- [Questions spécialisées](#questions-specialisees)
- [Index des responsabilités](#index-responsabilites)
- [Références primaires](#references-primaires)


<a id="ab-01"></a>
## AB-01 — Mandat, preuves et intégration


<a id="ab-01-01"></a>
### AB-01.01 — Périmètre et révisions

Cette cartographie couvre les composants livrés et les responsabilités significatives d’ARTEX et de Norma aux révisions ci-dessous. Elle résulte des deux investigations indépendantes, de leur audit croisé, de la réconciliation A/B et du rapprochement historique Browser et Codex. Les IDs AX et NX désignent les responsabilités consolidées. Les origines documentent la provenance de chaque fiche. Les rôles, états et interfaces sont décrits à la portée des implémentations lues.

| Corpus | Commit épinglé | Arbre Git racine |
|---|---|---|
| JN13012/ARTEX | [`becc47a58fa8859274a9fcd5cd9e599173f5445b`][PIN-ARTEX] | `64ded7a251142b5148d996f1cb2015f9665065ca` |
| BaaRai/Norma | [`6f8b270a424f028cd4657b6a91dd92277b13163b`][PIN-NORMA] | `7e6a10a1f7ba52c1fcc8952601fdde0c7674e9a1` |

Un **contrat** résume le comportement statique aux références indiquées. Un **oracle statique** rapporte une assertion lue dans un scénario. Une **interprétation** peut rapprocher des propriétaires ou qualifier un état à partir de ces preuves. Les limites et les questions `Q-` signalent la qualification restante. Installation, présence de code, intégration hôte, réglage déclaré, activation effective et garantie d’exécution demandent des preuves propres. L’étude reste statique et défensive.


La comparaison historique s’appuie sur la documentation Argos à deux révisions. La [copie COMPONENTS_V0.md][P6-003] conserve la synthèse historique V1. V1 décrivait un CLI, des magasins privés locaux et une fédération de lectures partant des propriétaires métier. L’architecture produit V2 distingue état technique de traitement, historique, contexte et persistance métier. Les magasins d’ARTEX et les primitives Norma sont décrits selon leurs propres contrats. Le vocabulaire comparatif ne transfère aucun statut d’implémentation ou choix de réutilisation vers Argos.

[Argos V1 `docs/architecture/ARCHITECTURE.md` L183–222][P52-102] · [Argos V2 `docs/ARCHITECTURE.md` L152–187][P52-103] · [Argos V2 `docs/research/references/artex/ARCHITECTURE.md` L1014–1023][P52-104]


<a id="ab-01-02"></a>
### AB-01.02 — Inventaire, preuves et couverture

Les deux inventaires concordent pour corpus, chemin, révision, type et mode. ARTEX contient 1 251 blobs et 131 sous-arbres. Norma en contient 232 et 24. Le total est de **1 638 entrées**. Les SHA et les tailles d’objets viennent du registre B. Les 157 arbres, racines incluses, ont été recalculés à partir de ces métadonnées en P4.

| Mesure | A | B | Commun | A seul | B seul | Union |
|---|---:|---:|---:|---:|---:|---:|
| L1 C, entrées versionnées | 1638 | 1638 | 1638 | 0 | 0 | 1638 |
| L2 P sur blobs | 547 | 577 | 404 | 143 | 173 | 720 |
| L3 P sur blobs | 410 | 254 | 219 | 191 | 35 | 445 |
| L4 P sur blobs | 100 | 49 | 27 | 73 | 22 | 122 |

L1 porte sur l’inventaire, L2 sur la structure, L3 sur une lecture sémantique et L4 sur les assertions lues. B attribue en plus L2 C aux 155 sous-arbres, classés L2 NE par A. Les conventions L4 diffèrent sur 844 chemins classés NE chez A et NA chez B. La réunion L4 compte 119 chemins de la population de 636 tests nommés d’A et trois validateurs autonomes, `cmd/artex-archive-check/main.go`, `web/scripts/check-i18n.mjs` et `web/scripts/navigation-browser.py`. Le rapprochement se fait par chemin, les fragments lus restent propres à chaque passe. Les champs cumulatifs et de dernière passe décrivent des portées différentes. La récupération et l’extraction lexicale restent des observations distinctes de la sémantique et des assertions.

Les statuts des registres sont C pour complet sur la portée déclarée, P pour partiel, NE pour non évalué et NA pour non applicable. D1 identifie, D2 établit un contrat délimité et D3 traite une question structurante ciblée. Les trois D3 d’A portent sur l’échéance, la boucle SDK et l’accès différé. Aucun code du corpus n’a été exécuté dans la campagne. L5 est hors périmètre.

La réconciliation historique rapproche aussi les qualifications Browser FINAL et Codex B2.1. Sur les 1 483 blobs, elle compte 903 chemins avec des preuves structurelles et 561 avec des lectures sémantiques. Pour L4, 261 chemins sont crédités sur une population normalisée de 648 candidats ou supports, dont 636 tests nommés, trois validateurs autonomes et neuf autres candidats ou supports Legacy. Ces présences sont partielles sur l’univers normalisé. Les registres historiques peuvent marquer une lecture complète à leur échelle locale. La jointure ne mesure ni le volume de code couvert ni la réussite de tests. Les 155 objets de type arbre gardent leur qualification de structure Git.

La maturité d’un mécanisme s’interprète selon la nature de la preuve. Une voie implémentée a un contrat lisible à la portée des chemins observés. Une voie documentée, optionnelle ou expérimentale a des conditions d’existence et d’activation propres. Un résultat simplement rapporté conserve sa source et son environnement. Les assertions statiques et les garanties non démontrées sont signalées dans les fiches et les questions.

[ARTEX `scripts/verify.sh` L91–177][SRC-001] · [ARTEX `web/scripts/check-i18n.mjs` L12–40][SRC-002] · [ARTEX `web/scripts/check-i18n.mjs` L44–61][SRC-003]


<a id="ab-01-03"></a>
### AB-01.03 — Composition ARTEX–Norma

ARTEX déclare Norma v0.4.11, puis remplace ce module par BaaRai/Norma v0.4.12. L’objet tag annoté `3211ccc39b107c515c5e63757ccf71dad0b3d385` pointe vers le commit Norma étudié. La vérification des imports ARTEX porte sur les imports Go directs de production au commit. ARTEX compose les sessions, rôles, profils et options. Norma fournit l’API de session, la boucle, les abstractions fournisseur, le dispatch et les options de contexte. Pour MCP, stdio utilise la primitive Norma et les transports HTTP/SSE lus s’appuient sur les adaptations hôtes. L’existence d’une primitive et la présence du module ne suffisent pas à établir les usages transitifs ou un binaire distribué. [Manifeste ARTEX][PIN-ARTEX-MOD] · [Tag Norma][PIN-NORMA-TAG]

[ARTEX `agent/assembly.go` L65–95][SRC-639] · [Norma `agentcore/agentcore.go` L283–351][SRC-671] · [Intégration MCP hôte](#ax-mcp) · [Primitive MCP SDK](#nx-mcp)

#### DGM-01 — Composition de l’hôte et du SDK

```mermaid
flowchart LR
  subgraph ARTEX["ARTEX · processus et services"]
    Config["Configuration résolue"] -->|options de processus| Server["Serveur HTTP"]
    Server -->|compose| Manager["Manager et dépôts"]
    Server -->|compose| Engine["Engine"]
    Host["Assemblage des rôles et options"] -->|sélectionne| Adapter["Profil et transport hôtes"]
    Engine -->|utilise| Host
    Engine -->|émet| Activity["Activité"]
    Adapter -->|enregistre selon intégration| Trace["Télémétrie LLM"]
  end
  subgraph Norma["Norma · primitives de bibliothèque"]
    Session["Session et options"] -->|appelle| Loop["Boucle SDK"]
    Loop -->|interface normalisée| Provider["Fournisseur et adaptateurs"]
    Session -.->|si option installée| Ctx["Interface de contexte dont NOA"]
  end
  Host -->|construit| Session
  Adapter -->|injecte le fournisseur résolu| Session
```

Le lien hôte–SDK exprime la composition attestée au commit. L’option de contexte et les choix de transport dépendent de la configuration. Les traces et l’activité ont des producteurs et magasins distincts.


<a id="ab-02"></a>
## AB-02 — Socle, runtime et distribution


<a id="ab-02-01"></a>
### AB-02.01 — Amorçage, API et contrôle HTTP

<a id="ax-base"></a>
#### AX-BASE — Amorçage et composition des services

**Origines** A `A-BOOT` · B `A-BASE`.

Le processus `cmd/artex` résout configuration et journalisation et prépare l’identité d’exécution. Il effectue l’autotest d’isolation applicable et applique la décision d’isolation avant d’ouvrir les magasins avec `NewManager`. Le Server reçoit les dépendances de tâche, d’activité et de modèle utiles à ses services. Dans le chemin nominal, `server.New` tente la reprise des runtimes de tâches persistées avant le lancement de `ListenAndServe`. La reprise traite notamment les intents restés en cours et l’outbox. Les tâches en file ou terminales ne suivent pas le même chemin de démarrage que les tâches déjà admises. Des effets de reprise peuvent échouer ou se poursuivre après l’ouverture de l’écoute. La capture et le navigateur partagé ont leur propre assemblage conditionnel. Le contexte d’arrêt et les handles de service appartiennent au processus. Le chemin nominal arrête la desserte HTTP, attend le drainage prévu et ferme les ressources avec des étapes de flush et des branches d’erreur distinctes. Les fenêtres d’attente observées bornent certaines étapes du code. Leur effet sous charge reste à qualifier.

[ARTEX `cmd/artex/main.go` L106–276][SRC-006] · [ARTEX `server/server.go` L310–419][SRC-007] · [ARTEX `cmd/artex/main.go` L227–254][SRC-008] · [ARTEX `server/server.go` L789–800][SRC-009]

<a id="ax-api"></a>
#### AX-API — Serveur HTTP, composition des routes et interfaces

**Origines** A `A-SERVER` · B `A-BASE`, `A-AUTH`, `A-UI-NAV` · Parent [AX-BASE](#ax-base).

Le serveur construit l’Engine, les résolveurs et les services conditionnels autour du Manager. Le handler enregistre les familles de routes métier et enveloppe leurs interfaces HTTP. Il expose JSON, consultations paginées, transferts et flux SSE selon la route. La console, les clients de domaine et les canaux externes consomment des surfaces différentes. La disponibilité s’appuie sur PostgreSQL et un résultat mis en cache. La vue publique de santé est minimale. Une session valide donne accès aux détails de version, de build et, selon l’état, d’isolation. Le contrôle de version publiée a son propre opt-in. Chaque handler conserve ses préconditions et réponses.

**Questions associées** [Q-20](#q-20).

[ARTEX `server/server.go` L310–419][SRC-007] · [ARTEX `server/ready.go` L25–80][SRC-010] · [ARTEX `server/server.go` L789–800][SRC-009] · [ARTEX `server/ready.go` L25–79][SRC-011] · [ARTEX `server/server.go` L1137–1152][SRC-012]

<a id="ax-config"></a>
#### AX-CONFIG — Configuration locale et environnement

**Origines** A `A-CONFIG` · B `A-CONFIG` · Parent [AX-BASE](#ax-base).

Le chargeur lit un fichier JSON et résout les chemins de clés et de skills relativement à la base applicable. Pour PostgreSQL, le résolveur examine la chaîne d’environnement, les champs d’environnement puis les valeurs du fichier. Il rend la chaîne et sa provenance ou remonte une erreur de lecture, de format ou de configuration insuffisante. Le mode de lancement intervient dans le choix de certains chemins. Les réglages opérationnels persistés possèdent leur propre contrat de lecture et d’écriture. Le traitement de présentation masque certaines valeurs dans les branches lues. La confidentialité de l’ensemble des journaux reste ouverte.

Le choix de fichier suit le chemin d’environnement, le répertoire courant puis le répertoire de l’exécutable. Le niveau intermédiaire des variables par composant de la DSN est visible dans le résolveur, même si le résumé de l’exemple ne le nomme pas.

[ARTEX `config/config.go` L91–139][P52-082] · [ARTEX `config/config.go` L181–255][P52-083] · [ARTEX `config.example.json` L2–12][P52-084]

**Questions associées** [Q-08](#q-08).

[ARTEX `config/config.go` L20–76][SRC-013] · [ARTEX `cmd/artex/main.go` L106–276][SRC-006] · [ARTEX `config/config.go` L47–77][SRC-014] · [ARTEX `config/config_test.go` L21–53][SRC-015]

<a id="ax-auth"></a>
#### AX-AUTH — Session opérateur et contrôles HTTP

**Origines** A `A-AUTH` · B `A-AUTH` · Parent [AX-API](#ax-api).

L’initialisation admin exige une preuve de setup et conserve un hachage du mot de passe. La connexion vérifie ce hachage et émet un jeton signé à durée bornée. Le contrôle de session associe la clé de signature et la version persistée du mot de passe à la validation du jeton. L’entrée accepte les transports jeton ou cookie selon le chemin. Les compteurs de tentatives et les protections et en-têtes HTTP relèvent des routes et du middleware. La preuve porte sur l’administration et les routes lues. La matrice des droits par déploiement, route et opérateur relève de Q-06.

Le chemin lu émet en HS256 et reconnaît la famille HMAC pour la vérification de signature. La version de mot de passe et son cache sont des conditions d’identité distinctes. L’autotest d’isolation vérifie des propriétés de démarrage propres à la plateforme et ne qualifie pas la révocation distribuée ou une multi-tenance.

[ARTEX `server/auth.go`][P52-087] · [ARTEX `server/isolation_test.go`][P52-088]

[ARTEX `server/auth.go` L27–95][SRC-016] · [ARTEX `server/auth_epoch_test.go` L16–50][SRC-017] · [ARTEX `web/src/lib/auth.ts` L13–29][SRC-018] · [ARTEX `server/auth.go` L59–67][SRC-019]


<a id="ab-02-02"></a>
### AB-02.02 — Machine, runtime et déploiement

<a id="ax-isolation"></a>
#### AX-ISOLATION — Privilèges de processus, environnement et prérequis OS

**Origines** A `A-ISOLATION` · B `A-ISOLATION` · Parent [AX-BASE](#ax-base).

Le démarrage résout les identités, prépare permissions et répertoires, installe le mécanisme de création de processus et transmet un environnement réduit à certaines voies. Le test d’état alimente un statut visible et conditionne le démarrage Linux lorsque la séparation est attendue. Une variante de développement peut autoriser un mode dégradé. La branche de self-test non-Unix renvoie explicitement un état non pris en charge. La racine de travail et les répertoires partagés ou privés sont des paramètres du contrat. Les statuts observés, la séparation d’identité et la sécurité d’un parc déployé ont des portées différentes. Q-07 et Q-20 conservent les conditions ouvertes.

**Questions associées** [Q-04](#q-04), [Q-07](#q-07), [Q-16](#q-16), [Q-20](#q-20).

[ARTEX `server/isolation.go` L40–84][SRC-020] · [ARTEX `server/isolation_unix.go` L64–118][SRC-021] · [ARTEX `server/isolation_unix.go` L64–84][SRC-022] · [ARTEX `server/isolation.go` L40–87][SRC-023] · [ARTEX `server/isolation_other.go` L1–9][SRC-024]

<a id="ax-deploy"></a>
#### AX-DEPLOY — Variantes de build et déploiement

**Origines** A `A-DEPLOY` · B `A-OPS` · Parent [AX-BASE](#ax-base).

La construction conteneurisée produit d’abord l’export Web statique puis le binaire Go avec les ressources de la distribution. Les variantes déployées déclarent services, attente de santé, montages de données et de clés et choix d’image. Le binaire peut embarquer la console ou exposer sa variante de construction sans assets. Le superviseur distingue sortie normale et reprise après erreur. La variante Compose GHCR fixe `ghcr.io/baarai/artex` et le workflow dérive son nom de dépôt. La disponibilité effective de cette image pour le fork étudié reste ouverte. La variante benchmark et ses références manquantes sont détaillées dans [AX-BENCH](#ax-bench).

**Questions associées** [Q-07](#q-07), [Q-10](#q-10), [Q-19](#q-19), [Q-20](#q-20).

[ARTEX `Dockerfile` L16–48][SRC-025] · [ARTEX `egress-guard/Dockerfile` L4–8][SRC-026] · [ARTEX `Dockerfile` L16–35][SRC-027] · [ARTEX `docker-compose.yml` L1–39][SRC-028] · [ARTEX `docker-compose.ghcr.yml` L1–35][SRC-029] · [ARTEX `.github/workflows/release.yml` L185–196][SRC-030] · [ARTEX `.github/workflows/release.yml` L33–80][SRC-031] · [ARTEX `.github/workflows/release.yml` L159–203][SRC-032]

<a id="ax-ci"></a>
#### AX-CI — Automatisation CI et distribution

**Origines** A `A-CI` · B `A-OPS` · Parent [AX-DEPLOY](#ax-deploy).

Les workflows filtrent les domaines selon les changements. Ils emploient des étapes Go et PostgreSQL, des contrôles du frontend, des scripts Python et une sélection de vérifications supplémentaires par domaine. La publication regroupe images et archives par cible, empreintes, métadonnées et, selon le workflow, SBOM ou attestation. Les jobs déclarés, les contrôles exécutés pour un SHA et la disponibilité d’un artefact sont trois ensembles distincts. La lecture établit les déclencheurs et chemins de packaging. Q-19 porte sur la provenance et Q-21 sur la représentativité des contrôles.

**Questions associées** [Q-04](#q-04), [Q-19](#q-19), [Q-20](#q-20).

[ARTEX `.github/workflows/ci.yml` L8–49][SRC-033] · [ARTEX `.github/workflows/release.yml` L1–30][SRC-034] · [ARTEX `.github/workflows/ci.yml` L87–116][SRC-035] · [ARTEX `.github/workflows/release.yml` L84–125][SRC-036]

<a id="ax-harden"></a>
#### AX-HARDEN — Ressources facultatives de durcissement

**Origines** A `A-HARDEN` · B `A-OPS`, `A-GOV` · Parent [AX-DEPLOY](#ax-deploy).

Les ressources de durcissement fournissent un contrat de déploiement complémentaire. Le service de base et son environnement alimentent la configuration concernée. Le pack livré n’est pas amorcé automatiquement dans le chemin lu et sa mise à disposition dépend d’un choix explicite de visibilité. Un overlay de montage SELinux est également facultatif. Déclaration du pack, visibilité dans l’interface et activation dans le déploiement possèdent des preuves séparées. La portée effective des protections relève de Q-07 et Q-19.

**Questions associées** [Q-07](#q-07), [Q-19](#q-19).

[ARTEX `hardening/README.md` L1–60][SRC-037] · [ARTEX `hardening/apply-intercept-rules.sh` L1–23][SRC-038] · [ARTEX `docker-compose.yml` L1–39][SRC-028] · [ARTEX `docker-compose.selinux.yml` L7–12][SRC-039] · [ARTEX `hardening/README.md` L1–18][SRC-040] · [ARTEX `hardening/intercept-rules.sql` L43–52][SRC-041] · [ARTEX `scripts/backup.sh` L34–82][SRC-042] · [ARTEX `hardening/apply-intercept-rules.sh` L4–23][SRC-043]


<a id="ab-02-03"></a>
### AB-02.03 — Maintenance, validation et ressources

<a id="ax-ops"></a>
#### AX-OPS — Maintenance, sauvegarde et contrôles de stockage

**Origines** A `A-OPS` · B `A-OPS` · Parent [AX-BASE](#ax-base).

La sauvegarde produit et contrôle le dump PostgreSQL compressé, applique une politique de rotation et peut archiver les fichiers ensuite. Le script lit son environnement via le shell. Les deux étapes ont des résultats et points de panne distincts. Certaines tâches de maintenance d’index sont documentées hors des migrations transactionnelles. Les vérifications locales sélectionnables et le contrôle de paquet ou du magasin distant ont leur propre verdict. La récupération, la synchronisation des ressources et la conservation des clés restent à qualifier. Voir [AX-ARCHIVE](#ax-archive) et Q-04.

**Questions associées** [Q-04](#q-04), [Q-07](#q-07), [Q-12](#q-12), [Q-16](#q-16), [Q-20](#q-20).

[ARTEX `scripts/backup.sh` L1–93][SRC-044] · [ARTEX `scripts/sql/README.md` L1–45][SRC-045] · [ARTEX `scripts/backup.sh` L56–74][SRC-046] · [ARTEX `Dockerfile` L16–35][SRC-027] · [ARTEX `scripts/backup.sh` L35–91][SRC-047] · [ARTEX `scripts/sql/20261115-task-query-indexes.sql` L1–23][SRC-048] · [ARTEX `scripts/verify.sh` L91–177][SRC-001] · [ARTEX `scripts/backup.sh` L34–82][SRC-042]

<a id="ax-validate"></a>
#### AX-VALIDATE — Infrastructure de test et validateurs autonomes

**Origines** A `A-TEST-HARNESS` · B `A-OPS`, `A-AUX` · Parent [AX-BASE](#ax-base).

Le dispositif combine helpers de fixtures, vérifications locales sélectionnables et workflow CI. Le helper de test PostgreSQL standardise un motif de skip si la base est indisponible. L’indexation par nom repère une population de tests. La lecture d’assertions couvre des scénarios définis et inclut trois validateurs autonomes, dont la vérification lexicale des dictionnaires. Les colonnes cumulatives, la dernière passe, le classement de test et le résultat d’un test ont des unités différentes. Les assertions sont exposées dans leurs fiches propriétaires. La [méthode de couverture](#ab-01-02) fixe les dénominateurs et Q-21 conserve le travail de validation.

Trois exemples bornent la lecture des résultats. L’oracle de l’agrégat [TaskOutcome](#ax-task-outcome) couvre sa fixture PostgreSQL avec condition de skip. Celui de fusion UI porte sur le helper isolé. Les assertions du grand graphe portent sur sa structure et ses populations attendues, sans établir de latence opérationnelle. La sélection de CI, les tests désactivés et les observations historiques restent attribués à leurs périmètres.

[ARTEX `server/task_outcome_test.go` L14–121][P52-094] · [ARTEX `web/src/lib/activity-merge.test.mjs` L14–54][P52-034] · [ARTEX `db/coverage_graph_large_test.go`][P52-095]

**Questions associées** [Q-04](#q-04), [Q-20](#q-20), [Q-21](#q-21).

[ARTEX `scripts/verify.sh` L1–90][SRC-049] · [ARTEX `db/testpg.go` L1–33][SRC-050] · [ARTEX `scripts/verify.sh` L117–148][SRC-051] · [ARTEX `Dockerfile` L16–35][SRC-027] · [ARTEX `db/testpg.go` L12–33][SRC-052]

<a id="ax-support"></a>
#### AX-SUPPORT — Documentation, métadonnées et ressources statiques

**Origines** A `A-SUPPORT` · B `A-OPS`, `A-UI-DESIGN`, `A-AUX` · Parent [AX-BASE](#ax-base).

Les métadonnées de projet décrivent conditions d’export, historique, licence et ressources distribuées ou vendoriées. Les exclusions déclarées par Git affectent le conditionnement concerné. Le matériau vendorié identifié par A porte une attribution MIT. Elle reste associée à ce matériau. Les documents d’exemple et ressources statiques fournissent de l’information ou des illustrations. Leur provenance, leur disponibilité et les droits de redistribution demeurent des questions propres à Q-19.

**Questions associées** [Q-19](#q-19).

**Portée de lecture** Fiche de famille à profondeur mixte. Les ressources et exemples restent à leur portée d’identification et les contrats locaux à la portée des références.

[ARTEX `.gitattributes` L1–5][SRC-053] · [ARTEX `LICENSE` L1–12][SRC-054] · [ARTEX `scripts/test-extract-changelog-section.sh` L35–54][SRC-055] · [ARTEX `web/scripts/check-i18n.mjs` L40–60][SRC-056] · [ARTEX `scripts/poc/php2shell/LICENSE` L1–7][SRC-057]


<a id="ab-03"></a>
## AB-03 — Cycle des engagements et activité


<a id="ab-03-01"></a>
### AB-03.01 — Engagements, entrée et objectifs

<a id="ax-task"></a>
#### AX-TASK — Engagements, cycle et interfaces opérateur

**Origines** A `A-TASK` · B `A-WORK`.

L’engagement lie identité, description, objectif, état persistant et données de restitution à une exploration. Le Manager possède son référentiel. Les opérations serveur de création, consultation et transition alimentent la console et les services de tâche. Les chemins de pause, reprise, relance et fin utilisent des contrats d’exécution et d’admission distincts. L’héritage ajoute des sources de données à certaines vues, tout en conservant l’identité de la tâche consultée. Le formulaire de création, l’admission et la complétude du résultat se vérifient indépendamment dans [AX-TASKDEF](#ax-taskdef), [AX-ADMISSION](#ax-admission) et Q-01.

[ARTEX `server/task_control.go` L72–152][SRC-058] · [ARTEX `server/task_metadata.go` L20–68][SRC-059] · [ARTEX `server/task_control.go` L92–128][SRC-060] · [ARTEX `server/manager.go` L1130–1144][SRC-061]

<a id="ax-taskdef"></a>
#### AX-TASKDEF — Métadonnées, modèles et données soumises à la création

**Origines** A `A-TASK` · B `A-TASKDEF` · Parent [AX-TASK](#ax-task).

Le modèle de tâche préremplit des champs éditables de description, objectif, catégorie et règles. La requête emporte les valeurs effectivement soumises. Catégories, modèles et identifiants de compte ont des écritures séparées. Dans le handler recoupé, la tâche est créée avant les insertions successives de credentials. Une erreur peut produire une réponse 400 avant `launchTask` et laisser la tâche ainsi que les écritures précédentes persistées. Le stockage scellé et le masque d’affichage relèvent de [AX-SECRETS](#ax-secrets). La branche étudiée fixe la portée de l’observation sur la création partielle.

**Questions associées** [Q-18](#q-18).

[ARTEX `server/server.go` L310–419][SRC-007] · [ARTEX `db/tasks.go` L13–109][SRC-062] · [ARTEX `server/task_assets.go` L24–92][SRC-063] · [ARTEX `server/server.go` L1827–1893][SRC-064] · [ARTEX `server/server.go` L1884–1921][SRC-065] · [ARTEX `web/src/app/(main)/function/tasks/page.tsx` L3216–3248][SRC-066] · [ARTEX `web/src/app/(main)/function/tasks/page.tsx` L3297–3311][SRC-067] · [ARTEX `server/server.go` L1880–1915][SRC-068]

<a id="ax-goals"></a>
#### AX-GOALS — Décomposition des objectifs et contrat de repli

**Origines** A `A-GOALS` · B `A-WORK`, `A-ROLE-PLANNER` · Parent [AX-TASK](#ax-task).

La décomposition reçoit le texte de but et le contexte d’engagement et matérialise des objectifs validés pour le graphe. Le serveur rattache les résultats au cycle de préparation et d’admission. L’absence de fournisseur signalée par `ErrGoalDecompositionNoProvider` admet un but brut dans la branche prévue. Une réponse de modèle invalide est refusée par le chemin contrôlé. La modification d’état d’un objectif dépend des écritures du graphe et de la provenance du fait associé, contrôlée dans le scénario de [AX-FACTS](#ax-facts). La qualité de décomposition reste ouverte.

Le contrôle initial applique des préconditions différentes aux faits, capacités et constats locaux. Le maintien d’un objectif déjà atteint lors de la révision du triage utilise un prédicat d’alternative propre au SQL. Ce prédicat ne répète pas les contrôles de provenance et de liaison du chemin initial. Une édition du texte ou de la classe dans le writer lu ne réévalue pas la preuve existante. L’écriture du lien de preuve et celle de l’état de l’objectif sont séparées dans le chemin outillé. La présence d’un objectif sans état ouvert, les conditions de fin liées à la découverte et la mesure du [Coverage Ledger](#ax-ledger) répondent à des contrats distincts. Voir [Q-05](#q-05) et [Q-17](#q-17).

[ARTEX `agent/tools.go` L1549–1719][P52-006] · [ARTEX `db/notification.go` L585–625][P52-007] · [ARTEX `db/exploration.go` L329–359][P52-008]

**Questions associées** [Q-01](#q-01), [Q-17](#q-17), [Q-21](#q-21).

[ARTEX `server/goals.go` L29–116][SRC-069] · [ARTEX `agent/goals.go` L128–267][SRC-070] · [ARTEX `server/task_control.go` L92–128][SRC-060] · [ARTEX `web/src/app/(main)/function/tasks/detail/page.tsx` L265–323][SRC-071] · [ARTEX `server/goals.go` L377–440][SRC-072] · [ARTEX `server/orchestration.go` L39–68][SRC-073] · [ARTEX `server/goals.go` L16–47][SRC-074]


<a id="ab-03-02"></a>
### AB-03.02 — Admission, état et déclencheurs

<a id="ax-admission"></a>
#### AX-ADMISSION — Admission, disponibilité, décision de file et réconciliation

**Origines** A `A-ADMISSION`, `A-TASK` · B `A-WORK`, `A-MANAGER`, `A-ENGINE` · Parent [AX-TASK](#ax-task).

Le serveur décide de l’admission et de la mise en file selon l’état de tâche et la disponibilité. Il distingue demande d’admission, démarrage effectif et réconciliation d’états. Il tient le verrou de concurrence d’admission, partagé avec l’installation de la barrière de suppression. Sous verrou, il résout de nouveau la tâche et vérifie que le handle est toujours courant. Une tâche supprimée, remplacée ou engagée dans la suppression est refusée. La barrière d’opération de l’Engine complète ce contrôle local.

Le Manager écrit la file persistante et conditionne l’écriture de l’admission à l’état attendu. L’Engine possède le handle qui matérialise l’exécution et fournit son état de disponibilité. Le bootstrap vérifie les préconditions de l’engagement avant le lancement. L’interface d’admission indique notamment si le travail est mis en file. La file d’intents et la file de conversations du scheduler ont d’autres propriétaires. La couverture des déclencheurs, l’équité et la reprise sous panne demeurent en Q-01.

**Questions associées** [Q-01](#q-01), [Q-18](#q-18).

[ARTEX `server/task_admission_test.go` L301–397][SRC-075] · [ARTEX `server/goals.go` L29–116][SRC-069] · [ARTEX `server/manager.go` L1130–1144][SRC-061] · [ARTEX `server/task_control.go` L92–128][SRC-060] · [ARTEX `server/goals.go` L190–217][SRC-076] · [ARTEX `server/goals.go` L249–315][SRC-077] · [ARTEX `server/manager.go` L1388–1439][SRC-078] · [ARTEX `server/goals.go` L128–175][SRC-091]

<a id="ax-manager"></a>
#### AX-MANAGER — Référentiel de tâche et écriture des transitions persistantes

**Origines** A `A-TASK`, `A-ADMISSION` · B `A-MANAGER` · Parent [AX-TASK](#ax-task).

Le Manager tient le référentiel d’engagement et ouvre leurs handles de stockage. Il persiste l’état de tâche et les transitions de file, fournit les objets consultés par le serveur et collabore avec l’Engine pour l’état joint. Le snapshot d’un handle en cours d’exécution est une vue distincte de l’état durable du Manager. Les opérations d’archive ferment ou rouvrent les accès selon le cycle de la tâche. Les limites de cohérence entre dépôt, handle et projections sont ouvertes sous concurrence et panne.

L’abandon d’une suppression part d’une hypothèse conservatrice de pause. Si la ligne persistée ne peut être relue dans la branche prévue, le contrôle peut retrouver les états de pause et de file depuis la projection du Manager. Le test HTTP de suppression après commit n’exerce pas ce repli. La réconciliation entre la suppression ordinaire et les stages d’archive est décrite dans [AX-ARCHIVE](#ax-archive).

[ARTEX `server/server_mgmt.go` L210–234][P52-004] · [ARTEX `server/task_delete_barrier_test.go` L349–365][P52-005]

**Questions associées** [Q-01](#q-01).

[ARTEX `server/manager.go` L115–136][SRC-079] · [ARTEX `server/manager_lifecycle_test.go` L9–110][SRC-080] · [ARTEX `server/manager.go` L1130–1144][SRC-061]

<a id="ax-sched"></a>
#### AX-SCHED — Déclencheurs, ordonnancement et curseur

**Origines** A `A-SCHED` · B `A-EVENT` · Parent [AX-TASK](#ax-task).

Le Scheduler examine les intervalles, l’apparition d’un constat, l’atteinte d’un objectif, l’expiration d’une tâche, les événements d’appel d’outil et la création d’une tâche. Les intervalles utilisent le dernier déclenchement de la règle. Les constats, appels d’outil et créations utilisent des positions de lecture persistées. Les objectifs atteints et expirations utilisent des ensembles d’événements consommés. Lorsque la passe examine une famille, elle peut avancer son état sans règle active pour cette famille. Une passe sans aucun déclencheur activé revient plus tôt. Consommation, persistance et lancement sont des opérations distinctes.

`StartTriggeredRun` remet les demandes à [AX-CHAT](#ax-chat), qui possède une file en mémoire par agent. Le mode série limite le traitement à une conversation à la fois et permet une fusion selon la politique configurée. Le mode parallèle utilise sa propre limite et consomme sans fusion. [AX-ADMISSION](#ax-admission) traite de son côté l’état et le démarrage des engagements. Équité et reprise des deux mécanismes restent à qualifier en Q-01 et Q-03.

**Questions associées** [Q-01](#q-01).

[ARTEX `server/scheduler.go` L1–145][SRC-081] · [ARTEX `db/triggers.go` L14–37][SRC-082] · [ARTEX `server/scheduler.go` L42–54][SRC-083] · [ARTEX `server/broadcast.go` L18–58][SRC-084] · [ARTEX `server/scheduler.go` L133–186][SRC-085] · [ARTEX `server/scheduler.go` L270–332][SRC-086] · [ARTEX `server/scheduler.go` L116–179][SRC-622] · [ARTEX `server/scheduler.go` L182–330][SRC-623] · [ARTEX `server/conversations.go` L643–732][SRC-624]


<a id="ab-03-03"></a>
### AB-03.03 — Engine, budgets et échéance

<a id="ax-engine"></a>
#### AX-ENGINE — Coordination d’exécution, handle et finalisation

**Origines** A `A-ENGINE` · B `A-ENGINE` · Parent [AX-TASK](#ax-task).

L’Engine coordonne les exécutions et leurs états en mémoire. Le verrou et la vérification du handle courant bornent certaines décisions de lancement ou de reprise. Les variantes examinées distinguent pause d’engagement et pause d’intent, perte de claim, retour de limite et annulation. Le contrôle de version d’état borne l’écriture persistante lors d’un changement concurrent. L’Engine articule intents, rôle de planification, retour de travail et finalisation, puis projette état et activité vers les interfaces de tâche. Le retour de compte et l’état terminal interviennent dans des chemins distincts. Le Manager conserve les transitions durables. Le cycle de l’Engine ne garantit pas la cohérence de tous les caches et états après reprise. Voir [AX-DEADLINE](#ax-deadline) et Q-01.

Le moteur acquiert l’intent par un claim conditionnel de la frontier puis transmet le jeton de propriété au run qui effectue le settlement. Le bail et le heartbeat bornent la reprise de l’intent. Ils ne clôturent pas l’engagement et ne protègent pas à eux seuls tous les effets du Worker. La voie de run détaché réemploie le settlement dans les chemins lus. Le drainage et la concurrence entre ces chemins restent en Q-01.

[ARTEX `server/engine.go` L1187–1240][P52-001] · [ARTEX `db/intent_admission.go`][P52-002] · [ARTEX `server/claim_heartbeat_test.go`][P52-003]

**Questions associées** [Q-01](#q-01), [Q-02](#q-02), [Q-07](#q-07), [Q-16](#q-16).

[ARTEX `server/engine.go` L188–226][SRC-087] · [ARTEX `server/engine_timeout.go` L29–74][SRC-088] · [ARTEX `server/engine.go` L188–205][SRC-089] · [ARTEX `server/engine_timeout.go` L132–159][SRC-090] · [ARTEX `server/goals.go` L128–175][SRC-091]

<a id="ax-budget"></a>
#### AX-BUDGET — Budget d’usage LLM cumulé par tâche

**Origines** A `A-BUDGET` · B `A-BUDGET` · Parent [AX-ENGINE](#ax-engine).

Le budget de tâche agrège l’usage LLM cumulé à partir des événements ou écritures comptables retenus. Le contrôle compare l’usage au plafond configuré et relie l’atteinte du budget à un état de fin ou à la restitution d’incomplétude. L’échéance est une horloge séparée. La pression de contexte se calcule sur la fenêtre d’une requête, à un autre niveau. Le ledger d’usage associe tâche et usage remonté et peut reprendre un cumul persisté. Les limites de tâche, d’intent, de tours et de durée ont leurs états propres. Le motif final et la restitution de complétude restent distincts des compteurs. Le traitement des écritures tardives et la tenue du plafond sous panne restent à qualifier en Q-02.

Au redémarrage, la reconstitution de consommation sélectionne des catégories d’usage persistées. Les moyennes conservées pour les workers et le cache d’échéance n’ont pas la même reprise. Le commentaire historique d’environnement ne suffit pas à caractériser ce chemin. Le test de pause et reprise borne son assertion aux états déjà décrits dans [AX-DEADLINE](#ax-deadline).

[ARTEX `server/engine_budget.go`][P52-054] · [ARTEX `agent/budget.go`][P52-055]

**Questions associées** [Q-02](#q-02), [Q-15](#q-15).

[ARTEX `server/engine_budget.go` L1–101][SRC-092] · [ARTEX `agent/budget.go` L1–35][SRC-093] · [ARTEX `server/engine_budget.go` L16–40][SRC-094] · [ARTEX `db/llm_usage.go` L45–63][SRC-095]

<a id="ax-deadline"></a>
#### AX-DEADLINE — Échéance d’exécution, cache et états de pause et reprise

**Origines** A `A-BUDGET`, `A-ENGINE` · B `A-ENGINE` · Parent [AX-ENGINE](#ax-engine).

La première exécution réelle, lorsque le modèle est prêt, initialise le premier départ et l’échéance persistée. L’Engine garde un cache et le handle expose un état courant. Dans le chemin lu, `taskDeadline` préfère le cache et le coordinateur lit l’échéance et l’état terminal. La reprise ordinaire relance ou réveille le dispositif sans rafraîchissement explicite du cache dans la branche étudiée. L’extension explicite met à jour le cache et la reprise d’une tâche expirée efface les marqueurs du run précédent pour permettre un nouveau départ. Le risque de divergence est statique et ciblé. Le test de pause et reprise observe le décalage SQL et le snapshot du handle. Il ne consulte pas le cache du coordinateur. L’effet observable après reprise et sous concurrence reste ouvert en Q-02.

**Questions associées** [Q-02](#q-02).

[ARTEX `server/engine_timeout.go` L29–74][SRC-088] · [ARTEX `server/task_pause_deadline_test.go` L14–78][SRC-096] · [ARTEX `server/engine_timeout.go` L132–159][SRC-090] · [ARTEX `server/engine.go` L188–205][SRC-089] · [ARTEX `server/engine_timeout.go` L88–131][SRC-097] · [ARTEX `server/engine.go` L375–411][SRC-098] · [ARTEX `server/engine_timeout.go` L88–98][SRC-099] · [ARTEX `server/engine_timeout.go` L191–218][SRC-100] · [ARTEX `server/engine_timeout.go` L88–152][SRC-625] · [ARTEX `server/engine_timeout.go` L335–345][SRC-626]


<a id="ab-03-04"></a>
### AB-03.04 — Activité, projection et intervention

<a id="ax-activity"></a>
#### AX-ACTIVITY — Journal d’activité, diffusion, outbox, projection et curseurs

**Origines** A `A-ACTIVITY` · B `A-EVENT`, `A-UI-HELPER`, `A-UI-NAV` · Parent [AX-TASK](#ax-task).

Le journal d’exploration porte une identité de séquence quand l’écriture durable réussit. L’Engine renseigne alors l’ID et diffuse l’enregistrement. En cas d’échec, il tente l’insertion dans l’outbox si le store existe. Cette tentative peut à son tour échouer. Si le diffuseur est présent, une notice d’erreur peut être publiée sans ID durable, indépendamment de la tentative d’outbox. Le schéma d’outbox conserve payload, erreurs, tentatives et dates sans FK vers l’exploration pour admettre certains états où elle manque. La reprise porte sur les entrées effectivement en file.

La vue SSE utilise le `snapshot_cursor` du store de la tâche consultée. Des lignes historiques héritées peuvent être lues ailleurs et annotées. La console fusionne les lignes et événements par identité puis trie sa projection. Les tests lus portent sur les pages ascendantes, l’absence de doublons et les comptes de leur scénario. L’outbox de notifications suit [AX-NOTIFY](#ax-notify).

Le flush sélectionne les entrées par identifiant avant les transactions par entrée. L’écriture de l’activité et le retrait de cette entrée sont atomiques dans la transaction lue. Le plafond de tentatives et l’abandon d’une entrée limitent la reprise. Le test de double flush est séquentiel.

`BroadcastTab` lit les nœuds du graphe d’exploration via `explorationNodes` avec page, taille, filtres, recherche et tri. Quand l’actualisation périodique est activée, la liste se rafraîchit sur la première page triée du plus récent au plus ancien. Ailleurs, après le premier rendu, les requêtes actualisent le total et le compteur de nouveaux éléments, calculé comme l’écart positif entre le total courant et le dernier total de la vue live. Le résultat visible reste celui du dernier rendu réussi. Le `Broadcaster` distribue des événements d’activité en mémoire aux abonnés de la tâche via des canaux tamponnés. L’envoi à chaque abonné est non bloquant et l’événement peut être perdu pour cet abonné si son tampon est plein. L’oracle du [helper de fusion UI](#ax-ui-helper) porte sur sa transformation locale. La livraison et la cohérence des vues restent en [Q-03](#q-03) et [Q-10](#q-10).

[ARTEX `db/activity_outbox.go` L55–118][P52-036] · [ARTEX `db/activity_outbox_test.go` L20–99][P52-037] · [ARTEX `server/broadcast.go`][P52-038] · [ARTEX `broadcast-tab.tsx` L457–531][P6-001]

**Questions associées** [Q-03](#q-03), [Q-10](#q-10), [Q-17](#q-17), [Q-21](#q-21).

[ARTEX `server/server.go` L3529–3652][SRC-101] · [ARTEX `db/activity_outbox.go` L37–118][SRC-102] · [ARTEX `server/server.go` L3276–3345][SRC-005] · [ARTEX `db/activity_outbox.go` L37–59][SRC-103] · [ARTEX `server/engine.go` L721–769][SRC-104] · [ARTEX `db/activity_outbox.go` L82–116][SRC-105] · [ARTEX `server/server.go` L3297–3345][SRC-106] · [ARTEX `db/activity_page_test.go` L45–124][SRC-107] · [ARTEX `server/engine.go` L721–771][SRC-627]

<a id="ax-operator"></a>
#### AX-OPERATOR — Interventions humaines, demande et effet sur l’exécution

**Origines** A `A-OPERATOR` · B `A-APPROVAL`, `A-BROWSER`, `A-EVENT` · Parent [AX-TASK](#ax-task).

Une demande issue du périmètre d’un travail possède question, tâche, intent, identité de demande et éventuellement pièce jointe. Une activité est publiée avant la transition de pause. La pause peut échouer après publication. Le traitement de réponse possède ses états de contrôle, compare la demande courante et rend un résultat distinct de la reprise d’exécution. Approbation d’une décision, intervention de tâche et contrôle d’un navigateur partagent des surfaces opérateur, avec états propres. Q-07, Q-11 et Q-16 gardent les garanties ouvertes.

**Questions associées** [Q-01](#q-01), [Q-03](#q-03), [Q-07](#q-07), [Q-11](#q-11), [Q-16](#q-16).

[ARTEX `server/ask_operator.go` L32–92][SRC-108] · [ARTEX `server/ask_operator_test.go` L337–353][SRC-109] · [ARTEX `server/engine.go` L721–788][SRC-110] · [ARTEX `db/migrations/0019_chat_bridge_approvals.sql` L11–30][SRC-111] · [ARTEX `server/intent_intervention.go` L38–107][SRC-112]

<a id="ax-task-outcome"></a>
#### AX-TASK-OUTCOME — Mesure de production et de coût indicatif par tâche

**Origines** Browser Legacy R01.09 et R01.15 (S32-08) · Codex Legacy B2.1, lot tâches · Parent [AX-TASK](#ax-task).

La route GET `/api/tasks/{id}/outcome` délègue à `DB.TaskOutcome`. Le résultat est une projection JSON calculée sur une tâche non supprimée, sans état durable propre. Il fournit l’ID et le statut de la tâche, sa catégorie et son entreprise, ainsi que les mesures suivantes.

- **Constats de la tâche.** Le total inclut tous ses constats. Le groupe confirmé réunit `confirmed`, `resolved` et `fixed`. Le groupe ouvert réunit `pending` et `in_progress`. `false_positive` et `duplicate` ont leurs propres compteurs. Les sévérités `critical`, `high`, `medium` et `low` sont comptées dans le seul groupe confirmé.
- **Recontrôles et activité.** Les recontrôles des constats de la tâche sont comptés par verdict `reproduced`, `fixed` et `inconclusive`, sans filtre sur le statut du dossier de recontrôle. Les tokens d’entrée, de sortie, de lecture et d’écriture du cache sont additionnés sur les lignes `activity` de type `result` de l’exploration de la tâche.
- **Usage et durée.** Le compteur d’outils compte les lignes `tool_usage` par `task_id`. Le compteur de recherches de skills manquées compte les lignes `skill_usage` de la tâche où `found` est faux. La durée murale en secondes va du premier run, ou à défaut de la création, à la fin enregistrée, ou à défaut à l’heure de la requête. Elle est bornée à zéro et inclut les pauses comprises dans cet intervalle.

La requête remplace les identifiants de catégorie ou d’entreprise absents et les agrégats SQL nuls par zéro. Le handler répond 400 pour un ID invalide, 404 si aucune tâche non supprimée n’est trouvée et 500 pour les autres erreurs de requête.

L’oracle `TestTaskOutcomeCard` vérifie, sur sa fixture PostgreSQL, la réponse 200, l’ID et le statut retournés, les compteurs et l’exclusion des lignes d’activité hors `result`. Pour la durée, il vérifie uniquement la non-négativité. Les cas HTTP d’erreur exercés sont 400 et 404. La formule de durée et le chemin 500 sont établis par la lecture du code. Le test peut être ignoré en l’absence du PostgreSQL de test. L’utilisation effective d’un écran reste à établir. La projection mesure la production de la tâche et fournit des indicateurs de coût, distincts du temps CPU, de la facturation, du [Coverage Ledger](#ax-ledger), de la [vérification de preuve](#ax-verify) et de la [télémétrie LLM](#ax-llm-trace).

**Questions associées** [Q-17](#q-17), [Q-21](#q-21).

[ARTEX `server/server.go` L820][P52-099] · [ARTEX `server/task_outcome.go` L11–31][P52-100] · [ARTEX `db/task_outcome.go` L40–118][P52-101] · [ARTEX `server/task_outcome_test.go` L14–121][P52-094]

<a id="dgm-02"></a>
#### DGM-02 — Cycle d’engagement et restitution d’activité

```mermaid
flowchart TD
  Schedule["Scheduler · règles et états consommés"] -->|déclenchement de conversation| Chats["Serveur · file mémoire par agent"]
  Chats -->|selon série, parallèle et fusion| Run["Conversation déclenchée"]

  Request["Demande de démarrage, reprise ou suivi"] -->|demande de passage| Admission["Serveur · admission et réconciliation"]
  Admission -->|persiste file ou transition via| Manager["Manager · état durable"]
  Admission -->|démarrage selon disponibilité| Engine["Engine · handle courant"]
  Engine -->|fin ou pause coordonnée| Manager
  Cache["Échéance en cache et état persistant"] -.->|lecture locale · convergence ouverte| Engine
  Engine -->|activité produite| Write["Tentative de persistance"]
  Write -->|succès avec ID| Store["Journal de la tâche"]
  Write -->|succès · publie le record avec son ID| Live["Diffusion live"]
  Write -->|échec · tente la mise en outbox| TryQueue["Insertion conditionnelle en outbox"]
  TryQueue -->|succès| Outbox["Outbox d’activité"]
  TryQueue -->|échec ou store absent| NoQueue["Entrée absente de la file"]
  Outbox -->|reprise selon le chemin| Store
  Write -.->|échec · notice si diffuseur présent| Live
  Store -->|curseur du store consulté| View["Vue SSE et projection UI"]
  Live -->|record durable ou notice sans ID durable| View
  Inheritance["Historique hérité annoté"] -->|lignes de contexte| View
```

Le scheduler produit des demandes de conversation et conserve ses propres états de déclenchement. L’admission utilise la file durable des engagements. Après échec d’une écriture d’activité, la notice live et l’insertion en outbox ont des issues indépendantes. Le curseur d’ouverture relève de la tâche consultée. L’historique affiché peut incorporer une source héritée. Q-02 couvre l’effet runtime de l’horloge et Q-03 la conservation après erreur.

<a id="ab-03-05"></a>
### AB-03.05 — Interface inter-engagements et workspace

<a id="ax-workspace"></a>
#### AX-WORKSPACE — Espace de travail et artefacts opérateur

**Origines** A `A-WORKSPACE` · B `A-OPER` · Parent [AX-TASK](#ax-task).

Les handlers liste, lecture, écriture et transfert résolvent des chemins à partir d’une racine de travail et appliquent exclusions et contrôles de type. Les données transportées peuvent être du texte, du binaire ou des métadonnées, avec limites selon la route. L’auxiliaire Unix ouvre, synchronise et ferme le répertoire, tandis que la variante non-Unix est sans effet. Un scénario de test vérifie refus hors de la racine et lecture valide à l’intérieur. Durabilité des appelants, concurrence entre contrôle et mutation et garanties de confinement restent à qualifier.

**Questions associées** [Q-04](#q-04), [Q-07](#q-07), [Q-16](#q-16).

[ARTEX `server/workspace.go` L30–93][SRC-113] · [ARTEX `web/src/app/(main)/function/workspace/page.tsx` L58–163][SRC-114] · [ARTEX `server/workspace.go` L117–164][SRC-115] · [ARTEX `server/symlink_confinement_test.go` L169–268][SRC-116] · [ARTEX `server/sync_dir_unix.go` L1–15][SRC-117] · [ARTEX `server/sync_dir_other.go` L1–7][SRC-118]

<a id="ax-orch"></a>
#### AX-ORCH — Interface hôte d’opérations entre engagements

**Origines** A `A-ORCH` · B `A-CHAT`, `A-TASKDEF`, `A-MANAGER`, `A-TOOLS` · Parent [AX-TASK](#ax-task).

Le catalogue hôte expose des fonctions de coordination entre engagements. Il couvre la consultation des tâches et profils, le contrôle du cycle d’engagement, la consultation du graphe et des constats, les traces et les interfaces de preuve et de rapport. La disponibilité de ces fonctions passe par des liaisons explicites par agent et par la résolution de visibilité des outils. Les handlers traitent métadonnées et liaisons parent et remettent l’admission et le lancement au cycle de tâche. La référence parent peut être écrite après création sur un chemin best effort. Les préconditions de bootstrap et la décision d’admission restent au service propriétaire de l’engagement. Voir [AX-AUTO](#ax-auto) pour la composition de rôle et [AX-POLICY](#ax-policy) pour les limites d’autorisation de la surface.

**Questions associées** [Q-01](#q-01).

[ARTEX `server/orchestration.go` L43–88][SRC-119] · [ARTEX `agent/chat.go` L75–140][SRC-120] · [ARTEX `agent/chat.go` L259][SRC-121] · [ARTEX `agent/assembly.go` L19–62][SRC-122] · [ARTEX `server/orchestration.go` L39–68][SRC-073] · [ARTEX `server/goals.go` L16–47][SRC-074]


<a id="ab-04"></a>
## AB-04 — Données, persistance et graphes


<a id="ab-04-01"></a>
### AB-04.01 — Persistance, migrations, secrets et archives

<a id="ax-data"></a>
#### AX-DATA — Persistance PostgreSQL et unités de travail

**Origines** A `A-DATA` · B `A-DATA` · Parent [AX-BASE](#ax-base).

L’ouverture du store PostgreSQL établit pool et ping, puis coordonne schéma, migrations et seed sous verrou. Les écritures de tâches, graphes, actifs, décisions et activité ont des frontières locales et des effets différés distincts. Le modèle relationnel constitue l’état durable des services métier. Les magasins de trafic et de fichiers sont séparés. Les assertions d’adoption ou de migration décrivent des scénarios statiques. Les séries de pannes, la couverture de chaque DDL et la cohérence inter-magasins restent ouvertes en Q-03 et Q-04.

**Questions associées** [Q-03](#q-03), [Q-11](#q-11), [Q-21](#q-21).

[ARTEX `db/db.go` L35–107][SRC-123] · [ARTEX `db/schema.sql` L522–543][SRC-124] · [ARTEX `db/db.go` L56–108][SRC-125] · [ARTEX `db/schema.sql` L28–41][SRC-126]

<a id="ax-migrations"></a>
#### AX-MIGRATIONS — Initialisation, évolution de schéma et réparations de données

**Origines** A `A-MIGRATIONS` · B `A-DATA` · Parent [AX-DATA](#ax-data).

Le chargeur ordonne les migrations versionnées et conserve numéro, nom, empreinte et date dans le registre. Il vérifie l’historique avant application des migrations restantes, avec transactions locales et traitement d’erreurs prévu par étape. L’installation initiale de schéma, l’adoption d’une base et la réparation de données de départ sont des chemins différents. La réparation du texte d’un outil builtin marque l’état après le résultat et garde les éditions opérateur dans la branche vérifiée. Le respect du registre de migrations et l’atomicité de toutes les étapes sont des propriétés distinctes. Q-20 garde l’analyse détaillée.

Le corpus contient 19 migrations embarquées. Les familles observées couvrent usage et télémétrie, index, règles et hooks, outbox, preuves, leçons, profils et bridge. La réparation 0017 vise la provenance de certains faits historiques de capture. Elle incrémente leur version de contenu et retire les digests et relations concernés dans son périmètre. La concordance avec un catalogue effectivement migré et le roundtrip d’une base ancienne restent en [Q-20](#q-20).

[ARTEX `db/migrate.go`][P52-044] · [ARTEX `db/migrations/0017_legacy_fact_capture_provenance.sql` L1–34][P52-045]

**Questions associées** [Q-03](#q-03), [Q-20](#q-20).

[ARTEX `db/migrate.go` L1–25][SRC-127] · [ARTEX `db/migrate_test.go` L298–372][SRC-128] · [ARTEX `db/migrate.go` L179–189][SRC-129] · [ARTEX `db/migrate_test.go` L15–37][SRC-130] · [ARTEX `server/fact_input_schema.go` L1–55][SRC-131]

<a id="ax-secrets"></a>
#### AX-SECRETS — Secrets scellés et comptes, valeur enregistrée et représentation masquée

**Origines** A `A-SECRET` · B `A-SECRETS`, `A-TASKDEF` · Parent [AX-DATA](#ax-data).

Le protecteur charge le matériel fourni ou la clé locale, valide le format et traite les valeurs héritées avant de publier le protecteur. Si la clé est absente et que les colonnes instrumentées contiennent déjà des valeurs scellées, l’initialisation échoue au lieu de créer une clé de remplacement. Une erreur de lecture ou un format inadéquat remonte également comme erreur. Des colonnes et réglages explicitement enregistrés sont scellés dans une enveloppe versionnée. Le mécanisme lu utilise AES-GCM, un nonce aléatoire et un AAD lié au contexte de colonne.

Les familles instrumentées comprennent certains champs de profils LLM, environnements MCP, mots de passe de comptes de tâche, configurations de canaux et de passerelles, champs d’exécution des outils personnalisés, en-têtes de preuve, champs de configuration et d’historique de trafic et réglages inscrits au registre. La valeur de restitution peut être masquée et une mise à jour peut garder la valeur antérieure. La preuve porte sur ces champs, avec rotation, confidentialité de bout en bout et reprise après erreur toujours ouvertes en Q-18.

Le domaine d’authentification du scellement dépend de la colonne ou du réglage. Le lecteur accepte certaines anciennes valeurs en clair. Les assertions sur la clé absente ou inadéquate portent sur les données préparées dans la fixture. La restauration d’archives contenant des en-têtes scellés dépend de la disponibilité de la clé applicable.

[ARTEX `db/secrets.go`][P52-059] · [ARTEX `db/evidence_secrets_test.go`][P52-060]

**Questions associées** [Q-11](#q-11), [Q-12](#q-12), [Q-18](#q-18).

[ARTEX `db/secrets.go` L80–126][SRC-132] · [ARTEX `db/secrets_test.go` L17–54][SRC-133] · [ARTEX `db/secrets.go` L154–186][SRC-134] · [ARTEX `db/secrets_test.go` L17–52][SRC-135] · [ARTEX `db/secrets.go` L251–317][SRC-628] · [ARTEX `db/secrets.go` L319–374][SRC-629]

<a id="ax-archive"></a>
#### AX-ARCHIVE — Paquet de tâche, restauration et façade distante

**Origines** A `A-ARCHIVE` · B `A-ARCHIVE` · Parent [AX-DATA](#ax-data).

Une file persistante fournit des jobs d’archivage, restauration ou suppression. L’archivage sélectionne les états de tâche admissibles, produit des snapshots et un paquet avec manifeste et somme de contrôle. Le trafic peut fournir un snapshot versionné avec liste de blobs, limité à la capture sous verrou local lue. La restauration reconstruit les ressources par étapes. Le paquet peut être local ou fourni via S3 quand configuré. Le journal distant garde un état distinct. Les chemins de reprise et les états d’échec portent sur leurs étapes. Le paquet tar.zst et son checksum sont distincts du job. Les variantes de manifeste documentées traitent en particulier le journal de télémétrie LLM. L’archivage sélectionne des tâches en pause ou terminales hors file, avec condition sur les dépendants. Les preuves lues distinguent le snapshot SQL en lecture répétable, le staging, le paquet et le passage en stockage froid avec une référence conservée en base. Les voies de reprise d’archive, de restauration et de suppression ont des états queued, en cours et en échec. Q-04 garde la cohérence entre PostgreSQL, SQLite de trafic, fichiers, paquet et journal.

Le format produit est v3. Le défaut 2 du DDL et les formats acceptés en lecture sont des données de compatibilité distinctes. Le périmètre SQL liste 22 tables. Les tables courante et historique du ledger sont absentes de l’export et de la liste de suppression de compaction lue. La conservation sur place avec le stub ne donne aucune garantie de portabilité du ledger. Les dossiers de recontrôle ne sont pas exportés et peuvent être supprimés par la cascade qui part d’un constat supprimé. La clé de conversation du dossier ne transmet pas cette cascade à la conversation.

Dans le chemin de restauration lu, les preuves sont préparées avant l’import du trafic SQLite, puis les fichiers sont installés et la restauration PostgreSQL est tentée. Le rollback des fichiers ne compense pas un import SQLite déjà commis. La reprise des stages de suppression dépend de l’autorité du journal et du type d’opération. Le passage à l’état froid, le paquet, sa copie distante et la sauvegarde d’installation ont des frontières distinctes. La convergence après un commit ambigu reste ouverte en [Q-04](#q-04).

[ARTEX `db/task_archives.go` L599–635][P52-010] · [ARTEX `db/task_archives_restore.go` L60–138][P52-011] · [ARTEX `db/schema.sql` L1220–1237][P52-012] · [ARTEX `server/task_archives.go` L362–425][P52-013] · [ARTEX `server/manager.go` L479–500][P52-014]

**Questions associées** [Q-04](#q-04), [Q-09](#q-09), [Q-12](#q-12), [Q-20](#q-20).

[ARTEX `server/task_archives.go` L39–133][SRC-136] · [ARTEX `server/task_archive_remote.go` L99–163][SRC-137] · [ARTEX `server/task_archives.go` L253][SRC-138] · [ARTEX `server/task_archive_remote.go` L77–145][SRC-139] · [ARTEX `traffic/archive.go` L14–70][SRC-140] · [ARTEX `server/task_archives.go` L185–238][SRC-141] · [ARTEX `server/task_archive_remote.go` L18–69][SRC-142] · [ARTEX `traffic/archive.go` L25–55][SRC-143]

#### DGM-03 — Magasins et frontières locales

```mermaid
flowchart LR
  Task["Manager et services métier"] -->|écritures SQL locales| PG["PostgreSQL"]
  Capture["Gestionnaire de trafic"] -->|index et écritures locales| SQLite["SQLite trafic"]
  Capture -->|corps référencés| Files["Fichiers et blobs locaux"]
  Task -->|artefacts de travail| Files
  PG -->|données de tâche| Archive["Travail d’archive"]
  SQLite -->|snapshot de trafic| Archive
  Files -->|données retenues| Archive
  Archive -->|manifeste et paquet| Package["Paquet local"]
  Archive -.->|si configuré| S3["Magasin S3"]
  Archive -.->|suivi distant distinct| Journal["Journal d’archives"]
```

Les flèches représentent des écritures, lectures ou transferts de portée locale. Le snapshot de trafic, le paquet et le journal ont des états distincts. Q-04 garde les garanties inter-magasins ouvertes.


<a id="ab-04-02"></a>
### AB-04.02 — Identité métier, import et enrichissement

<a id="ax-assets"></a>
#### AX-ASSETS — Catalogue, identité et liaisons d’actifs

**Origines** A `A-GRAPH` · B `A-ASSET`, `A-ASSET-CATALOG`.

Le catalogue conserve les objets typés, leurs identités, liaisons à une tâche et attributions organisationnelles. Les écritures d’upsert utilisent des clés propres au type. La lecture offre filtre et pagination, rattachement et retrait de référence. Un actif catalogue peut participer à plusieurs vues ou engagements. La projection de couverture ajoute des indicateurs de graphe et le scope de politique possède des décisions propres. Q-17 garde les règles d’identité et de fusion par type et Q-06 la portée des contrôles.

Les clés naturelles varient selon le type SQL, par exemple domaine normalisé, IP textuelle et combinaison propre à un service ou à un endpoint. L’association à la tâche et sa provenance sont séparées des ancres de graphe et du périmètre déclaré. Le lien tâche/actif a des writers complémentaires. Les effets de fusion et d’autorité dépendent du lecteur et du type.

[ARTEX `db/assets.go`][P52-046] · [ARTEX `db/task_assets.go`][P52-047] · [ARTEX `db/schema.sql`][P52-048]

**Questions associées** [Q-17](#q-17).

[ARTEX `db/assets.go` L19–63][SRC-144] · [ARTEX `db/asset_dsl.go` L1–85][SRC-145] · [ARTEX `db/assets.go` L87–115][SRC-146] · [ARTEX `db/asset_dsl.go` L163–200][SRC-147]

<a id="ax-company"></a>
#### AX-COMPANY — Organisation et périmètre organisationnel

**Origines** A `A-GRAPH` · B `A-COMPANY-SCOPE` · Parent [AX-ASSETS](#ax-assets).

Le référentiel distingue organisation, périmètre et rattachement d’actifs. Les chemins d’ajout de scope, d’attribution et de réattribution ont des entrées différentes. Les upserts SQL examinés conservent une attribution dont le champ company_source indique une source explicite lors d’un enrichissement automatique dans les branches où cette priorité est prévue. Les clés et règles dépendent du type d’actif. Le test de dispatch des travaux asynchrones couvre une autre responsabilité, décrite dans [AX-ENRICH](#ax-enrich). La synchronisation externe peut associer une organisation lorsque l’option est demandée. Ces écritures du référentiel ne suffisent pas à établir les droits d’un engagement ni la priorité de chaque preuve sous concurrence.

**Questions associées** [Q-17](#q-17).

[ARTEX `web/src/stores/company/company-store.ts` L16–22][SRC-148] · [ARTEX `db/task_scope.go` L116–241][SRC-149] · [ARTEX `db/assets.go` L87–115][SRC-146] · [ARTEX `db/companies.go` L123–172][SRC-150] · [ARTEX `db/assets.go` L395–422][SRC-162] · [ARTEX `db/assets.go` L545–570][SRC-163]

<a id="ax-ingest"></a>
#### AX-INGEST — Import typé et normalisation de résultats externes

**Origines** A `A-INGEST` · B `A-ASSET`, `A-ASSET-CATALOG` · Parent [AX-ASSETS](#ax-assets).

Les adaptateurs lisent des résultats bornés et typés, normalisent hôtes, services et URL, puis ajoutent données d’actifs et faits avec provenance et compteurs. Les formats Nmap XML, JSONL d’outils et JSON ont des chemins séparés. La lecture Nmap XML peut rendre un résultat partiel lorsque la troncature suit des événements déjà lus. L’import BBOT ignore les lignes non décodables. Pour un événement reconnu, `scope_distance` explicitement égal à zéro permet la provenance `tool_output`. Un champ absent ou non nul conduit à `third_party_intel` dans le chemin lu. Ce champ reste une déclaration de la source. La politique réseau et l’autorisation ont leurs propres contrôles. La déduplication et la reprise sont bornées par les parseurs et écritures observés.

**Questions associées** [Q-17](#q-17).

[ARTEX `agent/scan_ingest_tool.go` L37–136][SRC-151] · [ARTEX `agent/scan_ingest.go` L171–201][SRC-152] · [ARTEX `enrich/enrich.go` L46–67][SRC-153] · [ARTEX `server/sync_scopesentry.go` L258–313][SRC-154] · [ARTEX `agent/bbot_ingest.go` L70–120][SRC-155] · [ARTEX `agent/scan_ingest.go` L35–74][SRC-156] · [ARTEX `agent/fact_input.go` L16–42][SRC-157] · [ARTEX `agent/hypothesis.go` L13–39][SRC-158] · [ARTEX `agent/bbot_ingest.go` L70–93][SRC-630]

<a id="ax-enrich"></a>
#### AX-ENRICH — Enrichissement asynchrone et attribution

**Origines** A `A-ENRICH` · B `A-ASSET-ENRICH` · Parent [AX-ASSETS](#ax-assets).

L’insertion peut planifier un job typé dans une file mémoire bornée. Les workers appliquent un espacement et alimentent les upserts de métadonnées du catalogue. Les travaux DNS pour domaines ou sous-domaines et HTTP pour services avec URL ont des entrées différentes. Les types et clés d’écriture diffèrent selon les objets. `TestInsertAssetsTriggersEnrichment` vérifie le dispatch par type et la conservation du contexte appelant lors du traitement HTTP. Un scénario distinct vérifie l’absence de travail pour les IDs non persistés. La priorité de l’attribution d’entreprise relève des écritures SQL de [AX-COMPANY](#ax-company). Les abandons de file et erreurs d’upsert rendent l’enrichissement best effort. Son exhaustivité, sa fraîcheur et tous les cas de concurrence restent ouverts.

**Questions associées** [Q-17](#q-17).

[ARTEX `enrich/enrich.go` L67–103][SRC-159] · [ARTEX `agent/enrich_trigger_test.go` L29–96][SRC-160] · [ARTEX `enrich/enrich.go` L133–176][SRC-161] · [ARTEX `db/assets.go` L395–422][SRC-162] · [ARTEX `db/assets.go` L545–570][SRC-163] · [ARTEX `db/assets.go` L769–799][SRC-164]

<a id="ax-sync"></a>
#### AX-SYNC — Synchronisation externe d’actifs ScopeSentry

**Origines** A `A-SYNC` · B `A-ASSET-SYNC` · Parent [AX-ASSETS](#ax-assets).

Le serveur résout une connexion MCP configurée, consulte les ressources ScopeSentry paginées et importe les ressources sélectionnées. L’entrée peut porter sur un projet ou une tâche. L’import ajoute des actifs et des associations à partir des résultats, avec décision explicite pour organisation ou périmètre lorsque proposée. La réponse peut indiquer des traitements partiels ou des erreurs au sein du format d’API. Les écritures et le service distant ne fournissent pas, dans les chemins lus, un miroir complet ni de transaction partagée. Q-12 porte sur fidélité et disponibilité.

[ARTEX `server/sync_scopesentry.go` L47–62][SRC-165] · [ARTEX `web/src/app/(main)/function/sync/page.tsx` L113–127][SRC-166]


<a id="ab-04-03"></a>
### AB-04.03 — Graphes, faits, registres de couverture et capitalisation

Trois modèles de couverture et d’état coexistent. Le graphe d’exploration porte nœuds, faits et digests. Le graphe de couverture projette le catalogue et les affiliations. Le Coverage Ledger conserve déclarations courantes, historique et lacunes par surface et classe. Les connaissances embarquées et la capitalisation ont leurs propres dépôts et entrées.

[ARTEX `db/task_scope.go` L538–575][SRC-167] · [ARTEX `db/coverage_ledger.go` L207–259][SRC-168] · [ARTEX `db/digest.go` L122–151][SRC-169] · [ARTEX `db/coverage_ledger.go` L151–188][SRC-170]

<a id="ax-graph-exp"></a>
#### AX-GRAPH-EXP — Graphe d’exploration et ses nœuds et arêtes

**Origines** A `A-GRAPH` · B `A-GRAPH-EXP` · Parent [AX-TASK](#ax-task).

Le dépôt d’exploration écrit des nœuds typés, dont objectif, intent, fait et constat, avec état, origine et ancres de données. Le dépôt persiste certains ancrages avec le nœud. Les arêtes typées ont leurs propres écritures. La vue joint nœuds, arêtes et filiation, avec branche de source héritée. Les références d’actifs servent de liens de provenance et d’affichage. La complétude du graphe, la visibilité de toutes les références et la cohérence sous concurrence restent ouvertes.

**Questions associées** [Q-17](#q-17).

[ARTEX `db/exploration.go` L391–412][SRC-171] · [ARTEX `db/exploration_sources.go` L20–111][SRC-172] · [ARTEX `db/exploration.go` L226–252][SRC-173] · [ARTEX `db/schema.sql` L154–289][SRC-174]

<a id="ax-graph-digest"></a>
#### AX-GRAPH-DIGEST — Digests et membres dans le graphe d’exploration

**Origines** A `A-GRAPH`, `A-CONTEXT` · B `A-GRAPH-DIGEST` · Parent [AX-GRAPH-EXP](#ax-graph-exp).

Le compactor de graphe sélectionne des membres selon son état de génération et en synthétise une représentation. Le store ajoute le digest comme nœud d’exploration et conserve ses relations vers les membres. La lecture distingue nœuds repliés, agrégats et membres. Les états de round, refroidissement et version alimentent la sélection dans les chemins observés. Cette compaction du graphe a un état et un propriétaire séparés du transcript et de NOA. La fidélité des résumés et l’atomicité des opérations réparties restent ouvertes.

Les versions de contenu des membres, l’état actif et la signature du digest interviennent dans les chemins de réutilisation et d’invalidation. Les étapes de retrait et de création sont séparées. Les relations qu’affiche la vue et le registre canonique des membres répondent à leurs propriétaires. L’exclusivité d’un digest actif par membre reste une question de cohérence.

[ARTEX `db/digest.go` L15–174][P52-052] · [ARTEX `agent/compaction.go` L34–104][P52-053]

**Questions associées** [Q-17](#q-17).

[ARTEX `db/digest.go` L17–104][SRC-175] · [ARTEX `agent/tools_digest.go` L22–114][SRC-176] · [ARTEX `db/digest.go` L122–174][SRC-177] · [ARTEX `agent/compaction.go` L69–104][SRC-178]

<a id="ax-graph-assets"></a>
#### AX-GRAPH-ASSETS — Projection de couverture des actifs d’une tâche

**Origines** A `A-GRAPH`, `A-COVERAGE` · B `A-GRAPH-COVERAGE` · Parent [AX-ASSETS](#ax-assets).

La projection assemble nœuds d’actifs, regroupements organisationnels, arêtes et indicateurs à partir des liaisons de tâche. Elle distingue nœuds effectifs et regroupements, et peut montrer des données héritées selon la vue. L’indication « testé » s’appuie sur la présence d’ancrages de faits dans le chemin lu. La couverture sémantique du risque se consulte ailleurs dans [AX-LEDGER](#ax-ledger). Les scénarios du graphe observés bornent les preuves à la projection et à ses entrées.

L’indicateur de cible examinée peut être alimenté par l’ancrage d’un fact d’origine dans la projection lue. La population issue de ces CTE et des sources directes diffère de celle des résultats locaux du ledger. Les références du graphe expriment une lecture particulière du métier. Elles ne constituent pas une preuve d’exécution.

[ARTEX `db/task_scope.go` L514–763][P52-049] · [ARTEX `db/task_assets_context.go`][P52-050] · [ARTEX `db/coverage_ledger.go` L205–258][P52-051]

**Questions associées** [Q-17](#q-17).

[ARTEX `db/coverage_ledger.go` L55–188][SRC-179] · [ARTEX `agent/coverage_ledger.go` L17–91][SRC-180] · [ARTEX `db/coverage_graph_large_test.go` L87–169][SRC-181] · [ARTEX `web/src/app/(main)/function/tasks/detail/_tabs/coverage-graph-tab.tsx` L493–494][SRC-182]

<a id="ax-facts"></a>
#### AX-FACTS — Faits, provenance, confiance et hypothèses

**Origines** A `A-FACTS` · B `A-GRAPH-EXP`, `A-CONTEXT-DATA` · Parent [AX-GRAPH-EXP](#ax-graph-exp).

Source, confiance, provenance et état sont des champs distincts des faits et hypothèses écrits dans le graphe. Le traitement lit les activités pour corroborer certaines déclarations. Une observation système peut être écrite comme fait avec sa provenance. L’oracle associe un fait observé à une activité et permet l’acceptation d’un objectif dans son scénario. Une paraphrase non corroborée peut être rétrogradée avec source et confiance d’inférence, l’objectif restant ouvert. La présence d’une citation ne démontre pas la vérité de l’hypothèse.

**Questions associées** [Q-17](#q-17), [Q-21](#q-21).

[ARTEX `agent/fact_input.go` L20–42][SRC-183] · [ARTEX `agent/fact_provenance_test.go` L338–398][SRC-184] · [ARTEX `db/exploration.go` L226–252][SRC-173] · [ARTEX `db/schema.sql` L154–289][SRC-174] · [ARTEX `server/target_fingerprint.go` L285–314][SRC-185] · [ARTEX `agent/scan_ingest.go` L35–74][SRC-156] · [ARTEX `agent/fact_input.go` L16–42][SRC-157] · [ARTEX `agent/hypothesis.go` L13–39][SRC-158]

<a id="ax-ledger"></a>
#### AX-LEDGER — Coverage Ledger, historique et lacunes par surface et classe

**Origines** A `A-COVERAGE` · B `A-COVERAGE-LEDGER` · Parent [AX-TASK](#ax-task).

Le Coverage Ledger valide et normalise surface, classe, état et éléments justificatifs. Ses résultats déclarés comprennent reported, no_issue_found, ruled_out, not_applicable et needs_follow_up. Dans une transaction locale il consigne l’historique et met à jour l’entrée courante de la paire normalisée. Il projette les classes absentes, preuves ou raisons manquantes, relectures et complétude selon état de tâche. L’oracle distingue une entrée courante et deux historiques après variation de casse, refuse un outcome inconnu et maintient la complétude à faux lors de la fin sur budget testée. Le bilan normal de fin et la fermeture de toutes les lacunes sont deux états différents. Les preuves ou raisons absentes peuvent être signalées comme lacunes. Un pourcentage peut être absent lorsque son dénominateur est nul. La valeur mesurée porte sur le registre et sa convention. Q-17 et Q-21 gardent la qualification de la couverture réelle.

Le writer verrouille la tâche et borne le nombre de nouvelles clés. La lecture réunit entrées, classes de goals, compteurs de constats locaux et état de tâche dans des opérations séparées. Dans la voie de découverte lue, un artefact déclaré possédant la structure requise peut produire un fact avant l’écriture du ledger. Ces opérations n’ont pas de commit conjoint. Les erreurs et populations de l’API dédiée, du rapport et de l’interface de projection diffèrent. Comparer [AX-GRAPH-ASSETS](#ax-graph-assets) pour les actifs et [AX-TASK-OUTCOME](#ax-task-outcome) pour la mesure de production. Une classification de complétude ou un artefact déclaré ne qualifie ni l’autorisation ni la qualité d’une preuve.

[ARTEX `db/coverage_ledger.go` L149–258][P52-041] · [ARTEX `agent/coverage_ledger.go` L39–70][P52-042] · [ARTEX `agent/discovery_gate.go` L243–266][P52-043]

**Questions associées** [Q-17](#q-17), [Q-21](#q-21).

[ARTEX `db/coverage_ledger.go` L55–188][SRC-179] · [ARTEX `agent/coverage_ledger.go` L17–91][SRC-180] · [ARTEX `db/coverage_ledger.go` L151–188][SRC-170] · [ARTEX `agent/coverage_ledger.go` L61–91][SRC-186] · [ARTEX `db/coverage_ledger_test.go` L100–150][SRC-187]

<a id="ax-know"></a>
#### AX-KNOW — Taxonomies et référentiel de connaissances

**Origines** A `A-KNOWLEDGE` · B `A-KNOW`.

Le chargeur valide trois ensembles JSON embarqués, leurs noms de source, données et identifiants uniques. L’interface résout un identifiant exact ou retourne une recherche bornée par mots-clés ou source. Le pack conserve métadonnées, licence, URL et indicateurs de tronquage par entrée selon la source. La génération des ressources a un cycle distinct de la consultation embarquée. La provenance de chaque version, la redistribution et l’actualité des taxonomies restent ouvertes.

Le [manifeste versionné au commit étudié][P6-002], généré le 24 novembre 2026, déclare 706 entrées pour MITRE ATT&CK Enterprise, 133 pour l’OWASP Web Security Testing Guide (WSTG) et 956 pour MITRE Common Weakness Enumeration (CWE), soit 1 795 entrées. Le pack se consulte localement en lecture seule, par identifiant exact ou par recherche lexicale bornée. Cette voie lit les trois ensembles embarqués, sans intégration d’un flux CVE, NVD ou KEV dynamique ni recherche vectorielle dans ce pack. Les questions de provenance, d’actualité et de redistribution restent en [Q-17](#q-17) et [Q-19](#q-19). Le classement lexical des taxonomies se distingue de la sélection contextuelle des schémas d’outils. La mesure d’un miss ou d’un usage de skill ne qualifie pas le résultat de la recherche. Les modes d’enseignement restent ceux de [AX-LESSONS](#ax-lessons).

[ARTEX `knowledge/knowledge.go`][P52-089] · [Argos V2 `docs/research/references/artex/COMPONENTS.md` L63–76][P52-090]

[ARTEX `knowledge/knowledge.go` L16–52][SRC-188] · [ARTEX `agent/knowledge_tool.go` L14–49][SRC-189] · [ARTEX `knowledge/knowledge.go` L16–43][SRC-190] · [ARTEX `agent/knowledge_tool.go` L25–49][SRC-191]

<a id="ax-lessons"></a>
#### AX-LESSONS — Capitalisation et extraction de retours de tâche

**Origines** A `A-LESSONS` · B `A-LESSONS` · Parent [AX-KNOW](#ax-know).

Le serveur sélectionne les leçons en fonction du mode off, shadow ou injection, avec portée d’entreprise et de catégorie. L’extraction utilise états de constat et verdicts retenus, déduplication et sources de preuve. Le bloc transmis aux rôles et la consultation des leçons constituent des sorties différentes. Le test multi-entreprises lu attend l’absence d’extraction et de liaison de preuve dans le scénario. La portée des autres lecteurs, la pertinence des conseils et l’effet comportemental restent ouverts en Q-17.

Les migrations de preuves de leçons conservent retrait et historique à des périmètres distincts de l’usage des skills. La documentation du corpus décrit l’évolution automatisée du harness comme un contrat futur. Les mécanismes de leçons observés ne démontrent pas ce programme.

[ARTEX `db/migrations/0012_lesson_withdrawn.sql`][P52-091] · [ARTEX `db/migrations/0013_lesson_evidence_history.sql`][P52-092] · [ARTEX `RSI.md`][P52-093]

**Questions associées** [Q-17](#q-17).

[ARTEX `db/lessons.go` L143–157][SRC-192] · [ARTEX `server/lessons.go` L25–115][SRC-193] · [ARTEX `server/lessons.go` L25–62][SRC-194] · [ARTEX `db/lessons.go`][SRC-195] · [ARTEX `db/lessons_test.go` L273–318][SRC-196]


<a id="ab-05"></a>
## AB-05 — Constats et rapports


<a id="ab-05-01"></a>
### AB-05.01 — Constats, triage, projections et suivi

<a id="ax-find"></a>
#### AX-FIND — Constats, identité et cycle métier

**Origines** A `A-FIND` · B `A-FIND`.

L’écriture d’un constat d’exploration associe ID métier, nœud, ancres d’actifs et relation éventuelle à l’intent. Le dépôt persiste ces éléments dans le contrat transactionnel observé. Un constat autonome peut exister avec des références de tâche ou de nœud absentes. Le modèle garde état et sévérité du constat, état de rapport et évaluation déclarée. La persistance et la notification ont un contrat distinct. La chaîne de preuve, le triage et le recontrôle ont leurs propres états et références. Les conditions de validation internes bornent la preuve de cohérence.

Lorsqu’un triage invalidant entraîne une révision, le chemin SQL peut préserver un objectif atteint s’il trouve une alternative selon ses critères propres. Cette écriture n’effectue pas la validation initiale d’une preuve pour [AX-GOALS](#ax-goals). Le verdict du Reporter et le résultat d’un [recontrôle](#ax-retest) ne constituent pas la même décision. Les effets des différents writers et la révision de leurs références restent en [Q-05](#q-05) et [Q-17](#q-17).

[ARTEX `db/notification.go` L558–690][P52-009] · [ARTEX `db/finding_retests.go` L90–141][SRC-220]

**Questions associées** [Q-03](#q-03), [Q-05](#q-05), [Q-11](#q-11).

[ARTEX `db/findings.go` L17–140][SRC-197] · [ARTEX `db/finding_traffic.go` L378–476][SRC-198] · [ARTEX `server/findings_groups.go` L30–38][SRC-199] · [ARTEX `server/finding_traffic_export.go` L18–28][SRC-200]

<a id="ax-find-views"></a>
#### AX-FIND-VIEWS — Vues filtrées, groupes, arbre et projections de constats

**Origines** A `A-FIND` · B `A-FIND`, `A-UI` · Parent [AX-FIND](#ax-find).

Liste, groupes, arbre par actifs et export partagent la construction du filtre selon le chemin documenté. Le groupe expose un curseur autonome pour ses éléments et enrichit l’état de tâche depuis l’Engine. Le détail UI charge constat, liaison et contexte et peut lire des fragments additionnels de présentation. Les transformations UI sont des projections. Leurs tests et ancres décrivent le périmètre des filtres, de la pagination ou du détail considéré.

**Questions associées** [Q-05](#q-05), [Q-10](#q-10).

[ARTEX `db/findings.go` L17–140][SRC-197] · [ARTEX `db/finding_traffic.go` L378–476][SRC-198] · [ARTEX `server/findings_groups.go` L30–38][SRC-199] · [ARTEX `server/finding_traffic_export.go` L18–28][SRC-200] · [ARTEX `web/src/components/traffic-evidence-viewer.tsx` L17–63][SRC-201] · [ARTEX `server/findings_groups.go` L14–89][SRC-202]

<a id="ax-find-followup"></a>
#### AX-FIND-FOLLOWUP — Suivi opérateur d’un constat via l’admission de la tâche d’origine

**Origines** A `A-FIND`, `A-ENGINE`, `A-ADMISSION` · B `A-FIND`, `A-WORK`, `A-ENGINE` · Parent [AX-FIND](#ax-find).

Une demande humaine liée à un constat ajoute une intention de suivi dans la tâche d’origine lorsqu’elle est disponible. La création persiste l’intention et sa ligne d’audit dans la même opération transactionnelle. Après admission réussie, le serveur publie cette ligne déjà persistée. La réponse distingue l’état de l’intention, relu si possible, du booléen `queued` retourné par l’admission. Si celle-ci échoue, le handler tente de retirer l’intention. Cette compensation est best effort. Le dossier de recontrôle possède sa conversation et son état propres, décrits dans [AX-RETEST](#ax-retest).

**Questions associées** [Q-01](#q-01).

[ARTEX `db/findings.go` L17–140][SRC-197] · [ARTEX `db/finding_traffic.go` L378–476][SRC-198] · [ARTEX `server/findings_groups.go` L30–38][SRC-199] · [ARTEX `server/finding_traffic_export.go` L18–28][SRC-200] · [ARTEX `server/findings_groups.go` L92–190][SRC-203] · [ARTEX `server/findings_groups.go` L115–190][SRC-631] · [ARTEX `db/findings.go` L481–572][SRC-632]

<a id="ax-triage"></a>
#### AX-TRIAGE — Rapprochement consultatif de constats

**Origines** A `A-TRIAGE` · B `A-FIND` · Parent [AX-FIND](#ax-find).

Le service consultatif résout sa configuration et son seuil, dérive une empreinte si les champs le permettent et examine un ensemble borné de candidats incluant source directe et actifs communs. Le résultat peut indiquer rapprochement, absence de candidat ou erreur. Il retourne un signal de triage associé aux identités de contexte. Le statut de preuve est traité par [AX-VERIFY](#ax-verify). La qualité de rapprochement, l’absence de doublons et la calibration de confiance restent ouvertes.

**Questions associées** [Q-05](#q-05).

[ARTEX `agent/triage.go` L141–190][SRC-204] · [ARTEX `server/triage.go` L24–121][SRC-205] · [ARTEX `server/findings_groups.go` L30–38][SRC-199] · [ARTEX `server/finding_traffic_export.go` L18–28][SRC-200] · [ARTEX `agent/triage.go` L1–75][SRC-206] · [ARTEX `agent/finding_fingerprint.go` L225–245][SRC-207] · [ARTEX `server/triage.go` L24–49][SRC-208] · [ARTEX `server/triage.go` L78–121][SRC-209]


<a id="ab-05-02"></a>
### AB-05.02 — Preuves, vérification, recontrôle et rapport

Le snapshot identifie un contenu, la liaison relie ce contenu à un constat, l’évaluation statue selon ses critères et le rapport compare des versions. Le retest représente un dossier temporel avec ses activités, son snapshot et sa conversation.

<a id="ax-evidence"></a>
#### AX-EVIDENCE — Conservation des instantanés, liaisons et versions de preuve

**Origines** A `A-EVIDENCE`, `A-FIND` · B `A-FIND-EVIDENCE` · Parent [AX-FIND](#ax-find).

L’identité du snapshot est le SHA-256 du JSON normalisé après remise à zéro de `ID`, `CreatedAt` et `Rewritten`, et retrait de `RewriteRuleIDs`. `SourceTrafficID` et `CapturedAt` restent inclus. Le nettoyage UTF-8 porte sur l’ID source, l’URL, la méthode, le type de contenu et les en-têtes de requête et réponse. Le magasin des corps référencés vérifie séparément leur empreinte et leur longueur. Ce contrôle physique ne calcule pas l’identité du snapshot SQL.

La coordination des opérations d’évidence s’appuie sur un verrou consultatif transactionnel partagé. La préparation des corps peut précéder la liaison SQL. La colonne `evidence_version` de la ligne du constat dans `findings` versionne l’ensemble de ses preuves. Un lot d’ajouts réussi l’incrémente une seule fois si au moins une nouvelle liaison a été insérée. Un lot sans nouvelle liaison ne l’incrémente pas. L’édition du rôle ou de la note, le retrait et le réordonnancement vérifient la version attendue du constat avant d’incrémenter ce même compteur après succès. Les corps déjà présents et liaisons existantes suivent leurs branches propres. Les opérations sur fichiers ont une portée distincte de la transaction SQL. Évaluation et fraîcheur du rapport ont des prédicats séparés. Q-05 garde la rétention, la collecte de références et la continuité d’identité après restauration.

La lecture des métadonnées et le téléchargement d’un corps volumineux ont des portées de verrou distinctes. Dans le contexte de tâche lu, les preuves héritées peuvent être consultées avec des limites de mutation propres. La préparation, la rétention et la collecte concernent les références et les corps conservés, indépendamment de la capture courante. L’identité de contenu ne donne aucune authentification de la source.

[ARTEX `evidence/store.go`][P52-056] · [ARTEX `server/finding_traffic.go`][P52-057]

**Questions associées** [Q-04](#q-04), [Q-05](#q-05), [Q-10](#q-10), [Q-12](#q-12), [Q-17](#q-17).

[ARTEX `db/finding_traffic.go` L326–374][SRC-210] · [ARTEX `evidence/store.go` L34–116][SRC-211] · [ARTEX `db/finding_traffic.go` L125–143][SRC-212] · [ARTEX `evidence/store.go` L34–50][SRC-213] · [ARTEX `db/finding_traffic.go` L252–286][SRC-214] · [ARTEX `db/finding_traffic.go` L252–288][SRC-215] · [ARTEX `evidence/store.go` L34–66][SRC-216] · [ARTEX `db/finding_traffic.go` L15–43][SRC-633] · [ARTEX `db/finding_traffic.go` L252–287][SRC-634] · [ARTEX `db/finding_traffic.go` L191–214][SRC-672]

<a id="ax-verify"></a>
#### AX-VERIFY — État d’évaluation et de vérification des preuves

**Origines** A `A-FIND`, `A-EVIDENCE` · B `A-FIND-VERIFY` · Parent [AX-FIND](#ax-find).

L’évaluateur charge les pièces associées et décide si les conditions d’évaluation sont remplies. Le registre de vérification accepte cinq valeurs persistées, `verified`, `unverified`, `blocked`, `not_assessed` et `false_positive`. `SetFindingVerification` contrôle ce statut et le niveau POE de 0 à 4, puis écrit le statut, le niveau et la note. Le statut métier du constat, le rapport et la version de l’ensemble des preuves du constat ne font pas partie de cette mutation. L’état de vérification, le triage consultatif, l’empreinte de contenu et cette version répondent à des contrats distincts. Les seuils, l’exactitude du verdict et la vérité du constat relèvent de Q-05.

**Questions associées** [Q-05](#q-05), [Q-21](#q-21).

[ARTEX `evidence/store.go` L34–116][SRC-211] · [ARTEX `evidence/store_test.go` L178–229][SRC-217] · [ARTEX `server/finding_verification.go` L140–196][SRC-218] · [ARTEX `db/finding_verification.go` L30–49][SRC-219] · [ARTEX `db/finding_verification.go` L11–38][SRC-635]

<a id="ax-retest"></a>
#### AX-RETEST — Dossier de recontrôle et conversation associée

**Origines** A `A-RETEST` · B `A-FIND-RETEST`, `A-FIND-VERIFY` · Parent [AX-FIND](#ax-find).

Le recontrôle associe dossier, snapshot de référence et conversation dédiée. La création, l’écriture des activités et la décision finale ont des préconditions et états propres. Le scénario statique de huit créations concurrentes attend un seul dossier, un snapshot stable, une activité initiale unique et une écriture liée à la conversation. Le scénario de scellement refuse la modification après clôture, avec conditions propres au verdict fixed. L’oracle porte sur ces cas et ne qualifie pas toutes les pannes ou la pertinence du verdict.

Le dossier référence le constat avec suppression en cascade et la conversation avec mise à NULL si celle-ci disparaît. La disparition du constat ne supprime pas la conversation par cette clé. Le verdict de recontrôle et l’inclusion du dossier dans une archive suivent des contrats propres. Voir [AX-ARCHIVE](#ax-archive).

[ARTEX `db/schema.sql` L1220–1237][P52-012] · [ARTEX `db/task_archives.go` L599–635][P52-010]

**Questions associées** [Q-01](#q-01), [Q-05](#q-05), [Q-21](#q-21).

[ARTEX `db/finding_retests.go` L90–141][SRC-220] · [ARTEX `server/finding_retests.go` L61–192][SRC-221] · [ARTEX `db/finding_retests.go` L90–139][SRC-222] · [ARTEX `db/finding_retests_test.go` L30–114][SRC-223]

<a id="ax-report"></a>
#### AX-REPORT — Rapport, fraîcheur et export

**Origines** A `A-REPORT` · B `A-FIND-REPORT` · Parent [AX-FIND](#ax-find).

La restitution distingue document, export et fraîcheur calculée. Pour un rapport non vide, `ReportStale` compare `evidence_version` et `report_evidence_version`, deux colonnes du constat. Une divergence rend le rapport périmé sans que son contenu ait changé. Dans le chemin d’écriture étudié, la version attendue, si fournie, est comparée à la version courante avant d’être enregistrée comme `report_evidence_version`. Sans version fournie, l’écriture enregistre 0 lorsque le compteur des preuves est à 0, et `-1` sinon. La projection de qualité retourne `unavailable` si la lecture échoue, `missing` en l’absence de ligne et les données de qualité lorsqu’elles sont présentes. Ces états sont indépendants du prédicat de fraîcheur. Un export CSV préfixe certaines valeurs en fonction de leur premier caractère dans le helper lu. La sûreté du transport et de la lecture dans tous les tableurs demeure ouverte. Q-05 garde la pertinence du rapport au regard de ses preuves.

La voie ZIP prépare les pièces et relit le conteneur avant l’envoi dans le chemin étudié. Elle peut exposer des données différentes de la projection JSON. Vérifier ce conteneur ne prouve ni l’authenticité des données capturées ni la qualité du verdict.

[ARTEX `server/finding_traffic_export.go`][P52-058]

**Questions associées** [Q-05](#q-05).

[ARTEX `report/report.go` L16–136][SRC-224] · [ARTEX `report/findings.go` L41–123][SRC-225] · [ARTEX `report/report.go` L67–105][SRC-226] · [ARTEX `report/quality.go` L48–55][SRC-227] · [ARTEX `report/quality.go` L48–102][SRC-228] · [ARTEX `report/report.go` L67–130][SRC-229] · [ARTEX `report/findings.go` L203–243][SRC-230] · [ARTEX `report/quality.go` L48–75][SRC-636] · [ARTEX `db/finding_traffic.go` L704–724][SRC-673]

<a id="dgm-05"></a>
#### DGM-05 — Identités et états de preuve

```mermaid
flowchart LR
  Finding["Constat · porte evidence_version"] -->|possède| Binding["Liaisons de preuve associées"]
  Snapshot["Instantané SQL · SHA-256 du JSON normalisé"] -->|instantané associé| Binding
  Snapshot -->|références d’empreinte et longueur| Bodies["Corps conservés"]
  Store["Contrôle physique hash et longueur"] -->|vérifie les corps référencés| Bodies
  Binding -->|pièces associées| Verdict["Évaluation de la preuve"]
  Finding -->|compare evidence_version et report_evidence_version| Freshness["Fraîcheur du rapport"]
  Report["Rapport"] -->|condition de rapport non vide| Freshness
  Finding -->|dossier associé| Retest["Retest · snapshot et conversation"]
  Finding -->|demande humaine de suivi| Admission["Admission de la tâche d’origine"]
```

L’empreinte d’identité porte sur le JSON normalisé. Le contrôle physique porte sur les corps référencés. Le constat porte le compteur de l’ensemble de ses preuves. Les liaisons sont des objets associés. L’évaluation, le scellement du retest et la fraîcheur ont des états distincts.

<a id="ab-06"></a>
## AB-06 — Agents, outils et contexte ARTEX


<a id="ab-06-01"></a>
### AB-06.01 — Rôles, sessions hôtes et administration

<a id="ax-agent"></a>
#### AX-AGENT — Composition des agents et sessions chez l’hôte

**Origines** A `A-AGENT`, `A-AGENT-ROLES` · B `A-AGENT`.

L’hôte compose rôles, prompts, profils, options de session, outils et callbacks. Le résultat fournit une session et des événements consommés par Engine, console ou service conversationnel. Les rôles métier, le harnais SDK et la résolution de contexte ont des propriétaires séparés. Le choix du rôle détermine quelles options et catalogues sont proposés. Les réglages facultatifs et les ajouts tardifs dépendent de la configuration et de la branche. Voir [AB-09](#ab-09) pour les primitives génériques.

**Questions associées** [Q-01](#q-01).

[ARTEX `agent/planner.go` L125–137][SRC-231] · [ARTEX `agent/worker.go` L551–654][SRC-232] · [ARTEX `agent/chat.go` L259][SRC-121] · [ARTEX `agent/assembly.go` L36–62][SRC-233]

<a id="ax-planner"></a>
#### AX-PLANNER — Rôle Planner lié aux objectifs

**Origines** A `A-AGENT-ROLES`, `A-GOALS` · B `A-ROLE-PLANNER` · Parent [AX-AGENT](#ax-agent).

Le Planner lit les objectifs et données de contexte de la tâche. Il formule des décisions de planification et les rend au cycle de l’Engine, qui reste propriétaire du handle et de la finalisation. Le contexte expose des projections liées au graphe et à la continuité de la tâche. La matérialisation des objectifs possède son propre prétraitement. Les options de modèle et d’outils proviennent de l’intégration hôte. Les comportements réels en déploiement et la qualité du plan restent ouverts.

[ARTEX `agent/planner.go` L168–172][SRC-234] · [ARTEX `agent/worker.go` L653–663][SRC-235] · [ARTEX `agent/planner.go` L560–578][SRC-236] · [ARTEX `server/task_resolution.go` L48–101][SRC-237]

<a id="ax-worker"></a>
#### AX-WORKER — Rôle Worker lié au travail délégué

**Origines** A `A-AGENT-ROLES` · B `A-ROLE-WORKER` · Parent [AX-AGENT](#ax-agent).

Le Worker reçoit un intent associé à une tâche et des options de contexte, modèle et outils. Il tient son travail de session et rend résultat et activités aux services propriétaires de tâche. Les claims et transitions appartiennent au lifecycle. La session SDK porte le déroulement générique, tandis que le Worker porte les contrats métier de l’intent. Les issues selon arrêt, erreur, annulation et demande humaine doivent être lues à la portée des branches documentées.

[ARTEX `agent/worker.go` L653–663][SRC-235] · [ARTEX `agent/planner.go` L168–172][SRC-234] · [ARTEX `agent/worker.go` L111–113][SRC-238]

<a id="ax-main"></a>
#### AX-MAIN — Rôle MainAgent lié à la tâche

**Origines** A `A-AGENT-ROLES` · B `A-ROLE-MAIN` · Parent [AX-AGENT](#ax-agent).

Le MainAgent est une surface de dialogue liée à la tâche. La configuration l’associe à son contexte métier, à son historique et aux callbacks hôtes. La base d’outils observée pour MainAgent exclut les familles shell, fichiers, WebFetch et PTY. Les rôles de travail et les profils personnalisés ont une composition plus large selon les options. Des ajouts via liaison de configuration gardent leurs propres conditions. La composition de base établit les schémas exposés dans ce chemin, avec les limites d’autorisation de [AX-TOOLS](#ax-tools).

[ARTEX `agent/mainagent.go` L116–146][SRC-239] · [ARTEX `agent/planner.go` L168–172][SRC-234] · [ARTEX `agent/mainagent.go` L180–203][SRC-240]

<a id="ax-chatrole"></a>
#### AX-CHATROLE — Rôle ChatAgent des conversations

**Origines** A `A-AGENT-ROLES`, `A-CONVERSATION` · B `A-ROLE-CHAT` · Parent [AX-AGENT](#ax-agent).

Le ChatAgent interprète la configuration choisie pour une conversation autonome. Profils, outils et continuité de session proviennent de l’hôte. Le rôle rend messages et événements à l’interface conversationnelle. Les variantes Auto et profils personnalisés ont des liaisons et catalogues différents. L’identité de conversation, le routage modèle et l’administration des textes appartiennent à leurs services. Q-15 garde les écarts de paramètres et leur effet réel.

[ARTEX `agent/chat.go` L91–133][SRC-241] · [ARTEX `agent/planner.go` L168–172][SRC-234] · [ARTEX `agent/chat.go` L172–195][SRC-242]

<a id="ax-auto"></a>
#### AX-AUTO — Rôle Auto de coordination entre tâches et liaisons de configuration

**Origines** A `A-AGENT-ROLES`, `A-ORCH` · B `A-ROLE-CHAT`, `A-TOOLS` · Parent [AX-AGENT](#ax-agent).

Les preuves A individualisent Auto comme variante de coordination inter-engagements. Auto et MainAgent ont une composition initiale sans socle général d’exécution. Les autres profils conversationnels peuvent recevoir une base plus large, selon le rôle et la configuration. Les liaisons initiales et la résolution hôte déterminent ensuite le catalogue déclaré, avec des ajouts possibles selon configuration. Auto réutilise la famille conversationnelle et l’interface [AX-ORCH](#ax-orch). Les opérations inter-tâches retournent au cycle propriétaire de l’engagement. B couvre les responsabilités hôtes raccordées, tandis que le rôle explicite et sa composition sont principalement attestés par A. Cette composition ne démontre ni l’autorisation effective, ni l’efficacité des garde-fous.

[ARTEX `server/orchestration.go` L43–88][SRC-119] · [ARTEX `agent/chat.go` L91–133][SRC-241] · [ARTEX `agent/chat.go` L172–195][SRC-242] · [ARTEX `agent/assembly.go` L19–62][SRC-122]

<a id="ax-session"></a>
#### AX-SESSION — Identités hôtes, transcript et reprise

**Origines** A `A-AGENT`, `A-CONTEXT` · B `A-SESSION` · Parent [AX-AGENT](#ax-agent).

L’hôte associe identités de rôle et de conversation aux identifiants de session et au transcript. Il crée ou reprend les sessions selon le cycle du rôle, fusionne les options observées et projette événements et usage vers ses consommateurs. Une référence d’historique, l’état de la tâche et l’identité SDK sont des objets distincts. La réouverture dépend des données disponibles et des options de l’hôte. La réparation de transcript générique relève de [NX-TRANSCRIPT](#nx-transcript).

[ARTEX `agent/planner.go` L125–137][SRC-231] · [ARTEX `agent/worker.go` L551–654][SRC-232] · [ARTEX `agent/session.go` L14–19][SRC-243] · [ARTEX `agent/chat.go` L251–269][SRC-244]

<a id="ax-agent-config"></a>
#### AX-AGENT-CONFIG — Administration, visibilité et version des textes de configuration

**Origines** A `A-AGENT-CONFIG` · B `A-AGENT`, `A-TOOLS`, `A-LLM` · Parent [AX-AGENT](#ax-agent).

L’administration gère profils et liaisons de rôle, textes de configuration versionnés et visibilité. Les routes modifient ces objets et le résolveur les incorpore dans l’assemblage. Les deux écritures de visibilité observées sont séquentielles, avec atomicité commune indémontrée. La réparation d’un builtin, distincte du versionnement opéré par l’interface, relève de [AX-MIGRATIONS](#ax-migrations). L’objet déclaré et l’option finalement utilisée à l’exécution ont des preuves distinctes.

[ARTEX `agent/prompt.go` L21–84][SRC-245] · [ARTEX `agent/toolcatalog.go` L20–80][SRC-246] · [ARTEX `agent/chat.go` L259][SRC-121] · [ARTEX `agent/assembly.go` L36–62][SRC-233] · [ARTEX `server/server_mgmt.go` L820–841][SRC-247] · [ARTEX `db/config.go` L1093–1131][SRC-248] · [ARTEX `server/server_mgmt.go` L454–489][SRC-249] · [ARTEX `server/server_mgmt.go` L615–657][SRC-250]


<a id="ab-06-02"></a>
### AB-06.02 — Outils hôtes, catalogue et MCP

<a id="ax-tools"></a>
#### AX-TOOLS — Registres, assemblage et adaptation des outils hôtes

**Origines** A `A-TOOLS` · B `A-TOOLS` · Parent [AX-AGENT](#ax-agent).

Les registres hôtes assemblent les outils par configuration, rôle, visibilité et variantes d’adaptation. Les quatre types configurables ont des contrats distincts. Command, script et HTTP possèdent des handlers dédiés. Le type shell est déclaratif au stade de construction CoreTool. Le compteur est enregistré avant le handler et mesure l’invocation à ce stade. Schéma visible, dispatch et résultat ont des moments différents. La projection de catalogue intervient en amont et la décision de politique reste dans [AX-POLICY](#ax-policy). L’intégration est décrite au niveau des interfaces et préconditions.

**Questions associées** [Q-06](#q-06), [Q-13](#q-13), [Q-20](#q-20).

[ARTEX `db/tools.go` L12–47][SRC-251] · [ARTEX `agent/toolrag.go` L22–197][SRC-252] · [ARTEX `agent/assembly.go` L19–62][SRC-122] · [ARTEX `server/assembly.go` L31–72][SRC-253] · [ARTEX `server/customtool.go` L51–78][SRC-254] · [ARTEX `server/customtool.go` L361–411][SRC-255]

<a id="ax-projection"></a>
#### AX-PROJECTION — Projection contextuelle du catalogue et repli

**Origines** A `A-TOOL-PROJECTION`, `A-TOOLS` · B `A-TOOLS` · Parent [AX-TOOLS](#ax-tools).

La projection lexicale est désactivée par défaut. Quand elle est activée, elle intervient après résolution des liaisons sur le catalogue déjà reçu et n’ajoute aucun outil. Elle conserve les entrées désignées du socle et du chargement différé et classe les autres selon les scores de pertinence fournis à partir de la requête et du catalogue, avec BM25 par défaut. La branche vérifiée utilise un seuil de 20 entrées et conserve par défaut jusqu’à 12 entrées classées, en plus de celles réservées. Une requête vide, un catalogue inférieur au seuil ou une erreur du score font revenir le catalogue reçu entier. L’assembleur consomme le résultat. Cette sélection règle la présentation des schémas. La disponibilité et la décision d’autorisation conservent leurs propriétaires distincts. Les critères de qualité et l’activation réelle selon le rôle restent ouverts.

**Questions associées** [Q-06](#q-06), [Q-13](#q-13).

[ARTEX `agent/toolrag.go` L22–197][SRC-252] · [ARTEX `db/tools.go` L12–47][SRC-251] · [ARTEX `agent/assembly.go` L19–62][SRC-122] · [ARTEX `server/assembly.go` L31–72][SRC-253] · [ARTEX `agent/toolrag.go` L22–66][SRC-256] · [ARTEX `agent/toolrag.go` L173–197][SRC-257] · [ARTEX `agent/toolrag.go` L46–91][SRC-258] · [ARTEX `agent/assembly.go` L62–93][SRC-259] · [ARTEX `agent/toolrag.go` L22–75][SRC-637] · [ARTEX `agent/toolrag.go` L158–197][SRC-638] · [ARTEX `agent/assembly.go` L65–95][SRC-639]

<a id="ax-skills"></a>
#### AX-SKILLS — Catalogue hôte et ressources de skills

**Origines** A `A-SKILLS` · B `A-SKILLS` · Parent [AX-TOOLS](#ax-tools).

L’hôte rend disponibles des ressources de skills livrées ou configurées et les associe aux catalogues admissibles. Entrée, registre, visibilité et messages transmis ont des états distincts. La présence d’un fichier de skill atteste sa distribution ou son rôle documentaire au commit. L’activation dépend des options, liaisons et du mécanisme de chargement du SDK. La cartographie traite le texte des ressources comme donnée et reste au niveau de leur rattachement.

L’administration possède aussi une voie d’import et d’installation à partir d’un package ZIP. Ses contrôles de format, de structure et de taille bornent la préparation locale. Le chargement SDK et l’exposition d’outils différés interviennent dans un autre contrat. Une archive acceptée ne donne aucune attestation de provenance des instructions. La reprise d’une installation partielle et le remplacement restent à approfondir.

[ARTEX `server/skill_zip.go`][P52-031] · [ARTEX `server/server_mgmt.go` L1572–1745][P52-032] · [Norma `skill/skill.go`][P52-033]

[ARTEX `server/skill_usage.go` L42–88][SRC-260] · [ARTEX `db/skill_usage.go` L17–100][SRC-261] · [ARTEX `server/assembly.go` L31–72][SRC-253] · [ARTEX `server/pathconfine.go` L225–251][SRC-262]

<a id="ax-mcp"></a>
#### AX-MCP — Connexions MCP externes, transport et découverte hôte

**Origines** A `A-MCP` · B `A-MCP` · Parent [AX-TOOLS](#ax-tools).

ARTEX résout les connexions configurées et expose découverte ou adaptation d’outils. Le stdio s’appuie sur les primitives Norma. Des adaptateurs ARTEX portent les branches HTTP et SSE observées. La composition du transport applique le contrôle de destination à l’adresse effective dans le chemin lu, avec choix TLS et exceptions de configuration propres à cette interface. La disponibilité du serveur distant, l’activation par rôle et la portée des contrôles restent différées. Voir [NX-MCP](#nx-mcp) et Q-08, Q-12, Q-13.

**Questions associées** [Q-06](#q-06), [Q-08](#q-08), [Q-12](#q-12).

[ARTEX `server/mcpdiscover.go` L18–100][SRC-263] · [ARTEX `mcphttp/client.go` L171–257][SRC-264] · [ARTEX `server/mcpdiscover.go` L24–56][SRC-265] · [ARTEX `mcphttp/ssrf.go` L36–77][SRC-266] · [ARTEX `mcphttp/ssrf.go` L13–95][SRC-267]


<a id="ab-06-03"></a>
### AB-06.03 — Conversations, contexte et fournisseurs hôtes

<a id="ax-chat"></a>
#### AX-CHAT — Conversations autonomes et paramètres hôtes

**Origines** A `A-CONVERSATION` · B `A-CHAT`.

Une conversation autonome lie identité, transcript, rôle, paramètres et événements. Le serveur résout profil et options, gère les échanges et restitue l’état à la console. Les demandes du [Scheduler](#ax-sched) ont une file de conversations en mémoire par agent, distincte de la file persistante des engagements. L’ouverture, la reprise et la fourniture de données référencées ont des contrats d’entrée différents. Le contexte de tâche et la conversation de retest ont des propriétaires propres. Q-15 et Q-16 conservent les limites de confidentialité et de résolution effective des paramètres.

**Questions associées** [Q-06](#q-06), [Q-16](#q-16).

[ARTEX `agent/chat.go` L91–133][SRC-241] · [ARTEX `server/chat_mentions.go` L1–90][SRC-268] · [ARTEX `agent/chat.go` L259][SRC-121] · [ARTEX `server/conversations.go` L55–74][SRC-269] · [ARTEX `server/conversations.go` L643–732][SRC-624]

<a id="ax-chat-data"></a>
#### AX-CHAT-DATA — Résolution et bornage des données référencées dans le chat

**Origines** A `A-CONVERSATION`, `A-BOUNDARY`, `A-OPERATOR` · B `A-CHAT`, `A-CONTEXT-DATA` · Parent [AX-CHAT](#ax-chat).

Le serveur résout les références de données par type et identité. Une référence indisponible produit une erreur. La sérialisation JSON et l’ensemble des données sont bornés. Le message indique au modèle que ces données ont le statut d’information externe, sans leur attribuer qualité d’instruction ou d’autorisation. Le traitement de présentation, la sélection d’accès et l’encadrement des sorties relèvent de mécanismes séparés. Q-06 et Q-16 gardent la couverture de politique et de confidentialité.

**Questions associées** [Q-06](#q-06), [Q-16](#q-16).

[ARTEX `agent/chat.go` L91–133][SRC-241] · [ARTEX `server/chat_mentions.go` L1–90][SRC-268] · [ARTEX `agent/chat.go` L259][SRC-121] · [ARTEX `server/conversations.go` L55–74][SRC-269] · [ARTEX `server/chat_mentions.go` L97–138][SRC-270]

<a id="ax-side"></a>
#### AX-SIDE — Questions latérales et préparation du contexte

**Origines** A `A-SIDE` · B `A-CHAT`, `A-SIDE-CONTEXT` · Parent [AX-CHAT](#ax-chat).

Une question latérale construit une vue de contexte propre et rend réponse et usage au service appelant. Dans les chemins lus, Stream et Complete détectent une demande d’outil et la branche Answer ne la dispatche pas. Le scénario lu attend un appel, contexte inchangé et usage conservé sur erreur. Un autre oracle couvre une reprise bornée. L’activité latérale conserve sa propre sortie et son suivi compte tenu de cette portée locale.

**Questions associées** [Q-15](#q-15), [Q-16](#q-16).

[ARTEX `agent/side_questions.go` L12–23][SRC-271] · [ARTEX `sidequestion/capture.go` L18–63][SRC-272] · [ARTEX `sidequestion/service.go` L14–25][SRC-273] · [ARTEX `sidequestion/context.go` L132–175][SRC-274] · [ARTEX `sidequestion/service.go` L22–70][SRC-275] · [ARTEX `sidequestion/sidequestion_test.go` L162–199][SRC-276] · [ARTEX `sidequestion/context_test.go` L159–185][SRC-277]

<a id="ax-context"></a>
#### AX-CONTEXT — Gestion hôte de la continuité et de l’historique

**Origines** A `A-CONTEXT` · B `A-CONTEXT` · Parent [AX-AGENT](#ax-agent).

ARTEX assemble la continuité d’une session en combinant historique et options de rôle. La compaction conversationnelle classique et l’intégration NOA sont deux branches. NOA peut prendre le relais lorsque les options hôtes et l’état le permettent. L’historique de session et la compaction du graphe d’exploration ont leur cycle distinct. Les limites de fenêtre, l’encadrement de données et les états de bloc sont décrits dans leurs fiches propriétaires. Q-14 garde la fidélité et la continuité sous panne.

[ARTEX `agent/compaction.go` L50–149][SRC-278] · [ARTEX `agent/noa.go` L35–68][SRC-279] · [ARTEX `agent/session.go` L14–19][SRC-243] · [ARTEX `agent/compaction.go` L258–285][SRC-280]

<a id="ax-ctx-window"></a>
#### AX-CTX-WINDOW — Assemblage de la fenêtre LLM et option NOA côté hôte

**Origines** A `A-CONTEXT`, `A-LLM` · B `A-CONTEXT-LLM` · Parent [AX-CONTEXT](#ax-context).

La résolution hôte combine profil, rôle et options de relance pour déterminer la fenêtre et le mécanisme de compaction déclaré. La branche NOA lue peut conserver les options antérieures après échec. La fenêtre mesure une capacité de requête, distincte du budget d’usage de tâche et du profil de cadence réseau. La projection SDK possède son propre état de pression. Le modèle disponible, les données réellement présentes et l’activation chez un hôte nécessitent leurs preuves propres.

**Questions associées** [Q-02](#q-02), [Q-08](#q-08), [Q-15](#q-15), [Q-16](#q-16).

[ARTEX `db/task_context.go` L15–110][SRC-281] · [ARTEX `agent/noa.go` L35–68][SRC-279] · [ARTEX `agent/noa.go` L35–65][SRC-282] · [ARTEX `agent/noa_budget.go` L30–49][SRC-283]

<a id="ax-ctx-data"></a>
#### AX-CTX-DATA — Encadrement des données et stockage externe des sorties

**Origines** A `A-CONTEXT`, `A-BOUNDARY` · B `A-CONTEXT-DATA` · Parent [AX-CONTEXT](#ax-context).

Les résultats et données externes reçoivent un encadrement pour signaler leur statut au consommateur. Les sorties volumineuses peuvent être bornées ou accompagnées d’un fichier. Le SDK fournit la capture générique, puis l’hôte peut partager le fichier via un hook conditionnel et journaliser l’échec. Répertoire, taille, callback et référence ont leurs limites de portée. Les garanties de frontière, partage effectif et droits de fichier restent liées aux chemins et options.

**Questions associées** [Q-14](#q-14), [Q-21](#q-21).

[ARTEX `agent/spill.go` L1–100][SRC-284] · [ARTEX `agent/data_envelope.go` L23–80][SRC-285] · [ARTEX `agent/spill.go` L86–108][SRC-286] · [ARTEX `agent/data_envelope.go` L39–58][SRC-287]

<a id="ax-llm"></a>
#### AX-LLM — Résolution des profils et routage fournisseur côté hôte

**Origines** A `A-LLM` · B `A-LLM`.

Le résolveur hôte sélectionne fournisseurs et profils selon rôle et options, avec politiques séparées de connexion, résultat vide et flux et remplacements champ par champ. La passerelle particulière remodèle une requête Anthropic vers son invocation. Ce contrat de transport hôte s’ajoute aux formats du SDK. Dans les chemins recoupés, les attributs de compte transitent séparément dans cette résolution. Les options de relance et la fenêtre relèvent de [AX-CTX-WINDOW](#ax-ctx-window). La résolution de tâche considère d’abord une liaison du rôle, puis la chaîne de profils de l’engagement et le fournisseur global en absence de chaîne. Les chaînes explicitement sélectionnées et le pool ont des états distincts. La chaîne conserve pin, révision, disponibilité et épuisement. Les chemins de transition comparent la révision avant écriture. Le pool filtre santé et estimation de fenêtre, avec retour possible avant émission selon la branche. Une réponse déjà engagée borne les reprises transparentes. Compatibilité, résilience et exactitude des paramètres finaux restent ouvertes.

Les cinq niveaux distinguent connexion, réponse vide, réessai de flux, santé du pool et reprise d’intent. Les trois premiers ont des remplacements par champ dans les chemins décrits. La santé du pool et la reprise de travail ont leurs propres politiques. La chaîne de profils distingue un flux déjà engagé des appels futurs. Le pool a un seuil d’émission propre. Les compteurs de tentatives de transport, d’appels logiques et de runs d’intent ne forment pas un plafond global. Voir [NX-RETRY](#nx-retry) et [Q-15](#q-15).

[ARTEX `server/llmretry.go`][P52-025] · [ARTEX `server/task_llm.go` L138–255][P52-026] · [ARTEX `db/llmretry.go`][P52-027] · [ARTEX `llmpool/pool.go`][P52-028] · [ARTEX `llmpool/health.go`][P52-029]

**Questions associées** [Q-02](#q-02), [Q-15](#q-15).

[ARTEX `server/task_llm.go` L760–789][SRC-288] · [ARTEX `server/llmpool.go` L247–347][SRC-289] · [ARTEX `server/llmpool.go` L25–41][SRC-290] · [ARTEX `llmrec/context_telemetry.go` L68–113][SRC-291] · [ARTEX `agent/bedrock_gateway.go` L105–132][SRC-292] · [ARTEX `server/llmretry.go` L21–49][SRC-293] · [ARTEX `server/task_resolution.go` L48–101][SRC-237] · [ARTEX `server/llmretry.go` L21–64][SRC-294]


<a id="ab-06-04"></a>
### AB-06.04 — Observabilité et traces

<a id="ax-obs"></a>
#### AX-OBS — Journalisation serveur et métriques

**Origines** A `A-LOGS` · B `A-OBS`.

Le serveur produit journaux, états de santé et métriques associés au processus et aux requêtes. Les filtres et traitements d’assainissement ont une portée locale aux chemins lus. Le journal de commandes décrit les événements de la surface d’outils et la télémétrie de modèle utilise ses écritures propres. Les sources de corrélation peuvent partager des identités sans constituer un même flux. Q-15 garde l’exhaustivité, la confidentialité et la qualité des mesures.

[ARTEX `server/logsink.go` L35–124][SRC-295] · [ARTEX `db/logs.go` L9–84][SRC-296] · [ARTEX `server/logsink.go` L51–57][SRC-297] · [ARTEX `db/llm_usage.go` L45–63][SRC-095]

<a id="ax-commands"></a>
#### AX-COMMANDS — Historique de commandes, agrégats et sink

**Origines** A `A-COMMANDS` · B `A-OBS`, `A-OPER` · Parent [AX-OBS](#ax-obs).

Le sink collecte et traite des événements d’exécution. Les endpoints de consultation interrogent séparément historique paginé et agrégats, avec leurs filtres et identités. L’usage d’identifiants d’activité permet la corrélation sans fusionner les deux journaux. Le contrat du sink est distinct du format de lecture. Les conditions d’échantillonnage, perte ou reprise se lisent à la portée du chemin instrumenté.

[ARTEX `db/commands.go` L11–127][SRC-298] · [ARTEX `server/commands.go` L12–55][SRC-299] · [ARTEX `server/commands.go` L12–23][SRC-300] · [ARTEX `server/logsink.go` L51–57][SRC-297] · [ARTEX `server/commands.go` L12–45][SRC-301] · [ARTEX `db/commands.go` L83–119][SRC-302] · [ARTEX `server/logsink.go` L128–169][SRC-303]

<a id="ax-llm-trace"></a>
#### AX-LLM-TRACE — Télémétrie LLM, usage et traces de décision

**Origines** A `A-LLMREC` · B `A-LLM`, `A-OBS`, `A-BUDGET` · Parent [AX-LLM](#ax-llm).

Les enregistrements LLM conservent identité de demande, usage et états de réponse pour les chemins instrumentés. La trace d’interception est produite séparément par `intercept.Trace`, à la frontière [AX-POLICY](#ax-policy) et en relation avec [AX-APPROVAL](#ax-approval). Elle porte identités, digest d’entrée, contexte borné et marqueurs de troncature. Le rapprochement de la trace d’appel avec l’événement de boucle peut être `exact`, `ambiguous` ou `unavailable`. Une conclusion d’exécution exige le raccord exact dans le chemin lu. Complete marque succès ou échec. Finish marque inconnu lorsqu’aucun résultat n’a été reçu. L’état d’observation et les mises à jour du budget ont des propriétaires séparés. La confidentialité, le coût et la fidélité des mesures restent ouverts.

Le Recorder demande une écriture d’usage, mesure éventuellement les tailles de contexte et peut enregistrer des contenus détaillés. Les trois politiques ont des entrées, des destinations et des réglages distincts de la trace d’interception décrite ci-dessus. La télémétrie de taille est active par défaut dans la fonction de configuration, en dépit du commentaire historique de la migration 0009. Une mesure de taille sérialisée est distincte du corps HTTP. Le collector des corps ne conserve que des données accessibles à son transport, dans ses bornes. L’ordre observé sur le chemin global assemble fournisseur, Recorder, liaison du fournisseur latéral puis pool éventuel. Sa généralisation à toutes les voies reste ouverte.

[ARTEX `llmrec/llmrec.go`][P52-020] · [ARTEX `llmrec/context_telemetry.go` L13–31][P52-021] · [ARTEX `db/migrations/0009_llm_context.sql` L1–29][P52-022] · [ARTEX `llmrec/capture.go`][P52-023] · [ARTEX `server/server.go`][P52-024]

**Questions associées** [Q-15](#q-15).

[ARTEX `db/llm_usage.go` L42–60][SRC-304] · [ARTEX `llmrec/llmrec.go` L72–76][SRC-305] · [ARTEX `server/llmpool.go` L25–41][SRC-290] · [ARTEX `llmrec/context_telemetry.go` L68–113][SRC-291] · [ARTEX `intercept/trace.go` L49–84][SRC-306] · [ARTEX `intercept/trace.go` L125–160][SRC-307] · [ARTEX `intercept/trace.go` L49–111][SRC-640] · [ARTEX `intercept/trace.go` L125–190][SRC-641]


<a id="ab-07"></a>
## AB-07 — Politiques, canaux et trafic


<a id="ab-07-01"></a>
### AB-07.01 — Confiance, contraintes, autorisations et approbations

<a id="ax-approval"></a>
#### AX-APPROVAL — Décisions d’approbation et états de file et d’historique

**Origines** A `A-INTERCEPT`, `A-OPERATOR`, `A-BRIDGE` · B `A-APPROVAL` · Parent [AX-POLICY](#ax-policy).

La console charge séparément file d’attente et historique. Les surfaces Web et canal peuvent appeler le même décideur tout en apportant identités et provenance propres. Un enregistrement réussi porte un choix métier allow ou block. Une décision déjà tranchée et une erreur d’enregistrement sont des états de traitement distincts. Le dossier de canal a sa propre échéance et peut être consommé avant le verdict. La projection opérateur expose des états différents de ceux du transport. Voir [AX-BRIDGE](#ax-bridge) et Q-11.

**Questions associées** [Q-01](#q-01), [Q-03](#q-03), [Q-07](#q-07), [Q-11](#q-11), [Q-12](#q-12), [Q-16](#q-16).

[ARTEX `server/chatbridge_approvals.go` L75–115][SRC-308] · [ARTEX `intercept/intercept.go` L284–413][SRC-309] · [ARTEX `db/migrations/0019_chat_bridge_approvals.sql` L11–30][SRC-111] · [ARTEX `server/chatbridge_approvals.go` L49–72][SRC-310] · [ARTEX `db/chat_bridge_approvals.go` L1–95][SRC-311] · [ARTEX `db/chat_bridge_approvals.go` L89–125][SRC-312] · [ARTEX `server/chatbridge_approvals.go` L145–177][SRC-313] · [ARTEX `server/intercept.go` L394–427][SRC-314]

<a id="ax-policy"></a>
#### AX-POLICY — Interception, décisions et garde hôte

**Origines** A `A-INTERCEPT`, `A-GUARD` · B `A-GOV`.

ARTEX combine hooks de garde, interception et décision de politique avec des entrées hôtes de contexte et de scope. Dans les chemins lus, le dépôt tient règles ordonnées et paramètres, tandis que le runtime garde cache et états de contrôle. Les décisions allow, ask et deny ont des effets de restitution différents. Le jugement délégué, l’attente de décision opérateur et le scope s’attachent à leurs options. Les contrôles portent sur les surfaces instrumentées et produisent des décisions ou états d’audit selon la branche. La présentation de données non fiables, l’éligibilité d’un outil et la décision effective sont différentes. L’isolation OS et la politique réseau possèdent des mécanismes distincts. Q-06 et Q-07 gardent leur portée effective et les conditions par hôte.

Deux compositions de garde sont explicites. La garde complète pose des hooks avant et après l’usage de l’outil. La garde ciblée enregistre le hook de contrôle préalable. Le rôle et les options de l’hôte déterminent le raccordement. Les décisions issues de ces hooks, la permission SDK et les garanties de confinement portent sur des périmètres différents. La couverture effective par rôle reste en [Q-06](#q-06) et [Q-13](#q-13).

[ARTEX `guard/guard.go` L40–101][P52-015] · [ARTEX `agent/assembly.go` L65–95][SRC-639] · [Norma `harness/tools.go`][P52-016]

**Questions associées** [Q-06](#q-06), [Q-08](#q-08), [Q-12](#q-12), [Q-13](#q-13), [Q-15](#q-15).

[ARTEX `intercept/intercept.go` L284–413][SRC-309] · [ARTEX `db/intercept.go` L12–85][SRC-315] · [ARTEX `intercept/trace.go` L49–84][SRC-306] · [ARTEX `intercept/target_gate.go` L35–76][SRC-316]

<a id="ax-boundary"></a>
#### AX-BOUNDARY — Marquage des données externes et frontière de confiance

**Origines** A `A-BOUNDARY` · B `A-CONTEXT-DATA`, `A-GOV` · Parent [AX-POLICY](#ax-policy).

La frontière hôte marque les données externes et distingue résultat, rôle de message et contexte. L’enveloppe borne le statut documentaire du contenu et peut appliquer un format d’encadrement. Les choix de droits restent dans interceptions, permissions ou autres contrôles exécutoires. Le partage de fichiers et le contrôle de la provenance documentaire suivent leurs contrats propres. La résistance effective aux entrées non fiables est réservée à Q-06.

**Questions associées** [Q-06](#q-06), [Q-16](#q-16).

[ARTEX `agent/untrusted_boundary.go` L1–24][SRC-317] · [ARTEX `agent/untrusted_boundary_test.go` L9–64][SRC-318] · [ARTEX `agent/data_envelope.go` L39–58][SRC-287] · [ARTEX `agent/data_envelope_test.go` L84–97][SRC-319]

<a id="ax-scope"></a>
#### AX-SCOPE — Périmètre et état des autorisations de cible

**Origines** A `A-INTERCEPT`, `A-GUARD` · B `A-TARGET-SCOPE` · Parent [AX-POLICY](#ax-policy).

Le service d’autorisations de cible associe les décisions à une identité de scope portée par une tâche ou une conversation selon la surface. Les pins actifs consultés sont sélectionnés localement par scope, hôte et port. La révocation opérateur de la branche lue n’agit que sur un état actif, dans le scope demandé, et retourne la ligne correspondante. Les objets de référentiel et les liaisons d’actifs ont un autre contrat. Q-06 réserve l’effet de révocation sur les flux déjà en cours et la couverture des surfaces instrumentées.

**Questions associées** [Q-06](#q-06).

[ARTEX `intercept/target_gate.go` L92–298][SRC-320] · [ARTEX `intercept/target_request.go` L107–229][SRC-321] · [ARTEX `db/target_pins.go` L15–24][SRC-322] · [ARTEX `intercept/target_gate.go` L50–76][SRC-323] · [ARTEX `db/target_pins.go` L124–158][SRC-324]

<a id="ax-constraints"></a>
#### AX-CONSTRAINTS — Contraintes déclaratives d’engagement et commutateurs

**Origines** A `A-CONSTRAINTS` · B `A-TASKDEF`, `A-GOV`, `A-TARGET-SCOPE` · Parent [AX-POLICY](#ax-policy).

L’engagement conserve des contraintes textuelles et les réglages qui contrôlent leur consommation. Les commutateurs lus sont activés par défaut et consultés par les résolveurs concernés. La branche d’ajout humain observée persiste le texte sans notifier le Planner. Les règles déclarées, les décisions persistées et la politique exécutée ont des états distincts. Les conditions d’intégration de chaque contrôle restent en Q-06.

**Questions associées** [Q-06](#q-06).

[ARTEX `db/constraints.go` L11–85][SRC-325] · [ARTEX `server/constraints_api.go` L12–31][SRC-326] · [ARTEX `server/constraints_api.go`][SRC-327] · [ARTEX `server/task_templates.go` L97–139][SRC-328] · [ARTEX `db/constraints.go` L1–80][SRC-329] · [ARTEX `server/constraints_api.go` L10–73][SRC-330] · [ARTEX `db/constraints.go` L11–58][SRC-331] · [ARTEX `server/intercept.go` L394–427][SRC-314]


<a id="ab-07-02"></a>
### AB-07.02 — Notifications et messagerie

<a id="ax-notify"></a>
#### AX-NOTIFY — Notifications sortantes, canaux et livraison

**Origines** A `A-NOTIFY` · B `A-NOTIFY`.

Le producteur tente l’écriture de l’événement dans la transaction métier et peut isoler une erreur au moyen d’un savepoint. Dans le chemin de constat lu, un échec peut être ignoré avant le commit métier. Le worker et les paramètres de canal portent les états de tentative et de livraison. L’édition d’un canal peut conserver le secret masqué. La branche de type inconnu peut rendre une carte vide. La livraison réelle, l’idempotence et la réconciliation sous défaillance distante restent ouvertes.

La consommation de l’événement par le fan-out et la prise des livraisons sont des étapes indépendantes. Un événement déjà distribué n’est pas automatiquement rejoué pour un nouveau canal. La prise prend en compte l’échéance de bail. Les mises à jour de finalisation lues ciblent les identifiants de livraison. L’oracle d’expiration du bail ne démontre pas l’ordre des retours après une nouvelle prise. Les tentatives d’envoi et les exécutions du claim sont deux unités distinctes.

[ARTEX `db/notification.go`][P52-061] · [ARTEX `db/notification_delivery.go` L233–267][P52-062] · [ARTEX `db/notification_delivery.go` L304–383][P52-063] · [ARTEX `server/notifier.go`][P52-064]

**Questions associées** [Q-03](#q-03), [Q-11](#q-11), [Q-12](#q-12), [Q-18](#q-18).

[ARTEX `db/notification.go` L247–268][SRC-332] · [ARTEX `db/notification_delivery.go` L233–266][SRC-333] · [ARTEX `server/notifier.go` L311–316][SRC-334] · [ARTEX `web/src/app/(main)/system/notify/page.tsx` L208–251][SRC-335] · [ARTEX `notify/mask.go` L9–55][SRC-336] · [ARTEX `db/finding_traffic.go` L448–468][SRC-337]

<a id="ax-bridge"></a>
#### AX-BRIDGE — Passerelle de messagerie, dossiers canal et liaison aux tâches

**Origines** A `A-BRIDGE` · B `A-BRIDGE`.

Le bridge sélectionne canal, chat autorisé et tâche. Il réserve un dossier pour la demande avant l’envoi et traite les conflits locaux. La consommation de ce dossier est à usage unique et vérifie canal, chat, contexte du message, correspondance de la réponse et expiration. Elle peut réussir avant que le décideur écrive son verdict. Lorsque le décideur accepte l’enregistrement, le choix métier peut être allow ou block. Une erreur d’écriture ou une décision déjà prise ailleurs sont des résultats distincts. Le changement de révision qui fait abandonner un lot obsolète relève de la voie de transport. La persistance du dossier reflète l’état du canal. Le verdict et la livraison sont suivis séparément dans Q-11.

Dans le traitement du lot lu, le runner persiste le curseur avant de traiter les commandes et abandons individuels. Cette priorité réduit le rejeu du lot et laisse ouverte la perte d’un effet si le traitement cesse après la persistance du curseur. La sélection de tâche durable est portée par le chat. Les réponses asynchrones ordinaires relisent la configuration et les droits de ce chat avant livraison. Ce contrôle porte sur l’envoi à venir. Voir [Q-11](#q-11) et [Q-12](#q-12).

[ARTEX `server/chatbridge.go` L246–315][P52-017] · [ARTEX `server/chatbridge.go` L375–391][P52-018] · [ARTEX `db/chat_bridges.go`][P52-019]

**Questions associées** [Q-03](#q-03), [Q-11](#q-11), [Q-12](#q-12).

[ARTEX `chatbridge/bridge.go` L77–113][SRC-338] · [ARTEX `chatbridge/router.go` L122–186][SRC-339] · [ARTEX `server/chatbridge.go` L156–193][SRC-340] · [ARTEX `server/chatbridge.go` L279–314][SRC-342] · [ARTEX `db/chat_bridge_approvals.go` L89–125][SRC-312] · [ARTEX `server/chatbridge_approvals.go` L140–177][SRC-642]

<a id="dgm-06"></a>
#### DGM-06 — Approbation Web, canal et décision

```mermaid
sequenceDiagram
  participant UI as Console Web
  participant API as Routes de lecture Web
  participant Service as Service de décision
  participant Bridge as Passerelle
  participant Store as Dossier de canal
  UI->>API: Lire la file
  UI->>API: Lire séparément l’historique
  Bridge->>Store: Réserver le dossier avant envoi
  opt Un lot de transport devient obsolète
    Bridge-->>Bridge: Abandonner le lot selon sa révision
  end
  opt Une réponse d’approbation est reçue
    Bridge->>Store: Demander la consommation unique
    alt Dossier valide dans le contexte du message et avant expiration
      Store-->>Bridge: Rendre le dossier consommé
      Bridge->>Service: Transmettre le choix métier et sa provenance
      alt Écriture de la décision réussie
        Service-->>Bridge: Choix allow ou block enregistré
      else Échec applicatif ou décision déjà prise ailleurs
        Service-->>Bridge: Retourner l’état de traitement
      end
    else Dossier indisponible, expiré ou hors contexte
      Store-->>Bridge: Refuser la consommation
    end
  end
  Note over Service,Store: Consommation, choix métier et succès d’écriture sont distincts
```

La réservation et la consommation concernent le dossier du canal. Le service possède la décision métier. L’outbox de notifications et la livraison sont suivies séparément dans Q-03 et Q-11.

<a id="ab-07-03"></a>
### AB-07.03 — Gouvernance réseau, capture et stockage

<a id="ax-egress"></a>
#### AX-EGRESS — Gouverneur de cadence et interface de profil

**Origines** A `A-EGRESS` · B `A-NETPOL`.

Le gouverneur possède le profil de cadence et la façade serveur projette l’état et les compteurs par hôte. Au démarrage, un profil stocké valide est choisi avant la valeur d’environnement dans le chemin lu. La fenêtre LLM et le profil de cadence relèvent de services séparés. Un consommateur de contexte peut lire cet état. La couverture des requêtes, les variations de déploiement et l’efficacité des limites restent en Q-08.

**Questions associées** [Q-08](#q-08).

[ARTEX `server/noise.go` L13–32][SRC-343] · [ARTEX `egress/egress.go` L37–132][SRC-344] · [ARTEX `docker-compose.egress.yml` L6–21][SRC-345] · [ARTEX `egress-guard/Dockerfile` L4–8][SRC-026] · [ARTEX `server/noise.go` L10–32][SRC-346] · [ARTEX `server/noise.go` L11–32][SRC-347]

<a id="ax-egress-sidecar"></a>
#### AX-EGRESS-SIDECAR — Surcouche de déploiement egress

**Origines** A `A-EGRESS-SIDECAR` · B `A-NETPOL` · Parent [AX-EGRESS](#ax-egress).

La surcouche livrée déclare une configuration réseau optionnelle autour du service. Son assemblage, ses paramètres et sa présence sur les voies de sortie se constatent séparément du gouverneur applicatif. La disponibilité ou le statut de la surcouche ne prouve pas le passage effectif de tous les flux. La séparation réelle entre variantes Compose et autres hôtes appartient à Q-08.

Le service de filtrage déclaré a son entrée et son cycle distincts du gouverneur de cadence. Les voies de fin volontaire et de fin inopinée ont des contrats de nettoyage différents dans le script lu. La vérification syntaxique historique ne caractérise pas l’état réseau d’un hôte.

[ARTEX `egress-guard/Dockerfile` L1–8][P52-080] · [ARTEX `egress-guard/entrypoint.sh` L182–204][P52-081]

**Questions associées** [Q-08](#q-08).

[ARTEX `docker-compose.egress.yml` L1–42][SRC-348] · [ARTEX `egress-guard/entrypoint.sh` L41–204][SRC-349] · [ARTEX `docker-compose.egress.yml` L6–21][SRC-345] · [ARTEX `egress-guard/Dockerfile` L4–8][SRC-026]

<a id="ax-traffic"></a>
#### AX-TRAFFIC — Enregistrement et consultation du trafic

**Origines** A `A-TRAFFIC` · B `A-TRAFFIC`.

Le gestionnaire ouvre le stockage local du trafic et associe échanges, identités, horodatage, hôte, tailles, corps et références de blobs. Proxy et ingestion externe fournissent des entrées distinctes. Les surfaces lisent et filtrent les données avec aperçus et limites de conservation. Recherche, import/export et projection d’archives ont des interfaces propres. Plafonds, erreurs de persistance et voies absentes de la capture bornent la portée du registre.

L’ingestion directe traite des données déclarées, avec limites par corps, traitement par élément et bilan agrégé. `RecordExternal` crée l’identité et l’horodatage locaux. L’import [HAR](#ax-har) possède ses propres règles de reprise d’identité. Les petits corps en ligne, les blobs, les aperçus et les dérivés de recherche ont des bornes différentes. Aucune identité créée à l’ingestion n’atteste l’origine de la capture.

[ARTEX `server/traffic_ingest.go` L22–62][P52-039] · [ARTEX `traffic/external.go` L28–76][P52-040] · [ARTEX `traffic/har.go` L201–263][SRC-361]

**Questions associées** [Q-04](#q-04), [Q-09](#q-09), [Q-12](#q-12).

[ARTEX `traffic/traffic.go` L302–444][SRC-350] · [ARTEX `traffic/external.go` L12–120][SRC-351] · [ARTEX `traffic/traffic.go` L780–795][SRC-352] · [ARTEX `traffic/archive.go` L55][SRC-353]

<a id="ax-fts"></a>
#### AX-FTS — File d’indexation textuelle, reprise et projection FTS

**Origines** A `A-FTS`, `A-TRAFFIC` · B `A-TRAFFIC` · Parent [AX-TRAFFIC](#ax-traffic).

Quand FTS est disponible, trois branches distinctes alimentent l’index.

1. La capture par `writeViews` avec file persiste le texte dans `ex_fts_pending` dans la transaction de l’échange. Après commit, `recordViews` enfile le travail. L’indexeur joint la référence en attente à l’échange par rowid et identifiant, puis traite l’index et le retrait du pending dans une transaction propre.
2. Sans file et avec FTS actif, le même `writeViews` écrit directement dans `ex_fts` dans la transaction de l’échange.
3. L’ingestion par `insertExchange`, dont `RecordExternal` est un appelant, écrit directement dans `ex_fts` dans sa transaction lorsque FTS est actif.

La barrière prend pour cible les travaux déjà enfilés et attend leur traitement, la fermeture de la file ou le délai borné à 30 secondes. Le compteur `done` avance au retour de la tentative d’indexation, y compris si celle-ci a échoué. Les entrées encore en attente peuvent être reprises à la réouverture. Le retour de la barrière n’atteste donc pas la réussite de chaque écriture ou l’exhaustivité de la recherche. La disponibilité de l’index et son contenu restent distincts des données du magasin. [Q-09](#q-09) garde les fenêtres d’erreur et de reprise.

[ARTEX `traffic/traffic.go` L723–734][P52-096] · [ARTEX `traffic/traffic.go` L833–856][P52-097] · [ARTEX `traffic/external.go` L78–130][SRC-358] · [ARTEX `traffic/fts_queue.go` L84–168][P52-098]

**Questions associées** [Q-09](#q-09).

[ARTEX `traffic/fts_queue.go` L22–168][SRC-354] · [ARTEX `traffic/fts_queue_test.go` L11–74][SRC-355] · [ARTEX `traffic/fts_queue.go` L51–77][SRC-356] · [ARTEX `traffic/traffic.go` L780–795][SRC-352] · [ARTEX `traffic/fts_queue.go` L1–115][SRC-357] · [ARTEX `traffic/external.go` L78–130][SRC-358] · [ARTEX `traffic/fts_queue.go` L32–82][SRC-359] · [ARTEX `server/traffic_har.go` L33–94][SRC-360]

<a id="ax-har"></a>
#### AX-HAR — Import et export HAR, contrat de format et limites

**Origines** A `A-TRAFFIC`, `A-TRAFFIC-TRANSFORM` · B `A-TRAFFIC` · Parent [AX-TRAFFIC](#ax-traffic).

L’interface lit et écrit le format HAR 1.2. L’entrée HTTP est plafonnée à 32 MiB. L’import valide ses données, rend ses compteurs et conserve les plafonds propres au format décodé. Il conserve l’identité ARTEX valide fournie par le document ou dérive une identité déterministe dans l’autre cas. L’écriture d’import ne suit pas le chemin de réécriture de la capture. L’export reprend les filtres de la vue, ordonne les échanges par horodatage puis identité et signale les plafonds atteints par métadonnées et en-têtes. Le snapshot d’archive, l’enregistrement direct et la transformation d’un trafic courant ont des contrats distincts. Fidélité des formats et rétention restent en Q-09.

**Questions associées** [Q-04](#q-04), [Q-09](#q-09).

[ARTEX `traffic/har.go` L201–263][SRC-361] · [ARTEX `traffic/traffic.go` L302–444][SRC-350] · [ARTEX `traffic/har.go` L201–241][SRC-362] · [ARTEX `server/traffic_har.go` L33–76][SRC-363] · [ARTEX `server/traffic_har.go` L1–85][SRC-364] · [ARTEX `traffic/fts_queue.go` L32–82][SRC-359] · [ARTEX `server/traffic_har.go` L33–94][SRC-360] · [ARTEX `traffic/archive.go` L25–55][SRC-143] · [ARTEX `server/traffic_har.go` L29–96][SRC-643] · [ARTEX `traffic/har.go` L264–301][SRC-644] · [ARTEX `traffic/har.go` L395–433][SRC-645] · [ARTEX `traffic/har.go` L611–665][SRC-646] · [ARTEX `traffic/har.go` L675–737][SRC-647]


<a id="ab-07-04"></a>
### AB-07.04 — Traitements et transports facultatifs

Les modules facultatifs sont décrits par contrat d’administration, formats d’état et frontière de données. Leurs effets exhaustifs, l’efficacité réelle des contrôles et les variantes de déploiement relèvent des études spécialisées.

<a id="ax-traffic-x"></a>
#### AX-TRAFFIC-X — Composition des traitements et transports facultatifs

**Origines** A `A-TRAFFIC-TRANSFORM`, `A-NET-INBOUND` · B `A-TRAFFIC-X` · Parent [AX-TRAFFIC](#ax-traffic).

ARTEX compose des extensions de traitement et des transports facultatifs autour du gestionnaire. Règles administrées, hooks, relecture, capture de flux et dépôts de données brutes ont leurs propres types et états. Les surfaces opérateur peuvent en projeter un résultat ou un diagnostic. Les conditions de mode, chargement, enregistrement et efficacité de contrôle sont propres à chaque branche. La description reste au niveau des responsabilités et frontières de données.

**Questions associées** [Q-04](#q-04), [Q-09](#q-09).

[ARTEX `traffic/rewrite/engine.go` L85–172][SRC-365] · [ARTEX `traffic/rewrite_flow.go` L454–536][SRC-366] · [ARTEX `traffic/raw_tcp.go` L122–182][SRC-367] · [ARTEX `traffic/stream.go` L79–127][SRC-368]

<a id="ax-rewrite"></a>
#### AX-REWRITE — Règles déclaratives persistées, validation et état d’activation

**Origines** A `A-TRAFFIC-TRANSFORM` · B `A-TRAFFIC-REWRITE` · Parent [AX-TRAFFIC-X](#ax-traffic-x).

Une règle déclarative possède dates, état de configuration et représentation compilée. Le handler la crée désactivée, valide avant écriture et revalide lors de l’activation avant demande de recharge. La base, la compilation et le gestionnaire chargé ont des états distincts. Le numéro de version, l’empreinte et la table d’historique documentés appartiennent à [AX-TRAFFIC-HOOK](#ax-traffic-hook). Les effets en fonctionnement et la couverture des traces restent ouverts.

**Questions associées** [Q-08](#q-08), [Q-09](#q-09).

[ARTEX `traffic/rewrite/engine.go` L85–172][SRC-365] · [ARTEX `traffic/rewrite_flow.go` L454–536][SRC-366] · [ARTEX `server/traffic_rewrite.go` L153–176][SRC-369] · [ARTEX `traffic/rewrite/engine.go` L85–118][SRC-370] · [ARTEX `server/traffic_rewrite.go` L213–270][SRC-371] · [ARTEX `server/traffic_rewrite.go` L315–335][SRC-372] · [ARTEX `db/migrations/0005_traffic_rewrite_rules.sql` L11–23][SRC-373] · [ARTEX `db/migrations/0011_traffic_tamper_hooks.sql` L10–40][SRC-374]

<a id="ax-traffic-hook"></a>
#### AX-TRAFFIC-HOOK — Hooks de trafic, validation et historique versionné

**Origines** A `A-HOOKVM`, `A-TRAFFIC-TRANSFORM` · B `A-TRAFFIC-HOOK` · Parent [AX-TRAFFIC-X](#ax-traffic-x).

Le dépôt conserve définition, empreinte et historique versionné des hooks. L’administration valide lors de l’écriture selon la branche observée, puis le gestionnaire maintient un jeu chargé avec diagnostics possibles. L’interpréteur a des contrôles de forme et des bornes d’exécution. La présence de ces limites locales, l’état déclaré, l’activation et le comportement effectif restent des objets de preuve séparés. Q-09 garde sûreté et rétention.

**Questions associées** [Q-08](#q-08), [Q-09](#q-09).

[ARTEX `traffic/hookvm/validate.go` L55–138][SRC-375] · [ARTEX `traffic/hookvm/eval.go` L22–41][SRC-376] · [ARTEX `server/traffic_hooks.go` L135–173][SRC-377] · [ARTEX `traffic/rewrite_hooks.go` L120–187][SRC-378]

<a id="ax-traffic-replay"></a>
#### AX-TRAFFIC-REPLAY — Interface de relecture et état de validation

**Origines** A `A-TRAFFIC-TRANSFORM` · B `A-TRAFFIC-REPLAY` · Parent [AX-TRAFFIC-X](#ax-traffic-x).

Le formulaire de relecture et la route relient entrée bornée, validation, résultat ou diagnostic. Le contrat d’état inclut l’affichage du résultat, avec retrait ou correction d’une entrée refusée selon la branche. La relecture possède son propre modèle, séparé du format HAR et de la capture d’échange. Les effets réseau et le périmètre réel des politiques restent spécialisés.

[ARTEX `traffic/replay.go` L103–142][SRC-379] · [ARTEX `traffic/rewrite/engine.go` L85–172][SRC-365] · [ARTEX `traffic/replay.go` L179–204][SRC-380] · [ARTEX `web/src/lib/replay.ts` L28–33][SRC-381]

<a id="ax-stream"></a>
#### AX-STREAM — Capture de flux WebSocket et SSE

**Origines** A `A-STREAM` · B `A-TRAFFIC-STREAM` · Parent [AX-TRAFFIC-X](#ax-traffic-x).

La capture de flux rattache à un échange des messages avec séquence, sens, type et compteurs. Elle distingue WebSocket et SSE dans leurs modèles d’enregistrement, finalise l’état de flux et expose la pagination au frontend. Les curseurs, compteurs mémoire, plafonds et écritures persistantes évoluent selon leurs étapes. Les portions abandonnées ou tronquées restent un état du contrat. Q-09 garde la fidélité et la rétention.

[ARTEX `traffic/stream.go` L79–165][SRC-382] · [ARTEX `traffic/stream_direction_test.go` L94–142][SRC-383] · [ARTEX `traffic/stream.go` L79–127][SRC-368] · [ARTEX `web/src/lib/traffic-stream.ts` L25–50][SRC-384]

<a id="ax-net-inbound"></a>
#### AX-NET-INBOUND — Transports entrants facultatifs et stockage brut

**Origines** A `A-NET-INBOUND` · B `A-TRAFFIC-TRANSPORT` · Parent [AX-TRAFFIC-X](#ax-traffic-x).

Les transports entrants facultatifs déclarent des états d’écoute et de disponibilité, avec variante liée à la plateforme. TCP et UDP ont des modèles de capture brute, tailles, horodatage, aperçus ou blobs et indications de troncature distincts. Le Manager compose les interfaces selon configuration. Qualifier présence réelle, rétention et contrôles nécessite une preuve de l’hôte, ouverte en Q-08 et Q-09.

[ARTEX `traffic/socks5.go` L148–186][SRC-385] · [ARTEX `traffic/socks5_udp.go` L131–209][SRC-386] · [ARTEX `traffic/socks5.go` L248–291][SRC-387] · [ARTEX `traffic/transparent.go` L203–250][SRC-388]


<a id="ab-08"></a>
## AB-08 — Interfaces et navigateur


<a id="ab-08-01"></a>
### AB-08.01 — Console Web et parcours métier

<a id="ax-ui"></a>
#### AX-UI — Console Web et domaines métier

**Origines** A `A-UI`, `A-UI-DOMAINS` · B `A-UI`.

Le layout hydrate préférences, navigation et domaines métier. La console exportée statiquement peut être embarquée par le serveur ou servie via les variantes de développement. La réponse choisit la représentation brute ou gzip avant ETag, Vary et envoi. Chaque représentation possède un ETag fort distinct. La réponse indique `Vary: Accept-Encoding` dans le chemin de négociation. Le serveur réserve le cache long et immuable au préfixe `_next/static/`, destiné aux ressources de contenu haché. Le HTML et les autres ressources relèvent de la revalidation. L’oracle lu compare l’identité du contenu après décompression, la stabilité de l’ETag et la réponse 304 sans corps.

L’[adaptateur simulé](#ax-ui-mock) relève d’un choix au build. Le Dashboard agrège tâches, constats, activité, interceptions et usage par polling. La liste Tasks expose création, catégories, contrôle et archives. Le détail regroupe overview, sessions, graphe, constats, retests, actifs, comptes, couverture, interception et rapport. Graph et Coverage consomment des projections dédiées. Chat maintient fils, historique, pièces jointes et modèles. Les surfaces globales de trafic, commandes, enregistrements LLM, logs, synchronisation et workspace utilisent les contrats des services. L’administration configure agents, modèles, MCP, skills, outils et canaux. Filtres, brouillons, pagination et statuts de chargement demeurent l’état de la présentation.

**Questions associées** [Q-03](#q-03), [Q-10](#q-10), [Q-11](#q-11).

[ARTEX `web/src/app/(main)/layout.tsx` L25–85][SRC-389] · [ARTEX `web/src/lib/api.ts` L133–183][SRC-390] · [ARTEX `web/src/app/layout.tsx` L20–48][SRC-391] · [ARTEX `web/src/app/(main)/layout.tsx` L31–82][SRC-392] · [ARTEX `web/src/lib/mock/enabled.ts` L1–3][SRC-393] · [ARTEX `web/src/lib/api.ts` L150–161][SRC-394] · [ARTEX `web/src/lib/mock/handler.ts` L1003–1017][SRC-395] · [ARTEX `web/next.config.mjs` L21–39][SRC-396] · [ARTEX `server/webui_assets.go` L30–93][SRC-648] · [ARTEX `server/webui_assets.go` L138–176][SRC-649]

<a id="ax-ui-nav"></a>
#### AX-UI-NAV — Navigation, client des appels et diffusion Web

**Origines** A `A-UI`, `A-UI-DOMAINS` · B `A-UI-NAV` · Parent [AX-UI](#ax-ui).

Le client projette la navigation dans les paramètres d’URL et l’historique. Il appelle les API relatives et traite le refus de session. Le client de diffusion lit cadres SSE, événements et curseur et gère la reconnexion selon ses entrées. L’état d’historique serveur, le curseur de la tâche et l’état local de navigation restent indépendants. La parité des parcours, navigateurs et refus d’authentification est réservée à Q-10.

Dans le client SSE, la borne d’assemblage porte sur des unités de longueur JavaScript. Le client gère trames fragmentées et reprise du curseur selon les réponses reçues. Côté fichiers Web, la représentation négociée et son validateur HTTP appartiennent à la surface de cache, séparée des droits sur les routes.

[ARTEX `web/src/lib/sse.ts` L1–166][P52-085] · [ARTEX `server/webui_assets.go`][P52-086]

**Questions associées** [Q-03](#q-03), [Q-10](#q-10), [Q-21](#q-21).

[ARTEX `web/src/navigation/sidebar/sidebar-items.ts` L68–104][SRC-397] · [ARTEX `web/src/lib/sse.ts` L5–73][SRC-398] · [ARTEX `web/src/lib/navigation.ts` L4–20][SRC-399] · [ARTEX `web/src/lib/navigation.test.mjs` L40–101][SRC-400]

<a id="ax-ui-helper"></a>
#### AX-UI-HELPER — Transformations locales et présentation des données

**Origines** A `A-UI-DOMAINS` · B `A-UI-HELPER` · Parent [AX-UI](#ax-ui).

Les helpers convertissent des données applicatives en vues locales et états de composant. La fusion d’activité rapproche historique et flux par identité puis trie sa projection. Les vues de détail de preuve séparent constat, liaison et contexte et peuvent consulter des fragments supplémentaires. Les assertions portent sur ces transformations, avec une profondeur D1 pour la famille B et des précisions P3 ciblées. Le transport reste propriétaire de sa propre livraison.

L’oracle de fusion cité porte sur le helper isolé. Dans l’onglet des sessions, le chemin lu fusionne l’historique et les événements au moyen de son propre `mergeBySeq`. Les garanties mesurées pour le helper ne sont pas transposées à cette implémentation.

[ARTEX `web/src/lib/activity-merge.ts` L1–10][SRC-605] · [ARTEX `web/src/lib/activity-merge.test.mjs` L14–54][P52-034] · [ARTEX `web/src/app/(main)/function/tasks/detail/_tabs/sessions-tab.tsx` L149–168][P52-035]

**Questions associées** [Q-03](#q-03), [Q-05](#q-05), [Q-10](#q-10), [Q-21](#q-21).

**Portée de lecture** Fiche de famille à profondeur mixte. Les ressources et exemples restent à leur portée d’identification et les contrats locaux à la portée des références.

[ARTEX `web/src/app/(main)/function/findings/detail/page.tsx` L97][SRC-401] · [ARTEX `web/src/app/(main)/function/findings/page.tsx` L334–532][SRC-402] · [ARTEX `web/src/components/finding-traffic-panel.tsx` L223–234][SRC-403] · [ARTEX `web/src/app/(main)/function/tasks/detail/_tabs/sessions-tab.tsx` L1910–1917][SRC-404]

<a id="ax-ui-mock"></a>
#### AX-UI-MOCK — Adaptateur simulé sélectionné au build et fixtures

**Origines** A `A-UI` · B `A-UI-MOCK` · Parent [AX-UI](#ax-ui).

Le wrapper du client choisit l’adaptateur simulé en fonction d’une constante issue de `NEXT_PUBLIC_MOCK` au build. Les données simulées ont leurs jeux et branches propres. Elles peuvent fournir des résultats pour des routes ou parcours indépendamment du serveur. L’existence d’une fixture, de la branche et du build détermine le contrat observable. La parité exacte entre modes et l’activation réelle restent ouvertes.

**Questions associées** [Q-10](#q-10).

[ARTEX `web/src/lib/mock/enabled.ts` L3][SRC-405] · [ARTEX `web/src/lib/mock/handler.ts` L36–58][SRC-406] · [ARTEX `web/src/lib/mock/handler.ts` L1003–1011][SRC-407]


<a id="ab-08-02"></a>
### AB-08.02 — Présentation, navigateur et extension

<a id="ax-ui-design"></a>
#### AX-UI-DESIGN — Composants de présentation et design

**Origines** A `A-UI-DESIGN` · B `A-UI-DESIGN` · Parent [AX-UI](#ax-ui).

Le design system fournit des composants et styles partagés aux écrans et répartit layout, primitives visuelles et états d’affichage. Les DTO proviennent des domaines métier et les composants locaux gèrent interactions de présentation. Langue et préférences sont hydratées via leurs interfaces propres. L’inventaire structurel et les parcours échantillonnés délimitent la preuve de réutilisation. Accessibilité, rendu complet et équivalence de chaque vue relèvent de Q-10.

[ARTEX `web/src/components/ui/button.tsx` L1–67][SRC-408] · [ARTEX `web/src/app/globals.css` L1–143][SRC-409] · [ARTEX `web/src/app/layout.tsx` L37][SRC-410] · [ARTEX `web/src/app/globals.css` L1–9][SRC-411]

<a id="ax-ui-lang"></a>
#### AX-UI-LANG — Internationalisation, dictionnaires et contrôle statique

**Origines** A `A-I18N` · B `A-UI-DESIGN` · Parent [AX-UI](#ax-ui).

Le frontend charge des dictionnaires et résout les clés dans ses composants et aides de libellé. Le script de validation lexicale produit un échec si les contrôles prévus détectent un mauvais usage ou une incohérence. Le dictionnaire et l’assertion du validateur ont une portée documentaire distincte de l’exhaustivité des messages et de la qualité linguistique. Le script est un des trois validateurs autonomes du registre L4.

**Questions associées** [Q-21](#q-21).

[ARTEX `web/scripts/check-i18n.mjs` L7–61][SRC-412] · [ARTEX `web/src/i18n/index.ts` L13–95][SRC-413] · [ARTEX `web/scripts/check-i18n.mjs` L40–60][SRC-056] · [ARTEX `web/src/i18n/index.ts` L13–30][SRC-414]

<a id="ax-ui-pref"></a>
#### AX-UI-PREF — Préférences de présentation

**Origines** A `A-UI-PREF` · B `A-UI-DESIGN` · Parent [AX-UI](#ax-ui).

Le layout hydrate des préférences de présentation et permet leur lecture ou mise à jour dans la console. L’état utilisateur de présentation se distingue des réglages de serveur et de l’identité opérateur. Les composants partagent les valeurs retenues via le mécanisme de présentation observé. La persistance et la parité des variantes de build restent bornées aux chemins étudiés.

[ARTEX `web/src/stores/preferences/preferences-store.ts` L8–49][SRC-415] · [ARTEX `web/src/stores/preferences/preferences-provider.tsx` L23–120][SRC-416] · [ARTEX `web/src/stores/preferences/preferences-store.ts` L29–30][SRC-417] · [ARTEX `web/src/stores/preferences/preferences-provider.tsx` L46–119][SRC-418]

<a id="ax-browser"></a>
#### AX-BROWSER — Navigateur partagé et identité de profil

**Origines** A `A-BROWSER` · B `A-BROWSER`.

Le navigateur partagé maintient des profils, pages et état de disponibilité. Les routes séparent état, démarrage, contrôle opérateur, entrée utilisateur et diffusion. La configuration et la plateforme conditionnent le service, avec branches explicites lorsque le navigateur est indisponible. Le profil de navigateur est une identité technique propre. L’extension de capture constitue une autre voie de données. Arbitrage d’opérateurs, isolation de profil et parité des plateformes restent ouverts.

Le service partagé conserve un bail de run et l’état de prise de contrôle humaine. L’arbitrage à l’entrée tient compte du détenteur du bail et de l’activité opérateur. La fin de run peut libérer son bail indépendamment de la durée de vie du processus navigateur. Le profil de session ou de tâche est une identité de stockage. Le confinement, la révocation et les effets déjà en cours demandent des preuves propres.

[ARTEX `server/sharedbrowser.go` L1065–1151][P52-030] · [ARTEX `server/sharedbrowser_api.go` L23–187][SRC-419]

[ARTEX `server/sharedbrowser_api.go` L23–187][SRC-419] · [ARTEX `server/sharedbrowser.go` L342–453][SRC-420] · [ARTEX `server/sharedbrowser_api.go` L23–79][SRC-421] · [ARTEX `server/sharedbrowser.go` L132–208][SRC-422]

<a id="ax-extension"></a>
#### AX-EXTENSION — Extension de capture et état d’envoi

**Origines** A `A-EXT` · B `A-EXT` · Parent [AX-BROWSER](#ax-browser).

L’extension possède collecte, états d’envoi et projection des compteurs. Le snapshot lu persiste les compteurs d’état. La publication et la réception ont des conditions différentes. Le service côté ARTEX constitue une voie d’entrée de capture indépendamment du navigateur partagé. Effectivité des permissions, conservation, confidentialité et fidélité globale restent en Q-09.

**Questions associées** [Q-09](#q-09).

[ARTEX `extension/manifest.json` L1–10][SRC-423] · [ARTEX `extension/background.js` L10–84][SRC-424] · [ARTEX `extension/manifest.json` L2–9][SRC-425] · [ARTEX `extension/background.js` L140–150][SRC-426] · [ARTEX `extension/background.js` L18–36][SRC-341]


<a id="ab-09"></a>
## AB-09 — Primitives Norma


<a id="ab-09-01"></a>
### AB-09.01 — Session Norma, boucle et événements

Cette partie porte sur la bibliothèque Norma. Les options, contrôles et ressources propres à ARTEX se lisent dans [AB-06](#ab-06) et [AB-07](#ab-07).

<a id="nx-session"></a>
#### NX-SESSION — API de session SDK et composition d’options

**Origines** A `N-SESSION` · B `N-SESSION`.

`NewSession` assemble fournisseur, registre, options de contexte, hooks et primitives facultatives. `Prompt` prépare les entrées de boucle et délègue à `Query`. Un composant de contexte injecté prend priorité sur la compaction intégrée dans le chemin lu. La reprise reconstruit les messages via le transcript. La fermeture propage la fin du cycle au Manager de jobs et aux ressources insérées selon options. La disposition des options dans une session hôte reste distincte de leur activation chez ARTEX.

**Questions associées** [Q-07](#q-07), [Q-13](#q-13), [Q-14](#q-14), [Q-21](#q-21).

[Norma `agentcore/agentcore.go` L268–421][SRC-427] · [Norma `harness/event.go` L12–73][SRC-428] · [Norma `agentcore/agentcore.go` L284–309][SRC-429] · [Norma `agentcore/agentcore_resume_test.go` L11–66][SRC-430]

<a id="nx-transcript"></a>
#### NX-TRANSCRIPT — Transcripts, corrélation et reprise

**Origines** A `N-TRANSCRIPT`, `N-SESSION` · B `N-TRANSCRIPT` · Parent [NX-SESSION](#nx-session).

Le magasin écrit des enregistrements JSON par ligne et conserve la chaîne d’identifiants. Le writer peut reprendre après lecture du dernier enregistrement et le lecteur reconstruit l’historique à partir des entrées admissibles. Resume écarte les blocs de raisonnement sans signature et répare les paires outil/résultat orphelines. Le test lu préserve la paire synthétique d’interruption dans son scénario. La manœuvre de reprise, la fidélité des formats et la persistance sous panne restent bornées aux chemins attestés.

Lors d’une nouvelle coupe, le harness écrit une ligne de frontière d’observabilité puis les messages de la vue après coupe, y compris le marqueur-message fonctionnel. La copie de la vue comptabilise un usage nul sur les copies. Le writer dépend du stockage configuré. L’identité de session existe indépendamment du writer dans le constructeur lu. La relecture écarte les lignes de frontière d’observabilité et utilise le marqueur-message pour la vue, sans réécrire l’historique passé.

[Norma `harness/query.go` L311–335][P52-072] · [Norma `transcript/transcript.go` L129–145][P52-073] · [Norma `agentcore/agentcore.go` L268–452][P52-074]

**Questions associées** [Q-14](#q-14), [Q-21](#q-21).

[Norma `transcript/transcript.go` L37–190][SRC-431] · [Norma `transcript/transcript_test.go` L88–118][SRC-432] · [Norma `transcript/transcript.go` L57–104][SRC-433] · [Norma `transcript/transcript_test.go` L11–81][SRC-434] · [Norma `agentcore/agentcore_resume_test.go` L11–66][SRC-430]

<a id="nx-loop"></a>
#### NX-LOOP — Boucle agentique, ordonnancement et finalisation

**Origines** A `N-LOOP` · B `N-LOOP` · Parent [NX-SESSION](#nx-session).

`Query` maintient l’état des messages, consulte le compactor ou la vue adaptée, traite les réponses et rend une raison d’arrêt. L’ordonnancement utilise une limite de concurrence pour les travaux déclarés compatibles et une barrière pour les autres. Le drain peut publier les résultats prêts sans imposer un ordre FIFO universel. Le settlement conditionnel est une phase bornée par ses options. Il conserve la cause initiale et masque les schémas désignés. La permission effective relève de [NX-PERM](#nx-perm).

L’oracle MaxTurns attend `ReasonMaxTurns`, un message de settlement, au moins deux appels au modèle et le masquage du schéma ciblé au premier appel de finalisation. L’oracle MaxDuration attend `ReasonTimeout`, le message de settlement et exactement deux appels dans sa fixture. Avec annulation du parent pendant l’outil, le scénario attend `ReasonAbortedTools` et l’absence du message de settlement. Ces assertions bornent les preuves à leurs scénarios. La durée réelle, l’arrêt sous concurrence et le succès de la finalisation restent ouverts.

**Questions associées** [Q-21](#q-21).

[Norma `agentcore/agentcore.go` L268–421][SRC-427] · [Norma `harness/query.go` L378–594][SRC-435] · [Norma `harness/query.go` L210–278][SRC-436] · [Norma `harness/streaming.go` L116–130][SRC-437] · [Norma `harness/query.go` L606–695][SRC-438] · [Norma `harness/streaming.go` L53–144][SRC-439] · [Norma `harness/settlement_test.go` L17–74][SRC-440] · [Norma `harness/timeout_settle_test.go` L38–105][SRC-441] · [Norma `harness/streaming.go` L53–115][SRC-650]

<a id="nx-events"></a>
#### NX-EVENTS — Suivi et diffusion des événements d’exécution

**Origines** A `N-LOOP` · B `N-LOOP-EVENTS` · Parent [NX-LOOP](#nx-loop).

L’état d’un travail passe de l’attente à l’exécution, puis à la terminaison et l’émission. Le drain expose événements observables et résultats disponibles. Le consommateur voit progression, réponses, usage et cause de fin selon l’interface et le mode. Résultat prêt et publication sont des états séparés. Le rapprochement des surfaces flux et completion et leur ordre réel sous concurrence restent circonscrits aux chemins examinés.

**Questions associées** [Q-21](#q-21).

[Norma `agentcore/agentcore.go` L268–421][SRC-427] · [Norma `harness/event.go` L12–73][SRC-428] · [Norma `harness/streaming.go` L53–108][SRC-442] · [Norma `harness/scheduling_test.go` L65–87][SRC-443]


<a id="ab-09-02"></a>
### AB-09.02 — Dispatch, schéma, politiques et sorties

<a id="nx-hook"></a>
#### NX-HOOK — Hooks de cycle de vie et dispatch

**Origines** A `N-HOOK` · B `N-HOOK` · Parent [NX-LOOP](#nx-loop).

Le registre associe des callbacks aux événements de cycle, dont début ou fin de session, activité d’outil et soumission. Le dispatch préalable peut rendre une décision ou une entrée modifiée. Les chemins postérieurs représentent succès, échec et résultat selon le hook. L’hôte fournit les implémentations qui donnent leur portée aux callbacks. L’ordre de contrôle et ses branches sont décrits dans [NX-SCHEMA](#nx-schema) et [NX-PERM](#nx-perm).

**Questions associées** [Q-06](#q-06).

[Norma `hook/hook.go` L15–152][SRC-444] · [Norma `hook/hook_test.go` L8–54][SRC-445] · [Norma `hook/hook.go` L68–107][SRC-446] · [Norma `harness/tools.go` L78–117][SRC-447]

<a id="nx-perm"></a>
#### NX-PERM — Politique et décision d’autorisation SDK

**Origines** A `N-PERM` · B `N-PERM` · Parent [NX-LOOP](#nx-loop).

Le dispatcher fournit le nom, les propriétés déclarées de l’appel et le verdict propre de l’outil à l’évaluateur. Les refus configurés ont la priorité, puis le veto de l’outil. Le mode, les règles positives, la déclaration read-only et le verdict positif de l’outil interviennent aux étapes suivantes. Si une demande reste nécessaire, le callback de l’hôte est consulté dans les modes qui l’admettent. Sans décision exploitable, cette voie se termine par un refus.

Les six modes déclarés sont `default`, `acceptEdits`, `bypassPermissions`, `plan`, `dontAsk` et `auto`. Le mode plan s’appuie sur la déclaration read-only des outils. Les modes sans demande ont leurs branches propres pour le résultat résiduel. Les règles évaluées correspondent au nom de l’outil. Le code de comparaison lu ne valide pas ses paramètres. Schéma, veto de l’outil, règle de l’hôte et approbation sont des contrats distincts. Read-only décrit une propriété déclarée de l’interface. Les effets et la portée effective dépendent de l’hôte et des chemins et restent en Q-06.

**Questions associées** [Q-06](#q-06), [Q-13](#q-13), [Q-21](#q-21).

[Norma `permission/permission.go` L46–135][SRC-448] · [Norma `permission/permission_test.go` L13–58][SRC-449] · [Norma `permission/permission.go` L39–46][SRC-450] · [Norma `permission/permission_test.go` L13–50][SRC-451] · [Norma `permission/permission.go` L46–150][SRC-651] · [Norma `harness/tools.go` L28–90][SRC-652]

<a id="nx-bound"></a>
#### NX-BOUND — Enveloppes de résultats non fiables

**Origines** A `N-BOUNDARY` · B `N-BOUND` · Parent [NX-LOOP](#nx-loop).

Le harnais prépare les blocs de texte par capture, puis peut leur appliquer une enveloppe indiquant leur statut non fiable. Si l’option est désactivée, le résultat de capture est rendu directement. L’échec de préparation de l’enveloppe rend un résultat d’erreur local. Lorsque le résultat est conservé, les blocs non textuels ne sont pas transformés par ce traitement. L’autorisation et la protection effective du consommateur reposent sur leurs contrôles et hypothèses propres.

**Questions associées** [Q-14](#q-14), [Q-21](#q-21).

[Norma `harness/untrusted.go` L15–92][SRC-452] · [Norma `harness/tools.go` L132–151][SRC-453] · [Norma `harness/untrusted.go` L61–88][SRC-454] · [Norma `harness/tools.go` L132–147][SRC-455]

<a id="nx-output"></a>
#### NX-OUTPUT — Capture, bornage et conservation des sorties

**Origines** A `N-BOUNDARY`, `N-LOOP`, `N-TOOLS` · B `N-OUTPUT` · Parent [NX-LOOP](#nx-loop).

La capture conserve le texte sous limite. Au-delà, elle peut écrire une sortie longue si la configuration l’autorise et renvoyer une référence, ou tronquer la restitution après impossibilité d’écriture. Le traitement des blocs de texte précède l’enveloppe conditionnelle. Les autres blocs restent inchangés par la capture. Lorsque le résultat est rendu, les messages additionnels `Result.Extra` empruntent un retour distinct. L’oracle lu vérifie pointeur absolu, taille du fichier complet et découpage UTF-8 du préfixe et de la fin. Le nettoyage pilote la conservation selon la ressource et les options. Le partage conditionnel côté ARTEX est décrit dans [AX-CTX-DATA](#ax-ctx-data).

**Questions associées** [Q-14](#q-14), [Q-21](#q-21).

[Norma `harness/untrusted.go` L15–92][SRC-452] · [Norma `harness/tools.go` L132–151][SRC-453] · [Norma `tool/capture_test.go` L14–68][SRC-456] · [Norma `tool/helpers.go` L48–61][SRC-457] · [Norma `tool/helpers.go` L48–113][SRC-458] · [ARTEX `agent/spill.go` L86–108][SRC-286] · [Norma `harness/tools.go` L113–151][SRC-656]

<a id="nx-tools"></a>
#### NX-TOOLS — Contrat et registre des outils SDK

**Origines** A `N-TOOLS` · B `N-TOOLS`.

Le registre SDK maintient définitions et ordre par nom. Ajouter un nom existant remplace la définition à sa position. Le contrat porte sur introspection du catalogue, schéma et appel d’outil. Le registre peut être alimenté par l’hôte ou étendu par options. Construction, disponibilité et décision d’autorisation restent séparées. Voir [NX-SCHEMA](#nx-schema) et [NX-GATE](#nx-gate).

**Questions associées** [Q-06](#q-06).

[Norma `harness/tools.go` L28–131][SRC-460] · [Norma `tool/registry.go` L1–67][SRC-461] · [Norma `tool/registry.go` L12–62][SRC-462] · [Norma `tool/tool.go` L22–77][SRC-463]

<a id="nx-schema"></a>
#### NX-SCHEMA — Validation structurée des entrées au dispatch

**Origines** A `N-SCHEMA` · B `N-TOOLS` · Parent [NX-TOOLS](#nx-tools).

Le dispatcher résout la définition et valide la structure d’entrée, sauf pour la variante `RawInput`. La permission peut rendre une entrée modifiée. Le hook préalable reçoit cette entrée et peut à son tour la modifier ou interrompre l’appel. Le corps lu ne répète pas la validation structurée après ces modifications. Il procède à l’appel, au traitement de sortie et au hook postérieur selon la branche. Le schéma affiché et la validation initiale portent sur la forme. Provenance, décision d’autorisation et validité métier ont leur propre sémantique. Q-06 conserve la portée des protections par chemin.

**Questions associées** [Q-06](#q-06).

[Norma `tool/schema.go` L13–110][SRC-464] · [Norma `harness/tools.go` L28–131][SRC-460] · [Norma `agentcore/agentcore.go` L284–318][SRC-465] · [Norma `tool/registry.go` L12–62][SRC-462] · [Norma `tool/schema.go` L13–24][SRC-466] · [Norma `harness/tools.go` L28–59][SRC-467] · [Norma `tool/schema.go` L13–54][SRC-468] · [Norma `tool/deferred.go` L32–71][SRC-469] · [Norma `harness/tools.go` L28–90][SRC-652] · [Norma `harness/tools.go` L97–124][SRC-655]


<a id="ab-09-03"></a>
### AB-09.03 — Primitives locales et facultatives

<a id="nx-files"></a>
#### NX-FILES — Outils de fichiers et recherche locale

**Origines** A `N-TOOLS-FILES` · B `N-TOOLS-FS` · Parent [NX-TOOLS](#nx-tools).

La bibliothèque expose outils de lecture, modification, écriture et recherche dans le contexte de travail fourni. La lecture borne les extraits et traite le binaire à part. La recherche retourne des fragments ou références selon son contrat et les erreurs de chaque outil suivent leurs branches propres. Les vérifications locales de fichier et de forme portent sur les entrées traitées. Le confinement effectif relève de l’hôte et de Q-07.

[Norma `tool/files.go` L37–92][SRC-470] · [Norma `tool/ripgrep.go` L37–71][SRC-471] · [Norma `tool/files.go` L37–54][SRC-472] · [Norma `tool/search.go` L18–58][SRC-473]

<a id="nx-jobs"></a>
#### NX-JOBS — Cycle d’exécution des processus et tâches de fond

**Origines** A `N-TOOLS-EXEC` · B `N-TOOLS-JOBS` · Parent [NX-TOOLS](#nx-tools).

Le Manager de session tient les travaux de processus, leurs états, notifications et sorties. Le chemin de tâche garde des données en fichier temporaire, avec nettoyage ou conservation déclarée selon option. La fermeture par la session et les traitements de fin ont des états propres. Le terminal interactif a son propre cycle de vie. La gestion des descendants et les garanties après annulation ou panne restent à qualifier.

**Questions associées** [Q-07](#q-07), [Q-13](#q-13).

[Norma `tool/bash.go` L74–150][SRC-474] · [Norma `tool/task.go` L227–244][SRC-475] · [Norma `tool/tasklist.go` L23–34][SRC-476] · [Norma `tool/task.go` L552–561][SRC-477] · [Norma `tool/shell_session.go` L39–71][SRC-478] · [Norma `agentcore/agentcore.go` L320–350][SRC-479] · [Norma `agentcore/agentcore.go` L371–380][SRC-480] · [Norma `tool/websearch.go` L113–166][SRC-481]

<a id="nx-pty"></a>
#### NX-PTY — Sessions terminal SDK, état et buffers propres

**Origines** A `N-PTY` · B `N-TOOLS-JOBS` · Parent [NX-JOBS](#nx-jobs).

La session terminal persistante a un état et des buffers propres, distincts des fichiers de sortie de jobs. Les appels gèrent création, lecture d’état et fermeture selon les branches de plateforme. Une option distincte peut désactiver la famille. Le Manager libère ses ressources dans le cadre du cycle de session documenté. La disponibilité réelle chez ARTEX, l’annulation et les garanties système demeurent ouvertes.

**Questions associées** [Q-07](#q-07), [Q-13](#q-13).

[Norma `tool/shell_session.go` L39–71][SRC-478] · [Norma `tool/shell_tools.go` L19–67][SRC-482] · [Norma `tool/tasklist.go` L23–34][SRC-476] · [Norma `tool/task.go` L552–561][SRC-477]

<a id="nx-optional"></a>
#### NX-OPTIONAL — Composition des outils facultatifs

**Origines** A `N-TOOLS-OPTION` · B `N-TOOLS-GATE`, `N-TOOLS-WEB`, `N-SESSION` · Parent [NX-TOOLS](#nx-tools).

Les options d’une session peuvent insérer des outils et callbacks facultatifs. Les capacités, leur entrée de configuration et leur insertion dans le registre ont des preuves distinctes. Découverte différée, questions, liste textuelle de tâches et consultation Web ont leurs propres états et prérequis. Une option absente, une configuration invalide et un callback manquant peuvent rendre l’interface indisponible. Dans `NewSession`, l’échec du constructeur WebSearch laisse la session se construire sans cet outil. L’activation dans ARTEX exige un raccord d’hôte.

**Questions associées** [Q-06](#q-06), [Q-13](#q-13), [Q-21](#q-21).

[Norma `tool/webfetch.go` L208–283][SRC-483] · [Norma `tool/websearch.go` L113–167][SRC-484] · [Norma `tool/todo.go` L36–53][SRC-485] · [Norma `tool/deferred.go` L38–71][SRC-486] · [Norma `agentcore/agentcore.go` L310–335][SRC-657]

<a id="nx-gate"></a>
#### NX-GATE — Découverte différée et états de disponibilité

**Origines** A `N-DEFERRED` · B `N-TOOLS-GATE` · Parent [NX-OPTIONAL](#nx-optional).

Le registre contient les définitions de la session. Le harnais distingue les noms dont le schéma est présenté d’emblée et les outils dont l’accès est différé. La découverte s’appuie sur le catalogue différé et renseigne l’état de déverrouillage local à la session. Cette opération modifie la disponibilité ou la visibilité de définitions déjà présentes. L’assemblage hôte peut fournir les noms différés et des rattachements de skills ou de connexions MCP. Présence au registre, présentation du schéma, état de disponibilité et décision d’autorisation ont des contrats distincts.

La lecture D3 établit que le dispatch normal et les voies internes ne traversent pas tous la même chaîne de contrôles. La couverture effective doit être vérifiée par chemin et par hôte en Q-06 et Q-13. Les mécanismes de validation structurée et de politique de session restent décrits dans [NX-SCHEMA](#nx-schema) et [NX-PERM](#nx-perm).

**Questions associées** [Q-06](#q-06), [Q-13](#q-13).

[Norma `tool/deferred.go` L32–77][SRC-487] · [Norma `agentcore/agentcore.go` L268–421][SRC-427] · [Norma `tool/deferred.go` L38–71][SRC-486] · [Norma `tool/todo.go` L36–53][SRC-485] · [Norma `tool/deferred.go` L32–71][SRC-469] · [Norma `harness/tools.go` L28–59][SRC-467] · [Norma `tool/schema.go` L13–54][SRC-468] · [Norma `tool/deferred.go` L102–272][SRC-653] · [ARTEX `agent/assembly.go` L13–35][SRC-654]

<a id="nx-todo"></a>
#### NX-TODO — État des actions à faire dans la session

**Origines** A `N-TODO` · B `N-TOOLS-GATE`, `N-SESSION` · Parent [NX-OPTIONAL](#nx-optional).

Le store de tâches textuelles expose une liste d’état à la session. La lecture renvoie une copie et la mise à jour passe par l’interface d’outil avec sa validation propre. Ce mécanisme porte le suivi interne de la session. Il se distingue des engagements, intentions et événements opérateur d’ARTEX. La présence d’une option de liste doit être lue dans l’assemblage de l’hôte.

[Norma `tool/todo.go` L14–109][SRC-488] · [Norma `harness/todo_reminder_test.go` L49–97][SRC-489] · [Norma `tool/todo.go` L36–53][SRC-485] · [Norma `tool/deferred.go` L38–71][SRC-486]

<a id="nx-web"></a>
#### NX-WEB — Adaptateurs de lecture et recherche Web

**Origines** A `N-TOOLS-OPTION` · B `N-TOOLS-WEB` · Parent [NX-OPTIONAL](#nx-optional).

WebFetch borne les réponses et peut convertir du HTML en texte structuré. WebSearch valide la configuration de son fournisseur et normalise les résultats. DDGS est déclaré par défaut. Brave et Tavily exigent une clé. Keenable admet un mode public ou à clé avec validation. DeepSeek dépend d’un appel modèle avec les paramètres de profil requis. Une erreur de constructeur empêche l’ajout de l’outil dans la branche [NX-OPTIONAL](#nx-optional). Le scénario statique ciblé de transport attend l’appel du transport et du callback de redirection. Lorsque l’option exclut le repli direct, une erreur du proxy ne produit pas de requête directe dans ce scénario. La portée de l’oracle et l’activation hôte restent distinctes.

**Questions associées** [Q-21](#q-21).

[Norma `tool/webfetch.go` L208–283][SRC-483] · [Norma `tool/websearch.go` L113–167][SRC-484] · [Norma `tool/webfetch.go` L97–137][SRC-490] · [Norma `agentcore/webfetch_options_test.go` L53–69][SRC-491] · [Norma `agentcore/agentcore.go` L320–350][SRC-479] · [Norma `agentcore/agentcore.go` L371–380][SRC-480] · [Norma `tool/websearch.go` L113–166][SRC-481] · [Norma `tool/task.go` L627–639][SRC-492] · [Norma `tool/websearch.go` L32–81][SRC-658]

<a id="nx-mcp"></a>
#### NX-MCP — Primitives MCP SDK et RPC stdio

**Origines** A `N-MCP` · B `N-MCP` · Parent [NX-TOOLS](#nx-tools).

La primitive MCP initialise une connexion RPC, découvre les outils, puis les représente en CoreTool. Le transport stdio possède les flux et le processus et les ferme à la sortie. La bibliothèque fournit aussi une intégration en processus. Erreurs d’initialisation, découverte de schémas et adaptation de résultats ont des étapes séparées. Les transports HTTP/SSE observés côté ARTEX relèvent de [AX-MCP](#ax-mcp).

**Questions associées** [Q-06](#q-06), [Q-08](#q-08), [Q-12](#q-12).

[Norma `mcp/mcp.go` L179–257][SRC-493] · [Norma `mcp/stdio.go` L16–71][SRC-494] · [Norma `mcp/mcp.go` L21–34][SRC-495] · [Norma `mcp/stdio.go` L16–33][SRC-496]

<a id="nx-mem"></a>
#### NX-MEM — Mémoire durable et recherche

**Origines** A `N-MEM` · B `N-MEM` · Parent [NX-SESSION](#nx-session).

Le magasin de mémoire SDK lit et écrit des données textuelles et régénère un index après sauvegarde. La recherche de pertinence combine correspondances de mots, borne des résultats et départage temporel. Les chemins d’absence d’index, lecture directe et erreur ont leur contrat. La primitive et son exemple n’établissent pas l’activation chez un hôte. Confidentialité et qualité de sélection restent à qualifier.

Le magasin Markdown classe par correspondances pondérées de nom/type, description et contenu, avec poids respectifs 3, 2 et 1, puis départage par récence. L’index est régénéré après l’écriture du contenu. Le classement relève d’une recherche lexicale. La lecture du magasin, sa coordination et la déclaration de concurrence de l’outil ont des contrats distincts.

[Norma `memory/memory.go`][P52-071]

[Norma `memory/memory.go` L19–191][SRC-497] · [Norma `memory/relevant.go` L20–129][SRC-498] · [Norma `memory/memory.go` L44–87][SRC-499] · [Norma `memory/relevant.go` L52–68][SRC-500]

<a id="nx-plan"></a>
#### NX-PLAN — Mode plan et validation de transition

**Origines** A `N-PLAN` · B `N-PLAN` · Parent [NX-SESSION](#nx-session).

Le contrôleur garde le mode de session et fournit les transitions de plan. L’entrée sauvegarde le mode courant. La sortie peut consulter un callback de l’hôte selon les options. Le refus et l’approbation ont des effets distincts, couverts par des scénarios lus. La restriction des opérations par mode relève du contrat de permissions. Plan générique et rôle Planner d’ARTEX ont une intégration différente.

[Norma `plan/plan.go` L21–144][SRC-501] · [Norma `examples/planner-memory/main.go` L35–52][SRC-502] · [Norma `plan/plan.go` L21–77][SRC-503] · [Norma `examples/planner-memory/main.go` L35–54][SRC-504]

<a id="nx-skill"></a>
#### NX-SKILL — Registre et chargement de skills

**Origines** A `N-SKILL` · B `N-SKILL` · Parent [NX-TOOLS](#nx-tools).

Le chargeur lit des entrées de répertoire et construit un registre de compétences. Le sélecteur résout un nom et remet la représentation du contenu à la session ou rend une erreur. Le registre peut être construit par code ou chargé selon l’hôte. Les textes, données supplémentaires et configuration de visibilité ont des états propres. La provenance et l’activation effective restent en Q-13 et Q-19.

[Norma `skill/skill.go` L100–164][SRC-505] · [Norma `agentcore/agentcore.go` L1–125][SRC-506] · [Norma `skill/skill.go` L57–100][SRC-507] · [Norma `skill/skill_test.go` L14–45][SRC-508]

<a id="nx-deleg"></a>
#### NX-DELEG — Composition de sous-agents

**Origines** A `N-SUB` · B `N-DELEG` · Parent [NX-SESSION](#nx-session).

La primitive de sous-session prend un contrat d’hôte et une sélection de registre. Elle construit un contexte enfant avec options et restrictions déclarées et rend un résultat au parent. L’intégration du parent, la politique effective et le type de résultat restent des paramètres du point d’appel. La présence de cette primitive ne suffit pas à relier le Worker ou les autres rôles d’ARTEX à un appel SDK précis.

[Norma `subagent/subagent.go` L21–188][SRC-509] · [Norma `subagent/subagent_test.go` L39–80][SRC-510] · [Norma `subagent/subagent.go` L109–130][SRC-511] · [Norma `coordinator/coordinator.go` L119–138][SRC-512]

<a id="nx-coord"></a>
#### NX-COORD — Service de coordination des sous-agents

**Origines** A `N-COORD` · B `N-DELEG` · Parent [NX-DELEG](#nx-deleg).

Le coordinateur est un service de composition de sous-sessions et de suivi de leurs résultats. Il expose des états de travail et rend une restitution au contexte appelant selon l’interface de l’exemple et de la bibliothèque. La sélection des sous-sessions et leurs restrictions appartiennent à l’hôte. Les callsites ARTEX inspectés fournissent des contrats métier propres. L’existence de l’exemple de coordination établit la démonstration autonome.

La borne de concurrence du coordinateur est configurée par invocation. Le résultat conserve l’ordre des entrées, distinct de l’ordre d’achèvement. La délégation de [NX-DELEG](#nx-deleg) a son propre contexte, et des ressources peuvent être partagées selon la composition. Ces propriétés ne donnent aucune limite de concurrence globale de l’hôte.

[Norma `coordinator/coordinator.go`][P52-069] · [Norma `subagent/subagent.go`][P52-070]

[Norma `coordinator/coordinator.go` L33–140][SRC-513] · [Norma `examples/coordinator/main.go` L21–41][SRC-514] · [Norma `coordinator/coordinator.go` L119–138][SRC-512] · [Norma `examples/coordinator/main.go` L57–61][SRC-515]


<a id="ab-09-04"></a>
### AB-09.04 — Fournisseurs et trames SDK

<a id="nx-llm"></a>
#### NX-LLM — Contrat fournisseur et modèle de messages

**Origines** A `N-LLM` · B `N-LLM`.

La fabrique choisit le fournisseur par format. L’interface normalisée porte appels en flux et réponses complètes, messages structurés, options et usage. Les compteurs distinguent addition de consommations et fusion de fragments d’une même réponse. Les formats Anthropic, Chat Completions et Responses ont leurs représentations et variantes d’adaptation. La résolution des profils ARTEX et leur gateway relèvent de l’hôte.

**Questions associées** [Q-15](#q-15).

[Norma `llm/provider.go` L16–132][SRC-516] · [Norma `llm/types.go` L154–215][SRC-517] · [Norma `llm/provider.go` L180–198][SRC-518] · [Norma `llm/types.go` L154–214][SRC-519]

<a id="nx-wire"></a>
#### NX-WIRE — Adaptation des protocoles LLM

**Origines** A `N-LLM-WIRE` · B `N-LLM-ADAPTER` · Parent [NX-LLM](#nx-llm).

Les adaptateurs transforment le modèle de messages SDK en enveloppes Anthropic, Chat Completions ou Responses. Les champs système, messages, blocs et fragments d’outil sont représentés selon le format. La conversion de la réponse restitue données, erreurs et usage à la bibliothèque. Anthropic sépare le système et filtre certains blocs de raisonnement. Chat Completions adapte messages et champs de tokens. Responses utilise instructions et items typés pour les paires d’appels, et transmet store=false. Ce dernier champ porte sur la requête. La politique de rétention réelle du fournisseur reste à établir. La compatibilité de chaque combinaison et la fidélité de tous les champs ne sont pas déduites des branches présentes.

L’interprétation du raisonnement, des signatures, des appels d’outils et de la fin de flux dépend du format. La normalisation des compteurs n’est pas une conservation universelle des octets ou de l’usage facturé. Dans le modèle neutre, `Usage.Add` additionne les champs d’usage, et `MergeEcho` prend le maximum sur les compteurs d’entrée et de cache et ajoute la sortie. Les tests de fidélité restent délimités par adaptateur.

[Norma `llm/types.go`][P52-065] · [Norma `llm/anthropic.go`][P52-066] · [Norma `llm/openai.go`][P52-067] · [Norma `llm/openai_responses.go`][P52-068]

**Questions associées** [Q-15](#q-15).

[Norma `llm/anthropic.go` L50–88][SRC-520] · [Norma `llm/openai.go` L248–309][SRC-521] · [Norma `llm/anthropic.go` L50–108][SRC-522] · [Norma `llm/openai.go` L248–280][SRC-523]

<a id="nx-retry"></a>
#### NX-RETRY — Reprises de transport et limitation par requête logique

**Origines** A `N-LLM`, `N-LLM-WIRE` · B `N-LLM-RETRY` · Parent [NX-LLM](#nx-llm).

Les adaptateurs bornent les tentatives et appliquent une politique de délais selon option ou défaut. Ils distinguent erreurs transitoires, fin de contexte et parfois réponse vide selon le chemin. Le limiteur enveloppe le fournisseur et intervient une fois par requête logique avant les tentatives réseau. Le suivi des trames et leur agrégation ne sont pas ses états. La résilience et la précision des délais dépendent du fournisseur et de la configuration.

**Questions associées** [Q-15](#q-15).

[Norma `llm/retry.go` L21–78][SRC-524] · [Norma `llm/provider.go` L16–132][SRC-516] · [Norma `llm/retry.go` L21–44][SRC-525] · [Norma `llm/retry_config_test.go` L14–58][SRC-526] · [Norma `llm/retry.go` L21–59][SRC-527] · [Norma `llm/sse.go` L13–50][SRC-528] · [Norma `llm/accumulate.go` L12–62][SRC-529] · [Norma `llm/ratelimit.go` L97–132][SRC-530]

<a id="nx-frames"></a>
#### NX-FRAMES — Lecture des flux et agrégation des messages

**Origines** A `N-LLM-WIRE` · B `N-LLM-FRAMES` · Parent [NX-LLM](#nx-llm).

Le scanner assemble les lignes et événements du flux et expose les morceaux normalisés. L’accumulateur maintient un état de message et agrège blocs, fragments et usage selon les événements. Trames nommées, portions segmentées et fin de flux ont leurs traitements. La séparation du lecteur et de l’accumulateur borne la preuve à leur interface et aux formats examinés.

**Questions associées** [Q-15](#q-15).

[Norma `llm/openai.go` L248–309][SRC-521] · [Norma `llm/anthropic.go` L50–88][SRC-520] · [Norma `llm/sse.go` L23–51][SRC-531] · [Norma `llm/accumulate.go` L31–89][SRC-532]


<a id="ab-10"></a>
## AB-10 — Contexte SDK et NOA


<a id="ab-10-01"></a>
### AB-10.01 — Contexte logique, compaction et archivage

<a id="nx-compact"></a>
#### NX-COMPACT — Compaction générique native

**Origines** A `N-COMPACT` · B `N-COMPACT` · Parent [NX-SESSION](#nx-session).

La compaction générique estime la taille avant réduction. Elle remplace la représentation des messages de travail par des sorties raccourcies et, selon options et seuils, par un résumé de blocs anciens avec une frontière de contexte. Le dépassement peut déclencher une nouvelle tentative de réduction selon la disponibilité du modèle et du contexte. NOA, lorsqu’il est injecté comme compactor, laisse les messages d’origine inchangés à l’étape Pre et construit une vue de requête séparée. Le choix du compactor se fait à l’assemblage de [NX-SESSION](#nx-session). Fidélité des résumés, limites de contexte et qualité de reprise restent à qualifier.

[Norma `compaction/compaction.go` L36–90][SRC-533] · [Norma `compaction/summarizer.go` L30–108][SRC-534] · [Norma `compaction/compaction.go` L173–200][SRC-535] · [Norma `compaction/summarizer.go` L30–82][SRC-536] · [Norma `agentcore/agentcore.go` L283–305][SRC-659] · [Norma `noaadapter/compactor.go` L19–35][SRC-660]

<a id="nx-noa"></a>
#### NX-NOA — Pipeline NOA, contexte logique et interfaces

**Origines** A `N-NOA` · B `N-NOA`.

Le pipeline construit une représentation de travail du contexte et traite références, blocs actifs et vue réductible. Il produit des structures logiques pour la projection et peut ajouter des éléments synthétiques. Le noyau traite les entrées avec ou sans blocs et garde des interfaces distinctes pour le calcul de vue et la commande de compression. Le rôle hôte qui fournit les messages et la sauvegarde restent des intégrations. Voir DGM-04.

[Norma `noa/pipeline.go` L5–67][SRC-537] · [Norma `noa/processturn.go` L29–136][SRC-538] · [Norma `noa/processturn.go` L57–68][SRC-539] · [Norma `noa/pipeline.go` L34–59][SRC-540]

<a id="nx-noa-arc"></a>
#### NX-NOA-ARC — Archives de contexte et modèle de blocs

**Origines** A `N-NOA`, `N-NOA-STATE` · B `N-NOA-ARC` · Parent [NX-NOA](#nx-noa).

L’archive reçoit des éléments de messages ou de blocs, métadonnées et résumé. `RenderArchive` écrit un Markdown structuré qui garde ces catégories. L’archive, l’état actif et la vue synthétique ont des durées et usages différents. Le code fournit une représentation lisible des formes traitées. La restitution binaire de tous les blocs fournisseur et la conservation sous toutes les erreurs restent ouvertes en Q-14.

**Questions associées** [Q-14](#q-14), [Q-21](#q-21).

[Norma `noaadapter/archive.go` L13–99][SRC-541] · [Norma `noa/pipeline.go` L5–67][SRC-537] · [Norma `noa/archive.go` L60–105][SRC-542] · [Norma `noa/compress.go` L175–217][SRC-543]

<a id="nx-noa-command"></a>
#### NX-NOA-COMMAND — Commande de compression et application des mutations

**Origines** A `N-NOA`, `N-NOA-ADAPT` · B `N-NOA-COMMAND` · Parent [NX-NOA](#nx-noa).

La commande de compression est issue d’un appel de modèle pendant la boucle ordinaire. Le schéma est annoncé, et la définition `RawInput` confie l’analyse de ses arguments à la commande. L’outil est déclaré mutateur et non concurrent. Il transforme ses arguments en plages, les valide et fait préparer des blocs. L’archive est écrite avant l’application du nouvel état actif. Erreur de plage et échec d’archive ont leurs branches propres. Les interfaces de compression et de vue partagent état et dernière vue. Après mutation réussie, la session tente la sauvegarde et peut émettre un avertissement.

Dans une fixture avec archiver mémoire, l’échec du second archivage laisse zéro bloc actif et aucune archive restante. L’oracle porte sur cette configuration de test et ses mutations. Le contrat d’entrée de la commande et la politique exercée par l’hôte demeurent distincts.

**Questions associées** [Q-14](#q-14).

[Norma `noa/compress.go` L11–160][SRC-544] · [Norma `noaadapter/tool_compress.go` L16–27][SRC-545] · [Norma `noaadapter/tool_compress.go` L50–91][SRC-546] · [Norma `noa/compress.go` L175–217][SRC-543] · [Norma `noaadapter/tool_compress.go` L1–75][SRC-547] · [Norma `noaadapter/session.go` L1–100][SRC-548] · [Norma `noa/compress.go` L1–95][SRC-549] · [Norma `noa/turnintegrity.go` L33–90][SRC-550] · [Norma `noaadapter/tool_compress.go` L12–49][SRC-661] · [Norma `noaadapter/tool_compress.go` L50–92][SRC-662] · [Norma `noaadapter/session.go` L381–413][SRC-663]


<a id="ab-10-02"></a>
### AB-10.02 — Projection, reconstruction et adaptation NOA

Les oracles ciblés couvrent stabilité de la vue, pointeur d’archive, retrait de références, non-mutation et rollback dans leurs fixtures. Les transformations de contexte et la durabilité du store conservent leurs preuves distinctes.

[Norma `noaadapter/materialize_test.go` L50–109][SRC-459] · [Norma `tool/capture_test.go` L14–68][SRC-456] · [Norma `noa/compress_test.go` L109–134][SRC-551] · [Norma `noa/processturn_test.go` L9–77][SRC-552]

<a id="nx-noa-host"></a>
#### NX-NOA-HOST — Adaptation NOA dans agentcore

**Origines** A `N-NOA-ADAPT` · B `N-NOA-HOST` · Parent [NX-NOA](#nx-noa).

L’adaptateur construit la session NOA avec un répertoire d’archives explicite et installe options et interface de contexte dans agentcore. Pre relève une information d’usage et rend les messages inchangés. View reconstruit la vue envoyée. La branche ordinaire peut suggérer une compression au modèle sans se confondre avec l’appel effectif de la commande.

Après un dépassement détecté, Reactive arme une réduction mécanique, rebâtit la vue et compare son estimation avec la dernière vue envoyée et le plafond applicable. Il renvoie le signal de reprise en cas de progrès estimé, ou quand la mesure précédente est inconnue, sous réserve de tenir dans le plafond s’il est connu. En cas d’échec il désarme le mécanisme et renvoie un échec propre. Cette voie ne sollicite pas le modèle pour Compress. Le SDK expose plusieurs entrées d’activation et l’hôte sélectionne les options. La présence de la primitive ou de son exemple ne prouve pas l’appel systématique en ARTEX.

**Questions associées** [Q-14](#q-14), [Q-15](#q-15).

[Norma `noaadapter/noa.go` L31–71][SRC-553] · [Norma `noaadapter/session.go` L102–148][SRC-554] · [Norma `noaadapter/noa.go` L31–43][SRC-555] · [Norma `noaadapter/compactor.go` L25–35][SRC-556] · [Norma `noaadapter/session.go` L16–42][SRC-664] · [Norma `noaadapter/session.go` L102–147][SRC-665] · [Norma `noaadapter/session.go` L185–236][SRC-666] · [Norma `noaadapter/compactor.go` L19–83][SRC-667]

<a id="nx-noa-view"></a>
#### NX-NOA-VIEW — Projection et matérialisation de la vue

**Origines** A `N-NOA`, `N-NOA-ADAPT` · B `N-NOA-VIEW` · Parent [NX-NOA](#nx-noa).

La projection garde la correspondance des messages avec les blocs, assemble les segments ou éléments synthétiques et produit la vue consommée. `Materialize` requiert les messages et une session d’archive résolue. Sans bloc actif, il rend les messages d’entrée. Sinon il projette l’historique, relit l’état actif, élague la vue et réassemble sans balises de référence. Dans la fixture lue, les assertions distinctes couvrent réduction du nombre de messages, pointeur d’archive conservé, retrait des balises et égalité des textes lors d’appels de même entrée. Les garanties de reproduction de la vue sont circonscrites à ce scénario et aux formats étudiés.

**Questions associées** [Q-14](#q-14), [Q-21](#q-21).

[Norma `noaadapter/project.go` L13–100][SRC-557] · [Norma `noa/pipeline.go` L5–67][SRC-537] · [Norma `noaadapter/project.go` L45–80][SRC-558] · [Norma `noaadapter/session.go` L102–142][SRC-559] · [Norma `noaadapter/materialize.go` L34–92][SRC-004] · [Norma `noa/turnintegrity.go` L33–90][SRC-550] · [Norma `noaadapter/state_store.go` L76–115][SRC-560] · [Norma `noaadapter/materialize_test.go` L50–109][SRC-459] · [Norma `noaadapter/materialize.go` L34–52][SRC-562]

<a id="nx-noa-state"></a>
#### NX-NOA-STATE — État, persistance et reconstruction

**Origines** A `N-NOA-STATE` · B `N-NOA-PERSIST` · Parent [NX-NOA](#nx-noa).

`Save` met l’état en cache avant la tentative d’écriture durable, qui peut utiliser un remplacement de fichier temporaire selon configuration. `Load` lit le cache ou la représentation durable et la valide. La représentation durable JSON est versionnée. Elle porte identifiant de session, identifiants de blocs, références et compteurs. L’état chargé est cloné à la sortie du cache. Les archives de blocs sont conservées séparément. Si la session chargée n’a aucun bloc et que des ancêtres sont fournis, l’adaptateur peut hériter d’un ledger selon les références et limites d’héritage.

`RebuildFromHistory` reconstruit l’état à partir des appels de compression enregistrés, sans appel au modèle. Il reprend les résumés enregistrés et adopte les archives existantes. Il installe l’état reconstruit et tente Save. Si la tentative échoue, elle produit un avertissement et la session est tout de même rendue. Mémoire seule, fichier absent ou invalide et reconstruction forment des états distincts. Le remplacement de fichier ne démontre pas à lui seul la durabilité après panne. Q-14 conserve la cohérence après échecs et les limites de rétention.

L’application directe publie le résultat dès qu’il contient des blocs créés. Le rejeu écarte une application qui signale des erreurs, même en présence de blocs créés. L’échec d’archivage a une branche distincte. L’archiver de rejeu réutilise un objet sur preuve de présence. La dérivation conserve les références aux emplacements d’origine des archives héritées. Cela ne vérifie pas son contenu ni sa disponibilité future. Le test de sauvegarde avec remplacement vérifie l’état final et ses fichiers temporaires dans une exécution réussie. Les effets du succès partiel et les fenêtres de panne demeurent en [Q-14](#q-14).

[Norma `noa/rebuild.go` L45–94][P52-075] · [Norma `noaadapter/session.go` L381–412][P52-076] · [Norma `noaadapter/archive.go` L76–99][P52-077] · [Norma `noaadapter/inherit.go` L13–84][P52-078] · [Norma `noaadapter/state_store_test.go` L123–169][P52-079]

**Questions associées** [Q-14](#q-14), [Q-21](#q-21).

[Norma `noaadapter/state_store.go` L17–63][SRC-561] · [Norma `noaadapter/archive.go` L13–99][SRC-541] · [Norma `noaadapter/state_store.go` L76–115][SRC-560] · [Norma `noaadapter/materialize.go` L54–92][SRC-668] · [Norma `noaadapter/session.go` L102–147][SRC-665] · [Norma `noaadapter/session.go` L381–413][SRC-663]

<a id="nx-noa-fidelity"></a>
#### NX-NOA-FIDELITY — Cohérence locale des tours et représentation de la vue

**Origines** A `N-NOA`, `N-NOA-STATE` · B `N-NOA-FIDELITY` · Parent [NX-NOA](#nx-noa).

La projection relie blocs à groupes de raisonnement, demandes et résultats. `WithdrawSplitTurns` retire du pliage les éléments concernés lorsque le raisonnement plié laisserait visible une demande associée. Des oracles vérifient la non-mutation de certaines entrées et la projection stable dans une fixture. Transcript brut, archive structurée, références et représentation rendue ont des propriétés distinctes. Les formes non couvertes et la fidélité par fournisseur restent ouvertes.

**Questions associées** [Q-14](#q-14).

[Norma `noa/pipeline.go` L5–67][SRC-537] · [Norma `noa/processturn.go` L29–136][SRC-538] · [Norma `noaadapter/project.go` L13–84][SRC-563] · [Norma `noa/prune.go` L66–98][SRC-564] · [Norma `noa/turnintegrity.go` L33–115][SRC-565] · [Norma `noa/archive.go` L60–124][SRC-566] · [Norma `noa/turnintegrity.go` L33–90][SRC-550] · [Norma `noaadapter/materialize.go` L34–92][SRC-004]

<a id="nx-noa-budget"></a>
#### NX-NOA-BUDGET — Pression de contexte, fenêtre et repli

**Origines** A `N-NOA-ADAPT` · B `N-NOA-BUDGET` · Parent [NX-NOA](#nx-noa).

L’adaptateur conserve une fenêtre configurée ou apprise et un état de dépassement. Lorsqu’il est armé avec une fenêtre positive, le plafond local lu vaut 95 % de cette valeur. Le parsing des dépassements est borné aux formes reconnues. En régime ordinaire, les signaux peuvent conduire à suggérer une compression au modèle. La réaction d’urgence applique une réduction mécanique et vérifie l’estimation de la vue, selon [NX-NOA-HOST](#nx-noa-host). La fenêtre et l’estimation de contexte ne remplacent ni le comptage d’usage agrégé ni une mesure absolue du fournisseur.

**Questions associées** [Q-14](#q-14), [Q-15](#q-15).

[Norma `noaadapter/noa.go` L31–71][SRC-553] · [Norma `noaadapter/session.go` L102–148][SRC-554] · [Norma `noaadapter/overflow.go` L23–55][SRC-567] · [Norma `noaadapter/compactor.go` L42–80][SRC-568] · [Norma `noaadapter/overflow.go` L15–69][SRC-569] · [Norma `noaadapter/overflow.go` L15–55][SRC-669] · [Norma `noaadapter/compactor.go` L50–81][SRC-670]

<a id="dgm-04"></a>
#### DGM-04 — NOA, vue et reconstruction

```mermaid
flowchart TD
  Raw["Transcript et messages"] -->|projection d’origines| Turns["Groupes de tours et références"]
  Turns -->|messages projetés| View["Construction de la vue"]
  Blocks["État logique des blocs"] -->|état actif| View
  View -->|voie ordinaire · suggestion conditionnelle| Model["Modèle en cours de boucle"]
  Model -->|appel explicite| Command["Commande Compress"]
  View -->|dernière vue| Command
  Command -->|écrit avant mutation| Archive["Archive structurée"]
  Command -->|applique après prérequis| Blocks
  Command -->|après mutation réussie| Save["Save"]
  Overflow["Dépassement reconnu"] -->|arme une réduction mécanique| Reactive["Reactive"]
  Reactive -->|réduit et reconstruit| RescueView["Vue réactive · reconstruction mécanique"]
  Turns -->|messages projetés| RescueView
  Blocks -->|état actif| RescueView
  RescueView -->|mesure de la vue reconstruite| Check["Progression estimée et plafond applicable"]
  Check -->|progrès ou mesure antérieure inconnue · plafond respecté| Retry["Signal de reprise"]
  Check -->|échec du contrôle| Stop["Désarmement et échec propre"]
  Raw -->|messages d’entrée| Materialize["Materialize · vue sans balises"]
  Blocks -->|état actif relu| Materialize
  Raw -->|appels et résumés enregistrés| Rebuild["RebuildFromHistory"]
  Archive -->|archives réutilisées| Rebuild
  Rebuild -->|tente la sauvegarde| Save
  Save -->|met à jour| Cache["État mémoire"]
  Cache -.->|tentative durable selon configuration| Disk["État sur disque"]
```

Les flèches ordinaires vers le modèle indiquent une suggestion possible et son appel explicite. La reconstruction de vue par Reactive passe par la réduction mécanique et la mesure. La commande et la reconstruction d’état rejoignent la sauvegarde à leurs propres étapes. Materialize relit messages et état actif. L’archive structurée et le transcript fournissent des entrées différentes à la reconstruction. L’adaptation dans une session hôte reste conditionnelle.

<a id="ab-11"></a>
## AB-11 — Évaluation et distribution auxiliaire


<a id="ab-11-01"></a>
### AB-11.01 — Évaluation et artefacts auxiliaires ARTEX

<a id="ax-bench"></a>
#### AX-BENCH — Benchmarks et jeux de référence

**Origines** A `A-BENCH` · B `A-AUX`, `A-BENCH`.

Les auxiliaires de benchmark séparent jeux de référence, collecte et calcul. Le Compose épinglé compte 27 lignes. Il déclare `Dockerfile.bench` et `bench/.env` et mentionne `bench/.env.example` en commentaire. L’inventaire épinglé est dépourvu de ces trois chemins. La précision inclut les identifiants invalides dans son dénominateur malgré la description documentaire. Les deux valeurs de `precision_bounds_until_verified` sont identiques. La somme maximale des poids vaut cinq, tandis que `mean_gate_score_of_6` annonce six. Les sorties déclarées comportent références de données et de méthode, identités de modèles, états métiers, verdicts par entrée et taux. Le juge configurable a ses critères de validation et le rapprochement des références de capture et d’horodatage a une portée propre. Le résultat de revue de soumission et le registre de couverture métier correspondent à d’autres unités. Corrélation textuelle ou temporelle et causalité demandent des preuves séparées. Aucune mesure de capacité n’a été produite.

**Questions associées** [Q-19](#q-19), [Q-21](#q-21).

[ARTEX `scripts/benchmark/run_bench.py` L1–55][SRC-570] · [ARTEX `docker-compose.bench.yml` L1–27][SRC-571] · [ARTEX `scripts/benchmark/run_bench.py` L442–482][SRC-572] · [ARTEX `docker-compose.bench.yml` L11–24][SRC-573] · [ARTEX `docker-compose.bench.yml` L10–24][SRC-574] · [ARTEX `docker-compose.bench.yml` L4–24][SRC-575] · [ARTEX `scripts/benchmark/README.md` L18–46][SRC-576] · [ARTEX `scripts/benchmark/run_bench.py` L588–635][SRC-577]

<a id="ax-submission"></a>
#### AX-SUBMISSION — Évaluation auxiliaire des soumissions et limites du verdict

**Origines** A `A-BENCH` · B `A-SUBMISSION` · Parent [AX-BENCH](#ax-bench).

L’évaluateur auxiliaire lit rapport et règles, prépare la demande de revue et interprète la sortie comme verdict. Le parseur exige notamment un tableau non vide. La liste attendue et les types booléens ne sont pas vérifiés exhaustivement dans la branche lue et le prédicat d’échec dépend de la valeur interprétée. Ce contrat de revue est distinct de la mesure de benchmark. Éligibilité, qualité de jugement et reproductibilité restent ouvertes en Q-21.

**Questions associées** [Q-21](#q-21).

[ARTEX `scripts/submission_review/README.md` L1–65][SRC-578] · [ARTEX `scripts/submission_review/review.py` L71–155][SRC-579] · [ARTEX `scripts/submission_review/review.py` L71–81][SRC-580] · [ARTEX `scripts/submission_review/review.py` L71–99][SRC-581] · [ARTEX `scripts/submission_review/review.py` L125–151][SRC-582]

<a id="ax-experiment"></a>
#### AX-EXPERIMENT — Artefacts expérimentaux et ressources de sécurité

**Origines** A `A-EXPERIMENT` · B `A-EXPERIMENT`, `A-AUX`.

Le corpus contient documents, données et artefacts de démonstration ou de recherche. Le registre distingue ces ressources des workflows produit, du packaging, du catalogue de skills et des évaluateurs. Les preuves D1 établissent leur présence et leur rattachement. L’activation réelle et la provenance détaillée restent ouvertes. Les ressources sensibles sont décrites par leur fonction, à la portée des métadonnées et relations documentées.

**Questions associées** [Q-13](#q-13), [Q-19](#q-19).

**Portée de lecture** Fiche de famille à profondeur mixte. Les ressources et exemples restent à leur portée d’identification et les contrats locaux à la portée des références.

[ARTEX `scripts/poc`][SRC-583]


<a id="ab-11-02"></a>
### AB-11.02 — Exemples et distribution Norma

<a id="nx-cli"></a>
#### NX-CLI — Entrée CLI de démonstration

**Origines** A `N-CLI` · B `N-CLI`.

La CLI de démonstration résout configuration de modèle et options, construit une session et lit son entrée. Elle consomme les événements pour un tour ou un dialogue suivant le mode. Son rôle est celui d’un hôte simple du SDK. L’hôte ARTEX a son propre binaire, ses services et ses choix de configuration. L’exécution de la démo et la disponibilité des fournisseurs n’ont pas été qualifiées.

[Norma `cmd/agentcore/main.go` L1–196][SRC-584] · [Norma `cmd/agentcore/main.go` L29–41][SRC-585]

<a id="nx-examples"></a>
#### NX-EXAMPLES — Compositions hôtes illustratives

**Origines** A `N-EXAMPLES` · B `N-EXAMPLES`.

Quatre compositions génériques documentent des options distinctes. `coding-agent` illustre un hôte interactif, hooks et suivi de session. `custom-llm` illustre une adaptation de fournisseur. `planner-memory` combine transition de plan et mémoire persistante. `coordinator` illustre la composition de sous-sessions. A étaye une cinquième composition `examples/security-audit` avec instanciation de session et mode Plan. B a circonscrit la lecture fonctionnelle à quatre exemples génériques et classé la ressource restante. L’exemple supplémentaire est une composition illustrative sous options déclarées, avec portée statique. La restitution des ressources sensibles reste structurelle.

**Questions associées** [Q-13](#q-13), [Q-19](#q-19).

**Portée de lecture** Fiche de famille à profondeur mixte. Les ressources et exemples restent à leur portée d’identification et les contrats locaux à la portée des références.

[Norma `examples/coding-agent/main.go` L1–95][SRC-586] · [Norma `examples/coordinator/main.go` L1–88][SRC-587] · [Norma `examples/coding-agent/main.go` L78–103][SRC-588] · [Norma `examples/custom-llm/main.go` L39–65][SRC-589] · [Norma `examples/security-audit/main.go` L31–57][SRC-590] · [Norma `examples/coding-agent/main.go` L35–102][SRC-591] · [Norma `examples/custom-llm/main.go` L63–81][SRC-592] · [Norma `examples/planner-memory/main.go` L33–65][SRC-593]

<a id="nx-pack"></a>
#### NX-PACK — Métadonnées, documentation et licence

**Origines** A `N-SUPPORT` · B `N-PACK`.

Le module publie son chemin, ses dépendances et sa directive Go. Au commit épinglé, le README annonce Go 1.23+ et `go.mod` déclare Go 1.26.3. La documentation, la licence et les métadonnées de distribution restent distinctes des contrats SDK. Le contrat dépendance avec ARTEX est documenté en [AB-01.03](#ab-01-03). La compatibilité de construction, la provenance et la redistribution sont ouvertes.

**Questions associées** [Q-19](#q-19).

**Portée de lecture** Fiche de famille à profondeur mixte. Les ressources et exemples restent à leur portée d’identification et les contrats locaux à la portée des références.

[Norma `README.md` L1–55][SRC-594] · [Norma `go.mod` L1–35][SRC-595] · [Norma `README.md`][SRC-596] · [Norma `go.mod` L1–3][SRC-597] · [Norma `README.md` L1–10][SRC-598] · [Norma `go.mod` L1–11][SRC-599] · [Norma `README.md` L3–11][SRC-600] · [Norma `go.mod` L1–7][SRC-601]


<a id="ab-12"></a>
## AB-12 — Index et questions ouvertes


<a id="ab-12-01"></a>
### AB-12.01 — Index des responsabilités et des limites

Les IDs AB et les numéros de sections suivent le plan validé P4. Les origines restent indexées par auditeur et identifiant natif. L’[index des responsabilités](#index-responsabilites) donne accès à la fiche propriétaire. La taxonomie P4 comprend 139 unités consolidées issues des 209 fiches d’origine A/B. La mesure de production par tâche est rattachée à [AX-TASK-OUTCOME](#ax-task-outcome) et à ses preuves primaires. Les questions spécialisées nomment les travaux ouverts et leur portée.


<a id="questions-specialisees"></a>
## Questions spécialisées

Les 21 questions rassemblent les 46 points différés des deux investigations A/B et les approfondissements historiques réconciliés. Les destinations désignent les études où reprendre ces questions. Les constats et assertions restent auprès de leurs responsabilités.

<a id="q-01"></a>
### Q-01 — orchestration et lifecycle

Quelle est la couverture des déclencheurs, du bootstrap, des transitions terminales, des variantes métier et de la reprise des tâches ?

Contrats fonctionnels établis. Équité, courses, exhaustivité des transitions et reprise sous panne ouvertes.

**Reprise spécialisée** · AGENT_ARCHITECTURE, OBSERVABILITY_LIFECYCLE. Comparer claim, bail, settlement, reprise et drainage par unité de travail. Examiner les effets des écritures tardives et le repli du contrôle de suppression.

<a id="q-02"></a>
### Q-02 — horloges et budgets

Comment convergent échéance persistée, cache et handle lors de pause, reprise et extension, et comment l’usage influe-t-il sur la finalisation ?

Écart statique D-025 maintenu et périmètre du test limité à SQL/handle. Effets dynamiques et comptabilité exhaustive ouverts.

Voir [AX-DEADLINE](#ax-deadline) pour la preuve SQL, l’état du handle et la priorité du cache.

**Reprise spécialisée** · AGENT_ARCHITECTURE, OBSERVABILITY_LIFECYCLE. Distinguer échéance, restauration de l’usage, fenêtre de contexte et coût physique. Garder la portée de l’oracle SQL et handle.

<a id="q-03"></a>
### Q-03 — durabilité et cohérence distribuée

Quelles activités, écritures post-commit, projections et livraisons sont préservées à travers les pannes ?

Outbox, flux, historique, archivage et projections ont des propriétaires et garanties à vérifier séparément.

**Reprise spécialisée** · OBSERVABILITY_LIFECYCLE. Comparer le journal, l’outbox et le replay SSE après panne ou reconnexion. L’exclusion de flush concurrents et la cohérence de la vue restent ouvertes.

<a id="q-04"></a>
### Q-04 — stockage, sauvegarde et restauration

Quels champs et identités survivent aux archives, exports, sauvegardes et restaurations entre magasins ?

Interfaces établies. Atomicité, conservation, rétention, fidélité et reprise réelle ouvertes.

**Reprise spécialisée** · OBSERVABILITY_LIFECYCLE. Reprendre les exclusions snapshot/stub et les identités rétablies. Examiner séparément commit par magasin, compensation, compatibilité du paquet, conservation des clés et reprise après commit ambigu.

<a id="q-05"></a>
### Q-05 — qualité des preuves

Quelle intégrité peut être établie sur les liaisons, snapshots, verdicts et versions après changements concurrents ?

Empreinte, vérification, version et fraîcheur déjà séparées. Exactitude, causalité et rétention restent ouvertes.

**Reprise spécialisée** · DOUBLE_GRAPH, OBSERVABILITY_LIFECYCLE. Décrire la matrice preuve initiale, alternative, triage, Reporter et recontrôle. Qualifier versions, conservation et causalité exactement à la portée des observations.

<a id="q-06"></a>
### Q-06 — autorisation et frontières de confiance

Quelles frontières et décisions effectives s’appliquent aux outils, y compris différés, et quand la révocation prend-elle effet ?

Disponibilité, visibilité, garde, données non fiables et politique distinguées. Couverture effective par hôte ouverte.

**Reprise spécialisée** · EXECUTION_AND_TRUST, TOOLS. Vérifier la composition des contrôles par rôle, l’autorité sur l’entrée effective, la révocation et les appels imbriqués selon les hôtes.

<a id="q-07"></a>
### Q-07 — isolation OS et cycle système

Quels prérequis, variantes de plateforme, effets d’annulation et garanties de confinement s’appliquent au workspace, à l’intervention et aux processus ?

Variantes déclarées et interfaces statiques cartographiées. Qualification, contrôle des descendants et portée opérateur ouverts.

**Reprise spécialisée** · EXECUTION_AND_TRUST, AGENT_ARCHITECTURE. Qualifier le confinement, la terminaison des processus et le cycle d’arbitrage du navigateur partagé par plateforme et configuration.

<a id="q-08"></a>
### Q-08 — réseau et frontières de confiance

Quels chemins consomment chaque politique réseau, profil de cadence ou contrôle d’identité et selon quel déploiement ?

Contrats d’entrée, sortie, profil et option identifiés. Portée et efficacité en déploiement ouvertes.

**Reprise spécialisée** · EXECUTION_AND_TRUST, OBSERVABILITY_LIFECYCLE. Séparer profil de cadence, surcouche et transports réellement participants. Qualifier la portée des contrôles dans chaque déploiement.

<a id="q-09"></a>
### Q-09 — trafic et capture

Quels formats, contrôles et états activés sont fidèlement préservés entre navigateur, capture, import, stockage et vues ?

Versionnement corrigé pour les hooks, séparation des règles et du chargement. Fidélité, confidentialité, rétention et robustesse ouvertes.

**Reprise spécialisée** · OBSERVABILITY_LIFECYCLE, EXECUTION_AND_TRUST. Qualifier la fidélité entre capture, import, aperçu, index et preuve. Inclure les pertes et reprises FTS après erreur des branches différées, et la portée des variantes d’intégration.

<a id="q-10"></a>
### Q-10 — console et qualité d’usage

Quelle parité entre modes, exhaustivité des parcours, qualité de restitution et accessibilité des écrans et langues ?

Choix d’adaptateur et contrats ciblés décrits. Parité, rendu et qualité linguistique non qualifiés.

**Reprise spécialisée** · OBSERVABILITY_LIFECYCLE, BENCHMARKS. Relier l’oracle de fusion à son implémentation et réexaminer l’invalidation, les réponses concurrentes, le navigateur et la parité des variantes.

<a id="q-11"></a>
### Q-11 — canaux et cohérence distribuée

Comment se réconcilient les dossiers de messagerie, les décisions et les notifications après anomalie ou concurrence ?

La consommation du dossier, le verdict et les vues Web sont distingués. Réception, livraison, idempotence globale et récupération ouvertes.

**Reprise spécialisée** · OBSERVABILITY_LIFECYCLE, EXECUTION_AND_TRUST. Reprendre le savepoint, le fan-out et le bail de livraison, le curseur avant action et la clôture du dossier. Comparer les garanties de chaque autorité en cas de panne ou de concurrence.

<a id="q-12"></a>
### Q-12 — intégrations externes

Quelle disponibilité et fidélité des imports, transports distants et configurations externes ?

Frontières d’intégration établies à la portée des chemins lus. Validation distante et confidentialité ouvertes.

**Reprise spécialisée** · TOOLS, EXECUTION_AND_TRUST. Comparer les conditions de transport, contrats de données et confidentialité des adaptateurs et imports distants. La parité entre ingestion directe et HAR reste à qualifier.

<a id="q-13"></a>
### Q-13 — SDK et intégrations hôtes

Quelles primitives optionnelles sont activées, directement ou indirectement, par hôte et variante de session ?

Imports directs ARTEX et intégrations observées tracés. L’absence exhaustive ou l’activation réelle exigent des preuves propres.

**Reprise spécialisée** · NORMA_SDK, AGENT_ARCHITECTURE, KNOWLEDGE_AND_SKILLS. Distinguer activation effective et primitives disponibles, y compris ressources différées, options de session et choix d’assemblage.

<a id="q-14"></a>
### Q-14 — contexte, mémoire et reprise

Quelle continuité, fidélité et confidentialité entre transcript, projection, archive, pression de contexte et reconstruction ?

Responsabilités et oracles ciblés établis. Causalité sous panne et fidélité par format restent ouvertes.

**Reprise spécialisée** · NORMA_SDK, MEMORY_AND_LESSONS. Reprendre les marqueurs JSONL, la vue et l’héritage des archives. Tester les invariants de fidélité et de durabilité sous échec d’écriture et résultat partiel de compression.

<a id="q-15"></a>
### Q-15 — LLM, traces et compatibilité

Quels paramètres sont effectifs et quelles données, métriques et champs sont fidèles selon profil, format, routage et reprise ?

Résolution et variantes bornées cartographiées. Confidentialité, coût, exactitude et résilience à qualifier.

**Reprise spécialisée** · NORMA_SDK, OBSERVABILITY_LIFECYCLE. Comparer les projections par protocole, le seuil de rejeu selon le routeur, les reprises par appel logique et la comptabilité physique. Séparer télémétrie de taille, contenu et coûts.

<a id="q-16"></a>
### Q-16 — interactions et confidentialité

Quelles garanties entourent le passage de données référencées, les questions latérales et les interactions opérateur ?

Chargement, bornage et scénarios ciblés décrits. Étendue des données et décisions d’accès restent ouvertes.

**Reprise spécialisée** · AGENT_ARCHITECTURE, EXECUTION_AND_TRUST. Comparer le cycle d’intervention, la réponse latérale et les droits sur les données de contexte ou les réponses tardives.

<a id="q-17"></a>
### Q-17 — graphes, qualité et capitalisation

Comment les chemins de provenance, la capitalisation et la qualité des mesures influent-ils sur les vues et la couverture métier ?

Graphes, ledger, faits et connaissances séparés. Représentativité, actualité, sémantique métier et fidélité ouvertes.

**Reprise spécialisée** · DOUBLE_GRAPH, KNOWLEDGE_AND_SKILLS. Réconcilier populations du scope, ancres, provenance, ledger, complétude, digests et TaskOutcome. Les compteurs et déclarations n’attestent pas à eux seuls l’activité observée ou la validité d’un résultat.

<a id="q-18"></a>
### Q-18 — secrets et récupération

Quelles familles sont protégées de bout en bout et comment les clés, destinations et sauvegardes sont-elles maîtrisées ?

Initialisation, écritures partielles et masquage décrits pour les branches identifiées. Rotation, échecs et couverture restent ouverts.

**Reprise spécialisée** · EXECUTION_AND_TRUST, OBSERVABILITY_LIFECYCLE. Vérifier rétention et droits des captures, exports, archives et traces, rotation des clés et limites de projection des données sensibles.

<a id="q-19"></a>
### Q-19 — distribution et provenance

Quels artefacts sont réellement construits, publiés ou redistribuables et avec quelle provenance ?

Corrections Compose, GHCR et directive Go conservées. Disponibilité, droits, activation et ressources expérimentales non qualifiés.

**Reprise spécialisée** · BENCHMARKS, README. Vérifier parité de build, versions, provenance et droits de redistribution. Distinguer recettes, tests conditionnels et artefacts publiés.

<a id="q-20"></a>
### Q-20 — migrations et activation effective

Quels déploiements activent les chemins d’identité et quelles migrations ou maintenances modifient les garanties de persistance ?

Contrats observés établis. Qualification migration par migration et effets de déploiement ouverts.

**Reprise spécialisée** · OBSERVABILITY_LIFECYCLE, EXECUTION_AND_TRUST. Rapprocher migrations, catalogue effectif, réparations, maintenance, identités et préconditions de déploiement.

<a id="q-21"></a>
### Q-21 — validation et mesure

Quelles assertions et mesures représentent réellement les contrats, une fois clarifiés dénominateurs, bornes, poids et portée des oracles ?

Constats statiques de métrique et limites du verdict conservés. Représentativité, causalité et exécution hors étude documentaire.

Voir [AX-BENCH](#ax-bench) pour les trois écarts statiques et [AB-01.02](#ab-01-02) pour les dénominateurs de couverture.

**Reprise spécialisée** · BENCHMARKS. Comparer les populations et oracles des fixtures, notamment helper UI, grand graphe et TaskOutcome, en conservant les motifs de skip et le périmètre des verdicts.

<a id="index-responsabilites"></a>
## Index des responsabilités

| ID | Responsabilité | Section propriétaire |
|---|---|---|
| [AX-ACTIVITY](#ax-activity) | Journal d’activité, diffusion, outbox, projection et curseurs | [AB-03.04](#ab-03-04) |
| [AX-ADMISSION](#ax-admission) | Admission, disponibilité, décision de file et réconciliation | [AB-03.02](#ab-03-02) |
| [AX-AGENT](#ax-agent) | Composition des agents et sessions chez l’hôte | [AB-06.01](#ab-06-01) |
| [AX-AGENT-CONFIG](#ax-agent-config) | Administration, visibilité et version des textes de configuration | [AB-06.01](#ab-06-01) |
| [AX-API](#ax-api) | Serveur HTTP, composition des routes et interfaces | [AB-02.01](#ab-02-01) |
| [AX-APPROVAL](#ax-approval) | Décisions d’approbation et états de file et d’historique | [AB-07.01](#ab-07-01) |
| [AX-ARCHIVE](#ax-archive) | Paquet de tâche, restauration et façade distante | [AB-04.01](#ab-04-01) |
| [AX-ASSETS](#ax-assets) | Catalogue, identité et liaisons d’actifs | [AB-04.02](#ab-04-02) |
| [AX-AUTH](#ax-auth) | Session opérateur et contrôles HTTP | [AB-02.01](#ab-02-01) |
| [AX-AUTO](#ax-auto) | Rôle Auto de coordination entre tâches et liaisons de configuration | [AB-06.01](#ab-06-01) |
| [AX-BASE](#ax-base) | Amorçage et composition des services | [AB-02.01](#ab-02-01) |
| [AX-BENCH](#ax-bench) | Benchmarks et jeux de référence | [AB-11.01](#ab-11-01) |
| [AX-BOUNDARY](#ax-boundary) | Marquage des données externes et frontière de confiance | [AB-07.01](#ab-07-01) |
| [AX-BRIDGE](#ax-bridge) | Passerelle de messagerie, dossiers canal et liaison aux tâches | [AB-07.02](#ab-07-02) |
| [AX-BROWSER](#ax-browser) | Navigateur partagé et identité de profil | [AB-08.02](#ab-08-02) |
| [AX-BUDGET](#ax-budget) | Budget d’usage LLM cumulé par tâche | [AB-03.03](#ab-03-03) |
| [AX-CHAT](#ax-chat) | Conversations autonomes et paramètres hôtes | [AB-06.03](#ab-06-03) |
| [AX-CHAT-DATA](#ax-chat-data) | Résolution et bornage des données référencées dans le chat | [AB-06.03](#ab-06-03) |
| [AX-CHATROLE](#ax-chatrole) | Rôle ChatAgent des conversations | [AB-06.01](#ab-06-01) |
| [AX-CI](#ax-ci) | Automatisation CI et distribution | [AB-02.02](#ab-02-02) |
| [AX-COMMANDS](#ax-commands) | Historique de commandes, agrégats et sink | [AB-06.04](#ab-06-04) |
| [AX-COMPANY](#ax-company) | Organisation et périmètre organisationnel | [AB-04.02](#ab-04-02) |
| [AX-CONFIG](#ax-config) | Configuration locale et environnement | [AB-02.01](#ab-02-01) |
| [AX-CONSTRAINTS](#ax-constraints) | Contraintes déclaratives d’engagement et commutateurs | [AB-07.01](#ab-07-01) |
| [AX-CONTEXT](#ax-context) | Gestion hôte de la continuité et de l’historique | [AB-06.03](#ab-06-03) |
| [AX-CTX-DATA](#ax-ctx-data) | Encadrement des données et stockage externe des sorties | [AB-06.03](#ab-06-03) |
| [AX-CTX-WINDOW](#ax-ctx-window) | Assemblage de la fenêtre LLM et option NOA côté hôte | [AB-06.03](#ab-06-03) |
| [AX-DATA](#ax-data) | Persistance PostgreSQL et unités de travail | [AB-04.01](#ab-04-01) |
| [AX-DEADLINE](#ax-deadline) | Échéance d’exécution, cache et états de pause et reprise | [AB-03.03](#ab-03-03) |
| [AX-DEPLOY](#ax-deploy) | Variantes de build et déploiement | [AB-02.02](#ab-02-02) |
| [AX-EGRESS](#ax-egress) | Gouverneur de cadence et interface de profil | [AB-07.03](#ab-07-03) |
| [AX-EGRESS-SIDECAR](#ax-egress-sidecar) | Surcouche de déploiement egress | [AB-07.03](#ab-07-03) |
| [AX-ENGINE](#ax-engine) | Coordination d’exécution, handle et finalisation | [AB-03.03](#ab-03-03) |
| [AX-ENRICH](#ax-enrich) | Enrichissement asynchrone et attribution | [AB-04.02](#ab-04-02) |
| [AX-EVIDENCE](#ax-evidence) | Conservation des instantanés, liaisons et versions de preuve | [AB-05.02](#ab-05-02) |
| [AX-EXPERIMENT](#ax-experiment) | Artefacts expérimentaux et ressources de sécurité | [AB-11.01](#ab-11-01) |
| [AX-EXTENSION](#ax-extension) | Extension de capture et état d’envoi | [AB-08.02](#ab-08-02) |
| [AX-FACTS](#ax-facts) | Faits, provenance, confiance et hypothèses | [AB-04.03](#ab-04-03) |
| [AX-FIND](#ax-find) | Constats, identité et cycle métier | [AB-05.01](#ab-05-01) |
| [AX-FIND-FOLLOWUP](#ax-find-followup) | Suivi opérateur d’un constat via l’admission de la tâche d’origine | [AB-05.01](#ab-05-01) |
| [AX-FIND-VIEWS](#ax-find-views) | Vues filtrées, groupes, arbre et projections de constats | [AB-05.01](#ab-05-01) |
| [AX-FTS](#ax-fts) | File d’indexation textuelle, reprise et projection FTS | [AB-07.03](#ab-07-03) |
| [AX-GOALS](#ax-goals) | Décomposition des objectifs et contrat de repli | [AB-03.01](#ab-03-01) |
| [AX-GRAPH-ASSETS](#ax-graph-assets) | Projection de couverture des actifs d’une tâche | [AB-04.03](#ab-04-03) |
| [AX-GRAPH-DIGEST](#ax-graph-digest) | Digests et membres dans le graphe d’exploration | [AB-04.03](#ab-04-03) |
| [AX-GRAPH-EXP](#ax-graph-exp) | Graphe d’exploration et ses nœuds et arêtes | [AB-04.03](#ab-04-03) |
| [AX-HAR](#ax-har) | Import et export HAR, contrat de format et limites | [AB-07.03](#ab-07-03) |
| [AX-HARDEN](#ax-harden) | Ressources facultatives de durcissement | [AB-02.02](#ab-02-02) |
| [AX-INGEST](#ax-ingest) | Import typé et normalisation de résultats externes | [AB-04.02](#ab-04-02) |
| [AX-ISOLATION](#ax-isolation) | Privilèges de processus, environnement et prérequis OS | [AB-02.02](#ab-02-02) |
| [AX-KNOW](#ax-know) | Taxonomies et référentiel de connaissances | [AB-04.03](#ab-04-03) |
| [AX-LEDGER](#ax-ledger) | Coverage Ledger, historique et lacunes par surface et classe | [AB-04.03](#ab-04-03) |
| [AX-LESSONS](#ax-lessons) | Capitalisation et extraction de retours de tâche | [AB-04.03](#ab-04-03) |
| [AX-LLM](#ax-llm) | Résolution des profils et routage fournisseur côté hôte | [AB-06.03](#ab-06-03) |
| [AX-LLM-TRACE](#ax-llm-trace) | Télémétrie LLM, usage et traces de décision | [AB-06.04](#ab-06-04) |
| [AX-MAIN](#ax-main) | Rôle MainAgent lié à la tâche | [AB-06.01](#ab-06-01) |
| [AX-MANAGER](#ax-manager) | Référentiel de tâche et écriture des transitions persistantes | [AB-03.02](#ab-03-02) |
| [AX-MCP](#ax-mcp) | Connexions MCP externes, transport et découverte hôte | [AB-06.02](#ab-06-02) |
| [AX-MIGRATIONS](#ax-migrations) | Initialisation, évolution de schéma et réparations de données | [AB-04.01](#ab-04-01) |
| [AX-NET-INBOUND](#ax-net-inbound) | Transports entrants facultatifs et stockage brut | [AB-07.04](#ab-07-04) |
| [AX-NOTIFY](#ax-notify) | Notifications sortantes, canaux et livraison | [AB-07.02](#ab-07-02) |
| [AX-OBS](#ax-obs) | Journalisation serveur et métriques | [AB-06.04](#ab-06-04) |
| [AX-OPERATOR](#ax-operator) | Interventions humaines, demande et effet sur l’exécution | [AB-03.04](#ab-03-04) |
| [AX-OPS](#ax-ops) | Maintenance, sauvegarde et contrôles de stockage | [AB-02.03](#ab-02-03) |
| [AX-ORCH](#ax-orch) | Interface hôte d’opérations entre engagements | [AB-03.05](#ab-03-05) |
| [AX-PLANNER](#ax-planner) | Rôle Planner lié aux objectifs | [AB-06.01](#ab-06-01) |
| [AX-POLICY](#ax-policy) | Interception, décisions et garde hôte | [AB-07.01](#ab-07-01) |
| [AX-PROJECTION](#ax-projection) | Projection contextuelle du catalogue et repli | [AB-06.02](#ab-06-02) |
| [AX-REPORT](#ax-report) | Rapport, fraîcheur et export | [AB-05.02](#ab-05-02) |
| [AX-RETEST](#ax-retest) | Dossier de recontrôle et conversation associée | [AB-05.02](#ab-05-02) |
| [AX-REWRITE](#ax-rewrite) | Règles déclaratives persistées, validation et état d’activation | [AB-07.04](#ab-07-04) |
| [AX-SCHED](#ax-sched) | Déclencheurs, ordonnancement et curseur | [AB-03.02](#ab-03-02) |
| [AX-SCOPE](#ax-scope) | Périmètre et état des autorisations de cible | [AB-07.01](#ab-07-01) |
| [AX-SECRETS](#ax-secrets) | Secrets scellés et comptes, valeur enregistrée et représentation masquée | [AB-04.01](#ab-04-01) |
| [AX-SESSION](#ax-session) | Identités hôtes, transcript et reprise | [AB-06.01](#ab-06-01) |
| [AX-SIDE](#ax-side) | Questions latérales et préparation du contexte | [AB-06.03](#ab-06-03) |
| [AX-SKILLS](#ax-skills) | Catalogue hôte et ressources de skills | [AB-06.02](#ab-06-02) |
| [AX-STREAM](#ax-stream) | Capture de flux WebSocket et SSE | [AB-07.04](#ab-07-04) |
| [AX-SUBMISSION](#ax-submission) | Évaluation auxiliaire des soumissions et limites du verdict | [AB-11.01](#ab-11-01) |
| [AX-SUPPORT](#ax-support) | Documentation, métadonnées et ressources statiques | [AB-02.03](#ab-02-03) |
| [AX-SYNC](#ax-sync) | Synchronisation externe d’actifs ScopeSentry | [AB-04.02](#ab-04-02) |
| [AX-TASK](#ax-task) | Engagements, cycle et interfaces opérateur | [AB-03.01](#ab-03-01) |
| [AX-TASK-OUTCOME](#ax-task-outcome) | Mesure de production et de coût indicatif par tâche | [AB-03.04](#ab-03-04) |
| [AX-TASKDEF](#ax-taskdef) | Métadonnées, modèles et données soumises à la création | [AB-03.01](#ab-03-01) |
| [AX-TOOLS](#ax-tools) | Registres, assemblage et adaptation des outils hôtes | [AB-06.02](#ab-06-02) |
| [AX-TRAFFIC](#ax-traffic) | Enregistrement et consultation du trafic | [AB-07.03](#ab-07-03) |
| [AX-TRAFFIC-HOOK](#ax-traffic-hook) | Hooks de trafic, validation et historique versionné | [AB-07.04](#ab-07-04) |
| [AX-TRAFFIC-REPLAY](#ax-traffic-replay) | Interface de relecture et état de validation | [AB-07.04](#ab-07-04) |
| [AX-TRAFFIC-X](#ax-traffic-x) | Composition des traitements et transports facultatifs | [AB-07.04](#ab-07-04) |
| [AX-TRIAGE](#ax-triage) | Rapprochement consultatif de constats | [AB-05.01](#ab-05-01) |
| [AX-UI](#ax-ui) | Console Web et domaines métier | [AB-08.01](#ab-08-01) |
| [AX-UI-DESIGN](#ax-ui-design) | Composants de présentation et design | [AB-08.02](#ab-08-02) |
| [AX-UI-HELPER](#ax-ui-helper) | Transformations locales et présentation des données | [AB-08.01](#ab-08-01) |
| [AX-UI-LANG](#ax-ui-lang) | Internationalisation, dictionnaires et contrôle statique | [AB-08.02](#ab-08-02) |
| [AX-UI-MOCK](#ax-ui-mock) | Adaptateur simulé sélectionné au build et fixtures | [AB-08.01](#ab-08-01) |
| [AX-UI-NAV](#ax-ui-nav) | Navigation, client des appels et diffusion Web | [AB-08.01](#ab-08-01) |
| [AX-UI-PREF](#ax-ui-pref) | Préférences de présentation | [AB-08.02](#ab-08-02) |
| [AX-VALIDATE](#ax-validate) | Infrastructure de test et validateurs autonomes | [AB-02.03](#ab-02-03) |
| [AX-VERIFY](#ax-verify) | État d’évaluation et de vérification des preuves | [AB-05.02](#ab-05-02) |
| [AX-WORKER](#ax-worker) | Rôle Worker lié au travail délégué | [AB-06.01](#ab-06-01) |
| [AX-WORKSPACE](#ax-workspace) | Espace de travail et artefacts opérateur | [AB-03.05](#ab-03-05) |
| [NX-BOUND](#nx-bound) | Enveloppes de résultats non fiables | [AB-09.02](#ab-09-02) |
| [NX-CLI](#nx-cli) | Entrée CLI de démonstration | [AB-11.02](#ab-11-02) |
| [NX-COMPACT](#nx-compact) | Compaction générique native | [AB-10.01](#ab-10-01) |
| [NX-COORD](#nx-coord) | Service de coordination des sous-agents | [AB-09.03](#ab-09-03) |
| [NX-DELEG](#nx-deleg) | Composition de sous-agents | [AB-09.03](#ab-09-03) |
| [NX-EVENTS](#nx-events) | Suivi et diffusion des événements d’exécution | [AB-09.01](#ab-09-01) |
| [NX-EXAMPLES](#nx-examples) | Compositions hôtes illustratives | [AB-11.02](#ab-11-02) |
| [NX-FILES](#nx-files) | Outils de fichiers et recherche locale | [AB-09.03](#ab-09-03) |
| [NX-FRAMES](#nx-frames) | Lecture des flux et agrégation des messages | [AB-09.04](#ab-09-04) |
| [NX-GATE](#nx-gate) | Découverte différée et états de disponibilité | [AB-09.03](#ab-09-03) |
| [NX-HOOK](#nx-hook) | Hooks de cycle de vie et dispatch | [AB-09.02](#ab-09-02) |
| [NX-JOBS](#nx-jobs) | Cycle d’exécution des processus et tâches de fond | [AB-09.03](#ab-09-03) |
| [NX-LLM](#nx-llm) | Contrat fournisseur et modèle de messages | [AB-09.04](#ab-09-04) |
| [NX-LOOP](#nx-loop) | Boucle agentique, ordonnancement et finalisation | [AB-09.01](#ab-09-01) |
| [NX-MCP](#nx-mcp) | Primitives MCP SDK et RPC stdio | [AB-09.03](#ab-09-03) |
| [NX-MEM](#nx-mem) | Mémoire durable et recherche | [AB-09.03](#ab-09-03) |
| [NX-NOA](#nx-noa) | Pipeline NOA, contexte logique et interfaces | [AB-10.01](#ab-10-01) |
| [NX-NOA-ARC](#nx-noa-arc) | Archives de contexte et modèle de blocs | [AB-10.01](#ab-10-01) |
| [NX-NOA-BUDGET](#nx-noa-budget) | Pression de contexte, fenêtre et repli | [AB-10.02](#ab-10-02) |
| [NX-NOA-COMMAND](#nx-noa-command) | Commande de compression et application des mutations | [AB-10.01](#ab-10-01) |
| [NX-NOA-FIDELITY](#nx-noa-fidelity) | Cohérence locale des tours et représentation de la vue | [AB-10.02](#ab-10-02) |
| [NX-NOA-HOST](#nx-noa-host) | Adaptation NOA dans agentcore | [AB-10.02](#ab-10-02) |
| [NX-NOA-STATE](#nx-noa-state) | État, persistance et reconstruction | [AB-10.02](#ab-10-02) |
| [NX-NOA-VIEW](#nx-noa-view) | Projection et matérialisation de la vue | [AB-10.02](#ab-10-02) |
| [NX-OPTIONAL](#nx-optional) | Composition des outils facultatifs | [AB-09.03](#ab-09-03) |
| [NX-OUTPUT](#nx-output) | Capture, bornage et conservation des sorties | [AB-09.02](#ab-09-02) |
| [NX-PACK](#nx-pack) | Métadonnées, documentation et licence | [AB-11.02](#ab-11-02) |
| [NX-PERM](#nx-perm) | Politique et décision d’autorisation SDK | [AB-09.02](#ab-09-02) |
| [NX-PLAN](#nx-plan) | Mode plan et validation de transition | [AB-09.03](#ab-09-03) |
| [NX-PTY](#nx-pty) | Sessions terminal SDK, état et buffers propres | [AB-09.03](#ab-09-03) |
| [NX-RETRY](#nx-retry) | Reprises de transport et limitation par requête logique | [AB-09.04](#ab-09-04) |
| [NX-SCHEMA](#nx-schema) | Validation structurée des entrées au dispatch | [AB-09.02](#ab-09-02) |
| [NX-SESSION](#nx-session) | API de session SDK et composition d’options | [AB-09.01](#ab-09-01) |
| [NX-SKILL](#nx-skill) | Registre et chargement de skills | [AB-09.03](#ab-09-03) |
| [NX-TODO](#nx-todo) | État des actions à faire dans la session | [AB-09.03](#ab-09-03) |
| [NX-TOOLS](#nx-tools) | Contrat et registre des outils SDK | [AB-09.02](#ab-09-02) |
| [NX-TRANSCRIPT](#nx-transcript) | Transcripts, corrélation et reprise | [AB-09.01](#ab-09-01) |
| [NX-WEB](#nx-web) | Adaptateurs de lecture et recherche Web | [AB-09.03](#ab-09-03) |
| [NX-WIRE](#nx-wire) | Adaptation des protocoles LLM | [AB-09.04](#ab-09-04) |

<a id="references-primaires"></a>
## Références primaires

Les références primaires utilisent les commits ARTEX et Norma de l’étude. Les plages ancrent les lectures ciblées. Les liens Argos épinglés documentent la continuité historique et les orientations de l’architecture produit.

### Plages complémentaires des arbitrages

- [ARTEX `server/goals.go` L249–273][SRC-602]
- [ARTEX `server/engine.go` L375–391][SRC-603]
- [ARTEX `server/task_pause_deadline_test.go` L64–78][SRC-604]
- [ARTEX `web/src/lib/activity-merge.ts` L1–10][SRC-605]
- [ARTEX `server/server.go` L3308–3345][SRC-606]
- [ARTEX `db/migrations/0006_activity_outbox.sql` L1–15][SRC-607]
- [ARTEX `agent/triage.go` L141–167][SRC-608]
- [ARTEX `server/webui_assets.go` L138–175][SRC-609]
- [ARTEX `server/webui_assets.go` L33–86][SRC-610]
- [ARTEX `server/webui_assets.go` L139–176][SRC-611]
- [ARTEX `server/webui_assets_test.go` L23–96][SRC-612]
- [Norma `examples/coordinator/main.go` L51–79][SRC-613]
- [ARTEX `scripts/benchmark/run_bench.py` L597–637][SRC-614]
- [ARTEX `scripts/benchmark/README.md` L28–44][SRC-615]
- [ARTEX `docker-compose.ghcr.yml` L25–49][SRC-616]
- [ARTEX `server/chatbridge_approvals.go` L146–177][SRC-617]
- [ARTEX `web/src/components/approval-records.tsx` L825–878][SRC-618]
- [ARTEX `web/src/components/approval-records.tsx` L853–878][SRC-619]
- [ARTEX `intercept/trace.go` L125–167][SRC-620]
- [ARTEX `db/traffic_rewrite.go` L25–49][SRC-621]

[PIN-ARTEX]: <https://github.com/JN13012/ARTEX/commit/becc47a58fa8859274a9fcd5cd9e599173f5445b>
[PIN-NORMA]: <https://github.com/BaaRai/Norma/commit/6f8b270a424f028cd4657b6a91dd92277b13163b>
[PIN-ARTEX-MOD]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/go.mod>
[PIN-NORMA-TAG]: <https://api.github.com/repos/BaaRai/Norma/git/tags/3211ccc39b107c515c5e63757ccf71dad0b3d385>
[SRC-001]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/verify.sh#L91-L177>
[SRC-002]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/scripts/check-i18n.mjs#L12-L40>
[SRC-003]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/scripts/check-i18n.mjs#L44-L61>
[SRC-004]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/materialize.go#L34-L92>
[SRC-005]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L3276-L3345>
[SRC-006]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/cmd/artex/main.go#L106-L276>
[SRC-007]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L310-L419>
[SRC-008]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/cmd/artex/main.go#L227-L254>
[SRC-009]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L789-L800>
[SRC-010]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/ready.go#L25-L80>
[SRC-011]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/ready.go#L25-L79>
[SRC-012]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L1137-L1152>
[SRC-013]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/config/config.go#L20-L76>
[SRC-014]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/config/config.go#L47-L77>
[SRC-015]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/config/config_test.go#L21-L53>
[SRC-016]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/auth.go#L27-L95>
[SRC-017]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/auth_epoch_test.go#L16-L50>
[SRC-018]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/auth.ts#L13-L29>
[SRC-019]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/auth.go#L59-L67>
[SRC-020]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation.go#L40-L84>
[SRC-021]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation_unix.go#L64-L118>
[SRC-022]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation_unix.go#L64-L84>
[SRC-023]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation.go#L40-L87>
[SRC-024]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation_other.go#L1-L9>
[SRC-025]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/Dockerfile#L16-L48>
[SRC-026]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/egress-guard/Dockerfile#L4-L8>
[SRC-027]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/Dockerfile#L16-L35>
[SRC-028]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.yml#L1-L39>
[SRC-029]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.ghcr.yml#L1-L35>
[SRC-030]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.github/workflows/release.yml#L185-L196>
[SRC-031]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.github/workflows/release.yml#L33-L80>
[SRC-032]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.github/workflows/release.yml#L159-L203>
[SRC-033]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.github/workflows/ci.yml#L8-L49>
[SRC-034]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.github/workflows/release.yml#L1-L30>
[SRC-035]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.github/workflows/ci.yml#L87-L116>
[SRC-036]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.github/workflows/release.yml#L84-L125>
[SRC-037]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/hardening/README.md#L1-L60>
[SRC-038]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/hardening/apply-intercept-rules.sh#L1-L23>
[SRC-039]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.selinux.yml#L7-L12>
[SRC-040]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/hardening/README.md#L1-L18>
[SRC-041]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/hardening/intercept-rules.sql#L43-L52>
[SRC-042]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/backup.sh#L34-L82>
[SRC-043]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/hardening/apply-intercept-rules.sh#L4-L23>
[SRC-044]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/backup.sh#L1-L93>
[SRC-045]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/sql/README.md#L1-L45>
[SRC-046]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/backup.sh#L56-L74>
[SRC-047]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/backup.sh#L35-L91>
[SRC-048]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/sql/20261115-task-query-indexes.sql#L1-L23>
[SRC-049]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/verify.sh#L1-L90>
[SRC-050]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/testpg.go#L1-L33>
[SRC-051]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/verify.sh#L117-L148>
[SRC-052]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/testpg.go#L12-L33>
[SRC-053]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/.gitattributes#L1-L5>
[SRC-054]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/LICENSE#L1-L12>
[SRC-055]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/test-extract-changelog-section.sh#L35-L54>
[SRC-056]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/scripts/check-i18n.mjs#L40-L60>
[SRC-057]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/poc/php2shell/LICENSE#L1-L7>
[SRC-058]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_control.go#L72-L152>
[SRC-059]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_metadata.go#L20-L68>
[SRC-060]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_control.go#L92-L128>
[SRC-061]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L1130-L1144>
[SRC-062]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/tasks.go#L13-L109>
[SRC-063]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_assets.go#L24-L92>
[SRC-064]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L1827-L1893>
[SRC-065]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L1884-L1921>
[SRC-066]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/tasks/page.tsx#L3216-L3248>
[SRC-067]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/tasks/page.tsx#L3297-L3311>
[SRC-068]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L1880-L1915>
[SRC-069]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/goals.go#L29-L116>
[SRC-070]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/goals.go#L128-L267>
[SRC-071]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/tasks/detail/page.tsx#L265-L323>
[SRC-072]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/goals.go#L377-L440>
[SRC-073]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/orchestration.go#L39-L68>
[SRC-074]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/goals.go#L16-L47>
[SRC-075]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_admission_test.go#L301-L397>
[SRC-076]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/goals.go#L190-L217>
[SRC-077]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/goals.go#L249-L315>
[SRC-078]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L1388-L1439>
[SRC-079]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L115-L136>
[SRC-080]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager_lifecycle_test.go#L9-L110>
[SRC-081]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/scheduler.go#L1-L145>
[SRC-082]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/triggers.go#L14-L37>
[SRC-083]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/scheduler.go#L42-L54>
[SRC-084]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/broadcast.go#L18-L58>
[SRC-085]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/scheduler.go#L133-L186>
[SRC-086]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/scheduler.go#L270-L332>
[SRC-087]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L188-L226>
[SRC-088]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_timeout.go#L29-L74>
[SRC-089]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L188-L205>
[SRC-090]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_timeout.go#L132-L159>
[SRC-091]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/goals.go#L128-L175>
[SRC-092]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_budget.go#L1-L101>
[SRC-093]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/budget.go#L1-L35>
[SRC-094]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_budget.go#L16-L40>
[SRC-095]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/llm_usage.go#L45-L63>
[SRC-096]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_pause_deadline_test.go#L14-L78>
[SRC-097]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_timeout.go#L88-L131>
[SRC-098]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L375-L411>
[SRC-099]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_timeout.go#L88-L98>
[SRC-100]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_timeout.go#L191-L218>
[SRC-101]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L3529-L3652>
[SRC-102]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/activity_outbox.go#L37-L118>
[SRC-103]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/activity_outbox.go#L37-L59>
[SRC-104]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L721-L769>
[SRC-105]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/activity_outbox.go#L82-L116>
[SRC-106]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L3297-L3345>
[SRC-107]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/activity_page_test.go#L45-L124>
[SRC-108]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/ask_operator.go#L32-L92>
[SRC-109]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/ask_operator_test.go#L337-L353>
[SRC-110]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L721-L788>
[SRC-111]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrations/0019_chat_bridge_approvals.sql#L11-L30>
[SRC-112]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/intent_intervention.go#L38-L107>
[SRC-113]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/workspace.go#L30-L93>
[SRC-114]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/workspace/page.tsx#L58-L163>
[SRC-115]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/workspace.go#L117-L164>
[SRC-116]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/symlink_confinement_test.go#L169-L268>
[SRC-117]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sync_dir_unix.go#L1-L15>
[SRC-118]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sync_dir_other.go#L1-L7>
[SRC-119]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/orchestration.go#L43-L88>
[SRC-120]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/chat.go#L75-L140>
[SRC-121]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/chat.go#L259>
[SRC-122]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/assembly.go#L19-L62>
[SRC-123]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/db.go#L35-L107>
[SRC-124]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/schema.sql#L522-L543>
[SRC-125]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/db.go#L56-L108>
[SRC-126]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/schema.sql#L28-L41>
[SRC-127]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrate.go#L1-L25>
[SRC-128]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrate_test.go#L298-L372>
[SRC-129]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrate.go#L179-L189>
[SRC-130]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrate_test.go#L15-L37>
[SRC-131]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/fact_input_schema.go#L1-L55>
[SRC-132]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets.go#L80-L126>
[SRC-133]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets_test.go#L17-L54>
[SRC-134]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets.go#L154-L186>
[SRC-135]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets_test.go#L17-L52>
[SRC-136]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archives.go#L39-L133>
[SRC-137]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_remote.go#L99-L163>
[SRC-138]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archives.go#L253>
[SRC-139]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_remote.go#L77-L145>
[SRC-140]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/archive.go#L14-L70>
[SRC-141]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archives.go#L185-L238>
[SRC-142]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_remote.go#L18-L69>
[SRC-143]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/archive.go#L25-L55>
[SRC-144]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/assets.go#L19-L63>
[SRC-145]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/asset_dsl.go#L1-L85>
[SRC-146]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/assets.go#L87-L115>
[SRC-147]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/asset_dsl.go#L163-L200>
[SRC-148]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/stores/company/company-store.ts#L16-L22>
[SRC-149]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_scope.go#L116-L241>
[SRC-150]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/companies.go#L123-L172>
[SRC-151]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/scan_ingest_tool.go#L37-L136>
[SRC-152]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/scan_ingest.go#L171-L201>
[SRC-153]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/enrich/enrich.go#L46-L67>
[SRC-154]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sync_scopesentry.go#L258-L313>
[SRC-155]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/bbot_ingest.go#L70-L120>
[SRC-156]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/scan_ingest.go#L35-L74>
[SRC-157]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/fact_input.go#L16-L42>
[SRC-158]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/hypothesis.go#L13-L39>
[SRC-159]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/enrich/enrich.go#L67-L103>
[SRC-160]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/enrich_trigger_test.go#L29-L96>
[SRC-161]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/enrich/enrich.go#L133-L176>
[SRC-162]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/assets.go#L395-L422>
[SRC-163]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/assets.go#L545-L570>
[SRC-164]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/assets.go#L769-L799>
[SRC-165]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sync_scopesentry.go#L47-L62>
[SRC-166]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/sync/page.tsx#L113-L127>
[SRC-167]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_scope.go#L538-L575>
[SRC-168]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_ledger.go#L207-L259>
[SRC-169]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/digest.go#L122-L151>
[SRC-170]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_ledger.go#L151-L188>
[SRC-171]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/exploration.go#L391-L412>
[SRC-172]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/exploration_sources.go#L20-L111>
[SRC-173]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/exploration.go#L226-L252>
[SRC-174]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/schema.sql#L154-L289>
[SRC-175]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/digest.go#L17-L104>
[SRC-176]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/tools_digest.go#L22-L114>
[SRC-177]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/digest.go#L122-L174>
[SRC-178]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/compaction.go#L69-L104>
[SRC-179]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_ledger.go#L55-L188>
[SRC-180]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/coverage_ledger.go#L17-L91>
[SRC-181]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_graph_large_test.go#L87-L169>
[SRC-182]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/tasks/detail/_tabs/coverage-graph-tab.tsx#L493-L494>
[SRC-183]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/fact_input.go#L20-L42>
[SRC-184]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/fact_provenance_test.go#L338-L398>
[SRC-185]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/target_fingerprint.go#L285-L314>
[SRC-186]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/coverage_ledger.go#L61-L91>
[SRC-187]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_ledger_test.go#L100-L150>
[SRC-188]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/knowledge.go#L16-L52>
[SRC-189]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/knowledge_tool.go#L14-L49>
[SRC-190]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/knowledge.go#L16-L43>
[SRC-191]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/knowledge_tool.go#L25-L49>
[SRC-192]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/lessons.go#L143-L157>
[SRC-193]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/lessons.go#L25-L115>
[SRC-194]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/lessons.go#L25-L62>
[SRC-195]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/lessons.go>
[SRC-196]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/lessons_test.go#L273-L318>
[SRC-197]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/findings.go#L17-L140>
[SRC-198]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L378-L476>
[SRC-199]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/findings_groups.go#L30-L38>
[SRC-200]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/finding_traffic_export.go#L18-L28>
[SRC-201]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/components/traffic-evidence-viewer.tsx#L17-L63>
[SRC-202]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/findings_groups.go#L14-L89>
[SRC-203]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/findings_groups.go#L92-L190>
[SRC-204]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/triage.go#L141-L190>
[SRC-205]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/triage.go#L24-L121>
[SRC-206]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/triage.go#L1-L75>
[SRC-207]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/finding_fingerprint.go#L225-L245>
[SRC-208]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/triage.go#L24-L49>
[SRC-209]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/triage.go#L78-L121>
[SRC-210]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L326-L374>
[SRC-211]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store.go#L34-L116>
[SRC-212]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L125-L143>
[SRC-213]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store.go#L34-L50>
[SRC-214]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L252-L286>
[SRC-215]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L252-L288>
[SRC-216]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store.go#L34-L66>
[SRC-217]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store_test.go#L178-L229>
[SRC-218]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/finding_verification.go#L140-L196>
[SRC-219]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_verification.go#L30-L49>
[SRC-220]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_retests.go#L90-L141>
[SRC-221]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/finding_retests.go#L61-L192>
[SRC-222]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_retests.go#L90-L139>
[SRC-223]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_retests_test.go#L30-L114>
[SRC-224]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/report/report.go#L16-L136>
[SRC-225]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/report/findings.go#L41-L123>
[SRC-226]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/report/report.go#L67-L105>
[SRC-227]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/report/quality.go#L48-L55>
[SRC-228]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/report/quality.go#L48-L102>
[SRC-229]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/report/report.go#L67-L130>
[SRC-230]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/report/findings.go#L203-L243>
[SRC-231]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/planner.go#L125-L137>
[SRC-232]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/worker.go#L551-L654>
[SRC-233]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/assembly.go#L36-L62>
[SRC-234]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/planner.go#L168-L172>
[SRC-235]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/worker.go#L653-L663>
[SRC-236]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/planner.go#L560-L578>
[SRC-237]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_resolution.go#L48-L101>
[SRC-238]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/worker.go#L111-L113>
[SRC-239]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/mainagent.go#L116-L146>
[SRC-240]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/mainagent.go#L180-L203>
[SRC-241]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/chat.go#L91-L133>
[SRC-242]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/chat.go#L172-L195>
[SRC-243]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/session.go#L14-L19>
[SRC-244]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/chat.go#L251-L269>
[SRC-245]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/prompt.go#L21-L84>
[SRC-246]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolcatalog.go#L20-L80>
[SRC-247]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server_mgmt.go#L820-L841>
[SRC-248]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/config.go#L1093-L1131>
[SRC-249]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server_mgmt.go#L454-L489>
[SRC-250]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server_mgmt.go#L615-L657>
[SRC-251]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/tools.go#L12-L47>
[SRC-252]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolrag.go#L22-L197>
[SRC-253]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/assembly.go#L31-L72>
[SRC-254]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/customtool.go#L51-L78>
[SRC-255]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/customtool.go#L361-L411>
[SRC-256]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolrag.go#L22-L66>
[SRC-257]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolrag.go#L173-L197>
[SRC-258]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolrag.go#L46-L91>
[SRC-259]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/assembly.go#L62-L93>
[SRC-260]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/skill_usage.go#L42-L88>
[SRC-261]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/skill_usage.go#L17-L100>
[SRC-262]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/pathconfine.go#L225-L251>
[SRC-263]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/mcpdiscover.go#L18-L100>
[SRC-264]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/mcphttp/client.go#L171-L257>
[SRC-265]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/mcpdiscover.go#L24-L56>
[SRC-266]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/mcphttp/ssrf.go#L36-L77>
[SRC-267]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/mcphttp/ssrf.go#L13-L95>
[SRC-268]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chat_mentions.go#L1-L90>
[SRC-269]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/conversations.go#L55-L74>
[SRC-270]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chat_mentions.go#L97-L138>
[SRC-271]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/side_questions.go#L12-L23>
[SRC-272]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/capture.go#L18-L63>
[SRC-273]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/service.go#L14-L25>
[SRC-274]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/context.go#L132-L175>
[SRC-275]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/service.go#L22-L70>
[SRC-276]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/sidequestion_test.go#L162-L199>
[SRC-277]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/context_test.go#L159-L185>
[SRC-278]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/compaction.go#L50-L149>
[SRC-279]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/noa.go#L35-L68>
[SRC-280]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/compaction.go#L258-L285>
[SRC-281]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_context.go#L15-L110>
[SRC-282]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/noa.go#L35-L65>
[SRC-283]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/noa_budget.go#L30-L49>
[SRC-284]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/spill.go#L1-L100>
[SRC-285]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/data_envelope.go#L23-L80>
[SRC-286]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/spill.go#L86-L108>
[SRC-287]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/data_envelope.go#L39-L58>
[SRC-288]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_llm.go#L760-L789>
[SRC-289]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/llmpool.go#L247-L347>
[SRC-290]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/llmpool.go#L25-L41>
[SRC-291]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/context_telemetry.go#L68-L113>
[SRC-292]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/bedrock_gateway.go#L105-L132>
[SRC-293]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/llmretry.go#L21-L49>
[SRC-294]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/llmretry.go#L21-L64>
[SRC-295]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/logsink.go#L35-L124>
[SRC-296]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/logs.go#L9-L84>
[SRC-297]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/logsink.go#L51-L57>
[SRC-298]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/commands.go#L11-L127>
[SRC-299]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/commands.go#L12-L55>
[SRC-300]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/commands.go#L12-L23>
[SRC-301]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/commands.go#L12-L45>
[SRC-302]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/commands.go#L83-L119>
[SRC-303]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/logsink.go#L128-L169>
[SRC-304]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/llm_usage.go#L42-L60>
[SRC-305]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/llmrec.go#L72-L76>
[SRC-306]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/trace.go#L49-L84>
[SRC-307]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/trace.go#L125-L160>
[SRC-308]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chatbridge_approvals.go#L75-L115>
[SRC-309]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/intercept.go#L284-L413>
[SRC-310]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chatbridge_approvals.go#L49-L72>
[SRC-311]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/chat_bridge_approvals.go#L1-L95>
[SRC-312]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/chat_bridge_approvals.go#L89-L125>
[SRC-313]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chatbridge_approvals.go#L145-L177>
[SRC-314]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/intercept.go#L394-L427>
[SRC-315]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/intercept.go#L12-L85>
[SRC-316]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/target_gate.go#L35-L76>
[SRC-317]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/untrusted_boundary.go#L1-L24>
[SRC-318]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/untrusted_boundary_test.go#L9-L64>
[SRC-319]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/data_envelope_test.go#L84-L97>
[SRC-320]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/target_gate.go#L92-L298>
[SRC-321]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/target_request.go#L107-L229>
[SRC-322]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/target_pins.go#L15-L24>
[SRC-323]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/target_gate.go#L50-L76>
[SRC-324]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/target_pins.go#L124-L158>
[SRC-325]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/constraints.go#L11-L85>
[SRC-326]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/constraints_api.go#L12-L31>
[SRC-327]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/constraints_api.go>
[SRC-328]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_templates.go#L97-L139>
[SRC-329]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/constraints.go#L1-L80>
[SRC-330]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/constraints_api.go#L10-L73>
[SRC-331]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/constraints.go#L11-L58>
[SRC-332]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/notification.go#L247-L268>
[SRC-333]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/notification_delivery.go#L233-L266>
[SRC-334]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/notifier.go#L311-L316>
[SRC-335]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/system/notify/page.tsx#L208-L251>
[SRC-336]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/notify/mask.go#L9-L55>
[SRC-337]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L448-L468>
[SRC-338]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/chatbridge/bridge.go#L77-L113>
[SRC-339]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/chatbridge/router.go#L122-L186>
[SRC-340]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chatbridge.go#L156-L193>
[SRC-341]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/extension/background.js#L18-L36>
[SRC-342]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chatbridge.go#L279-L314>
[SRC-343]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/noise.go#L13-L32>
[SRC-344]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/egress/egress.go#L37-L132>
[SRC-345]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.egress.yml#L6-L21>
[SRC-346]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/noise.go#L10-L32>
[SRC-347]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/noise.go#L11-L32>
[SRC-348]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.egress.yml#L1-L42>
[SRC-349]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/egress-guard/entrypoint.sh#L41-L204>
[SRC-350]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/traffic.go#L302-L444>
[SRC-351]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/external.go#L12-L120>
[SRC-352]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/traffic.go#L780-L795>
[SRC-353]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/archive.go#L55>
[SRC-354]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/fts_queue.go#L22-L168>
[SRC-355]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/fts_queue_test.go#L11-L74>
[SRC-356]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/fts_queue.go#L51-L77>
[SRC-357]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/fts_queue.go#L1-L115>
[SRC-358]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/external.go#L78-L130>
[SRC-359]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/fts_queue.go#L32-L82>
[SRC-360]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/traffic_har.go#L33-L94>
[SRC-361]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/har.go#L201-L263>
[SRC-362]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/har.go#L201-L241>
[SRC-363]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/traffic_har.go#L33-L76>
[SRC-364]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/traffic_har.go#L1-L85>
[SRC-365]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/rewrite/engine.go#L85-L172>
[SRC-366]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/rewrite_flow.go#L454-L536>
[SRC-367]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/raw_tcp.go#L122-L182>
[SRC-368]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/stream.go#L79-L127>
[SRC-369]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/traffic_rewrite.go#L153-L176>
[SRC-370]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/rewrite/engine.go#L85-L118>
[SRC-371]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/traffic_rewrite.go#L213-L270>
[SRC-372]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/traffic_rewrite.go#L315-L335>
[SRC-373]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrations/0005_traffic_rewrite_rules.sql#L11-L23>
[SRC-374]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrations/0011_traffic_tamper_hooks.sql#L10-L40>
[SRC-375]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/hookvm/validate.go#L55-L138>
[SRC-376]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/hookvm/eval.go#L22-L41>
[SRC-377]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/traffic_hooks.go#L135-L173>
[SRC-378]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/rewrite_hooks.go#L120-L187>
[SRC-379]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/replay.go#L103-L142>
[SRC-380]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/replay.go#L179-L204>
[SRC-381]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/replay.ts#L28-L33>
[SRC-382]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/stream.go#L79-L165>
[SRC-383]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/stream_direction_test.go#L94-L142>
[SRC-384]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/traffic-stream.ts#L25-L50>
[SRC-385]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/socks5.go#L148-L186>
[SRC-386]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/socks5_udp.go#L131-L209>
[SRC-387]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/socks5.go#L248-L291>
[SRC-388]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/transparent.go#L203-L250>
[SRC-389]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/layout.tsx#L25-L85>
[SRC-390]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/api.ts#L133-L183>
[SRC-391]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/layout.tsx#L20-L48>
[SRC-392]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/layout.tsx#L31-L82>
[SRC-393]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/mock/enabled.ts#L1-L3>
[SRC-394]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/api.ts#L150-L161>
[SRC-395]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/mock/handler.ts#L1003-L1017>
[SRC-396]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/next.config.mjs#L21-L39>
[SRC-397]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/navigation/sidebar/sidebar-items.ts#L68-L104>
[SRC-398]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/sse.ts#L5-L73>
[SRC-399]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/navigation.ts#L4-L20>
[SRC-400]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/navigation.test.mjs#L40-L101>
[SRC-401]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/findings/detail/page.tsx#L97>
[SRC-402]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/findings/page.tsx#L334-L532>
[SRC-403]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/components/finding-traffic-panel.tsx#L223-L234>
[SRC-404]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/tasks/detail/_tabs/sessions-tab.tsx#L1910-L1917>
[SRC-405]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/mock/enabled.ts#L3>
[SRC-406]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/mock/handler.ts#L36-L58>
[SRC-407]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/mock/handler.ts#L1003-L1011>
[SRC-408]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/components/ui/button.tsx#L1-L67>
[SRC-409]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/globals.css#L1-L143>
[SRC-410]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/layout.tsx#L37>
[SRC-411]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/globals.css#L1-L9>
[SRC-412]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/scripts/check-i18n.mjs#L7-L61>
[SRC-413]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/i18n/index.ts#L13-L95>
[SRC-414]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/i18n/index.ts#L13-L30>
[SRC-415]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/stores/preferences/preferences-store.ts#L8-L49>
[SRC-416]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/stores/preferences/preferences-provider.tsx#L23-L120>
[SRC-417]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/stores/preferences/preferences-store.ts#L29-L30>
[SRC-418]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/stores/preferences/preferences-provider.tsx#L46-L119>
[SRC-419]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sharedbrowser_api.go#L23-L187>
[SRC-420]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sharedbrowser.go#L342-L453>
[SRC-421]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sharedbrowser_api.go#L23-L79>
[SRC-422]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sharedbrowser.go#L132-L208>
[SRC-423]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/extension/manifest.json#L1-L10>
[SRC-424]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/extension/background.js#L10-L84>
[SRC-425]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/extension/manifest.json#L2-L9>
[SRC-426]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/extension/background.js#L140-L150>
[SRC-427]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L268-L421>
[SRC-428]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/event.go#L12-L73>
[SRC-429]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L284-L309>
[SRC-430]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore_resume_test.go#L11-L66>
[SRC-431]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/transcript/transcript.go#L37-L190>
[SRC-432]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/transcript/transcript_test.go#L88-L118>
[SRC-433]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/transcript/transcript.go#L57-L104>
[SRC-434]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/transcript/transcript_test.go#L11-L81>
[SRC-435]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L378-L594>
[SRC-436]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L210-L278>
[SRC-437]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/streaming.go#L116-L130>
[SRC-438]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L606-L695>
[SRC-439]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/streaming.go#L53-L144>
[SRC-440]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/settlement_test.go#L17-L74>
[SRC-441]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/timeout_settle_test.go#L38-L105>
[SRC-442]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/streaming.go#L53-L108>
[SRC-443]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/scheduling_test.go#L65-L87>
[SRC-444]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/hook/hook.go#L15-L152>
[SRC-445]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/hook/hook_test.go#L8-L54>
[SRC-446]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/hook/hook.go#L68-L107>
[SRC-447]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go#L78-L117>
[SRC-448]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/permission/permission.go#L46-L135>
[SRC-449]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/permission/permission_test.go#L13-L58>
[SRC-450]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/permission/permission.go#L39-L46>
[SRC-451]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/permission/permission_test.go#L13-L50>
[SRC-452]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/untrusted.go#L15-L92>
[SRC-453]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go#L132-L151>
[SRC-454]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/untrusted.go#L61-L88>
[SRC-455]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go#L132-L147>
[SRC-456]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/capture_test.go#L14-L68>
[SRC-457]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/helpers.go#L48-L61>
[SRC-458]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/helpers.go#L48-L113>
[SRC-459]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/materialize_test.go#L50-L109>
[SRC-460]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go#L28-L131>
[SRC-461]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/registry.go#L1-L67>
[SRC-462]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/registry.go#L12-L62>
[SRC-463]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/tool.go#L22-L77>
[SRC-464]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/schema.go#L13-L110>
[SRC-465]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L284-L318>
[SRC-466]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/schema.go#L13-L24>
[SRC-467]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go#L28-L59>
[SRC-468]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/schema.go#L13-L54>
[SRC-469]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/deferred.go#L32-L71>
[SRC-470]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/files.go#L37-L92>
[SRC-471]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/ripgrep.go#L37-L71>
[SRC-472]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/files.go#L37-L54>
[SRC-473]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/search.go#L18-L58>
[SRC-474]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/bash.go#L74-L150>
[SRC-475]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/task.go#L227-L244>
[SRC-476]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/tasklist.go#L23-L34>
[SRC-477]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/task.go#L552-L561>
[SRC-478]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/shell_session.go#L39-L71>
[SRC-479]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L320-L350>
[SRC-480]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L371-L380>
[SRC-481]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/websearch.go#L113-L166>
[SRC-482]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/shell_tools.go#L19-L67>
[SRC-483]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/webfetch.go#L208-L283>
[SRC-484]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/websearch.go#L113-L167>
[SRC-485]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/todo.go#L36-L53>
[SRC-486]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/deferred.go#L38-L71>
[SRC-487]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/deferred.go#L32-L77>
[SRC-488]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/todo.go#L14-L109>
[SRC-489]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/todo_reminder_test.go#L49-L97>
[SRC-490]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/webfetch.go#L97-L137>
[SRC-491]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/webfetch_options_test.go#L53-L69>
[SRC-492]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/task.go#L627-L639>
[SRC-493]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/mcp/mcp.go#L179-L257>
[SRC-494]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/mcp/stdio.go#L16-L71>
[SRC-495]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/mcp/mcp.go#L21-L34>
[SRC-496]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/mcp/stdio.go#L16-L33>
[SRC-497]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/memory.go#L19-L191>
[SRC-498]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/relevant.go#L20-L129>
[SRC-499]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/memory.go#L44-L87>
[SRC-500]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/relevant.go#L52-L68>
[SRC-501]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/plan/plan.go#L21-L144>
[SRC-502]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/planner-memory/main.go#L35-L52>
[SRC-503]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/plan/plan.go#L21-L77>
[SRC-504]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/planner-memory/main.go#L35-L54>
[SRC-505]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/skill/skill.go#L100-L164>
[SRC-506]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L1-L125>
[SRC-507]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/skill/skill.go#L57-L100>
[SRC-508]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/skill/skill_test.go#L14-L45>
[SRC-509]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/subagent/subagent.go#L21-L188>
[SRC-510]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/subagent/subagent_test.go#L39-L80>
[SRC-511]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/subagent/subagent.go#L109-L130>
[SRC-512]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/coordinator/coordinator.go#L119-L138>
[SRC-513]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/coordinator/coordinator.go#L33-L140>
[SRC-514]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/coordinator/main.go#L21-L41>
[SRC-515]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/coordinator/main.go#L57-L61>
[SRC-516]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/provider.go#L16-L132>
[SRC-517]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/types.go#L154-L215>
[SRC-518]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/provider.go#L180-L198>
[SRC-519]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/types.go#L154-L214>
[SRC-520]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/anthropic.go#L50-L88>
[SRC-521]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai.go#L248-L309>
[SRC-522]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/anthropic.go#L50-L108>
[SRC-523]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai.go#L248-L280>
[SRC-524]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/retry.go#L21-L78>
[SRC-525]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/retry.go#L21-L44>
[SRC-526]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/retry_config_test.go#L14-L58>
[SRC-527]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/retry.go#L21-L59>
[SRC-528]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/sse.go#L13-L50>
[SRC-529]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/accumulate.go#L12-L62>
[SRC-530]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/ratelimit.go#L97-L132>
[SRC-531]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/sse.go#L23-L51>
[SRC-532]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/accumulate.go#L31-L89>
[SRC-533]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/compaction/compaction.go#L36-L90>
[SRC-534]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/compaction/summarizer.go#L30-L108>
[SRC-535]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/compaction/compaction.go#L173-L200>
[SRC-536]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/compaction/summarizer.go#L30-L82>
[SRC-537]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/pipeline.go#L5-L67>
[SRC-538]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/processturn.go#L29-L136>
[SRC-539]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/processturn.go#L57-L68>
[SRC-540]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/pipeline.go#L34-L59>
[SRC-541]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/archive.go#L13-L99>
[SRC-542]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/archive.go#L60-L105>
[SRC-543]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/compress.go#L175-L217>
[SRC-544]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/compress.go#L11-L160>
[SRC-545]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/tool_compress.go#L16-L27>
[SRC-546]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/tool_compress.go#L50-L91>
[SRC-547]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/tool_compress.go#L1-L75>
[SRC-548]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L1-L100>
[SRC-549]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/compress.go#L1-L95>
[SRC-550]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/turnintegrity.go#L33-L90>
[SRC-551]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/compress_test.go#L109-L134>
[SRC-552]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/processturn_test.go#L9-L77>
[SRC-553]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/noa.go#L31-L71>
[SRC-554]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L102-L148>
[SRC-555]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/noa.go#L31-L43>
[SRC-556]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/compactor.go#L25-L35>
[SRC-557]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/project.go#L13-L100>
[SRC-558]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/project.go#L45-L80>
[SRC-559]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L102-L142>
[SRC-560]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/state_store.go#L76-L115>
[SRC-561]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/state_store.go#L17-L63>
[SRC-562]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/materialize.go#L34-L52>
[SRC-563]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/project.go#L13-L84>
[SRC-564]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/prune.go#L66-L98>
[SRC-565]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/turnintegrity.go#L33-L115>
[SRC-566]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/archive.go#L60-L124>
[SRC-567]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/overflow.go#L23-L55>
[SRC-568]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/compactor.go#L42-L80>
[SRC-569]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/overflow.go#L15-L69>
[SRC-570]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/benchmark/run_bench.py#L1-L55>
[SRC-571]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.bench.yml#L1-L27>
[SRC-572]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/benchmark/run_bench.py#L442-L482>
[SRC-573]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.bench.yml#L11-L24>
[SRC-574]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.bench.yml#L10-L24>
[SRC-575]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.bench.yml#L4-L24>
[SRC-576]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/benchmark/README.md#L18-L46>
[SRC-577]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/benchmark/run_bench.py#L588-L635>
[SRC-578]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/submission_review/README.md#L1-L65>
[SRC-579]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/submission_review/review.py#L71-L155>
[SRC-580]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/submission_review/review.py#L71-L81>
[SRC-581]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/submission_review/review.py#L71-L99>
[SRC-582]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/submission_review/review.py#L125-L151>
[SRC-583]: <https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/poc>
[SRC-584]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/cmd/agentcore/main.go#L1-L196>
[SRC-585]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/cmd/agentcore/main.go#L29-L41>
[SRC-586]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/coding-agent/main.go#L1-L95>
[SRC-587]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/coordinator/main.go#L1-L88>
[SRC-588]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/coding-agent/main.go#L78-L103>
[SRC-589]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/custom-llm/main.go#L39-L65>
[SRC-590]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/security-audit/main.go#L31-L57>
[SRC-591]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/coding-agent/main.go#L35-L102>
[SRC-592]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/custom-llm/main.go#L63-L81>
[SRC-593]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/planner-memory/main.go#L33-L65>
[SRC-594]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/README.md#L1-L55>
[SRC-595]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/go.mod#L1-L35>
[SRC-596]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/README.md>
[SRC-597]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/go.mod#L1-L3>
[SRC-598]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/README.md#L1-L10>
[SRC-599]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/go.mod#L1-L11>
[SRC-600]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/README.md#L3-L11>
[SRC-601]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/go.mod#L1-L7>
[SRC-602]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/goals.go#L249-L273>
[SRC-603]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L375-L391>
[SRC-604]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_pause_deadline_test.go#L64-L78>
[SRC-605]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/activity-merge.ts#L1-L10>
[SRC-606]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L3308-L3345>
[SRC-607]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrations/0006_activity_outbox.sql#L1-L15>
[SRC-608]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/triage.go#L141-L167>
[SRC-609]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/webui_assets.go#L138-L175>
[SRC-610]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/webui_assets.go#L33-L86>
[SRC-611]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/webui_assets.go#L139-L176>
[SRC-612]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/webui_assets_test.go#L23-L96>
[SRC-613]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/examples/coordinator/main.go#L51-L79>
[SRC-614]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/benchmark/run_bench.py#L597-L637>
[SRC-615]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/scripts/benchmark/README.md#L28-L44>
[SRC-616]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docker-compose.ghcr.yml#L25-L49>
[SRC-617]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chatbridge_approvals.go#L146-L177>
[SRC-618]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/components/approval-records.tsx#L825-L878>
[SRC-619]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/components/approval-records.tsx#L853-L878>
[SRC-620]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/trace.go#L125-L167>
[SRC-621]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/traffic_rewrite.go#L25-L49>
[SRC-622]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/scheduler.go#L116-L179>
[SRC-623]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/scheduler.go#L182-L330>
[SRC-624]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/conversations.go#L643-L732>
[SRC-625]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_timeout.go#L88-L152>
[SRC-626]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_timeout.go#L335-L345>
[SRC-627]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L721-L771>
[SRC-628]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets.go#L251-L317>
[SRC-629]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets.go#L319-L374>
[SRC-630]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/bbot_ingest.go#L70-L93>
[SRC-631]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/findings_groups.go#L115-L190>
[SRC-632]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/findings.go#L481-L572>
[SRC-633]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L15-L43>
[SRC-634]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L252-L287>
[SRC-635]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_verification.go#L11-L38>
[SRC-636]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/report/quality.go#L48-L75>
[SRC-637]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolrag.go#L22-L75>
[SRC-638]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolrag.go#L158-L197>
[SRC-639]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/assembly.go#L65-L95>
[SRC-640]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/trace.go#L49-L111>
[SRC-641]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/intercept/trace.go#L125-L190>
[SRC-642]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chatbridge_approvals.go#L140-L177>
[SRC-643]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/traffic_har.go#L29-L96>
[SRC-644]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/har.go#L264-L301>
[SRC-645]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/har.go#L395-L433>
[SRC-646]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/har.go#L611-L665>
[SRC-647]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/har.go#L675-L737>
[SRC-648]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/webui_assets.go#L30-L93>
[SRC-649]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/webui_assets.go#L138-L176>
[SRC-650]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/streaming.go#L53-L115>
[SRC-651]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/permission/permission.go#L46-L150>
[SRC-652]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go#L28-L90>
[SRC-653]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/deferred.go#L102-L272>
[SRC-654]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/assembly.go#L13-L35>
[SRC-655]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go#L97-L124>
[SRC-656]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go#L113-L151>
[SRC-657]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L310-L335>
[SRC-658]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/websearch.go#L32-L81>
[SRC-659]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L283-L305>
[SRC-660]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/compactor.go#L19-L35>
[SRC-661]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/tool_compress.go#L12-L49>
[SRC-662]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/tool_compress.go#L50-L92>
[SRC-663]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L381-L413>
[SRC-664]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L16-L42>
[SRC-665]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L102-L147>
[SRC-666]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L185-L236>
[SRC-667]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/compactor.go#L19-L83>
[SRC-668]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/materialize.go#L54-L92>
[SRC-669]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/overflow.go#L15-L55>
[SRC-670]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/compactor.go#L50-L81>
[SRC-671]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L283-L351>
[SRC-672]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L191-L214>
[SRC-673]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go#L704-L724>

[P52-001]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L1187-L1240>
[P52-002]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/intent_admission.go>
[P52-003]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/claim_heartbeat_test.go>
[P52-004]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server_mgmt.go#L210-L234>
[P52-005]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_delete_barrier_test.go#L349-L365>
[P52-006]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/tools.go#L1549-L1719>
[P52-007]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/notification.go#L585-L625>
[P52-008]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/exploration.go#L329-L359>
[P52-009]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/notification.go#L558-L690>
[P52-010]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_archives.go#L599-L635>
[P52-011]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_archives_restore.go#L60-L138>
[P52-012]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/schema.sql#L1220-L1237>
[P52-013]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archives.go#L362-L425>
[P52-014]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L479-L500>
[P52-015]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/guard/guard.go#L40-L101>
[P52-016]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go>
[P52-017]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chatbridge.go#L246-L315>
[P52-018]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/chatbridge.go#L375-L391>
[P52-019]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/chat_bridges.go>
[P52-020]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/llmrec.go>
[P52-021]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/context_telemetry.go#L13-L31>
[P52-022]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrations/0009_llm_context.sql#L1-L29>
[P52-023]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/capture.go>
[P52-024]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go>
[P52-025]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/llmretry.go>
[P52-026]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_llm.go#L138-L255>
[P52-027]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/llmretry.go>
[P52-028]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmpool/pool.go>
[P52-029]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmpool/health.go>
[P52-030]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/sharedbrowser.go#L1065-L1151>
[P52-031]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/skill_zip.go>
[P52-032]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server_mgmt.go#L1572-L1745>
[P52-033]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/skill/skill.go>
[P52-034]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/activity-merge.test.mjs#L14-L54>
[P52-035]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/tasks/detail/_tabs/sessions-tab.tsx#L149-L168>
[P52-036]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/activity_outbox.go#L55-L118>
[P52-037]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/activity_outbox_test.go#L20-L99>
[P52-038]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/broadcast.go>
[P52-039]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/traffic_ingest.go#L22-L62>
[P52-040]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/external.go#L28-L76>
[P52-041]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_ledger.go#L149-L258>
[P52-042]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/coverage_ledger.go#L39-L70>
[P52-043]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/discovery_gate.go#L243-L266>
[P52-044]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrate.go>
[P52-045]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrations/0017_legacy_fact_capture_provenance.sql#L1-L34>
[P52-046]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/assets.go>
[P52-047]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_assets.go>
[P52-048]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/schema.sql>
[P52-049]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_scope.go#L514-L763>
[P52-050]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_assets_context.go>
[P52-051]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_ledger.go#L205-L258>
[P52-052]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/digest.go#L15-L174>
[P52-053]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/compaction.go#L34-L104>
[P52-054]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_budget.go>
[P52-055]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/budget.go>
[P52-056]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store.go>
[P52-057]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/finding_traffic.go>
[P52-058]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/finding_traffic_export.go>
[P52-059]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/secrets.go>
[P52-060]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/evidence_secrets_test.go>
[P52-061]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/notification.go>
[P52-062]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/notification_delivery.go#L233-L267>
[P52-063]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/notification_delivery.go#L304-L383>
[P52-064]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/notifier.go>
[P52-065]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/types.go>
[P52-066]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/anthropic.go>
[P52-067]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai.go>
[P52-068]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai_responses.go>
[P52-069]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/coordinator/coordinator.go>
[P52-070]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/subagent/subagent.go>
[P52-071]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/memory.go>
[P52-072]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L311-L335>
[P52-073]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/transcript/transcript.go#L129-L145>
[P52-074]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L268-L452>
[P52-075]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/rebuild.go#L45-L94>
[P52-076]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L381-L412>
[P52-077]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/archive.go#L76-L99>
[P52-078]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/inherit.go#L13-L84>
[P52-079]: <https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/state_store_test.go#L123-L169>
[P52-080]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/egress-guard/Dockerfile#L1-L8>
[P52-081]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/egress-guard/entrypoint.sh#L182-L204>
[P52-082]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/config/config.go#L91-L139>
[P52-083]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/config/config.go#L181-L255>
[P52-084]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/config.example.json#L2-L12>
[P52-085]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/lib/sse.ts#L1-L166>
[P52-086]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/webui_assets.go>
[P52-087]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/auth.go>
[P52-088]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation_test.go>
[P52-089]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/knowledge.go>
[P52-090]: <https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/COMPONENTS.md#L63-L76>
[P52-091]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrations/0012_lesson_withdrawn.sql>
[P52-092]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/migrations/0013_lesson_evidence_history.sql>
[P52-093]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/RSI.md>
[P52-094]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_outcome_test.go#L14-L121>
[P52-095]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_graph_large_test.go>
[P52-096]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/traffic.go#L723-L734>
[P52-097]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/traffic.go#L833-L856>
[P52-098]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/traffic/fts_queue.go#L84-L168>
[P52-099]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server.go#L820>
[P52-100]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_outcome.go#L11-L31>
[P52-101]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_outcome.go#L40-L118>
[P52-102]: <https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/ARCHITECTURE.md#L183-L222>
[P52-103]: <https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/ARCHITECTURE.md#L152-L187>
[P52-104]: <https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/ARCHITECTURE.md#L1014-L1023>

[P6-001]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/web/src/app/%28main%29/function/tasks/detail/_tabs/broadcast-tab.tsx#L457-L531>
[P6-002]: <https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/data/sources.json>
[P6-003]: <https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/COMPONENTS_V0.md>
