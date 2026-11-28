# M4.3d.0-C.2 — Persistance et mesures communes

Référence `e0c9b99`. C.1 et [C.1.1](OBSERVABILITY_C11_PERFORMANCE.md)
sont validés. Les écritures restent rattachées aux stores propriétaires
selon [l’ADR 0008](adr/0008-observability-lifecycle.md).

## Écritures et frontières

| Source | Faits persistés et vérification |
| --- | --- |
| Web, refus d’admission | Le refus conserve son identifiant de séquence, mission, identifiant de tentative, code et heure. L’index mission/séquence permet la consultation par mission. La borne d’adoption utilise le compteur SQLite, y compris si des lignes ont déjà été évincées. La vue marque les refus après la borne et signale le trou historique. La transaction d’admission conserve son refus. Aucun nouveau droit ni envoi réseau n’est ajouté. |
| Recon, instantané et révisions | `recon_runs` conserve son format. Une révision contient les champs utiles changés du parcours, des étapes et des observations HTTP déjà remises à Recon. Les changements de données seules portent des empreintes et une liste vide. Les révisions successives, leurs empreintes d’entrée/sortie et la tête sont liées dans la même transaction que l’instantané. Un enregistrement identique sans nouvelle mesure ressort sans doublon. |
| Web, fin accompagnée de mesures | Le reçu historique garde son format et ses règles de réservation. Une ligne compacte de mesures est liée à l’identifiant de requête, la mission et l’empreinte du reçu. Elle est écrite dans la transaction terminale propriétaire, avec le résultat de la revalidation existante. Le volume du corps reste indisponible si le reçu final ne retient pas de réponse. |
| Recon, fin accompagnée de mesures | Le parcours CLI, l'inventaire réseau supervisé et l'exécution contextuelle attachent la mesure agrégée de leur supervision à la révision finale. Si le parcours traite lui-même une interruption, il peut sauvegarder l’état et la mesure déjà recueillie. Une récupération après perte de processus enregistre la transition effective de récupération. Son échantillon historique reste indisponible. |

Les révisions Recon identifient le parcours et le numéro de révision. Les
événements utilisent des identités dérivées de ces valeurs logiques. Une
première révision d’un instantané préexistant porte la borne `legacy_anchor`
et l’empreinte de l’instantané effectivement lu, sans événement rétrospectif.
L’adaptateur ne restitue que les changements enregistrés et accepte les
archives sans les nouvelles tables. Les champs de référence sont bornés aux
identifiants et empreintes connus. Les pointeurs HTTP et Pentest ne sont
exposés que si une ligne propriétaire dans la même mission permet de les
rattacher. Ils restent des références enregistrées. La preuve complète
relève du lecteur propriétaire. L’instantané courant contient les
valeurs privées et les motifs libres. La révision porte un code explicite
d’indisponibilité dans un delta si le motif n’est pas dans la liste positive.
Aucune copie complète d’une révision de snapshot, aucun résultat natif et
aucun corps HTTP n’entrent dans ces nouvelles lignes.

## Mesures et disponibilité

| Mesure | Unité et périmètre effectif |
| --- | --- |
| Durée | Nanosecondes monotones de la supervision de l’opération, jusqu’au prélèvement avant le commit terminal. Les horloges de décision et de budget restent indépendantes. |
| Attente | Nanosecondes des attentes explicites instrumentées. Web mesure l’attente de réservation ou d’admission sur les chemins couverts. Recon mesure l’attente de son superviseur Nmap dans le parcours CLI et réseau. L’attente native, le temps d’attente en file hors de ces frontières et l’attente contextuelle restent indisponibles. |
| CPU utilisateur et système | Microsecondes, différence des compteurs Linux `getrusage(RUSAGE_SELF)` du processus superviseur pendant la fenêtre. Inclut ses autres threads et opérations concurrentes. Ces valeurs ne s’additionnent pas entre fenêtres superposées. |
| Mémoire | Octets du maximum RSS du processus superviseur depuis son démarrage, échantillonné en fin de fenêtre. |
| Volume | Octets de corps remis par l’adaptateur HTTP avec réponse enregistrée, après une éventuelle troncature. La mesure porte sur les octets remis, sans estimation du trafic sur le fil, du corps amont ou des volumes non observés. |
| État terminal | État effectivement validé par la transaction propriétaire. Une annulation ou récupération interrompue conserve son état. |

Le contrat distingue `process`, `process_tree`, `component` et
`mission`. Les CPU et la mémoire de l’arbre natif sont explicitement
indisponibles dans ces projections. Aucun agrégat de mission n’est
produit. La collecte directe du navigateur, des processus enfants
isolés et des pics de mémoire d’un ensemble de processus reste
hors qualification. Un champ connu et non observé a une valeur nulle
JSON et une raison. Une attente instrumentée sans attente effective peut
valoir zéro. Un crash avant commit peut empêcher toute mesure terminale
sans faire disparaître les faits déjà commis.

## Arborescence

```text
argos/backend/core/observability/metrics.py   Horloge, unités, disponibilité
argos/backend/attack/recon/observability.py   Adaptateur des révisions propriétaires
benchmarks/recon_v2/observability_persistence.py  Banc d’écriture SQLite
tests/test_observability_persistence.py      Fixtures de persistance et processus
```

Les stores d’écriture et leurs tables restent à leur emplacement. Les
nouvelles tables sont des ajouts logiques créés sur les chemins d’écriture.
Les consultations d’archives restent en lecture seule. L’ancienne version
du writer HTTP réactive l’écrêtage si elle est utilisée sur la base.
Le retour à l’ancien writer Recon ne maintient pas la chaîne des révisions.
La qualification couvre la compatibilité des lecteurs et un seul
générateur d’écritures par runtime.

## Qualification locale

- Le cas de rétention inscrit **1 400 nouveaux refus** répartis également
  entre deux missions en conservant une ligne ancienne. Les 700 et 701
  lignes sont vues séparément, avec les mêmes identités au fil des pages
  et sans changement d’octets pendant la consultation.
- La limite SQLite `max_page_count` déclenche `SQLITE_FULL` sur deux
  fixtures. Les refus déjà commis ainsi que l’instantané et l’historique
  Recon précédents restent consultables. Le message d’échec d’un runtime
  HTTP conserve son comportement de mise à l’arrêt.
- Un échec injecté à l’écriture de la tête Recon annule aussi sa révision
  et son changement d’instantané. Un échec injecté à l’écriture de la
  mesure HTTP annule aussi le reçu et la transition terminale. La
  récupération de la requête conserve un état interrompu et le transport
  factice reste appelé une seule fois.
- Une sortie abrupte d’un processus synthétique entre l’écriture de l’état
  Recon et celle de la tête laisse le dernier checkpoint intégralement
  consultable. La récupération écrit une seule transition interrompue.
- Les fixtures couvrent la séparation des missions, l’absence de valeurs
  canaris, le rejet d’une chaîne de révision tronquée, le rejet d’une
  mesure rattachée à une autre mission et la récupération d’un snapshot
  antérieur à C.2. Un processus synthétique distingue la durée, le temps
  d’attente, le CPU utilisateur et système et le RSS. Une réponse retirée
  en fin d’opération n’expose pas de volume.
- Le processus synthétique avec une attente demandée de 50 ms et
  une allocation de 8 Mio a mesuré 143,13 ms écoulées, 50,14 ms
  d’attente, 76,89 ms de CPU utilisateur, 16,14 ms de CPU système
  et un pic RSS de 25 718 784 octets. Son volume réseau est indisponible.

## Mesures avant/après

Banc Python 3.14, mêmes entrées synthétiques, processus séparé par
scénario/version, médianes de sept séries. Les horloges écoulée et CPU
sont indépendantes. Les ouvertures et initialisations sont exclues des
fenêtres d’écriture. La croissance persiste après commits et inclut les
pages libres éventuelles et les index. RSS Linux est le maximum du
processus complet, interpréteur compris.

```bash
umask 077
python -B -m benchmarks.recon_v2.observability_persistence /chemin/prive/refus \
  denial --count 800
python -B -m benchmarks.recon_v2.observability_persistence /chemin/prive/recon \
  recon --count 120
```

Pour l’avant, copier le banc seul dans un arbre isolé au commit
`e0c9b99`. Le scénario de saturation logique utilise 2 400 refus. Le
scénario Recon applique 120 changements avec un snapshot de données
synthétiques de 32 Kio. La fixture HTTP utilise le même faux transport
avant/après et 24 fins de requêtes par série. Les traces et ce lanceur de
fixture sont dans `data/qualification/m43d-c2.D8iQFz/`.

Les objectifs provisoires de performance portent sur des sorties
identiques. Au-dessus de 1 000 refus, le nombre de faits conservés
diffère. Comparer les durées de ces écritures en reportant également
leur couverture.

| Série | Durée médiane avant → après | CPU médian avant → après | Pic RSS avant → après (Kio) | Croissance avant → après (octets) | Lignes d’audit conservées avant → après |
| --- | ---: | ---: | ---: | ---: | ---: |
| 800 refus, deux missions | 9,39 → 7,31 s | 1 183 → 852 ms | 34 460 → 33 416 | 102 400 → 147 456 | 800 → 800 |
| 2 400 refus, deux missions | 26,45 → 21,87 s | 3 768 → 2 539 ms | 34 960 → 34 316 | 135 168 → 430 080 | 1 000 → 2 400 |
| 120 mises à jour Recon | 1,15 → 1,22 s | 160 → 235 ms | 35 388 → 35 816 | 32 768 → 147 456 | 0 → 120 révisions |
| 24 fins HTTP sur fixture | 4,40 → 4,21 s | 2 681 → 2 554 ms | 48 004 → 47 968 | 135 168 → 151 552 | 0 → 24 mesures |

À 2 400 refus, C.2 conserve 1 200 lignes par mission et alloue en moyenne
environ 179 octets par refus (données, index et espace de pages).
Les 24 mesures HTTP totalisent en médiane 7 885 octets de JSON interne.
L’instantané final Recon reste identique. Le CPU médian de son écriture
augmente de **47 %**, au-delà de l’objectif provisoire de +10 %.
Cette série ajoute l’historique, l’ancrage et leur vérification. Les
mesures de durée et de RSS sur cette fixture donnent respectivement
environ +6 % et +428 Kio. La série de sept essais sert à estimer les
médianes. La qualification des queues de distribution relève de F.

### Non-régression sur archives

Les deux emplacements historiques conservent chacun **311 empreintes**
(135 pour M2.7, 176 pour M2.7.1). Les signatures des projections
concordent avec celles des lecteurs propriétaires sur les 12 missions,
soit **872 événements** et **1 469 références distinctes déclarées
vérifiées**. L’export complet C.1.1 et C.2 et leur sortie commune
normalisée ont chacun le même SHA-256. La lecture laisse les archives
inchangées. Les comparaisons d’origine C.1 et C.1.1 restent documentées
avec leur périmètre respectif.

La comparaison C.1.1 → C.2 utilise 30 lectures à chaud par version et
par sortie, en six séries de cinq dont l’ordre avant/après alterne
sur le même cœur. La dispersion de la première campagne non alternée
justifie ce contrôle. Les volumes sont 249 656 octets normalisés
et 2 573 518 octets pour l’export complet.

| Sortie | Médiane durée avant → après | Médiane CPU avant → après | Pic RSS avant → après |
| --- | ---: | ---: | ---: |
| Commune normalisée | 304,41 → 304,23 ms | 303,23 → 300,85 ms | 44 788 → 44 108 Kio |
| Export fédéré complet | 357,59 → 358,56 ms | 357,52 → 358,52 ms | 44 784 → 44 456 Kio |

Les suites régulières sur l’hôte donnent **1 495 réussites et
122 ignorés** sous Python 3.12.15 et 3.14.6. Les neuf tests C.2
passent aussi séparément sur les deux versions. Ruff, formatage,
Pyright, liens documentaires et `git diff --check` passent. Les
tests ignorés conservent leurs limites de qualification.

## Limites et reprise en F

La simulation SQLite couvre la saturation des pages et les échecs dans les
transactions. La coupure physique, la garantie du matériel, le partage
du disque entre processus et la contention à forte charge restent à
qualifier. Les limites de première page et de mémoire observées en C.1.1
restent ouvertes pour F. Le stockage croît avec les faits conservés.
La politique de capacité et de rétention, l’administration des archives
et le Data Lifecycle Manager relèvent des lots suivants.
