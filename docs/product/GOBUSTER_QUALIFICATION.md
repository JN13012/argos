# M4.3d.2 — Audit et qualification de Gobuster 3.8.2

**2 décembre 2026 · Audit initial validé · Tranche A soumise à validation.**
L’audit initial a été réalisé sur la base Argos `761d562`.
Les sept archives historiques retenues se rouvrent et les 309 références HTTP
Gobuster concordent avec leurs reçus et la projection API. La fidélité des
résultats natifs et l'isolation hôte restent à qualifier. L’audit initial a livré le banc de relecture. Le bilan de la
[tranche A](#bilan-m43d2-a) décrit les corrections apportées ensuite.

## Matrice et frontière d'exécution

Le [cadre de qualification](TOOL_QUALIFICATION_FRAMEWORK.md) s'applique par
voie. L'unité HTTP est une requête identifiée, liée à une mission, une
configuration et un reçu. Pour la complétude, l'unité est une entrée retenue
pour une étape et une graine. Le verdict natif par entrée reste indisponible
quand la seule donnée conservée est une empreinte de flux.

| Capacité de Gobuster 3.8.2 | Intégration Argos au SHA audité |
| --- | --- |
| `dir`, fichiers et chemins HTTP, filtrage statut/taille, contrôle de réponse générique | Seul mode monté. GET anonyme via relais privé, liste de chemins relatifs littéraux, 256 entrées et 32 Kio au plus, un thread et 120 s de plafond worker. Argos n'ajoute qu'un filtre natif de taille issu de contrôles HTTP vérifiés. |
| Options HTTP, extensions, motifs, authentification, en-têtes et comportements de redirection natifs | Aucune surface d'options native exposée. Le runtime Argos conserve sa propre décision HTTP et sa politique de redirection. |
| `dns`, `vhost`, `s3`, `gcs`, `tftp`, `fuzz` | Présents en amont et hors de la voie montée et du protocole. |
| Résultat `dir` textuel, avec chemin, statut, taille et éventuellement destination de redirection | Aucun parseur de lignes natif. L'adaptateur conserve les empreintes des flux et reconnaît un état de précontrôle dans le diagnostic. Les consommateurs utilisent les observations du relais. |

Sources amont épinglées au [commit de la version](https://github.com/OJ/gobuster/commit/e8410cad6cacf08b82e2f610055f636f0be61c40),
[version 3.8.2](https://github.com/OJ/gobuster/releases/tag/v3.8.2),
[inventaire](https://github.com/OJ/gobuster/blob/e8410cad6cacf08b82e2f610055f636f0be61c40/README.md),
[format producteur](https://github.com/OJ/gobuster/blob/e8410cad6cacf08b82e2f610055f636f0be61c40/gobusterdir/result.go),
[licence Apache-2.0](https://github.com/OJ/gobuster/blob/v3.8.2/LICENSE)
et [dépendances Go](https://github.com/OJ/gobuster/blob/e8410cad6cacf08b82e2f610055f636f0be61c40/go.mod).
Le `go.mod` du tag déclare Go 1.25, alors que le README indique 1.24
pour l'installation. La chaîne de build du binaire archivé reste à vérifier.
Les sept reçus déclarent le même SHA-256 binaire
`bef069c4233495d8b83b1fa7bc856cdd3a5bcf0cb40056f806d7698002fc8bbf`
et la version 3.8.2. L'identité observée est celle des archives.

### Acquisition, preuves et consommateurs

- Le [worker](../../argos/backend/attack/recon/tools.py) vérifie le profil
  et l'identité, transmet sa configuration en JSON privé et vérifie à nouveau
  le SHA du binaire dans le bootstrap. Le [worker réseau](../../argos/backend/core/network_worker.py)
  borne l'accès au port du [relais](../../argos/backend/attack/recon/relay.py).
  Le relais fait passer les demandes via `WebRuntime`. Le reçu HTTP est
  vérifié avant remise de la réponse. Le relais remet le statut et les
  octets retenus sous une longueur recalculée, sans propager les en-têtes de
  la cible. La taille vue par Gobuster peut donc différer de la représentation
  HTTP amont.
- [Recon](../../argos/backend/attack/recon/pipeline.py) et
  [l'énumération contextuelle](../../argos/backend/attack/recon/context_execution.py)
  réutilisent `enumerate_paths`. La couverture compte les entrées ayant une
  réponse disponible au relais, avant écriture sur le socket. Un client
  déconnecté peut donc laisser une réponse comptée sans réception attestée.
  Les filtres natifs ne retirent aucun reçu. Les contrôles et les refus
  doivent rester identifiables dans la couverture.
- Le [store Recon](../../argos/backend/attack/recon/store.py) archive le
  profil, les résumés et les références HTTP. Le reçu canonique appartient
  à [WebStore](../../argos/backend/attack/web/store.py). Application Mapping
  consomme la [frontière et les signaux HTTP vérifiés](../../argos/backend/attack/recon/application_mapping.py).
  Observability projette les faits et références Recon et Data Lifecycle
  conserve les propriétaires selon l'[ADR 0008](../architecture/adr/0008-observability-lifecycle.md).
  L'[API de résultats](../../argos/backend/api/routes/results.py) et
  l'[interface](../../argos/frontend/src/features/results/ResultsPanel.tsx)
  utilisent les états, statuts et classes dérivées. La projection API relit
  les reçus de la mission et expurge les valeurs de query, identifiants URL
  et fragments. La parité de ces champs a été mesurée sur la voie API.

## Archives, fidélité et fiabilité

Échantillon fixé aux sept SQLite M2.2.4 de la campagne initiale, des reprises
et des budgets étendus. Sources historiques conservées en lecture seule,
SHA-256 vérifié avant et après. Les résultats utilisent les reçus HTTP
propriétaires comme oracle de compatibilité de l'étape et de la projection
publique. Cela vérifie les valeurs archivées et leur filiation. La précision
et le rappel des résultats natifs ou des routes utiles restent indisponibles.
Les fixtures à oracle indépendant sont les contrats existants dans
[test_recon](../../tests/test_recon.py),
[test_context_execution](../../tests/test_context_execution.py) et
[test_results_api](../../tests/test_results_api.py). Ils couvrent notamment
remise conditionnée par un reçu, défaut de persistance, arrêt, révocation,
relecture sans rejeu et classement générique sans confirmation.

| Archive privée | SHA-256 préfixe | Entrées avec réponse / retenues | Reçus relus | État, sortie et durée d'étape |
| --- | --- | ---: | ---: | --- |
| Initiale Quick | `cd1ff7b287f6` | 16 / 17 | 19 | Partiel, 0, 29,40 s |
| Initiale Standard | `66e861aad83f` | 36 / 128 | 38 | Timeout, 125 archivé, 120,43 s |
| Initiale Deep | `37ad0dc77731` | 47 / 256 | 49 | Partiel, 0, 116,91 s |
| Reprise Standard | `3c0f68de89e4` | 49 / 128 | 51 | Partiel, 0, 106,72 s |
| Reprise Deep | `e0d9801eb34b` | 47 / 256 | 49 | Partiel, 0, 110,11 s |
| Étendue Standard | `50061731b93e` | 49 / 128 | 52 | Timeout, 125 archivé, 120,72 s |
| Étendue Deep | `1057dd042da4` | 48 / 256 | 51 | Timeout, 125 archivé, 120,39 s |

- **PASS · Filiation et projection testées.** 309/309 références vérifiées
  pour la mission, la configuration, le GET, l'empreinte d'URL, l'état,
  l'erreur, l'empreinte de preuve et la réponse. L'API restitue ces 309
  identifiants avec le même statut, état et SHA de preuve. Deux reçus
  sont sans statut HTTP, et trois sont sans empreinte de remise de corps.
  Zéro URL répétée à l'intérieur d'une même étape. La projection classe
  285 observations en SPA générique, 14 en contrôles, trois en erreurs HTTP
  et sept en non vérifiées.
- **FAIL · Filiation de calibration au format actuel.** Les sept contrôles
  historiques correspondent à leur reçu et à la longueur recalculée. Tous
  omettent `evidence_sha256` dans le résumé d'étape. Le banc les compte
  comme hérités. Le comparateur strict du parcours contextuel actuel exige
  l'objet complet et cette règle est conservée.
- **PASS · États historiques restitués.** Quatre sorties zéro s'accompagnent
  d'une couverture partielle. Trois timeouts sont distingués. Le premier
  Standard porte `relay_failed`, les deux essais étendus portent
  `cancelled` et `tool_disconnected`. Il s'agit d'observations
  historiques, avec des versions Argos et des enveloppes différentes.
- **BLOQUÉ · Fidélité native.** Sur 7/7 étapes, aucun flux brut Gobuster
  n'est disponible. Les SHA indiquent que cinq stdout et sept stderr
  différaient du flux vide. Les lignes, diagnostics et éventuelles
  suppressions natives restent inconnus. Le délai par étape couvre le
  worker et son environnement. Les CPU/RSS du producteur et l'apport
  marginal causal à la mission restent indisponibles. Les sept étapes représentent 292 réponses disponibles
  au relais pour 1 169 entrées retenues dans ces essais hétérogènes.
- **NON EXÉCUTÉ · Essais natifs et assurance hôte.** Le binaire n'a pas été
  trouvé dans le PATH, le chemin système par défaut ni l'arborescence locale
  des outils inspectée lors de l'audit initial. Le diagnostic sur le
  registre administrateur a corrigé ce point pendant la tranche A.

### Coût de relecture

Mesure séquentielle sur WSL2 Linux 6.18.58, Ryzen 7 7735HS, Python 3.14.6.
Par archive, une première lecture sur une nouvelle connexion, puis 30
répétitions sur la même connexion. Le p95 utilise le rang 29 sur 30
après tri. L'empreinte initiale lit le fichier avant les chronos et
le cache OS est donc potentiellement chaud dès la première lecture.
L'horloge est `perf_counter_ns`. Les fichiers mesurent de 1 138 688
à 1 933 312 octets. La machine n'était pas réservée à la mesure.
Chaque cellule indique première lecture / médiane / p95 en millisecondes.

| Archive | Snapshot Recon | Vérification des reçus Gobuster | Vue API de mission |
| --- | ---: | ---: | ---: |
| Initiale Quick | 3,01 / 2,09 / 2,98 | 93,47 / 76,31 / 102,82 | 595,25 / 486,95 / 560,07 |
| Initiale Standard | 1,64 / 1,85 / 2,93 | 190,32 / 151,30 / 173,91 | 501,91 / 472,80 / 539,83 |
| Initiale Deep | 1,95 / 2,18 / 3,46 | 175,01 / 192,11 / 216,30 | 634,92 / 575,08 / 656,90 |
| Reprise Standard | 2,29 / 2,20 / 2,80 | 175,28 / 184,49 / 219,07 | 556,12 / 538,12 / 610,51 |
| Reprise Deep | 2,23 / 2,28 / 4,26 | 178,17 / 190,52 / 426,62 | 516,16 / 567,91 / 1128,13 |
| Étendue Standard | 6,08 / 5,27 / 8,47 | 908,90 / 520,74 / 875,73 | 3124,31 / 2072,78 / 3199,81 |
| Étendue Deep | 3,78 / 5,68 / 7,96 | 553,82 / 504,36 / 621,86 | 2591,49 / 2073,72 / 2661,83 |

La vue API inclut les reçus de toute la mission et sa projection. Son
temps ne permet pas d'isoler le coût marginal de Gobuster. Les 217
lectures ont pris 4 min 44 s au total, avec 283,70 s de CPU cumulé et
un pic RSS de 64 908 Kio pour le processus de relecture, selon
`/usr/bin/time -v`. Ces valeurs donnent une baseline descriptive
pour les archives retenues. Une comparaison appariée et un seuil de
production restent à établir.

Le module [de relecture](../../benchmarks/recon_v2/gobuster_archive.py)
ouvre chaque SQLite stable sans sidecar, en lecture seule et sans
initialisation. Il publie les SHA complets et des agrégats. Les rapports de
mission et URLs restent privés. Reproduction sur les archives opérateur
depuis la racine du dépôt.

```bash
.venv/bin/python -m benchmarks.recon_v2.gobuster_archive \
  .argos/benchmarks/m224/{quick,standard,deep}/missions.db \
  .argos/benchmarks/m224-followup/{standard,deep}/missions.db \
  .argos/benchmarks/m224-expanded/{standard,deep}/missions.db \
  --repetitions 31
```

## Corrections proposées et préparation de la validation native

Deux tranches reprennent les acquis Nmap. Le lecteur du reçu propriétaire
reste la source commune, les épreuves hors ligne et hôte gardent leur
verdict propre, et toute évolution est comparée à entrée et garanties
égales. Le plan en deux tranches a été approuvé avec l’audit initial.

1. **M4.3d.2-A · P0 intégrité et attribution, puis P1 complétude.**
   - Aligner la validation des références sur l'ensemble des projections.
     Aujourd'hui le comparateur contextuel relie digest d'URL, réponse et
     SHA du reçu, et le rapprochement API utilise principalement l'identifiant
     et le SHA. Les champs copiés et les motifs de refus doivent rester
     vérifiables. Utiliser le lecteur HTTP existant et qualifier les
     références absentes, altérées, de mission voisine ou contradictoires.
   - Définir un rattachement d'étape typé pour contrôle, entrée, refus et
     réponse. L'API infère parfois un précontrôle de l'absence de route et
     utilise une provenance de wordlist configurée au niveau de la source.
     Le parcours historique et la voie contextuelle appliquent des
     contrôles de sélection distincts au relais. Vérifier leurs invariants
     de refus avec les fixtures et rendre l'attribution explicite.
   - Distinguer réponse disponible, remise attestée, refus, non lancé et
     inconnu. Conserver les preuves d'une interruption. Le parcours
     historique publie les correspondances en fin d'étape et le contextuel
     les enregistre au fil des réponses. Rejouer les cas de perte
     du worker hors ligne, avec conservation du reçu et sans rejeu réseau.
   - Supprimer les copies redondantes seulement après preuve de parité.
     Les résumés de réponse et états se retrouvent dans le reçu, le
     snapshot et la projection. Le rapport public reparcourt les reçus.
     L'identité binaire est également calculée plusieurs fois lors de la
     validation de profil. Mesurer chaque coût avant consolidation. Les
     données historiques manquantes restent explicitement indisponibles.
2. **M4.3d.2-B · P1 qualification hôte et P2 coût.**
   - Préflight sur l'hôte de validation. Épingler binaire et build 3.8.2,
     origine du paquet, empreintes des helpers, politique, versions de
     Python, fixture et environnement. Réutiliser le registre, le worker
     isolé et les fixtures HTTP bénignes de
     [test_recon_network](../../tests/test_recon_network.py).
   - Geler un oracle côté évaluateur pour réponse attendue, absence,
     réponse générique, redirection et interruption. Vérifier en priorité
     le cloisonnement du relais, les refus, la révocation, l'absence de
     rejeu et la filiation après arrêt, puis la parité des vues. Les
     identifiants de fixture et les attentes restent réservés à l'évaluateur.
   - Examiner sur ce corpus si une capture bornée et privée des flux
     apporte une preuve nécessaire. Qualifier accès, minimisation,
     troncature et empreintes avant toute adoption. Garder les sorties
     privées hors des vues publiques et exclure les données de cible de
     la logique de contrôle. Tester la reconnaissance actuelle de
     `wildcard_precheck`, liée au libellé de stderr et à l'état worker.
   - Figer avant campagne les budgets et seuils appariés par environnement.
     Laisser le périmètre et les limites signées de la voie actuelle en
     vigueur. Comparer les coûts de préparation, acquisition, vérification
     et projection à garanties égales. Consigner séparément p50/p95,
     CPU/RSS, requêtes refusées et rôles des contrôles. Exiger 100 % des assertions
     déterministes obligatoires et zéro fuite, faux rapprochement ou
     promotion en constat.

## Vérifications de l’audit initial

| Vérification | Résultat |
| --- | --- |
| `.venv/bin/ruff check .` et `.venv/bin/ruff format --check .` | PASS, 484 fichiers au format attendu. |
| `.venv/bin/pyright` et vérification directe de `benchmarks/recon_v2/gobuster_archive.py` | PASS, zéro erreur ou avertissement. |
| `python -m pytest -q -o faulthandler_timeout=30`, Python 3.12.15 et 3.14.6 | PASS hors sandbox, 1 681 réussis et 125 ignorés par version. Les premiers passages en sandbox ont rencontré un échec puis une attente AnyIO. |
| Même commande sur `tests/test_recon.py tests/test_context_execution.py tests/test_results_api.py tests/test_recon_wordlists.py` | PASS hors sandbox, 52 tests sous Python 3.14.6. |
| Banc Gobuster, sept archives sous Python 3.14.6 et témoin Quick sous 3.12.15 | PASS sur les références HTTP et leur projection. Contrôles de calibration historiques rapportés sans réécriture. |
| Contre-épreuves du banc sur une copie temporaire de Quick | PASS, rejet d'une empreinte Recon altérée et d'un sidecar SQLite. |
| Liens locaux et `git diff --check` | PASS, 42 liens et ancres ajoutés ou audités. |

L'assurance hôte native et la mesure des flux restent ouvertes.

## Bilan M4.3d.2-A

La [vérification commune](../../argos/backend/attack/recon/evidence.py)
relie chaque référence d'étape à la requête GET et au reçu vérifiés par
WebStore. Elle contrôle la mission, la configuration et le propriétaire
quand ces deux derniers sont consignés, puis compare les champs recopiés.
L'API et le rapport CLI refusent les références absentes, contradictoires
ou répétées. La restitution contextuelle vérifie également le groupe
du plan et les cibles de l'étape. Un ancien contrôle de calibration sans
empreinte d'étape conserve le statut `legacy_missing_digest` après
vérification de son reçu. La calibration du format courant exige
l'empreinte.

| Champ | Garantie |
| --- | --- |
| `enumeration_role` | `entry`, `control` ou `unknown`, consigné par le relais et rattaché à un index d'étape. Dans les archives anciennes, l'absence de route laisse le rôle inconnu. |
| `response_availability` | Disponibilité dérivée du reçu et de l'état propriétaire. Distingue réponse, refus, interruption, absence de dispatch et état inconnu. Un refus antérieur à la création d'une demande HTTP conserve sa trace de refus ou d'étape existante. |
| `delivery` | `socket_written` indique l'écriture complète sur le socket privé. Cet état ne prouve pas la lecture par Gobuster. Une écriture interrompue est distincte d'une remise non tentée et d'un état inconnu. |

Les reçus HTTP restent persistés avant leur remise au relais. Les références
déjà collectées restent dans l'étape en cas d'échec traité par le processus.
En cas de perte brutale, le reçu propriétaire reste consultable après son
commit. La remise ou le lien avec l'étape peuvent rester inconnus si
leur état n'avait pas été enregistré. La reprise contextuelle existante
reconstruit sa couverture depuis les reçus sans rejouer de requête.
Les références d'Observability et l'inventaire Data Lifecycle conservent
leurs garanties de lecture et de propriété propres.

Le lecteur propriétaire vérifie historique, demande, reçu et ticket dans
une seule lecture logique. L'API et la couverture contextuelle réutilisent
ce résultat au lieu de reconstruire plusieurs fois le même historique.
Les copies historiques, l'empreinte du binaire et les mécanismes
d'autorisation sont conservés. Le banc a vérifié la parité des
identifiants, statuts et empreintes sur les sept archives de l'audit.
Le nouveau classement laisse les rôles historiques indéterminés
lorsqu'aucune donnée ne les atteste.

### Préparation de la tranche B

`scripts/argos doctor` confirme Gobuster 3.8.2 dans le registre
administrateur, disponible et compatible avec l'adaptateur fixe. Le
SHA-256 vérifié correspond aux sept archives. Le diagnostic signale
des dépendances ELF disponibles et la présence des helpers réseau.
La procédure locale de la tranche B reprend le registre existant et
les fixtures bénignes isolées de la [qualification Recon](WEB_RECON.md).
Le diagnostic d'installation et les essais de relais avec transport
simulé laissent la qualification hôte native ouverte.

### Vérifications de la tranche A

| Vérification | Résultat |
| --- | --- |
| `scripts/argos doctor` | PASS, Gobuster 3.8.2 disponible, SHA-256 du registre vérifié et identique aux archives. |
| `.venv/bin/ruff check .`, `.venv/bin/ruff format --check .`, `.venv/bin/pyright` | PASS, 485 fichiers au format attendu et zéro erreur ou avertissement de typage. Le banc a aussi été vérifié directement par Pyright. |
| `python -m pytest -q -o faulthandler_timeout=30`, Python 3.12.15 et 3.14.6 | PASS hors sandbox, 1 691 tests réussis et 125 ignorés par version. |
| Tests ciblés Recon, contexte, API, Observability et Data Lifecycle | PASS, 81 tests sous Python 3.14.6. Contradictions avec empreinte Recon recalculée, références manquantes ou dupliquées et références vers une autre mission refusées. |
| `tests/test_context_relay_host.py`, opt-in sur le socket loopback local | PASS, deux essais du relais avec transport HTTP simulé. Refus hors plan et des doublons, plafond de requêtes et trace de remise vérifiés. |
| Banc Gobuster, sept SQLite et trois lectures par archive sous Python 3.14.6 | PASS, 309 références et sept contrôles historiques relus. Les empreintes des archives sont stables. |
| `scripts/argos recon report` sur sept copies SQLite privées | PASS, contenu des sources et des copies identique avant et après lecture. |
| Liens locaux et `git diff --check` | PASS. |

La tranche A s'arrête pour validation. L'exécution du binaire en environnement
isolé et la qualification des performances natives relèvent de la tranche B.
