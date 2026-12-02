# M4.3d.1 — Audit et qualification hors ligne de l’adaptateur Nmap

**Audit initial du 30 novembre 2026 à `575fdf0`.** Le parsing nominal et la chaîne locale de
preuve sont vérifiés sur fixtures. Le contrat de complétude, la conservation
des sorties interrompues et plusieurs liens d’observabilité restent ouverts.
Les résultats ne qualifient ni le confinement sur l’hôte ni la couverture
d’un scan réel. Les sections suivantes conservent les constats de l’audit
initial. La [qualification des corrections](#m43d11--qualification-des-corrections)
consigne les résultats de la suite du lot.

L’audit part de `855f7ebde047b485e290711b20c298f1693a8a02`. Avant la création
de la branche locale, le [run Repository validation de main](https://github.com/JN13012/argos/actions/runs/46496833012)
était terminé avec succès sur ce SHA. Les jobs Python 3.12, Python 3.14 et
frontend/navigateur étaient verts. Le périmètre de la tranche vient du
[lot Recon V2](RECON_V2.md#qualification-des-outils-et-consolidation-recon).
Les [essais réseau M2.3](NETWORK_RECON.md) et les
[qualifications Web Recon](WEB_RECON.md) restent les références historiques
pour leurs environnements et versions respectifs.
La section de départ de M2.3 décrit un parseur qui ignorait les agrégats
et l’état hôte. Le code à `855f7eb` et les fixtures ci-dessous confirment
leur prise en charge actuelle dans les limites de la matrice.

## Architecture, contrats et voies d’exécution

| Fichier | Responsabilité et contrat observés |
| --- | --- |
| [planner.py](../../argos/backend/attack/pentest/planner.py) | `ScanPlan` exige 1 à 32 ports TCP entiers, triés et uniques. Les profils réseau bornent hôtes, ports, jobs et durée. Le choix de l’identification de service est explicite. |
| [authorized_execution.py](../../argos/backend/attack/pentest/authorized_execution.py) | Prépare une invocation à partir de l’ID de mission, d’une IP littérale et du plan. Relit le mandat signé, évalue la cible et l’action, journalise la décision et construit les arguments fixes. Son appel direct `execute()` utilise un processus local sans shell et un timeout, sans passer par le worker isolé ni le store des jobs. |
| [execution_manager.py](../../argos/backend/attack/pentest/execution_manager.py) | Seconde vérification avant lancement, file bornée, supervision, contrôle de révocation/expiration, arrêt et résultat terminal. La voie par défaut impose le worker isolé. `local_processes=True` est une voie explicite, distincte du chemin CLI Recon. |
| [network_policy.py](../../argos/backend/core/network_policy.py), [network_worker.py](../../argos/backend/core/network_worker.py), [network_guardian.py](../../argos/backend/core/network_guardian.py) | Valident destination unicast canonique et ports, préparent le profil et exécutent via réseau privé rootless, règles nftables à défaut de refus, auxiliaire sans DNS et sandbox du processus. Les adresses de connexion et cible logique peuvent différer pour le loopback. Une perte de précondition d’isolation bloque la voie supervisée. |
| [nmap_parser.py](https://github.com/JN13012/argos/blob/575fdf0/argos/backend/attack/pentest/nmap_parser.py), [models.py](../../argos/backend/attack/pentest/models.py) | XML UTF-8, BOM permis, plafond de 2 000 000 octets, DOCTYPE vide Nmap toléré, autres déclarations refusées. Observation normalisée d’au plus un hôte et de ports TCP, avec état, raison et métadonnées de service facultatives. En exécution supervisée, la cible et les ports explicites sont rapprochés du plan. Les ports non TCP sont ignorés. |
| [job_store.py](../../argos/backend/attack/pentest/job_store.py), [job_audit.py](../../argos/backend/attack/pentest/job_audit.py), [evidence_store.py](../../argos/backend/attack/pentest/evidence_store.py) | SQLite partagé. Demande, plan, profil et transitions dans les stores propriétaires. La transaction terminale lie état, preuve et journal canonique. Les lectures vérifient les empreintes des sorties et du reçu, ainsi que le lien profil/reçu quand présent. Un miroir d’audit sur un autre fichier a sa propre transaction. |
| [network.py](../../argos/backend/attack/recon/network.py), [pipeline.py](../../argos/backend/attack/recon/pipeline.py) | La voie réseau enregistre job, reçu, observation et couverture des paires IP/port. Le pipeline Web demande une mission IP signée séparée, conserve job et empreinte et résume les ports. Les deux utilisent le gestionnaire et le worker. |
| [nmap_runner.py](../../argos/backend/attack/pentest/nmap_runner.py), [orchestrator.py](../../argos/backend/attack/pentest/orchestrator.py) | Voie historique de laboratoire loopback. Le runner local retourne arguments et observation, avec résolution via le PATH en l’absence d’un exécutable fourni. Son timeout et le contrôle de politique local couvrent un contrat distinct. |

Le gestionnaire distingue `completed`, `failed`, `timed_out`, `cancelled`
et `interrupted`. Une erreur d’exécution ou de parsing ne produit aucune
observation normalisée. Les travaux en cours récupérés sont marqués
interrompus et les demandes en attente exigent une reprise explicite avec
revalidation. Le plafond de stderr persisté est de 65 536 octets. L’erreur
du worker isolé est souvent résumée par son état et son code de sortie.
Le timeout du job s’ajoute à celui de l’hôte dans la commande Nmap et à la
limite de durée du profil réseau. L’isolation et la révocation en conditions
hôte sont documentées ici par lecture du code et par les témoins historiques.

## Version et identité

Le [registre](../../argos/backend/core/tool_registry.py) vérifie l’empreinte
déclarée du binaire. Les empreintes des ressources sélectionnées sont
calculées au chargement du registre puis revérifiées avant utilisation.
Dans l’environnement administrateur local,
`ToolRegistry.load(config).get("nmap").identity()`
a validé le profil de Nmap déclaré **7.992**, SHA-256
`20848c2f312ca418d34b22245cbc00ae385c1a6e5868688d865ec51c9d457174`,
avec 235 fichiers de données contrôlés. Le binaire n’a pas été invoqué.
La version vient du registre. La [qualification historique M2.1.1](WEB_RECON.md)
consigne la licence NPSL 0.95 pour cette distribution. Aucun `nmap` n’était
résolu par le PATH du shell d’audit ni par le repli `/usr/bin/nmap`.
Pour un binaire système présent, le registre génère une empreinte et
indique `system (not probed)` comme version. Le profil de job lie les
arguments, les IP logique et effective, les limites, le binaire, les
auxiliaires, les règles et le runtime par empreintes. L’identité du registre
configuré complète ce profil. Les attributs `version` et
`xmloutputversion` restent dans le XML brut quand celui-ci est conservé.
Les modèles d’observation les omettent.

## Matrice de conformité

**PASS** désigne un résultat contrôlé par inspection locale, fixture ou test
synthétique selon la ligne.
**ÉCART** désigne une divergence reproduite ou confirmée dans le code.
**NON QUALIFIÉ** désigne un contrôle qui dépend d’un essai hors de cette tranche.

| Contrôle | Verdict | Preuve et portée |
| --- | --- | --- |
| Entrées bornées et autorisation | PASS synthétique | Plan trié, IP littérale, politique distincte par action, mandat invalide/révoqué et hors périmètre refusés. Voir [tests d’autorisation](../../tests/test_authorized_execution.py) et [réseau](../../tests/test_network_recon.py). |
| Identité configurée | PASS inspection | Empreintes du registre validées localement. Le profil isolé est revalidé avant lancement et lié au reçu. [Tests du registre](../../tests/test_tool_registry.py), [tests du store](../../tests/test_job_store.py). |
| Isolation et révocation sur l’hôte | NON QUALIFIÉ dans ce lot | Appels au worker simulés. Les règles, montages, dépendances, limites et refus effectifs restent couverts par leurs essais hôte historiques. Les chemins locaux directs sont distincts et ne démontrent aucun confinement. |
| IPv4/IPv6, service et états | PASS | Canonicalisation IPv6, raison d’état et champs de service, y compris le décodage de `&amp;`. La classe agrégée unique de cardinalité exacte renseigne les ports restants. |
| Données manquantes | PASS borné | Service absent à `None`, état et hôte non renseignés à `unknown`, ports ambigus omis, zéro hôte explicitement déclaré sans port inféré. La voie réseau compte les paires non résolues. |
| XML tronqué, échec explicite, timeout d’hôte, racine incorrecte | PASS | Rejet par `NmapParseError`. Les tests du parseur existant vérifient aussi DTD/entités, taille, doublons, port hors plan et hôte hors cible. |
| Clôture XML, erreur sémantique | ÉCART | NMAP-01 et NMAP-02, trois résultats `xfail` stricts. |
| États terminaux, annulation et reprise | PASS synthétique | États terminaux et absence d’observation après échec/timeout/annulation vérifiés. Les [tests du gestionnaire](../../tests/test_execution_manager.py) couvrent en plus arrêt de processus synthétique, révocation, rollback et reprise explicite. |
| Intégrité et filiation d’un reçu | PASS synthétique | Relecture SQLite, SHA-256 XML/stderr, mission/job/port, translation de cible, reçu vérifié dans Observability et même empreinte dans l’inventaire Lifecycle. Les tests existants couvrent aussi altération, rollback et lecture historique. Le SHA-256 atteste l’intégrité du contenu conservé, avec confiance dans le store. |
| Complétude de preuve et restitution | ÉCART | NMAP-03 à NMAP-06. Les données disponibles dans SQLite et leur projection publique sont distinctes. |
| Coût attribuable au binaire et couverture active | NON QUALIFIÉ | Les mesures du superviseur restent disponibles. Aucun débit, paquet, CPU enfant ou taux de couverture terrain n’est déduit des fixtures. |

## Corpus et résultats

Les [11 fichiers XML](../../tests/fixtures/nmap_qualification) sont écrits à la
main pour l’évaluateur, avec adresses d’exemple et valeur de version
synthétique. Les résultats attendus sont spécifiés indépendamment dans les
[assertions du parseur](../../tests/test_nmap_qualification.py) et les
[assertions de persistance](../../tests/test_execution_manager.py).
Le corpus reste dans `tests/` et aucun chemin de mission ne le charge.
Git fixe les octets des fixtures. Les essais de preuve calculent le SHA-256
des octets d’entrée indépendamment du store et utilisent une base temporaire.

| Fixture ou livraison du worker simulé | Attente | Résultat |
| --- | --- | --- |
| `complete.xml` | 443 ouvert, métadonnées HTTPS complètes, 22 et 80 fermés par agrégat exact | PASS |
| `missing-data.xml` | IPv6 canonique, 22 ouvert sans service, 443 inconnu, 80/8443 non attribués, hôte inconnu | PASS |
| `no-host.xml` | Fin explicite, aucune paire observée | PASS |
| `host-timeout.xml`, `tool-error.xml` | Rejet typé de l’incomplétude | PASS |
| `wrong-root.xml`, `truncated.xml` | Rejet typé du document invalide | PASS |
| `missing-finished.xml`, `missing-exit.xml` | Succès XML explicite requis pour une capture fraîche | ÉCART, deux `xfail` stricts |
| `invalid-address.xml` | Erreur de parsing typée | ÉCART, un `xfail` strict |
| `translated.xml` via worker simulé | IP logique dans l’observation, IP effective dans les arguments et le XML, même reçu dans les vues | PASS |
| `truncated.xml` via worker simulé retournant un succès processus | Job en échec, octets intacts et preuve relisible, aucune observation normalisée | PASS |
| `truncated.xml` via worker simulé en échec, timeout ou annulation | État, stderr et preuve relisibles, avec sortie brute bornée si disponible | États et stderr vérifiés dans les trois cas. Sortie XML absente du reçu dans les trois cas, NMAP-03. |

L’injection du résultat simule la frontière de retour de `NetworkWorker`.
Le profil injecté fixe l’identité du job, le port et la translation. La
création du mandat, `ExecutionManager`, le parsing, les transactions SQLite,
la relecture des reçus, la projection Pentest et l’inventaire Lifecycle
sont réels. Cette méthode laisse les tests de configuration du registre,
le binaire et le confinement à leurs contrôles propres. Les tests historiques
utilisent aussi des XML minimaux sans marqueur de fin. Leur compatibilité
devra être dissociée de la validation des nouvelles captures.

## Observability, Data Lifecycle et métriques

- [Pentest](../../argos/backend/attack/pentest/observability.py) projette
  décisions de politique et transitions. Le reçu terminal sert de référence
  vérifiée aux arguments et aux sorties disponibles. Le code de sortie est
  exposé en extension. Le lien avec la décision de politique reste
  `unavailable`. Les horaires de transition ne mesurent pas la durée
  native du binaire.
- [Recon](../../argos/backend/attack/recon/observability.py) projette les
  révisions et vérifie l’appartenance d’un job à la mission de la vue.
  Le [store Recon](../../argos/backend/attack/recon/store.py) enregistre
  l’empreinte sur l’étape. La projection Nmap expose une référence de job
  locale, sans référence de reçu Nmap. Le pipeline Web peut utiliser une
  mission IP distincte, auquel cas le job est explicitement indisponible
  dans la vue Web.
- [Data Lifecycle](../../argos/backend/lifecycle.py) réutilise les lecteurs
  propriétaires sur un instantané en lecture seule. La fixture confirme
  l’empreinte du reçu Pentest dans l’inventaire de la mission. La projection
  Recon et les liens suivent le périmètre des sources autorisées. Les
  qualifications antérieures d’[inventaire](../architecture/OBSERVABILITY_D_QUALIFICATION.md),
  d’[archive/restauration](../architecture/OBSERVABILITY_E_QUALIFICATION.md) et de
  [performance](../architecture/OBSERVABILITY_F_QUALIFICATION.md) conservent
  leur portée. Cette tranche ne rejoue pas le pilote complet sur des données
  historiques.
- **Disponibles.** Horodatages demande/démarrage/fin, états terminaux,
  code de sortie et tailles des blobs effectivement persistés. La voie
  réseau rapporte paires demandées, admises, observées, non résolues et
  non soumises, états de ports, services sondés, jobs prévus/finis/en erreur
  et durée du parcours. Les [mesures de supervision](../../argos/backend/core/observability/metrics.py)
  portent sur durée monotone, attente du superviseur et, quand disponibles,
  CPU du processus observateur et RSS maximale sur sa durée de vie.
- **Manquantes pour Nmap.** Durées monotones par étape native et temps en
  file, CPU/RSS du binaire et des auxiliaires, paquets et octets réseau,
  octets produits avant perte/troncature, coût du parsing et de la
  persistance, version de parseur et cardinalité par provenance
  (explicite, agrégée, indéterminée). Ces valeurs restent indisponibles pour
  la tranche. Le compteur `admitted_pairs` dérive de la présence du job,
  qui peut exister avant tout lancement effectif.

## Anomalies et corrections proposées

| Priorité | Anomalie | Correction à valider et critère d’acceptation |
| --- | --- | --- |
| P1 | **NMAP-01 — Faux succès de capture.** Sans `finished` ou sans son attribut `exit`, le parseur accepte le document. Une sortie bien formée peut donc être classée `completed` par le gestionnaire après un succès du processus. | Exiger un marqueur de succès explicite sur les captures nouvelles et distinguer fin du processus, complétude XML et couverture. Les deux `xfail` deviennent des tests de rejet et les observations historiques restent lisibles. |
| P1 | **NMAP-03 — XML brut perdu en cas d’arrêt.** Quand le worker restitue des octets avec un état non réussi, le gestionnaire garde stderr et l’état terminal mais omet stdout. Reproduit en échec, timeout et annulation. | Conserver seulement la part disponible et bornée avec état de capture explicite, empreinte et motif d’absence ou de troncature. Garder les sorties partielles hors des observations confirmées. Vérifier l’atomicité et le respect des plafonds. |
| P2 | **NMAP-02 — Erreur de parsing non uniforme.** Une adresse IP XML invalide propage un `ValueError` natif au lieu de `NmapParseError`. | Normaliser l’erreur, sans répercuter la valeur brute dans les motifs exposés. Vérifier également l’état, le protocole et les champs numériques malformés dans le futur contrat strict. |
| P2 | **NMAP-04 — Décision non rattachée au job.** La politique est journalisée, mais le lecteur Pentest ne peut pas identifier quelle décision a autorisé le lancement. | Lier l’identifiant de la décision applicable à la demande/l’exécution. Vérifier le mandat et la phase correspondants et garder `unavailable` pour les archives sans lien. |
| P2 | **NMAP-05 — Filiation Recon incomplète.** La projection Recon ne restitue pas le reçu Nmap et la vue Web ne résout pas la mission IP distincte. Le résumé Web ne donne pas les compteurs d’omission de la voie réseau. | Ajouter une référence au reçu vérifié dans le périmètre autorisé. Définir la restitution des ports non résolus. Tester mission identique, mission IP explicitement autorisée et accès refusé. |
| P3 | **NMAP-06 — Coût et identité insuffisamment projetés.** Les mesures disponibles concernent surtout le superviseur. Les informations de format XML et de parser ne sont pas projetées avec une provenance explicite. | Versionner les métadonnées utiles sur les nouvelles captures. Distinguer job admis, effectivement lancé et couverture observée, puis mesurer durée et volumes par job. Déclarer les autres mesures indisponibles tant qu’aucune source bornée ne permet de les attribuer au binaire. |

L’ordre proposé est de corriger d’abord la décision de complétude et la
conservation de preuve, puis la filiation des vues, puis les métriques.
La validation de ces changements devra vérifier les reçus et décodeurs
historiques en lecture, sans recalcul rétroactif des empreintes ni migration
des données existantes. L’audit ne nécessite aucune modification du runtime.

## Vérification

Les suites de qualification excluent les modes hôte optionnels et utilisent
des fixtures synthétiques. Aucun scan Nmap, profil actif, essai hôte réseau,
rejeu des archives privées ou mesure de coût du binaire n’a été effectué.

```bash
python -m pytest -q -rx tests/test_nmap_qualification.py \
  tests/test_execution_manager.py -k nmap
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/pyright
git diff --check
```

| Vérification | Résultat |
| --- | --- |
| Fixtures, Python 3.14.6 | 12 réussites, 3 écarts attendus (`xfail`), 28 désélections |
| Fixtures, Python 3.12.15 | 12 réussites, 3 écarts attendus (`xfail`), 28 désélections |
| Suite régulière, Python 3.14.6 | 1 545 réussites, 122 ignorés, 3 `xfail` |
| Suite régulière, Python 3.12.15 | 1 545 réussites, 122 ignorés, 3 `xfail` |
| Ruff, formatage, Pyright, liens locaux, `git diff --check` | Réussite, 269 liens locaux et ancres contrôlés dans les quatre documents modifiés |

## M4.3d.1.1 — Qualification des corrections

**Validation hors ligne le 1er décembre 2026.** La validation couvre
les fixtures et processus synthétiques consignés dans ce bilan.

### Phase A — Fiabilité

Le parsing d’une nouvelle capture exige une unique section `runstats`
et un unique `finished exit="success"`. La complétude XML reste distincte
de la couverture des ports. Les adresses invalides et champs numériques
malformés du corpus lèvent `NmapParseError`. Les trois `xfail` de l’audit
deviennent des tests de rejet ordinaires.

Le gestionnaire conserve les préfixes effectivement reçus, même si le
processus ou le worker a échoué, expiré ou été annulé. Les plafonds restent
2 000 000 octets pour stdout et 65 536 pour stderr. Les reçus couvrent
ces octets et les observations normalisées restent réservées aux jobs
terminés avec succès. Après perte du processus, une récupération ne peut
pas recréer les sorties qu’il n’a pas remises au gestionnaire. Les reçus
antérieurs relisent leurs observations persistées sans reparsing.

### Phase B — Traçabilité

Le reçu terminal distingue la décision de prévalidation de celle relue
avant l’exécution. Seul l’identifiant de la seconde est attaché au reçu.
L’empreinte de cette liaison est enregistrée dans la même transaction que
le reçu. La projection vérifie la mission, la cible, l’action, le verdict
et l’intervalle temporel du job avant de publier la référence. Les reçus
antérieurs et les archives dépourvues de la décision restent lisibles avec
un lien indisponible. Le format et les empreintes des reçus de base restent
lisibles par les décodeurs historiques.

Recon vérifie la référence au reçu auprès du store propriétaire, avec
comparaison d’empreinte et d’état, dans le périmètre de la mission lue.
Dans un parcours Web associé à une mission IP distincte, la vue Web garde
la référence indisponible et le lecteur autorisé consulte la preuve dans
la vue IP. Une autorisation portant sur les deux missions permet de lire
les deux vues séparément. L’inventaire Lifecycle reprend la filiation
vérifiée dans le même périmètre et l’API de résultats filtre également les
reçus par mission. Le résumé du pipeline comptabilise les ports demandés,
observés et non résolus à partir du plan et des observations normalisées.

### Phase C — Observabilité

Les nouveaux reçus peuvent porter des métadonnées versionnées et une
empreinte liée au reçu de base. Observability publie la révision du parseur,
les versions numériques déclarées par le registre ou rapportées dans
l’en-tête XML validé et, si le profil la contient, l’empreinte du binaire
prévu. Le format XML conserve la largeur du champ mineur, comme dans
`1.05`. Les valeurs sont typées et aucun texte brut issu du XML n’est
recopié dans la vue. Data Lifecycle restitue la référence vérifiée
des métadonnées dans la même mission.

| Mesure ou état | Source et limite |
| --- | --- |
| Durée supervisée | Horloge monotone autour de l’appel au worker ou du lancement et de la collecte du processus local. Inclut la supervision et éventuellement l’initialisation. |
| Octets stdout/stderr persistés | Longueur des préfixes conservés après retour ou collecte. Un indicateur signale le dépassement du plafond de persistance ou la saturation du plafond du worker. Zéro est mesuré seulement quand une capture vide a été collectée. |
| Job admis, résultat observé | Le job persisté représente l’admission. Le reçu indique si la supervision ou la collecte a été mesurée. La voie isolée ne mesure pas l’instant exact de lancement de Nmap. |
| Valeurs indisponibles | Les suites ne démontrent ni durée native du binaire, ni CPU ou RSS enfants, ni paquets ou octets sur le réseau. Aucun total avant troncature ni mesure historique rétrospective n’est déduit. |

Une sortie interrompue garde son état terminal, sa preuve brute bornée
et ses mesures de collecte, avec aucune observation de port confirmée.
Les tests vérifient également le dépassement du plafond de sortie,
la distinction entre zéro et indisponible, le refus d’un reçu modifié
et le cloisonnement des vues par mission.

### Vérifications des corrections

| Vérification | Résultat |
| --- | --- |
| Régressions ciblées A | 136 réussites, 14 tests hôte ignorés |
| Régressions ciblées B | 86 réussites |
| Régressions ciblées C | 55 réussites |
| Lecture croisée de reçus entre `575fdf0` et M4.3d.1.1 | Les deux lecteurs relisent le reçu de base de l’autre version avec la même empreinte, sur SQLite synthétique ouvert en lecture seule. |
| Python 3.14.6, suite régulière | 1 554 réussites, 122 ignorés, aucun `xfail` |
| Python 3.12.15, suite régulière | 1 554 réussites, 122 ignorés, aucun `xfail` |
| Ruff, formatage, Pyright, liens locaux, `git diff --check` | Réussite, 272 liens locaux et ancres contrôlés dans quatre documents |

Les commandes de suite régulière suivent le protocole de l’audit
avec `ARGOS_TEST_NETWORK`, `ARGOS_TEST_ISOLATION` et
`ARGOS_TEST_BROWSER` désactivées. Tous les essais Nmap utilisent du
XML de fixture ou des processus synthétiques. Le confinement de l’hôte,
les scans actifs et le coût propre du binaire restent hors qualification
dans M4.3d.1.1.

La [revue M4.3d.1.2](NMAP_CAPABILITY_REVIEW.md) documente la suite
de l’étude sur les formats et données Nmap.
Le [bilan M4.3d.1.4](NMAP_EXTENDED_XML_QUALIFICATION.md) couvre le
prototype de lecture étendue sur cette base.
