# M4.3d.1.6 — Couverture Nmap et revue comparative

**Revue du 1er décembre 2026, validée sur le plan architectural.** Base Argos
`510af25cdec191c4f8983bee503eb4e528d08b24`. La CI de ce SHA a réussi sur
Python 3.12, Python 3.14 et frontend/navigateur. La revue examine les
contrats et leurs preuves existantes, puis compare les deux lecteurs sur
six documents synthétiques en mémoire. Aucun binaire de scan invoqué.
[CI de départ](https://github.com/JN13012/argos/actions/runs/46689230442) ·
[Consolidation M4.3d.1.5](NMAP_CONSOLIDATION.md)

## Sources et échelle de preuve

| Projet | Instantané et sources examinées |
| --- | --- |
| Nmap natif | Release **7.98**, répertoire SVN consulté à r39734, NPSL 0.95. DTD épinglée, SHA-256 `6fcf69df3aea38a757221c2b64e37694ded71f5f6f56d84905f174e9ef47a37f`. Manuel officiel utilisé pour le contexte. Ce référentiel n’identifie pas le binaire Argos. [DTD](https://svn.nmap.org/nmap-releases/nmap-7.98/docs/nmap.dtd?rev=39734) · [Sortie C++](https://svn.nmap.org/nmap-releases/nmap-7.98/output.cc?rev=39734) · [Licence](https://svn.nmap.org/nmap-releases/nmap-7.98/LICENSE) · [Manuel](https://nmap.org/book/man.html) |
| Argos | SHA ci-dessus, code du plan au consommateur, fixtures, CI et bilans archivés. Le registre de l’audit historique déclarait **7.992** et vérifiait binaire et 235 fichiers. La déclaration, le major/minor XML et l’identité effective du job sont trois sources distinctes. La version d’un binaire système peut rester inconnue. [Audit d’identité](NMAP_ADAPTER_QUALIFICATION.md#version-et-identité) |
| ARTEX | `becc47a58fa8859274a9fcd5cd9e599173f5445b`, AGPL-3.0. Ingestion XML typée d’un fichier de travail, stockage d’actifs et faits, tests de lecture et du store. [Parseur](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/scan_ingest.go) · [Ingestion](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/scan_ingest_tool.go) · [Tests](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/scan_ingest_test.go) · [Licence](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/LICENSE) |
| Strix | `e458d8a76152c34f35965326cf484f7803be923f`, Apache-2.0 pour le dépôt. Image Kali, documentation du terminal et source de câblage de la capacité Shell du SDK, runtime Docker, recherche dans l’arbre de `nmaprun`, `extraports` et références Nmap. Le paquet Nmap de l’image n’a pas de version fixée sur sa ligne d’installation. [Sandbox](https://github.com/usestrix/strix/blob/e458d8a76152c34f35965326cf484f7803be923f/docs/tools/sandbox.mdx) · [Image](https://github.com/usestrix/strix/blob/e458d8a76152c34f35965326cf484f7803be923f/containers/Dockerfile) · [Câblage](https://github.com/usestrix/strix/blob/e458d8a76152c34f35965326cf484f7803be923f/strix/agents/factory.py) · [Licence](https://github.com/usestrix/strix/blob/e458d8a76152c34f35965326cf484f7803be923f/LICENSE) |

**Natif** désigne ce que le producteur peut émettre selon format, build et
mode. **Intégré** désigne une voie câblée. **Interprété** exige une donnée
typée ou un diagnostic. **Exploité** exige un consommateur observable
dans le code, y compris une restitution de consultation. **Qualifié**
désigne un résultat évalué sur un périmètre et avec des témoins nommés.
Un test présent chez un tiers relève de l’inspection statique pour cette
revue. Les SDK distants, extensions privées, images effectivement déployées
et campagnes tierces ne sont pas inclus dans le périmètre de preuve.

## Comparaison des voies

| Axe | Nmap natif | Argos | ARTEX | Strix |
| --- | --- | --- | --- | --- |
| Capacité intégrée | Producteur CLI. Découverte d’hôtes, TCP/UDP/SCTP/protocoles IP, versions, OS, topologie, NSE selon build et mode. | Job supervisé sur une IP littérale et 1 à 32 ports TCP explicites, connexion non privilégiée, identification légère facultative. Plan réseau plus large par lots bornés. Voies locales historiques distinctes. | CLI général dans l’environnement de travail et outil séparé d’ingestion XML. Le lecteur de fichier ne prouve ni le lancement ni un mandat Nmap par job. | Paquet installé et accessible via shell de sandbox. La documentation du terminal et son câblage SDK justifient un accès au binaire. |
| Données interprétées | États et raisons explicites, états résumés, services et confiance, identités, statistiques et annexes selon DTD. | Historique TCP et vue étendue XML versionnée. Hors plan de mission, le prototype interprète d’autres protocoles sur synthétiques. | Hôtes, noms, état d’hôte, premier IP retenu, candidats OS et ports ouverts TCP/UDP/SCTP avec métadonnées service et CPE en détail. Absence de règle de couverture pour états fermés, filtrés ou agrégés. | Sortie et fichiers du shell à la disposition du consommateur. Aucun décodeur XML Nmap ou projection structurée dédiée repéré dans le dépôt épinglé. |
| Données exploitées | Rapports et données de sortie du processus. | Résumé Recon, inventaire par paires, sources pour Fingerprinting et Application Mapping. Consultation étendue dans CLI privé et API d’archive expurgée. | Actifs IP/service et parfois URL, faits par hôte, résumés courts, liens entre domaine déclaré `user` et IP. PTR et texte libre conservés en détail. | Outil shell générique, historique de session terminal. La présence d’un résultat dans le contexte ou le rapport dépend de son utilisation par l’agent. |
| Interruption | Un délai hôte peut laisser `timedout` malgré un marqueur global de succès. Une interruption peut produire un XML sans fin. | Reçu terminal avec octets disponibles bornés et diagnostic. Une sortie tronquée, saturée ou issue d’un job non terminé avec succès ne devient pas une observation valide. | Décodage incrémental. En cas d’erreur après un hôte complet, garde les enregistrements déjà lus, indique `truncated` puis peut écrire des actifs et des faits. Le décodeur n’exige pas le marqueur `finished` d’Argos. | Sessions, durée et interruption au niveau shell/SDK. Aucun contrat Nmap de fidélité des octets interrompus ou de promotion de résultats repéré. |
| Frontières et traçabilité | Le producteur dépend des privilèges de l’appelant et ne porte pas de mandat, reçu ou séparation de mission Argos. | Mandat signé et revérifié, plan et profil d’isolation liés au job, reçu et preuves vérifiables, grant d’archive distinct. Source de capture et limites selon métadonnées disponibles. | Lecture bornée sous racine de travail, fichiers jusqu’à 256 Mio, limite nominale de 50 000 actifs/faits avec compteurs, scope exploration et provenance d’activité. Comparaison statique sans attestation d’équivalence avec le reçu Argos. | Sandbox Docker et réglages de capacités réseau visibles dans le runtime. Les contrôles proxy HTTP et la configuration Docker ne démontrent pas, pour Nmap, un mandat IP/ports signé ou une isolation équivalente à celle d’Argos. |
| Preuve de qualification | Code et documentation du producteur, aucune nouvelle exécution. | Qualification historique hôte sur son environnement et qualification moderne sur fixtures, processus synthétiques et archives synthétiques selon les lots. | Fixtures et tests de persistance présents au SHA. Leur présence établit les cas prévus par le code, avec résultat d’exécution indépendant indisponible ici. | Le benchmark publié pour Strix mesure des parcours agentiques web de bout en bout. Il ne donne aucun résultat attribuable à Nmap, ni oracle des ports, ni coût marginal. |

[Runtime Docker Strix](https://github.com/usestrix/strix/blob/e458d8a76152c34f35965326cf484f7803be923f/strix/runtime/docker_client.py) ·
[Shell Strix](https://github.com/usestrix/strix/blob/e458d8a76152c34f35965326cf484f7803be923f/strix/tools/shell/README.md) ·
[Benchmark Strix](https://github.com/usestrix/strix/blob/e458d8a76152c34f35965326cf484f7803be923f/benchmarks/README.md) ·
[Qualification hôte Argos](NETWORK_RECON.md)

## Couverture XML au SHA Argos

La couverture et les reports actualisés depuis ce relevé figurent dans
le [bilan M4.3d.1.10](NMAP_XML_NSE_COVERAGE.md).

Inventaire de la DTD par famille. Les valeurs sont déclarées par le
producteur. Les cellules « brut » supposent que le reçu contient ces
octets. La DTD sert d’oracle de structure, elle n’est ni chargée ni utilisée
comme validateur d’exécution. Le lecteur étendu tolère volontairement
certaines absences et son schéma décrit leur disponibilité.

| Famille XML | Historique et usage mission | Étendu privé / résumé API | Écart ou décision |
| --- | --- | --- | --- |
| `nmaprun`, `scaninfo`, `verbose`, `debugging` | Racine, fin et versions numériques de capture lorsque disponibles. | Version, format, début, type/protocole/services et nombre déclarés. Le résumé expurge les détails du producteur. | `scanner`, `args`, `startstr`, `profile_name`, `scanflags` et niveaux restent bruts. Le compte du producteur ne prouve pas les ports exécutés. |
| `target`, `taskbegin`, `taskprogress`, `taskend`, `hosthint`, `output` | Hors observations. | Progression horodatée en partie. | Intentions de cible, identifiants de tâche, temps d’estimation, hôtes indicatifs et annexes interactives restent bruts. Aucun de ces champs n’accorde de droits. |
| `host`, `status`, `address`, `hostnames`, `smurf` | IP canonique comparée à la cible effective, état/raison et délai d’hôte. | IPv4/IPv6/MAC et constructeur, noms `user`/`PTR` et sélecteurs. Le résumé donne des nombres plutôt que les identités. | Horaires et commentaire d’hôte, `smurf`, TTL de raison non projetés. Noms et adresses supplémentaires ne sont pas des autorisations, ni des liaisons validées. |
| `ports`, `port`, `state`, `owner`, `extraports`, `extrareasons` | TCP avec ordre explicite puis attribution simple. L’origine d’attribution est perdue dans l’observation historique. | États explicites, agrégats, raisons, protocole, attribution traçable, ports non résolus. IP protocol number distinct d’un port. API expurgée. | TTL, IP de raison et propriétaire restent bruts. Les listes `extrareasons/@ports` sont déclaratives, sans règle d’attribution qualifiée. Aucune parité générale entre lecteurs. |
| `service`, `cpe` | Nom, produit, version, informations complémentaires, tunnel, méthode et confiance. Utilisation versionnée en Fingerprinting, nom probé ou inféré dans Mapping. | CPE et nom d’hôte déclaré par le service en plus des champs normalisés. Résumé avec confiance et nombres. | RPC, type OS/appareil, empreinte brute non projetés. L’identification produit/CPE ne démontre ni exposition Web ni vulnérabilité. |
| `os`, `osmatch`, `osclass`, `portused`, `osfingerprint` | Hors observations. | Candidats, classes, précision et CPE. Nombre de candidats dans le résumé. | Port de référence, ligne du référentiel et empreinte brute absents. Aucune consommation mission des valeurs OS étendues. |
| `distance`, `trace`, `hop`, `uptime`, `tcpsequence`, `ipidsequence`, `tcptssequence`, `times` | Hors observations. | Distance et sauts, RTT et identité de saut si présents. Première trace/distance lue. Nombre de sauts dans le résumé. | Uptime, séquences et statistiques de temporisation restent bruts. Topologie rapportée, sans promotion en cible. |
| `prescript`, `hostscript`, scripts de port, `postscript` | Hors observations. | Aucune projection des identifiants, sortie, texte ou structure `table` / `elem`. La taille du contenu ignoré peut quand même déclencher une limite. | Un futur inventaire explicite de NSE peut préserver portée, ordre, clés dupliquées et références, à titre de données consultables. |
| `runstats/finished`, `runstats/hosts`, extensions inconnues | Succès explicite et absence de délai hôte exigés. Un rapport sans hôte ne prouve pas l’absence d’un service. | Fin, temps et compteurs déclarés, diagnostic si incohérence. Sections inconnues de premier niveau signalées génériquement. | Résumé/erreur textuels bruts, traitement des extensions et des répétitions non exhaustif. Distinction nécessaire entre complétude XML, succès du job et couverture par port. |

[Parseur historique](https://github.com/JN13012/argos/blob/60dcd27daa2fc12ab3d5c07b87e31b0a75bd62ba/argos/backend/attack/pentest/nmap_parser.py) ·
[Projection étendue](../../argos/backend/attack/pentest/nmap_extended.py) ·
[Résumé API](../../argos/backend/attack/pentest/nmap_consultation.py)

**Point NSE à vérifier sur la distribution Argos.** Le plan n’autorise
aucun choix explicite de script. Nmap natif avec Lua peut cependant exécuter
des scripts internes de catégorie `version` pendant l’identification de
services. Leurs effets et sorties sont intégrés à la détection et
l’absence de blocs `script` ne prouve pas leur absence. Le registre Argos
sélectionne les fichiers NSE de catégorie `version` d’après l’index de
la distribution et les bibliothèques prévues par le contrat. L’identité
du paquet, les ressources effectivement montées et cette distinction
doivent figurer dans le futur bilan. L’audit ne déduit aucune liste de
scripts effectivement exécutés pour un reçu.
[Manuel NSE](https://nmap.org/book/nse-usage.html) ·
[Source de sélection native](https://svn.nmap.org/nmap-releases/nmap-7.98/nmap.cc?rev=39734) ·
[Préparation Argos](../../argos/backend/attack/pentest/authorized_execution.py) ·
[Registre Argos](../../argos/backend/core/tool_registry.py)

## Registre des écarts

Les priorités P0/P1/P2 identifient les dépendances de consolidation. P0
conditionne la compatibilité ou une frontière de confiance, P1 la
couverture annoncée, P2 une optimisation ou une extension conditionnelle.
Les observations documentaires sur le graphe doivent être vérifiées sur
témoins avant d’en modifier le contrat.

| ID | Priorité | Écart, justification actuelle et contrôle attendu |
| --- | --- | --- |
| C01 | P0 | Deux interprétations concurrentes pour la racine, la fin, les adresses, les protocoles, l’attribution et la forme des nombres. Les interfaces ont évolué indépendamment. Figer les verdicts historiques et décider les écarts pour les nouvelles projections avant de partager un lecteur. |
| C02 | P0 | Results propose un lien d’extension si l’opt-in et la référence visible correspondent, puis l’ouverture exige une copie SQLite privée, quiescente et sans auxiliaires. Un lien peut donc exister sur une source qui ne satisfait pas cette vérification au moment de la lecture. Une preuve détachée de son job reste accessible historiquement sans lien enrichi. Couvrir explicitement l’indisponibilité et la parité des chemins sans transférer un grant d’archive à une source de mission. |
| C03 | P0 | L’historique conserve preuve, état et éventuelle observation persistée. L’étendu distingue état du document, saturation et état du job. Les octets perdus avant capture ou absents historiquement sont irrécupérables. Ajouter une matrice par état et cause, y compris interruption après un hôte complet, succès XML avec échec du job et hôte marqué en délai. |
| C04 | P0 | L’archive vérifie mission, job, reçu, profil et preuve. La projection est à la demande et n’est pas elle-même un reçu. Observability et Data Lifecycle continuent d’indexer les références d’origine. À contrôler à chaque lot, y compris dérive entre copies, preuve altérée, rattachement incomplet et restauration sans projection matérialisée. |
| C05 | P1 | Mapping lit les observations de `network_report` pour les étapes `completed`, pas le résumé d’archive. Chaque ligne port entraîne actuellement des nœuds hôte/service et une relation `exposes` avec `port_state`, y compris si l’état est fermé ou filtré. La sémantique du lien et des assertions contradictoires mérite des tests consommateurs. Aucun hôte seul déduit de cette boucle en l’absence de ports. |
| C06 | P1 | Mapping rapproche HTTP et Nmap par adresse/port, avec sources HTTP et Nmap, et traite un nom de service probé comme observé. L’historique ne distingue pas la provenance explicite/agrégée au niveau du port. CPE, alias, OS, topologie, NSE et diagnostics étendus n’alimentent pas le graphe. Étudier un consommateur de provenance et des assertions explicites, datées et non autorisantes. |
| C07 | P1 | Restitution XML inégale par famille, compteurs de couverture et statuts d’absence à ne pas confondre. Traiter les omissions selon les décisions de consommation et les fixtures, avec refus des déclarations externes et diagnostic pour les extensions reconnues mais non prises en charge. |
| C08 | P1 | Sorties NSE consultables en brut uniquement si présentes. Texte contrôlé par la cible, clés et éléments répétés, profondeurs variables et portée par phase. Qualifier d’abord des formes passives et une politique de confidentialité. Documenter séparément les scripts internes éventuels de l’identification de service. |
| C09 | P0 | Le chemin nominal s’appuie sur mandat IP signé et action distincte, registre revérifié, auxiliaires Linux rootless, namespace et filtrage réseau à défaut de refus, sandbox FS/processus et absence de repli. La réécriture loopback du worker distingue IP logique et effective. Les chemins locaux explicites ont un autre contrat. Documenter par voie et par environnement les préconditions réellement attestées, le refus et la révocation. |
| C10 | P1 | Les plafonds du plan limitent l’effet par job. Les limites de capture (XML 2 000 000 octets, stderr 65 536 octets) bornent le stockage et peuvent rendre la preuve incomplète. Les plafonds de lecture protègent la consultation même sur des sections ignorées. La compatibilité et le coût doivent être mesurés avant toute révision du contrat de lecture. |
| C11 | P2 | Lecteur incrémental conservé pour comparaison et stratégie arbre retenue. L’écart mesuré de mémoire dépend de la densité et de la coupure. La concurrence et la latence complète de service restent inconnues. Mesurer avant de supprimer l’expérimentation ou de décider d’un cache. |
| C12 | P1 | Durée supervisée, tailles retenues, saturation, état/code et identités/provenance sont disponibles sur les reçus qui les contiennent. Durée Nmap déclarée et durée supervisée ont des périmètres différents. CPU/RSS du binaire, trafic, nombre effectif de connexions, octets perdus et couverture physique ne sont pas déductibles des preuves actuelles. |
| C13 | P2 | Les sorties normales, interactives et grepables sont des formats producteurs et l’HTML est dérivé. Le prototype externe est une fonction de lecture de fixtures, sans parcours d’import produit. Prioriser un format secondaire ou une ingestion externe uniquement sur besoin démontré avec contrat de provenance distinct. |

[Résultats de mission](../../argos/backend/api/routes/results.py) ·
[Application Mapping](../../argos/backend/attack/recon/application_mapping.py) ·
[Fingerprinting](../../argos/backend/attack/recon/fingerprint.py) ·
[Worker réseau](../../argos/backend/core/network_worker.py) ·
[Archives et restauration](../architecture/OBSERVABILITY_LIFECYCLE.md)

### Écarts reproduits hors ligne

Python 3.14.6, `parse_nmap_xml` et `project_fixture` (arbre), IP
`192.0.2.1`, plan TCP de port 80. Chaque témoin part d’un `nmaprun`
avec un seul hôte et un `runstats/finished` déclarant le succès.
Les lignes modifient une convention à la fois. « Vide » désigne une
observation historique sans port.

| Mutation du témoin | Historique | Étendu |
| --- | --- | --- |
| Adresse IPv4 sans `addrtype` | Rejet de cible | Document complet, port non résolu. La DTD définit IPv4 par défaut. |
| Port 80 étiqueté UDP sous plan TCP | Vide | Rejet `port_outside_plan`. |
| Hôte avec port TCP ouvert placé après `runstats` | Port ouvert | XML incomplet, `data_after_completion`. |
| Agrégat fermé de taille 1 avec sous-ensemble déclaré dans `extrareasons/@ports` | Port 80 fermé | Document complet, port non résolu. |
| Taille d’agrégat écrite `01` | Vide | Port 80 attribué par règle agrégée. |
| Attribut `output` d’un script hôte de 4 097 octets | Vide | Refus `field_bytes`, même sans projection NSE. |

Les témoins n’écrivent aucun reçu. Leur comparaison prouve un écart de
lecteur et sert à cadrer les décisions de .1.7. Elle ne modifie aucun
verdict historique. L’exhaustivité est celle des familles du référentiel
DTD et des chemins repérés au SHA, avec extensions tierces et performances
non mesurées traitées explicitement.

### Mesures et bornes

Le chemin supervisé désactive la résolution de noms et la découverte
préalable des hôtes, restreint les relances et distingue le délai hôte
de 60 s du délai worker de 75 s et de l’enveloppe de phase. Pour
Quick/Standard/Deep, les plans actuels plafonnent à 1/4/8 hôtes,
32/128/256 ports par hôte, 1/16/64 jobs et 75/300/900 s. Cela borne
les demandes et la durée, sans mesurer le trafic effectif. Un hôte
déclaré `up/user-set` n’atteste pas une réponse.
[Plan réseau](../../argos/backend/attack/pentest/planner.py) ·
[Contrat et qualification historique](NETWORK_RECON.md)

Le lecteur étendu borne l’arbre à 32 niveaux, 50 000 éléments,
32 attributs par élément et 4 096 octets par attribut ou texte significatif.
Il borne également la projection à 1 Mio, le nombre de diagnostics à 64,
les hôtes à 1 avec plan ou 16 sans plan et les enregistrements de ports et
agrégats à 1 024. Les plafonds par sous-section couvrent notamment noms,
adresses, CPE, OS, sauts et progression. Ils limitent la mémoire et le
temps d’analyse des documents denses, y compris sur texte ignoré. Le
lecteur historique applique surtout le plafond global et les invariants
de plan. Ces plafonds ne sont pas des budgets réseau.
[Bornes d’entrée](../../argos/backend/attack/pentest/nmap_xml_input.py) ·
[Modèle et limites](NMAP_EXTENDED_DATA_MODEL.md)

Dans .1.4, la comparaison arbre/incrémental mesure des projections
équivalentes sur le corpus choisi. L’incrémental réduit le pic de RSS
de quelques Mio sur des cas volumineux clairsemés ou incomplets, avec un
surcoût temporel sur le cas incomplet. Dans .1.5, 30 lectures chaudes
par cas et vue donnent un p95 inférieur à 3,3 ms pour 32 ports et proche
de 138 ms sur un document artificiel proche du plafond. Le reçu seul est
le témoin de vérification. Ni transport HTTP, ni accès concurrent, ni coût
du binaire n’entrent dans ces mesures. Aucun coût comparable ARTEX ou
Strix n’a été observé pour les mêmes données et conditions.
[Mesures .1.4](NMAP_EXTENDED_XML_QUALIFICATION.md) ·
[Mesures .1.5](NMAP_CONSOLIDATION.md#reconstruction-et-persistance)

## Séquence proposée et décisions de passage

La roadmap porte le statut. Les lots sont des portes de preuve, sans
engagement d’implémentation avant validation de la revue ni extension
des autorisations existantes.

| Lot | Périmètre et dépendances | Porte de passage |
| --- | --- | --- |
| **M4.3d.1.7 — Contrats historiques et oracles** | C01–C04, C07. Épingler versions de schéma, reçus, plans, règles et assertions. Figer les cas différentiels et une référence indépendante de l’implémentation. Recenser les archives représentatives autorisées ou leurs équivalents synthétiques. | Chaque divergence a un verdict approuvé, un oracle et un consommateur identifié. Les cas historiques distinguent résultat préservé et interprétation nouvelle. |
| **M4.3d.1.8 — Lecteur en arbre commun** | Après .1.7. Un lecteur XML et un modèle canonique uniques en production. Adaptations de sortie minimales pour les contrats démontrés. C01, C03, C10–C11. Garder la bascule derrière une validation distincte. | Tests différentiels, reproduction des reçus et couverture des échecs. Toute divergence non approuvée bloque la substitution. L’incrémental reste témoin jusqu’à décision. |
| **M4.3d.1.9 — Parité de consultation et cycle de vie** | Après .1.7, intégration après .1.8. Vérifier archives et lectures de résultats d’une mission sous leurs grants respectifs. C02–C04. | Projections publiques équivalentes sur source et droits équivalents. Échecs et indisponibilités vérifiables. Observation et reçu historiques intacts après restauration. |
| **M4.3d.1.10 — Couverture XML et NSE passif** | Établir le corpus dès .1.7. Ajouter seulement les données XML justifiées et qualifiées en lecture. C07–C08. | Sur synthétiques et captures autorisées disponibles, attribution des portées, valeurs répétées, diagnostics, expurgation et plafonds. Aucune filiation vers une action ou un constat automatique. |
| **M4.3d.1.11 — Usage Application Mapping** | Après .1.8 et .1.9, avec ou sans extensions .1.10 selon le besoin. C05–C06. | Fixtures indépendantes entre adressage, preuve HTTP, état de port et identité service. Pas de relation d’exposition fondée sur un état fermé, filtré ou inconnu. Traçabilité, conflits et parité des vues historiques. |
| **M4.3d.1.12 — Qualification intégrée et coûts** | Protocole et seuils préparés en .1.7, rejoués après les lots d’intégration. C09–C12. | Rejeu par voie et version, mesures froid/chaud et concurrence, vérification des préconditions et refus via preuves hôte historiques ou métriques réellement disponibles. Toute validation hôte non démontrée reste listée. [Bilan .1.12](NMAP_INTEGRATED_QUALIFICATION.md). |
| **M4.3d.1.13 — Revue de clôture Nmap** | Réconcilier statuts, risques, preuves, dépendances Recon et reports. | Critères ci-dessous satisfaits, bilan vérifiable, validation explicite. [Bilan .1.13](NMAP_FINAL_CONSOLIDATION.md). |

Les [contrats M4.3d.1.7](NMAP_QUALIFICATION_CONTRACTS.md) validés fixent
les oracles, seuils et conditions de retrait. Le
[bilan M4.3d.1.8](NMAP_UNIFIED_READER.md) décrit le candidat mesuré
et les conditions restantes.

L’ordre protège d’abord l’historique et les frontières. Les témoins
NSE et Mapping peuvent être préparés dès .1.7. Imposer tout le travail
NSE avant Mapping retarderait la correction d’un état de port sans
bénéfice démontré. .1.10 peut s’arrêter à un inventaire et à un report
motivé si aucun consommateur ne justifie une projection. Fusionner
.1.8 et .1.9 masquerait la différence entre compatibilité de parsing et
autorisation de lecture. Les mesures commencent avant toute substitution
et sont répétées en .1.12. La décision sur une persistance suit ces
mesures. Les qualifications des autres outils relèvent de leur propre
validation après le bilan Nmap.
[ADR 0009](../architecture/adr/0009-nmap-reader.md) ·
[Cadre transversal](TOOL_QUALIFICATION_FRAMEWORK.md)

### Critères de clôture proposés

- Un seul lecteur XML Nmap et un seul modèle canonique en production.
  Adaptations de sortie minimales, sans décodage ni règles sémantiques
  dupliqués. Ancien parseur, repli et prototype incrémental retirés du
  paquet de production après preuve de parité et revue des appelants.
  [Critères de retrait](NMAP_QUALIFICATION_CONTRACTS.md#retrait-du-code-redondant)

- Aucun écart inexpliqué dans le corpus historique ni changement de
  SHA-256 pour les octets reçus, les observations persistées ou les
  références des lecteurs historiques. Une projection nouvelle porte ses
  propres versions et source. Tout refus d’intégrité attendu est vérifié.
- Tous les cas P0 pertinents documentés et exercés hors ligne avec oracle
  indépendant, dont mauvaise mission, reçu incohérent, plan/IP divergents,
  reprise et capture interrompue, saturée ou absente. Aucun faux
  positif de promotion depuis un diagnostic, une sortie NSE ou une
  source incomplète. Couverture et indisponibilités restent explicites.
- Vues privées et publiques, mission et archive, Observability et Data
  Lifecycle font l’objet de vérifications de filiation, expurgation,
  accès et préservation de l’historique. Mapping documente les
  assertions effectivement consommées et leurs limites.
- Suite régulière sur les deux versions Python, tests ciblés, mesures et
  preuves reproductibles selon le cadre. Les plafonds observés, coût de
  consultation et seuils approuvés sont tracés. Les essais hôte historiques
  sont référencés avec leur environnement et leurs incidents, et toute
  qualification non acquise est restreinte dans le périmètre annoncé.
- Inventaire de reports explicite avec motif et condition de réexamen.
  Validation du bilan par l’opérateur avant clôture.

Reports proposés : exécution NSE sélectionnable, protocoles réseau
supplémentaires, privilèges raw, détection OS, traceroute et périmètre
élargi exigent des chantiers d’exécution distincts. Restent aussi à part
l’import de sorties externes, les formats secondaires, les enrichissements
OS/topologie sans consommateur, la persistance sans charge démontrée,
les métriques natives indisponibles et l’implémentation de Mission Profile
Engine. L’historique Nmap n’est pas clôturé par cette revue.

## Vérifications de cette revue

| Contrôle | Résultat et portée |
| --- | --- |
| CI du SHA de départ | Trois jobs réussis, deux versions Python et frontend/navigateur. |
| Comparaison différentielle | Six écarts reproduits sur XML synthétiques en mémoire et consignés ci-dessus. |
| Rejeu ciblé | 65 tests réussis par version Python 3.12.15 et 3.14.6. Les deux premières invocations ont été interrompues dans l’environnement restreint après 64 résultats. Le même ensemble a abouti hors de cet environnement avec les modes hôte désactivés et consultation ASGI synthétique. |
| Documentation | Huit fichiers, 342 liens locaux ou ancres, cohérence des sept étapes et `git diff --check` vérifiés. |

Commande ciblée exécutée sur `60dcd27` avec chaque interpréteur.

```bash
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=10 tests/test_nmap_parser.py \
  tests/test_nmap_extended.py tests/test_nmap_archive_consultation.py
```

La qualification hôte, un banc comparatif exécuté chez les tiers et la
mesure de charge concurrente restent hors de cette revue.
