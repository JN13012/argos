# M4.3d.0-F — Qualification et performances

La CI E du SHA `1f60049` est terminée avec succès sur Python 3.12,
Python 3.14 et le frontend/navigateur. Le lot E est accepté sur son
périmètre testé. [CI du lot E](https://github.com/JN13012/argos/actions/runs/46453530513)

## Validation de clôture

Le lot F est validé fonctionnellement sur son périmètre testé, avec
réserves de performance. Le chantier M4.3d.0 est clôturé dans le cadre
de l’ADR 0008, qui reste applicable. La CI du SHA
`c12ee257f3dbc1792cc415de229676579b69ee75` a terminé avec succès sur
Python 3.12, Python 3.14 et le frontend/navigateur.
[ADR 0008](adr/0008-observability-lifecycle.md) · [CI du lot F](https://github.com/JN13012/argos/actions/runs/46458730919)

- **Topologie** — SQLite partagé conserve l’autorité. La migration vers
  une base par mission est reportée.
- **Format d’archive** — `plain` reste le défaut local et `gzip` reste
  disponible en option.
- **Révisions Recon** — le coût résiduel est accepté provisoirement.
  À historique égal, le candidat F réduit le CPU médian de 18,6 %.
  Le coût total reste supérieur de 52,5 % au writer pré-C.2 dans la
  campagne F, avec des garanties de persistance différentes. Toute
  nouvelle optimisation est reportée.
- **Suite** — les dettes ci-dessous restent ouvertes. La prochaine tâche
  est M4.3d.1, en commençant par l’audit de conformité de l’adaptateur
  Nmap existant sur fixtures hors ligne et contrôlées.
  [Roadmap](../product/ROADMAP.md#objectif-et-prochaine-tâche)

La clôture a revérifié les manifestes épinglés et les 311 empreintes
dans chacun des deux emplacements historiques. L’audit des fichiers
suivis et des blobs de la tranche d’intégration n’a détecté aucun
résultat privé ni corpus binaire. Le plus gros fichier de benchmark
suivi pèse 25 515 octets.

## Protocole avant la campagne

Le stockage SQLite partagé est la référence. Les comparaisons de coût
portent sur des sorties équivalentes. Le writer pré-C.2 sert seulement à
décomposer le coût de l’historique durable. La décision de topologie dépend
aussi de la fermeture des dépendances, de l’intégrité et du retour.
[ADR 0008](adr/0008-observability-lifecycle.md) · [R&D.6 et incertitude](../research/synthesis/TARGET_ARCHITECTURE.md)

Unité d’écriture Recon, une nouvelle base et 120 enregistrements homogènes
avec 32 Kio de snapshot. Comparer la référence `1f60049`, le candidat de
persistance et le repère pré-C.2, en ordre tournant. Fixer 60 blocs. Évaluer
le plafond provisoire de +10 % de médiane CPU et p95 de durée sur les
variantes avec le même historique, et +32 Mio de RSS. Mesurer séparément
les CPU du superviseur et d'un enfant synthétique collecté avec `wait4`.
L’arbre natif de mission demeure indisponible sans observation équivalente.

À l’échelle, préparer 10 000 missions synthétiques et 1 000 000 de références
d’audit, puis 100 000 références dans une mission distincte. Mesurer une page
de 100 identités et les premières pages de 100 dossiers propriétaires, puis
la première et la deuxième page de la mission volumineuse. Budget provisoire
de 250 ms au p95 pour 100 dossiers à chaud, 5 s par lecture froide et 2 Gio
de RSS pour inventaire et plan à cette échelle. Inclure deux lecteurs
concurrents et un writer SQLite synthétique à part. Une lecture froide au
sens de ce banc ouvre un nouveau lecteur après avis Linux `DONTNEED`. La
gestion de la mémoire par le noyau et par l’hôte WSL reste observable
indirectement. Aucune purge globale du cache noyau.

Pour les archives, comparer `plain` et `gzip` sur le même extrait de
données inertes avec 30 paires alternées par format. Budgets d’essai local
de 5 s par phase pour une fixture de 8 Mio, 128 Mio de RSS et une enveloppe
disque transitoire de quatre fois la taille source plus 16 Mio. Exercer
séparément une base SQLite dépassant 64 Mio. Le support est le filesystem
ext4 de travail sous WSL. Le coût de `fsync` est inclus. La survie à une
coupure électrique et la perte de support relèvent d’une autre qualification.

P95 au rang empirique supérieur, avec publication de l’effectif, des erreurs,
des expirations et des bornes par statistiques d’ordre sous hypothèse
d’indépendance. Les blocs sur un seul hôte partagent le cache, la charge et
le filesystem. Le résultat descriptif garde cette limite. Pour 30 succès,
le rang est 29 et la probabilité théorique de manquer le vrai p95 même au
maximum est 21,5 %. Aucun p95 global n’agrège froid, chaud et contention.

## Reprise et garde

`archive-reconcile` réexamine l’objet déjà publié et reconstitue son
reçu. Pour un paquet, la vérification repasse par le manifeste,
les empreintes et les contrôles SQLite. Pour une restauration déjà
publiée, elle compare le manifeste, les fichiers, le plan de
répertoires, les modes de lecture et les invariants SQLite.

```bash
argos data archive-reconcile --workspace "$ARCHIVES" --id "$MANIFEST_ID"
argos data archive-reconcile --workspace "$ARCHIVES" --id "$MANIFEST_ID" --into essai
```

Les reçus de réussite ont une identité déterministe par état,
opération, manifeste et destination. Le reçu est d’abord écrit et
synchronisé sous un nom temporaire. Son renommage atomique fait
autorité dans le catalogue. Deux réconciliations concurrentes forment
un seul reçu de réussite. Les anciens reçus restent historiques.
Le catalogue peut aussi conserver un échec ultérieur constaté sur
une copie précédemment vérifiée.

Les tests arrêtent réellement le processus avant et après la
publication du paquet, de la restauration et de leurs reçus.
Ils injectent également une erreur de persistance de type
`ENOSPC` de part et d’autre du renommage du reçu. Avant publication,
la relance part de l’archive ou de la source admise. Après publication,
la réconciliation garde les octets et l’inode de la copie restaurée.
Les fixtures couvrent une destination en concurrence, un reçu
concurrent et une copie publiée ensuite corrompue.

Les quatre cas `e0c9b99` conservent leurs verdicts sur copies
synthétiques. Le banc Landlock ABI 7 refuse aussi une ouverture
directe `O_RDWR` avant l’appel du writer, avec un lecteur SQLite
concurrent. Les résultats concordent sous Python 3.12 et 3.14.
Les commandes d’archive restent hors activation et sans rejeu.
La garde noyau est qualifiée pour les processus du banc. Elle ne
s’étend pas automatiquement aux programmes qui ouvrent un chemin
en dehors de ce banc.

## Coût des révisions Recon

Le profil de 240 écritures relève la sérialisation canonique et
la relecture du snapshot précédent. Avant/après, les appels à
`canonical` passent de 1 199 à 720, ceux à `digest` de 719 à 240
et les projections de faits de 479 à 240. Le temps cumulé
échantillonné de `canonical` passe de 122,7 à 64,1 ms dans ce
profil. La vérification de la révision de tête est toujours
appelée 239 fois.

Le writer sérialise une fois l’entrée de révision avant son
hachage. Il garde les faits d’un seul snapshot d’au plus 1 Mio
après commit. À l’écriture suivante, il compare sous transaction
les octets et le SHA-256 relus à cette entrée. Toute divergence
repasse par le vérificateur normal. Une autre connexion d’écriture,
un échec transactionnel et une altération du snapshot sont testés.
La révision, la tête et le snapshot gardent leur frontière de
commit et leur représentation persistée.

| Writer, 60 blocs sur CPU logique 6, tmpfs | CPU médian | Durée médiane | p95 durée, rang 57 | Intervalle d’ordre indicatif, rangs 54 à 60 | Révisions | Croissance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pré-C.2 | 74,42 ms | 75,70 ms | 105,91 ms | 97,59–148,11 ms | indisponible | 32 768 o |
| Référence E | 139,42 ms | 141,99 ms | 184,62 ms | 177,45–236,10 ms | 120 | 147 456 o |
| Candidat F | 113,46 ms | 115,71 ms | 150,46 ms | 135,83–171,85 ms | 120 | 147 456 o |

Aucun échec ni expiration. Le candidat réduit de 18,6 % le CPU
médian et de 18,5 % le p95 de durée observés face au writer avec
le même historique. Le pic RSS des trois processus du banc est
58 420 Kio. Le coût demeure de +52,5 % face au repère pré-C.2 sur
cette campagne. Les sorties ayant des garanties différentes,
ce dernier écart décrit le coût total avec historique et ne se
substitue pas au comparatif à historique égal. Le +47 % de C.2
reste le résultat daté de sa fixture et son environnement.

Le superviseur synthétique mesure 77,0 ms écoulés, 72,2 ms
d’attente, 4 012 µs de CPU utilisateur et 1 757 µs système.
L’enfant direct mesuré séparément par `wait4` consomme
32 965 µs utilisateur et 18 313 µs système et atteint
58 712 Kio de RSS propre. Le CPU et le pic de mémoire de
l’arbre natif d’une mission restent indisponibles. Le résultat
de cet enfant ne permet pas de les déduire.

## Échelle, pagination et contention

Le banc d’échelle tourne sur le CPU logique 4 de WSL2
`6.18.58.1-microsoft-standard-WSL2`. L’hôte expose 16 CPU
logiques, un AMD Ryzen 7 7735HS et environ 15 Gio de RAM.
Les datasets sont sur ext4. Les 10 000 missions et le million de
références de refus synthétiques occupent 182 091 776 octets.
Le store séparé de la mission volumineuse contient 100 000
références et occupe 18 132 992 octets. Le contrôle du volume porte
sur les lignes commises. Les lectures échantillonnées sont
vérifiées par le lecteur propriétaire. Le curseur renvoie une
deuxième page de 100 faits sans doublon avec la première.

| Scénario, 30 succès chacun | Durée médiane | p95 durée | CPU médian |
| --- | ---: | ---: | ---: |
| 100 identités, à chaud | 3,36 ms | 16,73 ms | 1,40 ms |
| 100 identités, avis de froid | 7,76 ms | 51,46 ms | 4,21 ms |
| 100 dossiers propriétaires, à chaud | 606,38 ms | 742,83 ms | 600,08 ms |
| 100 dossiers propriétaires, avis de froid | 610,10 ms | 774,09 ms | 594,21 ms |
| Première page volumineuse, à chaud | 4 126,43 ms | 5 058,75 ms | 4 125,39 ms |
| Première page volumineuse, avis de froid | 4 132,64 ms | 5 476,28 ms | 4 121,04 ms |
| Deuxième page volumineuse, à chaud | 4 131,44 ms | 4 981,61 ms | 4 130,38 ms |
| Deux lecteurs de 50 dossiers, même CPU | 604,19 ms | 868,79 ms | 604,01 ms |
| Inventaire, simulation et vérification JSON | 3 856,95 ms | 4 941,59 ms | 3 856,16 ms |
| Lecteur et writer SQLite, essai séparé | 13,79 ms | 17,67 ms | 9,67 ms |

Les neuf séries principales et la série de contention donnent
300 succès, zéro échec et zéro expiration. Les mesures normales
se terminent sans censure de durée. Les p95 sont au rang 29.
Les intervalles d’ordre indicatifs sont ouverts côté supérieur
au niveau prévu. Leur borne basse est de 691 ms pour les
dossiers à chaud et de 4 436 ms pour la première page volumineuse
avec avis de froid. Les portes de 250 ms pour les dossiers à chaud
et de 5 s pour la grande première page froide sont dépassées sur
les estimations observées. L’intervalle de la grande page traverse le seuil de 5 s. Le protocole sur
un hôte ne qualifie pas un p95 de production.

Les 100 dossiers livrent 10 000 faits à environ 16 500 faits/s
à la médiane chaude. Les identités seules sont mesurées séparément.
Le curseur de la mission volumineuse refait la vérification du flux et
le coût de sa page suivante reste proche du coût de la première.
Le pic RSS du banc est de 175 316 Kio et le pic de descripteurs
échantillonné de 15. La contention admet le lecteur et bloque
les 30 captures pendant les transactions d’écriture. Aucune
capture partielle n’est publiée dans cette série.

La projection JSON indépendante utilise les 10 000 identités et
produit 13 891 481 octets d’inventaire et 9 761 063 octets de plan.
Le plan de 44 944 447 octets de D se vérifie aussi en CLI.
Un contrôle par version prend 3,38 s sous Python 3.12 et 2,19 s
sous 3.14, avec 246 236 et 253 076 Kio de RSS. Ces contrôles
ponctuels mesurent la compatibilité, avec une granularité de
chronométrage plus grossière que celle des séries d’échelle.

Pour le store de 182 Mo, l’inventaire restitue
`read_limit` et conserve la protection de l’état indéterminé.
La capture, la vérification et la restauration `plain` passent
sur ce même store avec empreintes identiques, en respectivement
1,08 s, 2,14 s et 1,94 s. Les CPU observés sont 0,77 s, 1,89 s
et 1,87 s. Le maximum alloué après restauration est de
364 212 224 octets dans le workspace en plus de la source.
Ce contrôle de capacité est une mesure ponctuelle.

## Archivage durable local

Fixture SQLite de 7 933 952 octets, 30 paires alternées, zéro
échec et zéro expiration. Les durées comprennent les appels
`fsync` sur ext4. L’allocation de l’espace inclut les blocs
des fichiers publiés et des reçus à la fin de chaque phase.
La vérification peut utiliser en plus une image décompressée
transitoire, de taille égale à la source dans ce scénario.

| Format et phase | Durée médiane | p95 durée, rang 29 | CPU médian | Maximum alloué après phase |
| --- | ---: | ---: | ---: | ---: |
| plain capture | 68,75 ms | 91,40 ms | 36,87 ms | 7 942 144 o |
| plain vérification | 76,57 ms | 99,29 ms | 46,53 ms | 7 946 240 o |
| plain restauration | 76,78 ms | 93,17 ms | 41,60 ms | 15 888 384 o |
| gzip capture | 275,34 ms | 314,74 ms | 245,84 ms | 3 977 216 o |
| gzip vérification | 94,47 ms | 140,45 ms | 64,07 ms | 3 981 312 o |
| gzip restauration | 99,49 ms | 119,40 ms | 63,94 ms | 11 923 456 o |

Le pic RSS global observé est de 64 232 Kio et le pic de
descripteurs échantillonné de 15. Les deux profils restent
dans l’enveloppe expérimentale sur cette fixture. Le paquet
`gzip` passe de 7 934 673 à 3 968 301 octets et paie un coût CPU
mesurable. `plain` reste le défaut local. Les deux copies sont des
sauvegardes locales et la restauration a été relue. La survie à la
perte du volume demande une copie et une garde indépendantes.
Aucune coupure électrique matérielle n’a été exécutée.

## Témoins, limites et recommandation

Les deux emplacements conservent 311 empreintes chacun, les
12 missions, 872 événements et 1 469 références vérifiées.
Les six triplets W6 et les projections Recon M4.3c concordent.
Six restitutions privées M3.5.10 sont relues sur les témoins
de trois archives et deux régimes. Les absences de restitution
et les preuves incohérentes gardent leur état dans les deux
fixtures de robustesse.

Pour les six missions HTTP bloquées dans le pilote, le champ
`network_run_id` lie douze cartes d’application et six
empreintes technologiques à des parcours réseau d’une autre
mission. Le lecteur propriétaire suit ce lien pour revérifier
la projection. La base unique par mission n’a pas cette fermeture
sans séparation d’autorité ou résolution fédérée attestée. Les six
missions à fermeture vérifiée passent. Le stockage SQLite partagé
est retenu comme topologie de référence et reste l’autorité de production.

| Dette résiduelle ouverte | Résultat et limite retenus |
| --- | --- |
| Lecture de 100 dossiers propriétaires à chaud | **Objectif non atteint.** p95 observé de **743 ms** pour une cible de **250 ms**. |
| Première page de la mission volumineuse | **Budget dépassé sur l’estimation observée.** p95 de **5,48 s** après avis de cache froid pour un budget de **5 s**. La page suivante revérifie elle aussi le flux. |
| Inventaire des bases dépassant 64 Mio | Inventaire limité aux métadonnées, avec état indéterminé protégé et motif `read_limit`. La capture et la restauration par blocs ont été vérifiées séparément sur la base de 182 Mo. |
| Dépendances intermissions | Six extractions sur douze restent bloquées par des références vers des parcours réseau d’une autre mission. La restauration du stockage partagé conserve la parité des douze témoins. |
| Mesures des ressources natives | Le superviseur et un enfant direct sont mesurés séparément sur fixture. L’arbre natif de mission, la concurrence des superviseurs et les pics conjoints restent indisponibles. |
| Protection contre la perte du support | La sauvegarde locale et sa restauration sont qualifiées sur ext4 sous WSL. La perte de volume, la panne physique et la garde d’une copie indépendante restent à qualifier. |
| Limites de Landlock | La protection est démontrée pour le protocole de qualification et les processus supervisés sous ABI 7. Une ouverture par un programme externe hors de ce cadre reste hors qualification. |
| Incertitude des benchmarks | Les séries décrivent un hôte. La dépendance des blocs et le cache limitent l’inférence. Pour 30 répétitions, les intervalles au niveau prévu restent ouverts côté supérieur. Aucun p95 de production n’est qualifié. |

## Reproduire les mesures

```bash
git archive 1f60049 argos | tar -xf - -C "$BASELINE"
git archive e0c9b99 argos | tar -xf - -C "$PRE_C2"
python -B -m benchmarks.recon_v2.lifecycle_f_performance writers \
  --workspace "$SCRATCH" --repeats 60 --baseline "$BASELINE" --legacy "$PRE_C2"
python -B -m benchmarks.recon_v2.lifecycle_f_performance scale \
  --workspace "$EXT4_SCRATCH" --repeats 30
python -B -m benchmarks.recon_v2.lifecycle_f_performance contention \
  --workspace "$EXT4_SCRATCH" --repeats 30
python -B -m benchmarks.recon_v2.lifecycle_f_performance formats \
  --workspace "$EXT4_SCRATCH" --repeats 30
python -B -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
git diff --check
```

Les commandes de parité des archives, de la revue et des quatre cas
pré-C.2 sont détaillées dans le dossier E. Les résultats bruts du
lot F sont conservés dans l’espace de qualification privé du poste.
[Commandes de qualification E](OBSERVABILITY_E_QUALIFICATION.md#rejouer-les-contrôles)

| Contrôle final | Résultat |
| --- | --- |
| Python 3.12.15, suite régulière | 1 533 réussites, 122 ignorés |
| Python 3.14.6, suite régulière | 1 533 réussites, 122 ignorés |
| Ruff lint et format, Pyright, liens locaux, `git diff --check` | Réussite |

Les essais hôte optionnels ignorés dans la suite régulière gardent
leur statut. La qualification Landlock et les bancs d’archives
sont des exécutions distinctes.
