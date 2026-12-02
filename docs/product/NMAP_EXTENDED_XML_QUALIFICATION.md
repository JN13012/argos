# M4.3d.1.4 — Qualification du lecteur XML Nmap étendu

**Prototype A validé sur son périmètre hors ligne.** La conception M4.3d.1.3
est validée sur le plan architectural. Le run de référence sur
`dc69b3c362783a746fa723e7b7e60e2890e7649f` est vert pour Python 3.12,
Python 3.14 et le frontend/navigateur.
[Conception](NMAP_EXTENDED_DATA_MODEL.md) ·
[CI du commit de départ](https://github.com/JN13012/argos/actions/runs/46639334071)

Le lecteur est un module autonome. `project_fixture` accepte les octets
d’une fixture ou d’un document synthétique. `project_archive` requiert
une copie quiescente, un `ArchiveGrant`, une mission et un job terminal.
Il utilise le lecteur propriétaire en lecture seule et vérifie
l’empreinte du reçu si l’appelant l’a épinglée. Les projections restent
en mémoire. Les stores, contrats de reçus, fichiers historiques et
points d’entrée d’exécution conservent leurs formats.
[Lecteur](../../argos/backend/attack/pentest/nmap_extended.py) ·
[Collecte XML](../../argos/backend/attack/pentest/nmap_xml_input.py)

Les deux stratégies partagent les mêmes limites, la normalisation et
la sérialisation déterministe. L’arbre complet retient les éléments
jusqu’à la clôture du parseur. La stratégie incrémentale consomme les
éléments de premier niveau et les détache à mesure. Les deux gardent
une projection provisoire jusqu’à validation de la clôture. Un
document rejeté, incomplet ou dont la capture est saturée conserve
des diagnostics sans publier les observations provisoires.

Le banc arbre/incrémental et ses commandes ci-dessous correspondent au
code du commit `eaa24b2`. La
[qualification M4.3d.1.8](NMAP_UNIFIED_READER.md) documente le lecteur
en arbre canonique et le banc apparié actuel.

## Résultats de fidélité et de compatibilité

| Vérification | Résultat et portée |
| --- | --- |
| Corpus épinglé | Les 11 fixtures existantes et la fixture structurelle ajoutée sont couvertes. Le manifeste contrôle les octets. L’oracle indépendant fixe les états, diagnostics et valeurs attendues dans les tests. Les deux stratégies donnent les mêmes octets JSON pour les cas exercés. |
| Données et provenance | IPv4, IPv6, MAC, noms `user` et PTR, valeurs de service, CPE, candidats OS, sauts et RTT disponibles, protocoles TCP/UDP/SCTP/IP, zéro et état inconnu sont exercés sur documents synthétiques. Le cas de référence compare la projection TCP et la provenance des états au lecteur historique et à l’oracle. |
| Agrégats, conflits et incomplétude | Le lecteur conserve les agrégats ambigus. Il refuse l’attribution lorsque les motifs contredisent la classe ou le plan, par protocole, cardinalité ou sous-ensemble déclaré. Un hôte lu avant une coupure ne produit aucune observation. |
| Limites et sûreté de lecture | Les essais couvrent tailles, profondeur, éléments, attributs, cardinalités, texte et projection. Les déclarations d’entités, DTD externes et XInclude sont refusés. Une instruction de feuille de style reste inerte. L’autorisation et les noms observés ne déclenchent aucune résolution ni action. |
| Historique, intégrité et frontières | Sur cinq variantes d’archives SQLite synthétiques, les octets, empreintes et projections existantes restent identiques avant/après lecture. Les cas couvrent ancienne disposition du reçu, capture traduite, interruption, brut manquant et saturation. La projection utilise la même empreinte que Pentest Observability et Data Lifecycle. Un brut modifié ou un reçu inattendu échoue. Un accès depuis une autre mission échoue même si cette mission appartient au même grant. |

[Fixtures et manifeste](../../tests/fixtures/nmap_qualification) ·
[Tests et oracle](../../tests/test_nmap_extended.py)

## Écarts et limites

- Le lecteur historique appliquait l’agrégat unique selon sa classe et
  son compte, sans examiner ses motifs. Le prototype laisse les ports
  non résolus si les motifs contredisent l’agrégat ou déclarent un
  sous-ensemble. Cette différence est circonscrite à l’extension et
  fait l’objet de tests. La parité du cas TCP nominal reste vérifiée.
- Une ancienne preuve intègre peut avoir été produite à partir d’un XML
  sans marqueur de succès explicite. Le lecteur historique et son
  reçu restent consultables. La projection étendue indique
  l’incomplétude. L’absence de métadonnées historiques reste explicite.
- L’identification de syntaxe CPE est une reconnaissance de forme. Les
  assertions de produit, d’OS et de topologie proviennent du document
  synthétique. Le périmètre couvre leur restitution et leur filiation.
- Le lecteur incrémental reçoit encore un document UTF-8 borné en
  mémoire et garde tous les faits normalisés jusqu’à la clôture.
  Les coûts de l’arbre XML et de la projection peuvent varier
  indépendamment. Les mesures d’un seul hôte décrivent le corpus
  exercé. Les seuils de production et le choix final du lecteur restent
  à valider.
- La répétition et la parité des vues existantes sont qualifiées sur
  des copies synthétiques. Les scénarios de restauration d’une
  projection persistée et de dépendance manquante appartiennent
  à l’option B.

## Mesures comparatives

Le [banc reproductible](../../benchmarks/recon_v2/nmap_extended.py)
utilise une fixture épinglée et trois charges synthétiques déterministes.
Il alterne l’ordre des lecteurs, lance un processus neuf par échantillon,
mesure le temps monotone de lecture et sérialisation, et relève le RSS
maximal du processus Linux. Le coût de démarrage du processus est exclu
du temps mesuré. Le RSS inclut l’interpréteur, les imports, l’entrée et
la projection. Un seul SHA-256 de sortie doit être observé par cas.

Hôte de mesure AMD Ryzen 7 7735HS, Linux x86_64 sous WSL2. Les deux
suites ont terminé avant le banc, exécuté sur le CPU logique 4.
Chaque lecteur a été lancé 15 fois par cas et par version Python.
Le p95 est calculé par rang empirique et correspond au maximum sur
15 valeurs. Les RSS indiqués sont les médianes des pics par processus.

| Python | Cas | Entrée / projection (octets) | Arbre médiane / p95 (ms) | Incrémental médiane / p95 (ms) | RSS arbre / incrémental (Kio) |
| --- | --- | ---: | ---: | ---: | ---: |
| 3.12.15 | Fixture épinglée | 2143 / 7495 | 1.267 / 1.986 | 1.301 / 2.059 | 20788 / 20788 |
| 3.12.15 | Dense, 1 024 ports | 118569 / 919438 | 53.817 / 60.299 | 53.063 / 74.389 | 27512 / 26568 |
| 3.12.15 | Parsemé, près de 50 000 éléments | 499966 / 1457 | 94.076 / 110.011 | 93.408 / 105.506 | 26272 / 21576 |
| 3.12.15 | Interrompu après un hôte | 499922 / 1017 | 78.266 / 99.499 | 93.028 / 115.391 | 26500 / 21716 |
| 3.14.6 | Fixture épinglée | 2143 / 7495 | 1.222 / 1.982 | 1.238 / 1.896 | 23568 / 23584 |
| 3.14.6 | Dense, 1 024 ports | 118569 / 919438 | 52.210 / 60.485 | 51.982 / 64.449 | 30564 / 29620 |
| 3.14.6 | Parsemé, près de 50 000 éléments | 499966 / 1457 | 87.000 / 144.360 | 83.727 / 104.127 | 29192 / 24436 |
| 3.14.6 | Interrompu après un hôte | 499922 / 1017 | 70.190 / 107.204 | 83.085 / 98.533 | 29284 / 24456 |

Les projections ont des empreintes identiques entre stratégies et
versions Python. Le lecteur incrémental réduit le pic de RSS médian
d’environ 4,6 Mio sur les cas parsemé et interrompu. Sur le cas dense,
l’écart est inférieur à 1 Mio et la médiane de temps reste proche.
Sur le cas interrompu, l’incrémental prend environ 18 à 19 % de temps
médian supplémentaire. La fixture nominale n’établit aucun avantage
systématique. Ces résultats justifient de garder l’arbre comme référence
du prototype et l’incrémental comme option à évaluer sur des charges
plus riches avant tout choix de lecteur ou de persistance.

```bash
taskset -c 4 python -m benchmarks.recon_v2.nmap_extended --repeats 15
python -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
git diff --check
```

## Vérifications de livraison

| Contrôle | Résultat |
| --- | --- |
| Qualification ciblée | 46 cas sur chaque version Python, avec parité entre les deux stratégies, plans de lecture et reçus synthétiques épinglés. |
| Suite Python 3.12.15 | 1 600 réussites, 122 ignorés. |
| Suite Python 3.14.6 | 1 600 réussites, 122 ignorés. Le corpus avec les dernières épingles de qualification a ensuite été rejoué en ciblé. |
| Ruff, formatage, Pyright, liens locaux, `git diff --check` | Réussite. |

Les modes hôte optionnels étaient désactivés dans les suites. La
première tentative Python 3.12 a rencontré un environnement temporaire
absent. Le cache local était incomplet. La suite a été exécutée après
recréation de l’environnement à partir du verrou du dépôt.
La lecture évaluée ne qualifie ni l’isolation réseau ni une exécution
réelle de Nmap.

La [consolidation M4.3d.1.5](NMAP_CONSOLIDATION.md) décrit les interfaces
de consultation qui utilisent l’arbre et les mesures de reconstruction.
