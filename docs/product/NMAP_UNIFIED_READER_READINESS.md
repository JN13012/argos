# M4.3d.1.8.2 — Performance et préparation de la migration Nmap

**Qualification et seuils validés hors ligne.** M4.3d.1.8.1 est
validé fonctionnellement. Le commit de départ
`0ebf368d593f2d6e11b7ec80d48372a33d357a4c` passe les jobs Python 3.12,
Python 3.14 et frontend/navigateur en CI.
[CI du commit de départ](https://github.com/JN13012/argos/actions/runs/46842289276) ·
[Campagne originale .1.8.1](NMAP_UNIFIED_READER_PERFORMANCE.md) ·
[Qualification de la parité .1.9](NMAP_CONSULTATION_PARITY.md)

## Arbitrage approuvé

Le comparateur qui décide du passage est `e00dc12`. Son lecteur
canonique applique les mêmes garanties, y compris dans l’adaptation
`ScanObservation` exercée hors runtime. `60dcd27` reste comparé dans
chaque bloc. Ses écarts documentent l’écart de coût historique et, sur
l’adaptation, les contrôles supplémentaires détaillés en .1.8.1.
Ses résultats antérieurs et leurs verdicts restent consultables.

La médiane et le p95 gardent tous les seuils relatifs .1.7. Le plafond
est `1,15 × référence + 0,10 ms` pour la latence isolée et le CPU,
`1,15 × référence + 0,25 ms` pour la latence intégrée et
`1,15 × référence + 1 Mio` pour le pic RSS. Sur le XML dense, le
p95 de l’adaptation doit aussi être ≤ **100 ms** pour la latence
et le CPU, à froid et à chaud. En consultation chaude, sérialisation
incluse et transport exclu, le p95 reste ≤ **4 ms** à 32 ports et
≤ **175 ms** en dense. La limite de projection reste **1 Mio**.
Les critères de fidélité, d’intégrité, de refus et de cloisonnement
continuent de s’appliquer dans leur intégralité.
[Contrat .1.7 avec amendement .1.8.2](NMAP_QUALIFICATION_CONTRACTS.md#amendement-m43d182)

## Origine de la médiane à froid sous Python 3.12

Avec le harnais de `0ebf368`, les échantillons sont pris dans un
enfant créé par `fork` pour chaque lecture. L’enfant hérite des
générations, compteurs et objets alloués par le worker. Le worker
accumule des allocations entre échantillons. Dans la petite fixture
à froid, le seuil de génération 0 est franchi pendant la lecture des
enfants tant que les compteurs du parent sont proches de ce seuil.
Avec un compteur de génération 1 déjà à 11 et un seuil à 10,
c’est la génération 1 qui est collectée. Les workers historiques
et équivalents démarrent avec des compteurs différents du candidat,
et le compteur du parent retombe à des rangs différents. Les blocs
appariés ne suffisent donc pas à égaliser l’état initial du GC.

Rejeu sur Python 3.12.15, CPU 8, 60 blocs. Une sonde de diagnostic
relève les compteurs hérités via `gc.get_count()` et mesure les
événements `start` / `stop` de `gc.callbacks` au CPU, du même
chronomètre que la lecture. Elle couvre d’abord l’héritage original,
puis applique `gc.collect()` avant d’armer les callbacks et de
démarrer le chronométrage. La collecte automatique reste active.

| Sondage | Échantillons avec collecte de génération 1, candidat / équivalent | CPU médian candidat / équivalent (ms) | Porte équivalente |
| --- | ---: | ---: | --- |
| Héritage du parent | 38 / 11 | 5,14 / 2,78 | Échec médian latence et CPU |
| État initial égalisé | 0 / 0 | 1,42 / 1,42 | Réussite |

Sur les enfants qui déclenchent la collecte de génération 1,
celle-ci coûte 3,30 ms CPU de médiane au candidat et 3,92 ms
au témoin. Les ruptures sont après les enfants 38 et 11
respectivement. Sans sonde, la nouvelle reproduction avec le
harnais d’origine confirme l’écart médian et les ruptures aux
mêmes rangs. Les mesures précédentes et cette reproduction restent
dans les relevés. La correction est une collecte complète pour
chaque enfant du banc, avant les mesures et avant les cinq lectures
de préparation du mode chaud. Cela fixe l’état d’entrée du
collecteur et mesure le travail GC que la lecture peut elle-même
déclencher. Le pic RSS reste celui du processus entier et le
banc conserve aussi le RSS au départ de la lecture. Ce protocole
mesure un début de lecture avec état contrôlé, avec le code et
les entrées déjà chargés par le harnais.
[Banc apparié](../../benchmarks/recon_v2/nmap_extended.py)

Cette expérience attribue l’écart médian au coût hérité du harnais.
Elle ne mesure pas la latence du GC d’un service en charge. La
qualification .1.12 doit conserver la collecte automatique avec
des lectures concurrentes et mesurer le service dans ses conditions
d’exploitation. Aucun gain du lecteur en production n’est revendiqué
par ce changement. Les sources du lecteur canonique et le runtime
gardent les mêmes empreintes qu’en `0ebf368`.

Le test supplémentaire intercale des sous-arbres ignorés contenant
des éléments `host`. Il vérifie l’empreinte des octets, le diagnostic
unique, l’ordre des véritables hôtes et le sélecteur d’un état de port
explicite. Les tests existants couvrent les bornes, notamment attributs,
profondeur, éléments et texte UTF-8 dans les sections ignorées, la
priorité d’un refus structurel après `runstats`, XInclude, les données
après la fin et le décompte d’hôtes fermés sur interruption.
[Témoins du lecteur](../../tests/test_nmap_extended.py) ·
[Oracles indépendants](../../tests/test_nmap_contracts.py)

## Réinterprétations et partage du modèle

| Trajet | Lectures effectives et possibilité de réutilisation |
| --- | --- |
| Capture par `ExecutionManager`, `AuthorizedNmapRunner` ou `NmapRunner` | L’exécution interprète une fois par capture sur son propre chemin. Les trois entrées sont des voies distinctes. Les résultats appris ou stockés sont des `ScanObservation`; un appel de consultation étendue de cette même preuve l’interprète de nouveau, cette fois par le lecteur canonique et avec son contexte vérifié. |
| CLI privé et résumé API d’archive | Chaque consultation vérifie la source et appelle `project_archive`, qui lit le XML une fois par requête. Deux demandes du même reçu, même si elles s’adressent à des interfaces différentes, reconstruisent chacune le modèle. Le résumé expurgé est une projection de la vue privée créée dans le même appel. Cette construction de champs intermédiaires a un coût de projection, sans seconde lecture XML. |
| Rapports de mission, inventaire réseau, Fingerprinting, Mapping et revue | Ils consomment des observations et des références déjà sérialisées. L’inventaire compare les observations stockées avec le rapport. Pas de réinterprétation XML par ces consommateurs. La future entrée canonique de Mapping pourra partager un modèle déjà établi dans une même opération autorisée. |
| Observability et Data Lifecycle | Observability lit et vérifie les reçus propriétaires et réutilise leurs champs. Data Lifecycle inventorise les autorités détenues et vérifie les archives, avec restitution des reçus par leurs lecteurs propriétaires. La vérification d’empreintes des octets est un contrôle distinct. Elle ne produit pas de faits XML et reste requise même si une valeur dérivée existe. |
| Tests, oracles, bancs | Les lectures répétées servent à comparer les sorties et à mesurer la dispersion. Elles ne démontrent pas une fréquence de doublons en exploitation. |

[Runtime historique](../../argos/backend/attack/pentest/execution_manager.py) ·
[Projection archive](../../argos/backend/attack/pentest/nmap_extended.py) ·
[CLI archive](../../argos/archive_cli.py) ·
[Vues API](../../argos/backend/api/routes/results.py) ·
[Rapport réseau](../../argos/backend/attack/recon/network.py) ·
[Événements Pentest](../../argos/backend/attack/pentest/observability.py) ·
[Cycle de vie](../architecture/OBSERVABILITY_LIFECYCLE.md)

| Approche | Coût et ressources | Complexité, cohérence et intégrité |
| --- | --- | --- |
| Reconstruction à la demande | CPU, allocations et vérification à chaque consultation. Pas de RAM retenue entre les demandes et aucun disque dérivé. Les mesures unitaires ci-dessous bornent les cas qualifiés. | Compatible avec les contrôles actuels. Résultat recalculé avec la révision déclarée et les octets intacts. Adaptée aux demandes isolées; aucun état d’invalidation à synchroniser. |
| Réutilisation du modèle canonique en mémoire | Économise la répétition de la lecture et des allocations si plusieurs consommateurs participent à une opération. Prolonge la vie du modèle pendant cette opération. Une rétention interrequêtes ajouterait budget mémoire et gestion d’éviction. | Faire circuler une valeur typée produite à partir du même contexte vérifié. Chaque vue applique encore ses droits et son expurgation. Une réutilisation entre requêtes exigerait de démontrer identité, autorisation actuelle, cohérence de version et invalidation. |
| Persistance des données normalisées | Peut amortir les lectures récurrentes et faciliter l’indexation. Ajoute écritures, espace, lecture et décodage du dérivé, migration, coût de rotation et de sauvegarde. Aucun gain chiffré sans profil d’usage et qualification de concurrence. | Le dérivé devrait rester sous l’autorité du store propriétaire. Lier le dérivé au reçu, à l’empreinte brute, aux versions du modèle, du lecteur et des règles, ainsi qu’au contexte de lecture. Contrats nécessaires pour la cohérence à l’écriture, les révocations, la rétention, l’effacement, la restauration et la reconstruction après échec. La preuve brute reste la source de vérification. |

Principe commun aux outils Argos. Conserver la preuve brute et produire
une normalisation versionnée, avec sélecteurs et diagnostics. Quand une
même opération autorisée sert plusieurs consommateurs, mutualiser cette
valeur normalisée et appliquer ensuite à chaque restitution ses propres
droits. Une observation historique reste liée à la révision sous laquelle
elle a été enregistrée. Déclencher une étude d’un partage interrequêtes ou
d’une persistance seulement si des mesures d’usage montrent des relectures
répétées, leur part de CPU/RSS ou de latence, et un bénéfice net après
vérification propriétaire, coût mémoire/disque et concurrence. Le choix
actuel conserve la reconstruction à la demande. Aucun cache, store ou
champ de reçu n’est ajouté dans ce lot.
[Décision ADR 0009](../architecture/adr/0009-nmap-reader.md)

## Préparation de la migration

1. **Voies de consultation, .1.9.** Préparer des tests de parité du même
   modèle avec provenance de source distincte et une matrice des droits
   par interface. L’archive reste ouverte en lecture seule sous son grant.
   La vue mission doit vérifier mission, job, reçu, plan, profil et octets
   avec le propriétaire dans une lecture cohérente. Inclure preuve détachée,
   historique sans capture, altération, autre mission, interruption,
   saturation, révocation et reprise. Comparer les observations persistées
   de chaque version historique à leurs empreintes existantes.
2. **Voies de capture, lot autorisé séparément.** Inventorier et couvrir
   `ExecutionManager` (voie supervisée et isolée), `AuthorizedNmapRunner`
   et `NmapRunner` avec processus synthétiques. Préparer l’adaptation de
   sortie `ScanObservation` et la traduction d’erreurs à partir du
   modèle, sans traitement XML dans l’adaptation. Vérifier plan logique
   et cible effective, ordre, erreurs, complétude,
   octets conservés, révision, empreintes et décisions aval. Toute
   divergence doit être couverte par un verdict approuvé du contrat ou
   bloquer la substitution. Les limites, budgets et autorisations ne
   dépendent pas de l’interprétation du document.
3. **Retrait après validation.** Rejouer les oracles, les suites, les
   comparaisons de consommateurs et les seuils applicables à toutes les
   voies à remplacer, y compris les mesures intégrées de .1.12. Vérifier
   le chemin de retour à la version précédente par lecture de reçus
   authentiques de test, sans réparation ni réécriture. Une fois la
   bascule approuvée, supprimer le corps de `parse_nmap_capture` et
   les appels à l’ancienne logique. Migrer les symboles encore utiles
   vers le contrat partagé. La projection utilise la classe d’erreur et
   la normalisation lexicale de version. Le store de preuves et
   Observability utilisent aussi cette dernière. Le gestionnaire dépend
   de la révision d’interprétation et de la borne d’entrée. Un éventuel
   alias API conserve un contrat d’appel démontré et délègue au
   point d’entrée canonique. Le graphe d’appels et le paquet doivent
   montrer un seul décodage et une seule normalisation XML Nmap en
   production, sans second parseur en repli. Les comparatifs historiques
   restent attachés à des révisions épinglées.
4. **Décision de clôture distincte, .1.13.** Vérifier les portes restantes
   de provenance XML/NSE passif, Application Mapping et qualification
   intégrée. Le passage de performance hors ligne du présent lot prépare
   la migration. Les voies de mission, la concurrence et le retrait
   effectif demandent leurs propres preuves.
[Contrats de retrait](NMAP_QUALIFICATION_CONTRACTS.md#retrait-du-code-redondant) ·
[Séquence de qualification](NMAP_COVERAGE_REVIEW.md#séquence-proposée-et-décisions-de-passage)

## Reproduction et vérification

Quatre charges, cinq chemins, deux modes et 60 blocs par combinaison
et version. Les blocs alternent `60dcd27 → e00dc12 → candidat` et
l’ordre inverse. Les trois parcours partagent des empreintes d’entrée,
de reçu et de sortie sémantique identiques dans chaque bloc, sauf la
révision déclarée omise de la comparaison des sorties. Les huit
combinaisons reçu seul par version sont les contrôles de vérification.
Les empreintes des octets SQLite du banc sont également comparées
avant et après lecture.

Linux WSL2 x86_64, AMD Ryzen 7 7735HS. Campagne principale avec
Python 3.12.15 sur CPU 8 et 3.14.6 sur CPU 4. Les suites tournent
sur d’autres cœurs. La série 32 ports avec observations persistées
emploie CPU 10, une version à la fois.

```bash
mkdir -p /tmp/argos-nmap-old /tmp/argos-nmap-equivalent
git archive 60dcd27 argos | tar -xf - -C /tmp/argos-nmap-old
git archive e00dc12 argos | tar -xf - -C /tmp/argos-nmap-equivalent
taskset -c 8 python -B -m benchmarks.recon_v2.nmap_extended \
  --baseline /tmp/argos-nmap-old --equivalent /tmp/argos-nmap-equivalent
taskset -c 10 python -B -m benchmarks.recon_v2.nmap_extended \
  --baseline /tmp/argos-nmap-old --equivalent /tmp/argos-nmap-equivalent \
  --case 32_ports --view full --view summary --mode warm --populated-archive
```

Le nombre de paires, les empreintes, les mesures brutes de toutes les
variantes, les refus et les compteurs GC des sondages sont conservés.
Les résultats .1.8 et .1.8.1 gardent leurs références et leur protocole.
[Relevés .1.8.2](../../benchmarks/recon_v2/nmap_reader_readiness_samples.json) ·
[Relevés .1.8.1](../../benchmarks/recon_v2/nmap_reader_performance_samples.json) ·
[Relevés .1.8](../../benchmarks/recon_v2/nmap_unified_samples.json)

Les suites régulières conservent les essais hôte optionnels désactivés.
Les oracles et la compatibilité des reçus sont également rejoués dans
les suites Nmap, Job Store et Lifecycle ciblées.

```bash
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30 \
  tests/test_nmap_contracts.py tests/test_nmap_extended.py \
  tests/test_nmap_archive_consultation.py tests/test_nmap_qualification.py \
  tests/test_job_store.py tests/test_lifecycle_archive.py
ruff check .
ruff format --check .
pyright
pyright benchmarks/recon_v2/nmap_archive.py benchmarks/recon_v2/nmap_extended.py \
  benchmarks/recon_v2/nmap_profile.py
git diff --check
```

| Contrôle | Python 3.12.15 | Python 3.14.6 |
| --- | ---: | ---: |
| Suite ciblée, six verdicts canoniques et reçus historiques compris | 132 réussis | 132 réussis |
| Suite régulière | 1 624 réussis, 122 ignorés | 1 624 réussis, 122 ignorés |

Ruff, formatage, Pyright (y compris les bancs), contrôle des liens locaux
et `git diff --check` passent. La compatibilité et le cloisonnement sont
qualifiés sur les reçus synthétiques épinglés avec et sans métadonnées,
avec contrôles d’intégrité, de restitution CLI/API et de cycle de vie.
Les essais hôte opt-in et la qualification de concurrence ne font pas
partie de ce bilan.

## Résultats de performance

La série dédiée aux reçus qui contiennent les 32 observations historiques
passe l’ensemble des seuils relatifs face aux deux références et le plafond
de consultation absolu.

| Interpréteur | p95 archive privée (ms) | p95 résumé expurgé (ms) |
| --- | ---: | ---: |
| 3.12.15 | 3,07 | 2,97 |
| 3.14.6 | 3,52 | 3,06 |

En campagne principale, la petite fixture à froid sous Python 3.12
passe de 1,66 ms au témoin à 1,72 ms pour le candidat en latence
médiane. Le plafond relatif est de 2,01 ms. Le CPU médian passe de
1,69 à 1,72 ms pour un plafond de 2,04 ms. Les résultats sous l’état
hérité du collecteur restent publiés à côté de cette comparaison.

| Campagne principale | Python 3.12.15 | Python 3.14.6 |
| --- | ---: | ---: |
| `e00dc12`, critères relatifs et absolus applicables | 32/32 | 32/32 |
| `60dcd27`, comparatif historique aux mêmes seuils relatifs | 28/32 | 26/32 |
| Empreintes d’entrée, de reçu et de sortie sémantique et tailles identiques à .1.8.1 | 40/40 | 40/40 |

Les dépassements face à `60dcd27` concernent tous le temps de
l’adaptation `ScanObservation`. Ils touchent la petite fixture et
la fixture dense à froid et à chaud sur les deux versions, et
sous Python 3.14 la fixture à 32 ports et la capture coupée à froid.
Le p95 de latence dense à chaud est de 39,26 / 116,52 / 77,05 ms
sous Python 3.12 et de 39,83 / 117,72 / 77,13 ms sous 3.14, dans
l’ordre historique, équivalent, candidat. Les écarts historiques
restent visibles. Les seuils applicables à la décision sont satisfaites.

| Candidat, p95 (ms) | Plafond | Python 3.12.15 | Python 3.14.6 |
| --- | ---: | ---: | ---: |
| Adaptation dense à froid, latence / CPU | 100 / 100 | 77,24 / 77,24 | 84,51 / 84,32 |
| Adaptation dense à chaud, latence / CPU | 100 / 100 | 77,05 / 77,06 | 77,13 / 77,15 |
| Consultation dense à chaud, archive privée / résumé | 175 | 86,93 / 90,79 | 85,74 / 79,48 |
| Consultation à 32 ports à chaud, archive privée / résumé | 4 | 2,79 / 2,44 | 2,80 / 3,04 |

La porte de performance passe dans le périmètre synthétique du banc.
La migration du runtime et le retrait du parseur historique restent
soumis aux preuves de parité et de passage décrites ci-dessus.
