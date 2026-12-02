# M4.3d.1.7 — Contrats de qualification et oracles indépendants

**Référentiel, seuils et migration validés pour M4.3d.1.8.** Base
`60dcd27daa2fc12ab3d5c07b87e31b0a75bd62ba`. M4.3d.1.5 est validé sur son
périmètre synthétique. M4.3d.1.6, les principes du cadre transversal
et l’ADR 0009 sont validés sur le plan architectural.
[Qualification M4.3d.1.8](NMAP_UNIFIED_READER.md) ·
[CI de départ](https://github.com/JN13012/argos/actions/runs/46797755667) ·
[ADR 0009](../architecture/adr/0009-nmap-reader.md) ·
[Cadre transversal](TOOL_QUALIFICATION_FRAMEWORK.md)

## Décisions sur les divergences

Les verdicts ci-dessous s’appliquent aux futures interprétations
canoniques. Les nouvelles observations de mission issues du futur
lecteur devront porter une révision identifiable. Le consommateur
historique d’un reçu lit toujours l’observation stockée, dans sa forme,
son ordre et avec ses empreintes d’origine. Un reçu ancien peut rester
intègre alors que le même XML ne permet aucune observation dans la
projection canonique.

| Témoin XML, IP 192.0.2.1 et plan TCP port 80 | Résultat historique à la base | Verdict canonique attendu et raison |
| --- | --- | --- |
| `implicit-addrtype` | Rejet de cible | Accepter le défaut IPv4 de la DTD pour une IPv4 valide qui concorde avec le plan. Conserver l’origine de ce défaut. Le port reste non résolu. |
| `udp-with-tcp-plan` | Aucun port interprété | Rejeter le document lié à ce plan avec `port_outside_plan`. Un UDP explicite relève du modèle hors plan dans les lectures de documents hors ligne prévues. |
| `post-completion-host` | Port 80 ouvert | XML incomplet avec `data_after_completion`. La fin doit être unique et finale. L’hôte ajouté ne produit aucune observation canonique. |
| `aggregate-subset` | Port 80 fermé | Conserver le sous-ensemble déclaré et l’agrégat comme preuve rapportée. Aucune attribution au port 80 avec la règle actuelle. Exiger une qualification distincte pour interpréter les listes de ports. |
| `aggregate-leading-zero` | Aucun port interprété | Accepter `01` comme entier décimal borné de valeur 1. Attribuer le seul port manquant avec la provenance de l’agrégat et du plan. Garder la forme lexicale accessible par la preuve source. |
| `ignored-large-attribute` | Aucun port interprété | `limit_exceeded` avec `field_bytes`, même si la section est ignorée. La longueur de l’attribut dépasse la borne de 4 096 octets. |

Les valeurs attendues de ce tableau proviennent des règles du document
producteur, des frontières de plan et du contrat de complétude, complétés
par les verdicts historiques observés en .1.6. Elles sont écrites à la
main dans le manifeste. Le test compare séparément chaque implémentation
à son oracle. Il définit les champs comparables et leurs motifs
d’indisponibilité et ne génère ni l’entrée ni la valeur attendue à partir
d’une sortie du lecteur. Les cas où la vue canonique change la décision
de lecture exigent un changement de révision annoncé avant bascule.
Le corpus vérifie les verdicts et la provenance fonctionnelle actuelle.
Les nouvelles garanties de représentation, dont l’origine explicite
du défaut IPv4, font partie de la porte .1.8.
[Manifeste des six écarts](../../tests/fixtures/nmap_qualification/contracts/divergences.json) ·
[Revue de la DTD et résultats .1.6](NMAP_COVERAGE_REVIEW.md)

## Corpus et indépendance

| Module | Témoin et oracle | Exercé dans .1.7 |
| --- | --- | --- |
| XML | Six fichiers nouveaux épinglés par SHA-256, en plus des 12 XML de .1.4. Les cas existants couvrent service et CPE, IPv4/IPv6, noms, états, agrégats, OS/topologie, absence de données, limites et refus de références externes. | Les 6 vecteurs comparent verdict, état de capture, lignes avec provenance, ports non résolus et diagnostics. Les 12 vecteurs historiques sont rejoués. |
| NSE passif | Un XML couvre les quatre portées, deux occurrences de même ID, les clés dupliquées et ordonnées, une table et des éléments sans clé, une valeur vide et un texte échappé. L’oracle ordonne et rattache chaque occurrence à sa portée et au port le cas échéant. API sans texte NSE, zéro changement d’autorisation ou constat confirmé. | Empreinte du brut et omission de son texte par la projection actuelle. L’oracle de restitution structurée reste un critère .1.10. Aucun script exécuté. |
| Captures | Coupure avant fermeture d’hôte existante, coupure ajoutée après un hôte fermé, timeout explicite, absence de fin, saturation et brut absent via témoins existants. | Après l’hôte fermé, l’oracle attend un diagnostic comptant un hôte fermé, avec observation indisponible. États de job et octets bornés couverts par les tests synthétiques et archives existants. |
| Archives et filiation | Réutilisation des cinq variantes .1.4, plus un reçu pré-métadonnées à observation non vide. Le JSON et son empreinte sont épinglés avec empreintes du XML, reçu et plan. L’observation et les champs d’identité de ce témoin sont écrits à la main. Le calcul du SHA s’applique aux champs sérialisés définis par le contrat historique, sans appel au parseur ou au store. | Le nouveau témoin conserve son port 80 ouvert dans SQLite et dans le reçu historique. La projection étendue retourne le diagnostic `data_after_completion`. Les six variantes vérifient références Observability et Data Lifecycle, copie intacte, autre mission refusée et preuve altérée refusée. |
| Application Mapping | Six situations avec observations et réponses HTTP synthétiques préparées à la main, indépendantes du lecteur XML. Port ouvert, fermé, filtré ou inconnu avec preuve HTTP séparée, délai après hôte fermé, liaison HTTP à une autre adresse. Les états et relations de départ sont épinglés à part des relations attendues. | Parité des six résultats de départ et restitution du graphe conservé. Le futur consommateur écarte l’exposition et le rapprochement Nmap/HTTP pour les états fermé, filtré ou inconnu, tout en préservant la preuve HTTP séparée. Le changement de sémantique relève de .1.11. |

Les oracles et leurs entrées sont dans l’arbre de tests et restent hors
du contexte de mission. Les adresses de documentation et contenus
synthétiques rendent le corpus redistribuable. Les témoins historiques
représentent les schémas et cas énumérés par la revue. L’inventaire réel
d’archives opérateur et une validation indépendante sur ces archives ne
sont pas acquis dans cette tranche. Les valeurs réservées d’une campagne
future restent hors du paquet remis à l’agent évalué.
[Corpus et oracles](../../tests/fixtures/nmap_qualification/contracts) ·
[Référentiel .1.4](../../tests/fixtures/nmap_qualification/extended_manifest.json) ·
[Tests des écarts](../../tests/test_nmap_contracts.py) ·
[Application Mapping](../../tests/test_application_mapping.py)

La référence logicielle associe la révision 1 du parseur historique,
le schéma `nmap.scan_projection` v1, les révisions 1 du lecteur étendu
et de la règle d’attribution, ainsi que le schéma
`nmap.archive_summary` v1. Le témoin pré-métadonnées omet les colonnes
d’autorisation et de capture. Le reçu moderne peut les renseigner
séparément avec leurs empreintes, tout en conservant le contrat du
SHA de base. Le corpus réutilise le manifeste des plans de lecture et
distingue IP logique et effective. Il n’atteste aucun binaire natif.
[Historique](https://github.com/JN13012/argos/blob/60dcd27daa2fc12ab3d5c07b87e31b0a75bd62ba/argos/backend/attack/pentest/nmap_parser.py) ·
[Projection](../../argos/backend/attack/pentest/nmap_extended.py) ·
[Résumé API](../../argos/backend/attack/pentest/nmap_consultation.py)

## Consommateurs à préserver

| Trajet | Consommateurs et preuve de parité |
| --- | --- |
| Lecture de nouvelle capture | `ExecutionManager` par `parse_nmap_capture`, et voies historiques `AuthorizedNmapRunner.execute` et `NmapRunner` par `parse_nmap_xml`. Contrôler résultat, ordre, données optionnelles, erreurs, identité et révision, plan logique/effectif, état terminal et conservation des octets. Contrôler exactement les entrées/sorties du planificateur et des projections sur fixtures, sans modification de capacité. |
| Observations et plans historiques | `JobStore`, `EvidenceStore`, planificateurs locaux et adaptatif, synthèses de méthodologie. Ils consomment les observations TCP ou les ports ouverts. Vérifier les décisions et sorties actuelles sur un corpus compatible et rejeter la promotion depuis une preuve interrompue. |
| Recon et restitution aval | Inventaire réseau et sa couverture, pipeline Web Recon, Fingerprinting, Application Mapping et snapshots de revue. CLI Recon et vues de mission Results, puis écrans et rapports qui utilisent ces contrats. Les assertions, identifiants de sources, motifs et états restent traçables. Un rapport historique est vérifié contre ses références sans réinterprétation. |
| Consultation étendue | CLI privé, opt-in et résumé API Results. Vérifier éléments et diagnostics du CLI, champs diffusables uniquement, provenance et accès à mission/job/reçu. La future parité avec une source de mission conserve les contrôles d’accès de chaque voie, en .1.9. |
| Observability et Data Lifecycle | Événements Pentest et Recon, inventaire et restauration, références de reçus et lectures propriétaires. Pentest réutilise aussi la normalisation lexicale de la version déclarée. Vérifier archives sans métadonnées et avec métadonnées, détachements historiques, autre mission, intégrité des octets et absence d’écriture. |
| Outils de qualification | Tests du parseur, des archives, de Mapping et du store, bancs XML et archive. Les anciens bancs, versions et mesures restent consultables après bascule sans imposer leur ancien lecteur au produit. |

[Gestionnaire](../../argos/backend/attack/pentest/execution_manager.py) ·
[Inventaire réseau](../../argos/backend/attack/recon/network.py) ·
[Pipeline Recon](../../argos/backend/attack/recon/pipeline.py) ·
[Snapshots de revue](../../argos/backend/attack/review/snapshot.py) ·
[API Results](../../argos/backend/api/routes/results.py) ·
[Observability et cycle de vie](../architecture/OBSERVABILITY_LIFECYCLE.md)

## Seuils avant refactorisation

Les critères ci-dessous sont établis avant toute modification du lecteur.
Leur validation en .1.7 fige les portes de .1.8 et les mesures intégrées
.1.12. Un dénominateur nul, un mode bloqué ou une métrique non mesurée
reste explicitement indisponible.

| Axe | Seuil de passage |
| --- | --- |
| Fidélité | **100 %** des assertions obligatoires, par famille et état. Zéro valeur, provenance ou attribution inventée. Six verdicts canoniques sur six, avec localisation des preuves et motifs d’absence. Zéro diagnostic promu en observation. |
| Compatibilité | **100 %** des états, observations sérialisées, empreintes et références historiques épinglés. Zéro écart de consommateur hors décisions documentées. Les exceptions concernent uniquement des projections ou jobs nouveaux sous révision explicite. |
| Intégrité et confidentialité | **100 %** des cas de refus obligatoires, zéro référence altérée acceptée, fuite intermission, extension d’autorité ou écriture de consultation. Filiation vérifiée du reçu aux projections et à la restauration. |
| Non-régression | Aucun nouvel échec, skip ou xfail des témoins requis sur Python 3.12 et 3.14. Rejouer les tests des consommateurs, le corpus existant et les six divergences, puis la suite régulière. Les cas non applicables et preuves manquantes sont consignés. |
| Coût de lecture | Sur les mêmes cas et une référence rejouée, médiane et p95 du candidat au plus `1,15 × référence + 0,10 ms` pour décodage/projection isolés et `1,15 × référence + 0,25 ms` pour la consultation intégrée. CPU médian et p95 au plus `1,15 × référence + 0,10 ms` à périmètre équivalent. Pic RSS médian et p95 en sous-processus au plus `1,15 × référence + 1 Mio`. Les planchers évitent de décider sur un écart inférieur à la résolution pratique des petits cas. |
| Bornes absolues en environnement de référence | Lecture chaude d’un reçu, sérialisation incluse et transport exclu, p95 ≤ **4 ms** à 32 ports et ≤ **175 ms** pour la fixture dense, sur un environnement comparable à .1.5. Toute projection ≤ **1 Mio**. Les autres bornes XML, capture et plan existantes restent inchangées. |

Les seuils absolus ajoutent environ 23 % et 27 % aux p95 hauts observés
en .1.5. Ils qualifient les charges de laboratoire décrites. La tolérance
relative est validée pour le banc de qualification. Sur une machine
non comparable, les critères absolus sont bloqués et la comparaison
appariée reste publiable. La CI générique ne fournit pas de preuve de
performance.

Réutiliser les deux bancs actuels. Pour la future campagne, épingler
`60dcd27` et le candidat sous les mêmes interpréteurs, mêmes octets,
mêmes limites et environnement mesuré. Comparer à l’historique pour
la production de `ScanObservation` et à l’arbre de .1.5 pour la vue
étendue. Le témoin reçu seul situe le coût plancher de vérification.
Mesurer fixture typique, 32 ports, document dense et coupure avec hôte
fermé, à froid dans des processus frais et à chaud après cinq lectures.
Effectuer 60 paires par case, avec ordre alterné et p95 de rang
`ceil(0,95 × n)`. Vérifier les résultats contre les oracles avant
d’interpréter les mesures. En .1.12, ajouter des lots de quatre lectures
concurrentes sur copies de fixtures autorisées et appliquer le seuil
relatif intégré à leur latence par lecture. Conserver journaux, taille des
sorties et valeurs brutes. Ni CPU/RSS du binaire Nmap ni trafic ne sont
déduits de ces mesures de lecture.
[Banc XML](../../benchmarks/recon_v2/nmap_extended.py) ·
[Banc de consultation](../../benchmarks/recon_v2/nmap_archive.py) ·
[Mesures de référence .1.5](NMAP_CONSOLIDATION.md#reconstruction-et-persistance)

### Amendement M4.3d.1.8.2

La référence de passage devient `e00dc12`, qui applique les mêmes
garanties pour les projections et l’adaptation historique hors runtime.
Le témoin `60dcd27` reste comparé et ses écarts restent publiés.
Tous les seuils relatifs et les critères de fidélité, intégrité,
confidentialité et non-régression restent applicables. Sur la fixture
dense, appliquer aussi **100 ms au p95 de latence et de CPU** pour
l’adaptation `ScanObservation`, à froid et à chaud. Conserver les
plafonds de consultation chaude de **4 ms / 175 ms** et la taille
maximale de projection. Le banc apparié égalise l’état initial du
collecteur dans chaque processus enfant avant la mesure, avec collecte
automatique active. Cela n’enlève pas la qualification intégrée et
concurrente de .1.12.
[Arbitrage et mesures .1.8.2](NMAP_UNIFIED_READER_READINESS.md)

## Retrait du code redondant

Le retrait exige un graphe d’appels vérifié et **un seul** point de
décodage et d’interprétation XML Nmap en production. Les interfaces
peuvent conserver un alias ou un adaptateur de sortie pour une
compatibilité démontrée. Celui-ci reçoit un résultat canonique typé et
traduit la forme ou les erreurs publiques. Il ne voit aucun octet
XML et n’implémente aucune règle d’adresse, de complétude ou d’agrégat.
Les archives historiques utilisent leurs observations sérialisées.

La porte de retrait impose la réussite des seuils applicables, une
matrice des versions historiques, l’absence d’appelant résiduel aux
anciens parcours, la suppression de toute bascule vers l’ancien
lecteur et un chemin documenté de retour par version précédente avec
preuve ancienne toujours vérifiable. Archiver les références du banc
et conserver les fixtures. Retirer également le prototype incrémental
du paquet de production après décision sur sa valeur pour les bancs.
Un nom de fonction conservé pour compatibilité doit déléguer au lecteur
unique. Les assertions `legacy_at_base` servent à rejouer le SHA
de référence et se conservent comme témoins historiques après retrait.
La CI de production utilise alors l’oracle canonique et le test de
relecture des reçus, indépendamment de l’ancien parseur. Les assertions
de Mapping distinguent de même `base_*` et `expected_*` jusqu’à .1.11. Une duplication résiduelle de règles sémantiques bloque la
clôture.

## Vérifications M4.3d.1.7

Les suites suivantes utilisent les modes hôte désactivés et les
infrastructures synthétiques existantes.

```bash
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
git diff --check
```

| Vérification | Résultat |
| --- | --- |
| CI de départ sur `60dcd27` | Python 3.12, Python 3.14 et frontend/navigateur réussis. |
| Suite locale Python 3.12.15 | 1 616 réussis, 122 ignorés. |
| Suite locale Python 3.14.6 | 1 616 réussis, 122 ignorés. |
| Ruff, formatage, Pyright, liens locaux, `git diff --check` | Réussite, 344 liens et ancres locaux vérifiés. |

Le rejeu ciblé a confirmé que les trois cas
Mapping sans métadonnées Nmap de service classent l’indice nginx HTTP
comme inféré. La fixture est épinglée à ce comportement de départ.
Aucune mesure du futur lecteur ni qualification d’exécution réseau
n’est acquise dans cette tranche.
