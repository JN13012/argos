# M4.3d.0-C.1 — Socle et qualification de la lecture fédérée

La [conception validée](OBSERVABILITY_LIFECYCLE.md) et
[l’ADR 0008](adr/0008-observability-lifecycle.md) cadrent ce premier socle
en lecture seule. La qualification couvre Pentest et HTTP sur archives
et fixtures synthétiques. La roadmap porte le statut du lot.
La [campagne C.1.1](OBSERVABILITY_C11_PERFORMANCE.md) reprend ce corpus
avec des sorties équivalentes et qualifie le parcours continu `iter_pages`.

## Arborescence créée

```text
argos/backend/
├── core/observability/
│   ├── contracts.py      Enveloppe v1, références, disponibilités, unités, extensions
│   ├── journal.py        Grant d’archive, connexion et pagination fédérée
│   └── reporting.py      Restitution par liste positive
└── attack/
    ├── pentest/observability.py  Décisions, transitions de jobs et reçus vérifiés
    └── web/observability.py      Refus conservés, chaîne HTTP, tickets et reçus

benchmarks/recon_v2/observability.py   Comparaison avec les lecteurs propriétaires
tests/test_observability.py           Périmètre, intégrité, confidentialité, parité
```

Les deux adaptateurs restent dans leur domaine. Core compose des
`Stream` de confiance avec le même contrat, y compris pour de futurs
adaptateurs Recon et Review. Les stores propriétaires acceptent une
connexion d’archive déjà ouverte. Avec cette connexion, leur
initialisation de schéma et leur gestion de cycle de vie de connexion
restent à la charge de l’appelant. Leurs chemins d’écriture habituels
gardent les mêmes transactions.

## Usage interne sur archive contrôlée

L’appelant autorisé choisit une racine privée, un emplacement relatif, un
UUID logique stable d’archive et les UUID de missions admis. Le contrat
porte sur une archive figée, sans fichiers SQLite auxiliaires présents.
Le lecteur vérifie la propriété et les permissions locales et refuse les
chemins qui sortent de la racine ainsi que les liens symboliques et les
fichiers à liens physiques multiples. La connexion SQLite utilise
`mode=ro&immutable=1` et `query_only`. Le contrôle de métadonnées détecte
une modification de l’archive pendant une lecture. Il suppose une racine
administrée par l’opérateur et une archive quiescente. Ce contrat ne
couvre pas la substitution concurrente par un autre processus du même UID.

```python
from argos.backend.attack.pentest.observability import PENTEST
from argos.backend.attack.web.observability import WEB
from argos.backend.core.observability.journal import ArchiveGrant, iter_pages, read_page
from argos.backend.core.observability.reporting import page_view

grant = ArchiveGrant(root, relative_database, archive_id, frozenset({mission_id}))
page = read_page(grant, mission_id, (PENTEST, WEB), limit=100)
public = page_view(page)
if page.next_cursor is not None:
    following = read_page(grant, mission_id, (PENTEST, WEB), after=page.next_cursor)

# Pour une consultation complète dans la même opération.
for page in iter_pages(grant, mission_id, (PENTEST, WEB)):
    public = page_view(page)
```

Les pages sont classées par heure d’enregistrement UTC puis identité
d’événement. Cet ordre donne une navigation stable. La causalité dépend
des références attestées. Le curseur est limité à l’archive logique, la
mission et les flux demandés. Réutiliser le même UUID logique pour une
copie identique après déplacement conserve les identités. Un autre
instantané utilise un autre UUID de grant. Chaque appel indépendant à
`read_page` revalide les sources de la mission et conserve un nombre
borné d'événements à restituer. Pour un export continu, C.1.1 ajoute
`iter_pages` avec une seule lecture complète vérifiée.

Une décision Pentest historique sans empreinte est
`recorded_unverified`. Une preuve et une transition HTTP validées par le
store propriétaire sont `verified`. L’absence de lien décision/job et
l’absence de justification Web apparaissent comme indisponibles. Le rôle
d’agent est non applicable pour les transitions de job déterministes.
Les mesures de durée native, CPU et RAM manquent dans ces historiques. Les
unités v1 permettent de représenter de futures mesures avec leur
périmètre et leur source. Les erreurs d’intégrité de la vue indiquent le
flux sans recopier la valeur privée rejetée. L’export conserve des
identifiants et empreintes et omet les URL, arguments, résultats bruts,
chemins et textes de justification.

## Protocole et résultats

Corpus contextuel M2.7 et M2.7.1, trois environnements par version, avec la
mission HTTP et la mission réseau de chaque archive. Le mode `baseline`
interroge directement DecisionAudit, JobStore et WebStore au travers de
la même connexion d’archive. Le mode `federated` ajoute le contrat v1,
les contrôles de projection, le tri paginé et la sérialisation JSON. Les
mêmes identités, états et références sont normalisés pour la comparaison.
Le temps des contrôles de manifestes et le démarrage sont hors de la
fenêtre chronométrée. Le pic RSS Linux inclut le processus complet. Chaque
case mesure la médiane de trois répétitions dans un processus distinct
par mode et version.

```bash
umask 077
destination=$(mktemp -d data/qualification/m43d-c1.XXXXXX)
python -B -m benchmarks.recon_v2.observability --archives .argos/qualifications \
  --mode baseline > "$destination/baseline.json"
python -B -m benchmarks.recon_v2.observability --archives .argos/qualifications \
  --mode federated > "$destination/federated.json"
```

Les **12 missions** produisent des signatures de parité identiques sous
chaque Python. **872 événements** correspondent aux sources, dont
18 décisions Pentest, 18 transitions de jobs et 836 transitions HTTP.
Les **1 469 références distinctes déclarées vérifiées**, après
déduplication par mission, correspondent intégralement aux identifiants
et empreintes relus par les vérificateurs propriétaires. Les **311
entrées** des manifestes épinglés ont été revérifiées dans les deux
emplacements historiques. Les bases consultées ont conservé leurs
empreintes. Les fixtures vérifient parité, reflets des états, détachement
inter-mission, mutation de preuve, stabilité après déplacement, refus
d’accès et absence de canaris dans la vue et ses erreurs. Elles échouent
si une consultation tente d’ouvrir un socket ou de lancer un processus.

| Python | Durée médiane avant → après | CPU médian avant → après | Pic RSS avant → après |
| --- | ---: | ---: | ---: |
| 3.12.15 | 0,394 → 0,576 s (+46,2 %) | 0,394 → 0,576 s (+46,2 %) | 39 724 → 40 688 Kio (+964 Kio) |
| 3.14.6 | 0,401 → 0,721 s (+79,8 %) | 0,401 → 0,721 s (+79,8 %) | 42 908 → 43 972 Kio (+1 064 Kio) |

Cette mesure initiale dépasse les objectifs provisoires de +10 % en durée
et CPU. C.1.1 reprend la comparaison avec un contenu de sortie identique.
Le delta de RSS est inférieur à +32 Mio sur ce corpus. Les trois
répétitions par case donnent un premier ordre de grandeur, sans
estimation de p95. Le JSON fédéré complet totalise **2 573 518 octets**
par passe. La représentation normalisée de contrôle totalise 249 656
octets dans les deux modes. Les périmètres de ces deux représentations
diffèrent. La croissance du stockage des archives est de **0 octet**
et la consultation n’installe aucun journal central.

### Limites et suites

- Les archives de cette campagne ne contiennent aucun refus HTTP encore
  présent pour les missions retenues. Le flux de refus et sa fenêtre de
  rétention sont testés sur fixture. La complétude historique des refus
  reste indéterminée.
- La couverture directe porte sur les sources listées ci-dessus. Les
  navigations, les récupérations écrites dans une table séparée, les
  projections Recon et les restitutions Review n’ont pas encore
  d’adaptateur dédié. La vérification HTTP propriétaire continue à
  contrôler les liaisons aux reçus de navigation lorsqu’elles existent.
- C.2 traite les refus écrêtés à l’avenir et les révisions Recon. Le
  rapport C.1.1 distingue les coûts de construction, de tri et de
  sérialisation sur archives. L’échelle multi-missions, les écritures
  nouvelles et la reprise restent des qualifications distinctes.

Les traces de mesure sont conservées dans le dossier privé
`data/qualification/m43d-c1.*`. Les essais couvrent la consultation locale
des archives et des fixtures, sans qualification supplémentaire des
capacités des outils.

Le patch final passe les suites régulières sur l’hôte sous Python 3.12.15
et 3.14.6 avec **1 482 réussites et 122 tests ignorés** par version.
Ruff, formatage, Pyright, liens locaux et `git diff --check` passent.
