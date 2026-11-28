# M4.3d.0-C.1.1 — Performances de la lecture fédérée

Périmètre identique à la [qualification C.1](OBSERVABILITY_C1_QUALIFICATION.md).
La campagne utilise six bases historiques quiescentes et trois missions
synthétiques locales. Le point de comparaison fédéré est `2525e86`.
Les mesures couvrent uniquement la lecture, la vérification et la restitution.

## Comparaisons et protocole

- **Export fédéré avant/après.** Pour chaque mission, même ordre, pages de 256,
  mêmes curseurs et mêmes octets JSON expurgés. Les signatures SHA-256 de
  l'export servent au contrôle de parité. L'ancienne lecture fait une
  consultation indépendante par page. La nouvelle utilise un parcours continu
  pour l'export complet et conserve l'API indépendante pour une page ciblée.
- **Lecteurs propriétaires / lecture fédérée.** L'opération `common` produit
  dans les deux modes le même JSON normalisé d'identités, d'états et de
  références vérifiées. La restitution complète C.1, dont le schéma porte
  davantage de champs et d'états, est mesurée séparément. La comparaison
  publiée en C.1 utilisait des sorties au périmètre différent.
- **Deux horloges.** `perf_counter_ns` mesure le temps écoulé, y compris les
  attentes. `process_time_ns` mesure le CPU utilisateur et système du processus.
  Une lecture chaude et principalement CPU peut donner deux valeurs proches.
  Le témoin de 150 ms d'attente donne 150,17 ms écoulées et 0,07 ms CPU.
  L'initialisation des fixtures, les manifestes, la préparation du cache et le
  profilage sont hors fenêtre. Le pic RSS Linux inclut l'interpréteur.
- **Froid et chaud.** Froid demande au noyau de libérer le cache des pages du
  fichier via `POSIX_FADV_DONTNEED`. Le noyau peut conserver des pages. Chaud
  précharge les octets du fichier hors fenêtre. Chaque consultation ouvre une
  nouvelle connexion SQLite. Ces termes portent sur le cache de fichiers, avec
  le même processus Python par série. Les p95 utilisent le rang empirique
  `ceil(0,95 × n)` avec au moins 30 répétitions.
- **Échelle.** Les fixtures utilisent le schéma propriétaire des décisions
  Pentest. Elles contiennent 1 000, 10 000 ou 100 000 événements avec heures
  distinctes, sans trafic ni preuve HTTP synthétisée. Les deux exemplaires de
  chaque fixture ont la même empreinte. La page médiane indépendante commence
  à `floor(N / 512) × 256`. La page médiane en parcours continu est mesurée
  quand les pages précédentes ont été consommées.

Sur l'arbre à mesurer, avec le banc de ce lot et un répertoire privé vide
pour la fixture, les commandes de référence sont les suivantes.

```bash
umask 077
python -B -m benchmarks.recon_v2.observability_performance \
  --archives .argos/qualifications --mode traversal --operation complete \
  --cache warm --repeats 30 --profile --verify

python -B -m benchmarks.recon_v2.observability_performance \
  --synthetic /chemin/prive --size 10000 --mode traversal \
  --operation complete --cache cold --repeats 30
```

Sur `2525e86`, copier uniquement le banc `observability_performance.py`
dans l'arbre isolé et sélectionner `--mode separate`. Une page isolée
utilise `--operation first` ou `middle`. Pour tester la sortie normalisée,
sélectionner `--operation common` sur les archives. Les résultats détaillés,
profils, observations SQLite et preuves de parité sont dans le dossier privé
`data/qualification/m43d-c11.H5vEFM/`.

## Diagnostic et modifications

Le profil des 12 missions historiques montre **12 ouvertures** des deux côtés.
Chaque mission tient dans une page de 256, donc l'export historique ne déclenche
aucune relecture par pagination. Le surcoût observé ici vient surtout de
l'entrée HTTP, du contrat de projection et de la restitution.

Pour 209 requêtes HTTP, C.1 relit et vérifie la chaîne 627 fois et le ticket
836 fois. L'adaptateur lisait séparément la requête, ses événements, le reçu
et le ticket. Le lecteur de reçu revérifiait la requête, la chaîne et le
ticket. La projection recalculait l'empreinte de chaque transition déjà
vérifiée. Le store résout désormais ces éléments ensemble sur la connexion
d'archive. Il conserve la vérification du calcul de l'empreinte de la chaîne,
de sa tête, de ses liaisons, du ticket et du reçu. Le reçu reste relié aux
vérifications propriétaires de redirection, de navigation, de couverture,
de résolution et de découverte. Les lectures historiques gardent leurs
interfaces. Sur la campagne, les `SELECT` passent de **4 781 à 2 900**, les
lectures de chaîne et de ticket à **209 chacune**, et les appels à
`digest` Web de **10 526 à 6 346**.

Sur les grandes missions, le second coût est la répétition de la
vérification complète à chaque page. `iter_pages` vérifie et trie une fois
tous les événements typés d'une mission avant de livrer la première page.
Il ferme la connexion avant livraison et vérifie de nouveau grant,
permissions, liens, fichiers auxiliaires et métadonnées du fichier
(périphérique, inode, taille, mtime et ctime) avant chaque page.
Une mutation détectée interrompt la livraison. L'appelant
consomme le parcours dans la même opération et sous le même grant. Une reprise
ou une consultation indépendante repasse par `read_page`, qui revalide
intégralement les sources. L'UUID dérivé est calculé une fois par objet
immuable. Les états indisponibles par défaut partagent leur valeur immuable.
La projection et les preuves restent en mémoire pendant le parcours,
avec zéro stockage persistant ajouté et aucun cache partagé entre lectures.

L'index exploratoire `(mission_id, timestamp)` sur une **copie synthétique**
fait passer le plan Pentest de `SCAN` avec tri temporaire à `SEARCH`
indexé. Sur 30 lectures complètes de la requête à 100 000 lignes, sa médiane
wall/CPU passe de **427/424 à 368/365 ms**, pour **7 155 712 octets** de plus
(+36,1 %). Une pagination SQL par horodatage seul ne respecte pas l'ordre
fédéré (UTC puis UUID logique), et une fenêtre SQL ne valide pas les
liaisons hors page. Sur 30 lectures brutes avec
`timestamp > ? ORDER BY timestamp,rowid LIMIT 256`, l'index ramène
la médiane écoulée de 36,5 à 0,32 ms en première page et de 31,7 à
0,59 ms en page médiane. Ce sondage mesure le coût SQLite de la fenêtre.
Les index existants des requêtes et événements Web sont
réutilisés. Le lot conserve les schémas historiques et choisit un seul
parcours complet, ce qui élimine les relectures dominantes.

## Archives historiques

Valeurs en millisecondes, médiane puis p95, notées **durée / CPU**.
Chaque case comporte 30 consultations complètes des 12 missions. Les
exécutions se sont déroulées sur un hôte partagé. L'écart entre durée et
CPU, surtout à froid et dans les queues de distribution, reste visible.

| Python et cache | Médiane C.1 → C.1.1 | p95 C.1 → C.1.1 | Pic RSS C.1 → C.1.1 (Kio) |
| --- | ---: | ---: | ---: |
| 3.12.15, froid | 1 177 / 1 066 → 707 / 687 | 1 598 / 1 250 → 879 / 817 | 41 732 → 41 160 |
| 3.12.15, chaud | 719 / 715 → 582 / 582 | 1 945 / 981 → 731 / 730 | 41 272 → 41 076 |
| 3.14.6, froid | 703 / 645 → 468 / 424 | 810 / 758 → 524 / 486 | 44 688 → 44 496 |
| 3.14.6, chaud | 662 / 662 → 426 / 426 | 767 / 767 → 503 / 503 | 44 700 → 44 388 |

En sortie normalisée `common` à chaud (30 mesures), propriétaires →
fédération C.1.1, la médiane durée/CPU passe de **607/607 à 490/490 ms**
sous 3.12 et de **641/617 à 504/484 ms** sous 3.14. Les p95 correspondants
passent de 777/777 à 550/550 ms et de 972/833 à 734/623 ms.
Le RSS de la fédération est inférieur de 692 et 696 Kio, respectivement.
Les objectifs provisoires de +10 % en médiane durée et CPU et +32 Mio en
RSS sont atteints sur ce corpus et cette sortie commune. L'export v1
complet a sa propre référence, car les lecteurs propriétaires ne
produisent pas cette sortie.

### Coût par poste sur l'export historique

Profil ciblé 3.14, corpus complet chaud. Méthodes et périmètres sont
indiqués car les appels propriétaires s'imbriquent. Les cumuls du
profilage incluent leur instrumentation et ne s'additionnent pas.
Les compteurs sont reproductibles. La durée du profil isolé est sensible
à l'ordonnancement de l'hôte. Le tableau précédent porte les durées
de qualification, mesurées hors profilage.

| Poste | CPU profilé C.1 → C.1.1 (ms) | Mesure |
| --- | ---: | --- |
| Ouverture | 2,7 → 2,7 | 12 appels SQLite `connect`, durée profilée 17 → 14 ms, hors vérifications de chemin |
| Requêtes SQLite | 198 → 126 | Exécution, itération et récupération des lignes, y compris PRAGMA, hors connexion. 4 781 → 2 900 `SELECT` |
| Lecture des événements HTTP | 638 → 236 | Temps inclusif de `events` ou `_event_records`, 627 → 209 chaînes |
| Lecture des événements Pentest | ~5 → ~5 | Décisions et transitions de jobs, sans la vérification du reçu natif |
| Vérification des empreintes Web | 943 → 656 | Appels `digest`, incluant la canonicalisation qui alimente SHA-256. 10 526 → 6 346 appels |
| Résolution des références | 388 → 120 | Temps inclusif des tickets, 836 → 209. Le lecteur de reçu est appelé 209 fois dans les deux modes |
| Corrélation et construction | 86 → 77 | Temps propre de l'adaptateur HTTP, incluant les comparaisons de liaisons et l'assemblage des références. Les contrôles de liaisons des stores restent compris dans leurs appels |
| Tri et pagination | 8,6 → 6,8 | Temps propre de `nsmallest` ou `sorted`. Les 872 calculs de clé sont mesurés à part et coûtent 140 à 165 ms dans ce profil |
| Expurgation | 1 726 → 1 909 | Temps inclusif de `page_view`, 872 événements restitués des deux côtés |
| Sérialisation JSON de sortie | 48 → 52 | Différence entre `export_page` et `page_view`. La canonicalisation des preuves est attribuée aux vérificateurs |

## Missions synthétiques sous Python 3.14.6

Médiane en millisecondes **durée / CPU**. Les deux colonnes s'appuient
sur les mêmes fichiers de fixture et un export de même contenu. Pour une
page indépendante, les deux versions utilisent `read_page`. Pour un export
complet, C.1 ouvre et vérifie la mission à chaque page et C.1.1 le fait une
seule fois.

| Événements | Opération | Froid C.1 → C.1.1 | Chaud C.1 → C.1.1 |
| ---: | --- | ---: | ---: |
| 1 000 | Première page | 64/63 → 50/49 | 59/59 → 53/53 |
| 1 000 | Page médiane indépendante | 66/65 → 51/50 | 65/65 → 51/51 |
| 1 000 | Complet | 257/256 → 99/98 | 254/254 → 98/98 |
| 10 000 | Première page | 418/417 → 330/329 | 411/411 → 357/357 |
| 10 000 | Page médiane indépendante | 441/439 → 384/383 | 388/388 → 348/348 |
| 10 000 | Complet | 18 082/18 078 → 1 023/1 021 | 18 703/18 697 → 1 138/1 089 |
| 100 000 | Première page | 4 526/4 525 → 5 131/5 118 | 6 416/6 413 → 5 116/5 078 |
| 100 000 | Page médiane indépendante | 6 097/6 087 → 3 595/3 588 | 6 513/6 513 → 4 403/4 395 |
| 100 000 | Complet | Voir ci-dessous → 14 193/14 094 | Voir ci-dessous → 14 762/14 702 |

À 100 000, l'export séquentiel C.1.1 a trois répétitions par état du cache.
Les écarts entre durée et CPU sur cet hôte partagé varient selon la série.
La première page à froid reste coûteuse et la médiane augmente sur la série
de 30 répétitions. L'amplitude des écarts entre séries sur ce volume limite
l'attribution de cette variation au patch.

Quelques p95 issus des séries de 30, en **durée / CPU** :

| Événements | Opération | Froid C.1 → C.1.1 | Chaud C.1 → C.1.1 |
| ---: | --- | ---: | ---: |
| 1 000 | Première page | 101/100 → 66/65 | 79/79 → 67/67 |
| 1 000 | Page médiane indépendante | 81/80 → 63/62 | 89/89 → 68/68 |
| 1 000 | Complet | 318/317 → 120/118 | 293/293 → 117/117 |
| 10 000 | Première page | 466/465 → 406/405 | 511/511 → 453/453 |
| 10 000 | Page médiane indépendante | 522/521 → 424/423 | 496/496 → 429/429 |
| 10 000 | Complet | — → 1 110/1 109 | — → 2 454/1 690 |
| 100 000 | Première page | 6 135/6 129 → 6 352/6 146 | 8 362/7 869 → 6 506/6 464 |
| 100 000 | Page médiane indépendante | 8 134/8 037 → 5 744/5 730 | 7 535/7 535 → 5 594/5 592 |

Le parcours complet C.1 à 10 000 a trois répétitions par état du cache.
En parcours continu C.1.1, la première page et la page médiane prête à
consommer prennent à chaud **50 et 15 ms**, **402 et 20 ms**, puis
**5 000 et 24 ms** pour 1 000, 10 000 et 100 000 événements. Le pic RSS
de l'export continu à chaud est respectivement **40 552, 51 768 et
144 636 Kio**. À 100 000, une page indépendante atteint environ 132 Mio
et le parcours continu environ 141 Mio. La mémoire totale comprend
aussi la lecture des décisions par le store propriétaire. La croissance
persistante des archives reste à **0 octet**.

Pour terminer la référence C.1 à 100 000, huit processus parcourent
des plages contiguës de 49 pages maximum, avec les mêmes consultations
indépendantes et sans partage de projection. `--start-page` (base zéro)
et `--max-pages` reproduisent le découpage. Les huit signatures
correspondent à celles des mêmes plages dans le parcours continu
C.1.1. Les 391 pages contiennent exactement 100 000 événements dans
chaque série. À chaud, le CPU cumulé est de **2 738 s** et le processus
le plus lent termine en **362 s**. À froid, avec un exemplaire privé
identique par processus et une demande d'éviction avant chaque plage,
ces valeurs sont **2 403 s** et **319 s**. Ces durées sont parallèles.
Elles ne mesurent ni le temps séquentiel C.1 ni un effet causal du cache.

## Garde-fous et décision C.2

La parité des **872 événements** et des **1 469 références distinctes
déclarées vérifiées** est reproduite avec les lecteurs propriétaires dans les
deux emplacements. Les **311 empreintes** des manifestes épinglés
(135 M2.7 et 176 M2.7.1) ont été revérifiées dans chacun. Les signatures
des exports C.1 et C.1.1 coïncident, curseurs inclus. Les tests couvrent
l'expurgation avec canaris, l'absence de rejeu, l'isolation des missions,
la stabilité après copie, le rejet d'une corruption avant la première page
et l'interruption après changement de fichier, de permissions ou apparition
d'un fichier auxiliaire. Les états historiques manquants restent explicites.

Les suites régulières sur l'hôte donnent **1 486 tests réussis et
122 ignorés** sous Python 3.12.15 et sous Python 3.14.6. Ruff (lint et
format), Pyright, liens documentaires et `git diff --check` passent. Les
tests ignorés conservent leurs limites de qualification historiques.

Le parcours continu est adapté aux exports locaux d'une archive quiescente.
Le coût de première page reste lié à la validation complète et sa mémoire
croît avec la mission. Le modèle de confiance C.1 reste celui d'une racine
privée contrôlée par l'opérateur. Les valeurs à 100 000 événements
qualifient des décisions historiques simples. La qualification d'une
charge Web équivalente avec reçus et des accès concurrents reste ouverte.

Pour C.2, utiliser le banc équivalent `common` et l'export fédéré comme
références distinctes. Mesurer séparément le coût des nouvelles écritures
et de leurs vérifications, avec le même contrôle transactionnel et en
conservant les refus et révisions attendus. Réserver la qualification de
volumes Web mixtes et le choix d'un mécanisme borné en mémoire à la
qualification de charge. Les conditions de périmètre, l'intégrité
propriétaire et le contrat de pagination sont des critères de conservation.
