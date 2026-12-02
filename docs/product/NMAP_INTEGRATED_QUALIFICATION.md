# M4.3d.1.12 — Qualification intégrée Nmap

**Validé fonctionnellement sur périmètre synthétique, avec réserves
opérationnelles.** La [consolidation .1.13](NMAP_FINAL_CONSOLIDATION.md)
consigne le diagnostic de l’environnement et le rejeu du résumé NSE. La chaîne synthétique et la compatibilité des
trois voies de capture sont exercées. La qualification native sur hôte,
le passage des portes de performance applicables et le retrait du parseur
historique restent des décisions distinctes.

Base `aab1998e34784d24f08ab2c3216eb8facab2d16b`. M4.3d.1.11 est validé
fonctionnellement sur son périmètre synthétique.
[CI du commit de départ](https://github.com/JN13012/argos/actions/runs/46886743442) ·
[Cadre de qualification](TOOL_QUALIFICATION_FRAMEWORK.md) ·
[Oracles et seuils](NMAP_QUALIFICATION_CONTRACTS.md) ·
[ADR 0009](../architecture/adr/0009-nmap-reader.md)

## Chaîne et vérité terrain

Le service HTTP de qualification existant ouvre un socket sur
`127.0.0.1` et choisit un port éphémère. Le contrôle indépendant est un
`GET /` sur ce port, qui vérifie le code 200 et le lien HTML attendu.
Le journal de la fixture atteste une seule requête par essai. Les attentes
Nmap et HTTP du parcours sont fixées dans le test. Le port fermé simulé
est un scénario de divergence sur le même endpoint joignable. La fixture
d'interruption conserve un hôte XML fermé et attend un résultat indisponible.

| Épreuve | Verdict | Preuve |
| --- | --- | --- |
| Réponse du service HTTP bénin | PASS local | Écoute loopback et réponse indépendante sur les deux versions de Python. |
| Capture Nmap native et HTTP signé dans le runtime isolé | BLOQUÉ | Binaire `nmap` et `slirp4netns` absents du PATH et des chemins attendus. `nft` est présent sous `/usr/sbin`. Le test HTTP signé existant, lancé seul en opt-in, a échoué avec `isolation_unavailable` avant échange. Identité et version du binaire Nmap, privilèges, confinement effectif, durée/CPU/RAM natives, trafic et coût total natif restent indisponibles. |
| Capture simulée → preuve → normalisation → stockage | PASS synthétique | Frontières d'exécution doublées dans les tests. Admission signée, liaison de la cible logique à la cible effective, états terminaux, SHA-256 du XML et du reçu vérifiés. Octets partiels conservés. |
| Stockage → Application Mapping → rapport | PASS synthétique | Les trois cas conservent le 200 HTTP indépendant. Seule l'ouverture explicite donne une correspondance inférée à deux sources. Le rapport recalculé égale la carte enregistrée. Les six oracles Mapping existants couvrent également le filtrage, l'inconnu et l'adresse différente. |
| Consultation mission → archive restaurée | PASS synthétique | Même projection hors identifiant de source, reçus et octets identiques, refus d'une autre mission sans droit d'archive, même carte et même rapport après restauration. Les contrôles existants couvrent l'altération, la saturation et l'absence de preuve. |
| Preuve dans Observability et Data Lifecycle | PASS synthétique | Le même reçu reste associé à la décision signée, aux octets et aux mesures attestées. Le rejeu du gestionnaire et de la restauration confirme les références vérifiées. |

Les missions et preuves HTTP du scénario intégré passent par les stores
réels avec un échange HTTP synthétique. Le `GET` indépendant sert de
contrôle local. Les deux transports ont des résultats de qualification
distincts. Les mesures de ce lot ne comportent aucune exécution du binaire
Nmap ni de NSE.
[Test intégré](../../tests/test_nmap_integrated.py) ·
[Tests de cartographie](../../tests/test_application_mapping.py) ·
[Consultation et restauration](../../tests/test_nmap_archive_consultation.py)

## Performances et intégrité des lectures

### Chaîne synthétique

Suivre la durée et le CPU du processus par étape avec des horloges monotone
et CPU, et le maximum RSS du processus de test Linux en Kio. Les temps
de vérification, transition SQLite et normalisation sont imbriqués dans
les temps des opérations, donc non additifs. La durée totale commence
après la mise en place des missions et s'arrête au premier rapport vérifié.
La prise d'archive avec restauration et sa consultation sont
chronométrées hors de ce total. La supervision instrumentée comprend le contrat
d'appel du worker synthétique. Le RSS inclut Python et pytest.

| Composant | Python 3.12 mur / CPU (ms) | Python 3.14 mur / CPU (ms) |
| --- | ---: | ---: |
| GET loopback réel et validation du corps | 2,43 / 2,88 | 1,94 / 1,93 |
| Parcours synthétique total | 231,09 / 190,46 | 204,60 / 163,73 |
| HTTP simulé et stockage | 102,52 / 102,32 | 88,54 / 88,38 |
| Capture simulée, supervision et stockage réseau | 84,66 / 45,08 | 76,76 / 36,16 |
| Transitions JobStore | 2,44 / 2,44 | 1,81 / 1,81 |
| Normalisation pendant la capture | 0,27 / 0,29 | 0,21 / 0,21 |
| Relectures vérifiées du reçu, cumulées par scénario | 7,99 / 7,99 | 6,15 / 6,16 |
| Construction de la carte | 20,75 / 20,71 | 16,57 / 16,57 |
| Consultation mission | 2,61 / 2,56 | 2,43 / 2,43 |
| Résumé public et sérialisation | 0,09 / 0,09 | 0,06 / 0,06 |
| Rapport vérifié | 20,58 / 20,54 | 16,19 / 16,14 |
| Capture d’archive et restauration | 14,39 / 14,37 | 9,59 / 9,58 |
| Consultation de l’archive restaurée | 3,08 / 3,09 | 2,35 / 2,35 |

Médianes descriptives sur six scénarios par version, trois pour le
`GET` réel et quatre pour la normalisation à la capture. Le maximum RSS
du processus est de 89,2 Mio sous Python 3.12 et 108,1 Mio sous 3.14.
Le contrôle HTTP réel mobilise client et serveur dans le même processus.
Ces petits échantillons ne fournissent pas de p95 opérationnel.

L'instrumentation vérifie un seul décodage lors de la capture acceptée,
puis un seul décodage par reçu admissible par opération Mapping ou
relecture de rapport. La consultation mission et la consultation archive
sont des opérations séparées et reconstruisent chacune leur modèle,
y compris pour diagnostiquer une preuve partielle. Les vérifications
répétées s'appuient sur les droits et le snapshot de l'opération.
La sérialisation des annexes puis leur expurgation dans la vue publique
est un coût supplémentaire observable sur la charge NSE dense.
Aucun cache ni stockage n'a été ajouté.

### Banc apparié

Le banc existant ouvre des copies quiescentes, vérifie les vrais reçus
et sérialise la projection privée ou le résumé expurgé. Le mode
`concurrent_*` libère quatre threads ensemble après cinq lectures de
chauffe et consigne leurs temps muraux, le CPU par thread, le temps et
CPU du lot et le pic RSS commun. Chaque lot démarre dans un enfant
frais. Le même reçu et les mêmes octets sont utilisés pour les
trois comparateurs. Les sorties de chaque lot sont vérifiées octet
par octet. Chaque copie SQLite et sa liste de fichiers sont vérifiées
après la campagne. Les octets de production du lecteur sont identiques
à ceux de `aab1998`.

Campagne appariée sur Linux WSL2 x86_64 et AMD Ryzen 7 7735HS,
affinité CPU 4–7, avec Python 3.12.15 et 3.14.6. Chaque case
comporte 60 blocs alternés entre les deux témoins et le candidat.
Pour la concurrence, le p95 par lecture utilise les 240 relevés
de chaque comparaison, celui du lot ou du RSS les 60 valeurs
correspondantes. L'estimateur est le rang `ceil(0,95 × n)`.
Les plafonds de 4 ms et 175 ms s'appliquent aux lectures chaudes
unitaires. Les lectures concurrentes ont le critère relatif intégré.
Pour l'adaptation dense froide et chaude, le plafond est de 100 ms
sur le p95 mur et CPU. Aucun seuil n'a été changé.


`e00dc12` est le témoin principal de lecture à garanties équivalentes
sur les charges sans annexes nouvelles. `60dcd27` reste comparatif.
Pour les charges NSE privées, les empreintes des sorties diffèrent
par construction. Les comparaisons relatives de la vue privée sont
alors indisponibles. Les vues publiques NSE ont le même contenu,
avec davantage de travail interne dans le candidat. Les écarts
mesurés sont conservés, y compris le verdict numérique des
seuils relatifs sur cette vue.

Le témoin XML à 32 ports et le témoin dense près de 50 000 éléments
sont repris du banc .1.8.2. Le témoin NSE ajoute 128 occurrences
et 1 024 nœuds, en plus des 32 ports ouverts. L'oracle de charge
vérifie l'ordre, les sélecteurs, les clés dupliquées et les textes.
À 129 scripts, l'annexe est indisponible avec diagnostic et le cœur
reste disponible. La vue publique expurge le marqueur de contenu
privé aux deux charges et la projection reste sous 1 Mio.
[Oracles XML/NSE](../../tests/test_nmap_contracts.py) ·
[Banc apparié](../../benchmarks/recon_v2/nmap_extended.py)

### Résultats de la campagne

Le tableau donne le p95 mur / CPU (ms) / pic RSS (Mio) du candidat.
En concurrence, le temps et le CPU sont individuels et le RSS est celui
du lot de quatre lectures. Les médianes, le CPU du lot, les témoins,
les empreintes et les relevés bruts sont conservés.
[Jeu de mesures](../../benchmarks/recon_v2/nmap_integrated_samples.json)

| Charge et opération | Python 3.12 | Python 3.14 |
| --- | ---: | ---: |
| 32 ports, reçu seul | 1,43 / 1,43 / 25,19 | 1,29 / 1,30 / 28,79 |
| 32 ports, projection privée | 3,75 / 3,76 / 25,44 | 2,48 / 2,49 / 29,04 |
| 32 ports, résumé public | 3,35 / 3,36 / 25,38 | 2,68 / 2,68 / 29,04 |
| 32 ports, 4 lectures privées | 26,67 / 10,37 / 26,89 | 25,60 / 10,27 / 30,34 |
| 32 ports, 4 résumés publics | 25,38 / 9,82 / 26,89 | 25,12 / 9,93 / 30,34 |
| XML dense, reçu seul | 3,58 / 3,58 / 26,13 | 2,77 / 2,78 / 29,70 |
| XML dense, projection privée | 81,58 / 81,59 / 27,32 | 81,96 / 81,97 / 30,38 |
| XML dense, résumé public | 103,90 / 103,90 / 27,32 | 62,16 / 62,17 / 30,38 |
| XML dense, 4 lectures privées | 291,35 / 83,39 / 32,58 | 250,79 / 71,03 / 36,06 |
| XML dense, 4 résumés publics | 299,15 / 86,02 / 32,68 | 248,43 / 72,49 / 36,06 |
| NSE dense, reçu seul | 3,77 / 3,78 / 26,13 | 2,96 / 2,96 / 29,70 |
| NSE dense, projection privée | 30,60 / 30,61 / 28,48 | 20,53 / 20,54 / 33,01 |
| NSE dense, résumé public | 23,94 / 23,95 / 28,58 | 16,70 / 16,71 / 33,01 |
| NSE dense, 4 lectures privées | 126,79 / 39,12 / 39,09 | 90,43 / 28,27 / 43,88 |
| NSE dense, 4 résumés publics | 106,03 / 33,85 / 38,89 | 77,62 / 24,83 / 43,45 |
| XML dense, adaptation à froid | 78,72 / 78,70 / 23,66 | 64,61 / 64,61 / 26,62 |
| XML dense, adaptation à chaud | 77,88 / 77,89 / 23,97 | 57,36 / 57,37 / 27,07 |

Les portes absolues unitaires et d'adaptation passent sur les deux
versions. Les critères relatifs face à `e00dc12` passent pour 32 ports,
le XML dense et l'adaptation dense froide et chaude. Face au témoin
historique `60dcd27`, l'adaptation dense dépasse encore les seuils
comparatifs de latence et CPU sur les deux versions. Le p95 CPU de
la projection privée à 32 ports dépasse aussi le seuil de ce témoin
sous Python 3.12. Le témoin historique garde son rôle comparatif.

**Écart significatif sur NSE dense.** À sortie publique identique, la latence
p95 à une lecture est de 23,94 ms sous Python 3.12 et 16,70 ms sous 3.14,
contre 15,33 et 11,56 ms pour `e00dc12`. À quatre lecteurs, le p95 par
requête atteint 106,03 et 77,62 ms contre 59,21 et 46,32 ms. Les limites
relatives de latence et de CPU sont dépassées en médiane et au p95 sur
les deux versions. Le reçu seul reste stable. Pour la vue privée le
candidat sérialise 604 747 octets, contre 14 092 octets pour le témoin
sans annexe. Le plafond de 1 Mio est respecté.

Un sondage séquentiel distinct encadre `read_nmap` et
`_projection_size` pendant `project_archive`, puis chronomètre
`public_receipt_summary` avec sa sérialisation. Cinq lectures de chauffe
et vingt mesures par charge, sur CPU 2. Au sein de la projection privée,
la lecture canonique médiane passe de 0,53 à 7,47 ms sous Python 3.12 et
de 0,48 à 6,93 ms sous 3.14. Le contrôle par sérialisation de la taille
privée passe respectivement de 0,17 à 3,33 ms et de 0,18 à 4,63 ms. La
formation et la sérialisation du résumé restent près de 0,2 ms.
Cette voie effectue un seul décodage. Le coût supplémentaire vient
de la préparation de l'annexe privée en amont de l'expurgation.
L'écart doit être arbitré avant la bascule. Le cas échéant, qualifier la
restitution publique sans matérialisation privée inutile en conservant
les contrôles structurels, les diagnostics diffusables et les plafonds.
Le lot conserve les garanties et le chemin de production actuels.

## Migration et retour arrière

| Voie | Expérience synthétique | Verdict |
| --- | --- | --- |
| `NmapRunner` (lab historique) | Simuler la sortie du sous-processus. Rejouer le résultat complet et les six divergences, injecter uniquement l'adaptation de sortie canonique. | Verdicts attendus et forme de `ScanObservation` préservés sur le témoin compatible. Les divergences intentionnelles restent visibles. |
| `AuthorizedNmapRunner.execute` | Même corpus, sous mandat signé et persisté. Les deux chemins directs gardent leur contrat de retour ou d'erreur et ne produisent pas de reçu à cette frontière. | Même verdict attendu, mêmes droits vérifiés par la voie normale. |
| `ExecutionManager` | Worker synthétique traduit ou processus local doublé, parseur actuel ou candidat injecté. Succès, XML tronqué, échec producteur, délai, annulation et dépassement de sortie pour le worker traduit. Succès et refus d’un hôte incomplet pour le processus local. | Mêmes états attendus. XML et stderr vérifiés, versions XML/producteur présentes sur succès, révision 1 ou 3 explicite quand l'interprétation a lieu. Une sortie inutilisable ne confère aucune observation. |

Le test ferme le gestionnaire candidat, restaure le code de capture
historique en mémoire, rouvre la même base et lit le snapshot et le
reçu vérifié, y compris l'observation persistée. Le worker n'est ni
relancé ni rappelé. Les empreintes et les métadonnées sont comparées
par égalité du reçu vérifié. Les oracles et tests de stockage complètent
ce contrôle pour les reçus historiques. Le test valide la compatibilité
de lecture et l'absence de rejeu sur les états terminaux du corpus.
Un retour logiciel après déploiement reste à vérifier avec le futur lot
de bascule.

La recherche des imports dans le paquet repère trois appelants qui
décodent du XML. Trois autres imports consomment seulement des symboles
du contrat. `nmap_projection` reprend la classe `NmapParseError` et la
normalisation lexicale `numeric_xml_version`. `evidence_store` et
Observability reprennent la normalisation lexicale. `evidence_store`
et `ExecutionManager` reprennent aussi la limite `MAX_XML_BYTES`, déjà
définie dans `nmap_xml_input`. La suppression peut déplacer les seuls
symboles encore nécessaires sans copier la logique ni changer la version
des reçus.
[Parseur historique](https://github.com/JN13012/argos/blob/aeb6e82bf02a8400e32562d9b29df869423b46fd/argos/backend/attack/pentest/nmap_parser.py) ·
[Projection de compatibilité](../../argos/backend/attack/pentest/nmap_projection.py) ·
[Limites à l'entrée](../../argos/backend/attack/pentest/nmap_xml_input.py)

Ordre de bascule proposé, sous les portes de l'ADR 0009.

1. Rejouer le protocole et vérifier les portes encore ouvertes. Avant
   substitution du writer, figer la compatibilité du candidat avec les
   reçus nouveaux et anciens, ainsi que l'absence de migration SQL.
2. Raccorder les trois points d'entrée au même lecteur, avec un
   adaptateur de retour minimal. Porter le plan logique/effectif depuis
   le contrôle existant et réutiliser le contrat partagé d'erreurs,
   les bornes et la lecture lexicale des versions. Distinguer la
   révision d'interprétation de la version des métadonnées du reçu.
3. Vérifier la réouverture sous la révision précédente et l'absence
   de relance. En cas d'écart, revenir au logiciel précédent avec les
   preuves conservées, sans régénérer les observations.
4. Supprimer l'ancien corps de `parse_nmap_capture` et tout repli XML.
   Vérifier par le graphe d'appels et le paquet qu'il ne reste qu'un
   décodeur et une normalisation Nmap. Conserver les comparateurs
   épinglés et les résultats antérieurs.

Les bornes réseau, les reçus propriétaires et la production restent
sur leur chemin de référence. La réussite sur processus synthétiques
ne ferme ni l'assurance hôte ni les portes de performance.
[Tests des appels directs](../../tests/test_nmap_contracts.py) ·
[Transitions et reçus](../../tests/test_execution_manager.py)

## Reproduction

```bash
ARGOS_TEST_NMAP_LOOPBACK_TRUTH=1 python -m pytest -q -s \
  tests/test_nmap_integrated.py tests/test_nmap_contracts.py \
  tests/test_execution_manager.py tests/test_nmap_archive_consultation.py \
  tests/test_application_mapping.py

mkdir -p /tmp/argos-nmap-old /tmp/argos-nmap-equivalent
git archive 60dcd27 argos | tar -xf - -C /tmp/argos-nmap-old
git archive e00dc12 argos | tar -xf - -C /tmp/argos-nmap-equivalent
taskset -c 4-7 python -B -m benchmarks.recon_v2.nmap_extended \
  --baseline /tmp/argos-nmap-old --equivalent /tmp/argos-nmap-equivalent \
  --populated-archive --case 32_ports --case element_limit --case nse_heavy \
  --view verify --view full --view summary --mode warm \
  --view concurrent_verify --view concurrent_full --view concurrent_summary
taskset -c 4-7 python -B -m benchmarks.recon_v2.nmap_extended \
  --baseline /tmp/argos-nmap-old --equivalent /tmp/argos-nmap-equivalent \
  --populated-archive --case element_limit --view legacy

env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  -u ARGOS_TEST_NMAP_LOOPBACK_TRUTH python -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
git diff --check
```


## Vérifications finales

| Vérification | Résultat |
| --- | --- |
| CI du commit de départ | Python 3.12, Python 3.14, frontend et navigateur verts. |
| Ciblée avec vérité terrain, Python 3.12.15 | 118 tests réussis. |
| Ciblée avec vérité terrain, Python 3.14.6 | 118 tests réussis. |
| Suite régulière Python 3.12.15 | 1 674 réussis, 125 ignorés. |
| Suite régulière Python 3.14.6 | 1 674 réussis, 125 ignorés. |
| Ruff, formatage, Pyright et `git diff --check` | Réussite. |
| Liens et ancres de la documentation | Réussite. |

Les essais optionnels hôte et navigateur sont désactivés dans les
suites régulières. Le test HTTP isolé lancé séparément et l'état
de la voie native figurent dans la matrice.
