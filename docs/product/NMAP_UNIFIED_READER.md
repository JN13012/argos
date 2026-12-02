# M4.3d.1.8 — Lecteur XML Nmap canonique

**Implémentation validée fonctionnellement sur son périmètre hors ligne.** La CI de `6829c6878bee6d8231b4fbae748d47dc6bf03579` est
verte sur Python 3.12, Python 3.14 et frontend/navigateur. La référence
de mesure est `60dcd27daa2fc12ab3d5c07b87e31b0a75bd62ba`, conformément
aux critères validés en .1.7.
[CI de départ](https://github.com/JN13012/argos/actions/runs/46804268458) ·
[Contrats et oracles](NMAP_QUALIFICATION_CONTRACTS.md) ·
[ADR 0009](../architecture/adr/0009-nmap-reader.md)

[Consolidation des performances M4.3d.1.8.1](NMAP_UNIFIED_READER_PERFORMANCE.md)

## Architecture obtenue

1. **Décodage.** `read_xml` construit un arbre borné lors d’un seul
   décodage. Les limites d’entrée, de profondeur, d’éléments et de
   champs s’appliquent aussi aux sections ignorées. La coupure garde
   le nombre d’hôtes fermés déjà décodés dans le diagnostic. La voie
   incrémentale est retirée du code embarqué. Son témoin reste
   reproductible au commit `eaa24b2`.
2. **Interprétation.** `read_nmap` valide la complétude, le plan de
   lecture et les valeurs, puis construit un `Document` canonique
   typé v1. Le modèle distingue les états explicites, attribués et
   non résolus, les données rapportées et les diagnostics. Il conserve
   l’origine DTD du défaut IPv4. La valeur lexicale `01` reste accessible
   dans la preuve et l’agrégat normalisé vaut 1. Une coupure, un rejet
   ou une limite ne laissent aucun hôte canonique exploitable.
3. **Restitution.** La projection assemble le document avec l’état du
   job et les octets déjà vérifiés par le store propriétaire. La
   consultation conserve ses schémas `nmap.scan_projection` v1 et
   `nmap.archive_summary` v1, déclare le lecteur révision 2 et ajoute
   `family_origin` au CLI seulement pour une adresse implicite. La
   sortie publique reste expurgée et le plafond JSON reste à 1 Mio.
   La saturation ou l’interruption d’un job peut retirer les
   observations même pour un XML complet.
4. **Adaptation historique.** `project_legacy` projette
   `ScanObservation`, versions et classe d’erreur à partir du type
   canonique. Elle ne reçoit aucun octet ou arbre XML. Ce chemin est
   exercé par les tests et le banc. `ExecutionManager`,
   `AuthorizedNmapRunner` et `NmapRunner` continuent d’utiliser le
   parseur historique. Les observations et empreintes d’un reçu ancien
   restent celles du store. Aucun cache, migration ou stockage
   intermédiaire n’est ajouté.

[Entrée XML](../../argos/backend/attack/pentest/nmap_xml_input.py) ·
[Interprétation](../../argos/backend/attack/pentest/nmap_reader.py) ·
[Modèle](../../argos/backend/attack/pentest/nmap_model.py) ·
[Projections](../../argos/backend/attack/pentest/nmap_projection.py) ·
[Archives](../../argos/backend/attack/pentest/nmap_extended.py)

## Fidélité, compatibilité et intégrité

- Les six cas épinglés passent sur le document canonique et la projection
  de consultation. Le témoin historique garde son verdict d’origine.
  Pour le reçu historique qui rapporte un port ouvert après le résumé,
  l’observation stockée et ses empreintes restent intactes. La nouvelle
  lecture produit le diagnostic `data_after_completion` sans hôte.
- L’adaptation de la forme historique retrouve l’ordre des ports, les
  champs facultatifs et les versions pour les captures compatibles du
  corpus, dont une adresse traduite et le cas sans hôte. Elle suit les
  six décisions canoniques sur les entrées divergentes.
- L’archive légitime, la copie d’un schéma ancien, une sortie saturée,
  la coupure après hôte fermé, le brut absent, le refus intermission et
  la preuve altérée sont exercés sur fixtures et copies synthétiques.
  Les références Observability et Data Lifecycle restent vérifiables.
  La qualification de restauration intégrée est une porte ultérieure.
- Le texte NSE reste absent des vues et le brut garde son empreinte.
  L’interprétation du contenu NSE relève de .1.10. Application Mapping
  conserve son comportement actuel. Sa migration relève de .1.11.

[Oracles des six écarts](../../tests/test_nmap_contracts.py) ·
[Témoins de lecture](../../tests/test_nmap_extended.py) ·
[Consultation et frontières d’accès](../../tests/test_nmap_archive_consultation.py)

## Duplication et complexité

Le comptage couvre les modules de lecture, projection et accès archive,
en excluant commentaires et lignes vides. Les décisions incluent
`if`, expressions conditionnelles, boucles, branches `except`, groupes
booléens et générateurs avec leurs filtres. La complexité d’une fonction
est ce nombre augmenté de 1. Les classes de données et les adaptateurs
de restitution rendent les champs du contrat explicites.

| Ensemble | Lignes | Décisions | Complexité maximale |
| --- | ---: | ---: | ---: |
| Référence, parseur historique et lecteur étendu avec restitution | 954 | 216 | 49 |
| Candidat XML borné et normalisation | 508 | 125 | 19 |
| Modèle canonique | 187 | 8 | 9 |
| Projections et consultation archive | 520 | 80 | 21 |
| Cible calculée après retrait, somme des trois groupes | 1 215 | 213 | 21 |
| État livré avec maintien temporaire du runtime historique | 1 366 | 263 | 49 |

Le décodage incrémental a disparu du chemin livré. Deux chemins
d’interprétation XML subsistent pendant la transition, dont l’ancien
chemin runtime. Son retrait ramènera de deux à une les implémentations
des contrôles communs de fin, de cible, de numéro et d’unicité des ports,
de confiance et d’attribution agrégée. La réduction concerne les
règles dupliquées et la complexité maximale après retrait. Le volume
de code total augmente d’environ 27 % après retrait projeté, du fait du
modèle typé et des projections séparées. La mesure inclut ce coût.

## Protocole comparatif

Le [banc apparié](../../benchmarks/recon_v2/nmap_extended.py) réutilise
les [générateurs et témoins d’archive](../../benchmarks/recon_v2/nmap_archive.py).
Quatre charges, cinq chemins, deux modes et 60 paires par combinaison.
Linux WSL2 x86_64, AMD Ryzen 7 7735HS, Python 3.12.15 et 3.14.6. Chaque
campagne est fixée sur un cœur logique, CPU 8 pour Python 3.12 et CPU 4
pour Python 3.14, sur deux cœurs physiques distincts. La suite ordinaire
a utilisé d’autres cœurs. La valeur « froid » est la première lecture
d’un processus enfant, après chargement du harnais et sans lecture
préalable. Elle n’implique aucune purge du cache disque de l’OS. La
valeur « chaud » suit cinq lectures dans cet enfant. Les pages, octets
d’entrée, paramètres et identifiants de reçus sont identiques dans
chaque paire. Le chronomètre mesure la sortie sérialisée avec le CPU
du processus et son RSS maximal. La validation de l’empreinte est
effectuée hors chronomètre. Aucun transport HTTP ou scan.

```bash
mkdir -p /tmp/argos-nmap-base
git archive 60dcd27 argos | tar -xf - -C /tmp/argos-nmap-base
taskset -c 4 python -B -m benchmarks.recon_v2.nmap_extended \
  --baseline /tmp/argos-nmap-base > /tmp/argos-nmap-samples.json
```

La référence historique est rejouée pour la forme `ScanObservation`.
Pour les trois vues étendues, la comparaison de contenu retire
uniquement le champ de révision du lecteur pour ces quatre charges.
Le cinquième chemin vérifie le reçu seul et sert de témoin fixe.
Les six divergences et les raisons de disponibilité restent
qualifiées séparément sur leurs oracles.

## Résultats de performance

Les deux campagnes ont conservé l’identité des entrées, des reçus et
des résultats comparés dans les 40 combinaisons par interpréteur.
Les seuils RSS médiane/p95 et la taille de sortie passent sur toutes les
vues soumises aux seuils. Les 8 combinaisons par version qui vérifient
seulement le reçu sont des témoins. Sur les 32 comparaisons qualifiantes
par version, 26 passent sous Python 3.12 et 25 sous Python 3.14 lors du
premier relevé. Les échantillons, empreintes et écarts sont conservés.
[Données brutes appariées](../../benchmarks/recon_v2/nmap_unified_samples.json)

| Chemin à chaud | p95 Python 3.12, base → candidat (ms) | p95 Python 3.14, base → candidat (ms) |
| --- | ---: | ---: |
| Adaptation historique, XML dense | 40,59 → 114,41 | 49,29 → 106,83 |
| Projection étendue isolée, XML dense | 159,14 → 108,67 | 204,09 → 123,36 |
| Archive privée, XML dense | 161,80 → 118,86 | 164,94 → 119,13 |
| Résumé expurgé, XML dense | 149,89 → 113,71 | 122,46 → 90,13 |
| Archive privée, 32 ports | 2,75 → 2,84 | 3,16 → 3,15 |
| Résumé expurgé, 32 ports, campagne | 2,64 → 2,77 | 4,39 → 5,19 |
| Résumé expurgé, 32 ports, rejeu ciblé de 60 paires | — | 2,33 → 2,26 |

**Adaptation historique.** Six combinaisons par interpréteur dépassent
les seuils de temps ou CPU. Sur la charge dense à chaud, le p95 CPU
passe de 40,59 à 114,42 ms sous 3.12 et de 49,30 à 106,85 ms sous 3.14.
Le candidat applique les contrôles du lecteur borné là où la référence
historique fait un décodage plus léger. Le p95 RSS dense de cette
adaptation reste dans l’enveloppe, de 27 428 à 26 980 Kio sous 3.12 et
de 29 924 à 29 604 Kio sous 3.14. La porte de coût de cette voie
reste ouverte et bloque sa bascule.

**Consultation.** En Python 3.14, le résumé chaud à 32 ports dépasse
au premier relevé le p95 absolu de 4 ms et la tolérance CPU p95
(5,20 ms pour une référence à 4,40 ms). Le rejeu ciblé sur le même CPU
et sans autre campagne en cours donne un p95 CPU de 2,27 ms pour une
référence à 2,34 ms, et le p95 de latence passe à 2,26 ms. Les deux
relevés restent au dossier. Les autres vues étendues passent le banc
apparié et les deux vues archive restent sous 175 ms près de 50 000 éléments.
Le p95 RSS dense du résumé vaut 30 224 Kio sous 3.12 et 34 412 Kio sous
3.14, dans l’enveloppe de référence.

Le banc apparié utilise une observation stockée vide pour les reçus
terminés, sous la même identité dans chaque paire. Le banc d’archive
M4.3d.1.5 a aussi été rejoué en contrôle supplémentaire sur CPU 10
avec les observations de ses fixtures et 30 lectures chaudes par vue
(`taskset -c 10 python -B -m benchmarks.recon_v2.nmap_archive`).
À 32 ports, le p95 de l’archive privée vaut 4,16 ms sous 3.12 et 2,28
ms sous 3.14, et celui du résumé vaut 3,39 et 2,60 ms. Les quatre
mesures denses restent sous 137 ms. Ces mesures supplémentaires
ainsi que l’écart non reproduit du banc apparié motivent une réserve
sur la stabilité du seuil à 32 ports. Elles ne changent pas les seuils
validés ni le verdict de la voie historique.

## Conditions de retrait

- Valider les seuils sur les voies qui doivent basculer. Pour chaque
  écart restant, conserver le relevé apparié et la décision. Tant que
  la porte historique n’est pas franchie, conserver son chemin actuel.
- Inventorier et vérifier les trois appelants qui lisent les nouvelles
  captures, les consommateurs de version dans Observability, puis les
  accès portés par Results et les archives. La bascule doit faire
  l’objet d’une décision distincte. La migration des vues de mission
  relève de .1.9.
- Relire les anciennes preuves avec leurs observations sérialisées,
  références et empreintes d’origine. Conserver les oracles et réutiliser
  le SHA de référence pour reproduire les verdicts historiques.
- Après accord, supprimer le corps de `parse_nmap_capture` et tout
  chemin de repli qui relirait le XML. Si les noms historiques restent
  importés, les conserver comme adaptations de sortie. Déplacer alors
  les seuls types et fonctions partagés, dont `NmapParseError` et la
  présentation de version. Le retour arrière passe par la version
  logicielle antérieure, avec les mêmes preuves vérifiables.

La qualification NSE, l’intégration Mapping, la concurrence et les
mesures d’exécution réelle conservent leurs lots dédiés.
## Vérifications

| Contrôle | Résultat |
| --- | --- |
| Python 3.12.15 | 1 620 réussis, 122 ignorés. |
| Python 3.14.6 | 1 620 réussis, 122 ignorés. |
| Ruff, formatage, Pyright avec bancs ciblés, liens locaux, `git diff --check` | Réussite. |

```bash
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
pyright benchmarks/recon_v2/nmap_archive.py benchmarks/recon_v2/nmap_extended.py
git diff --check
```
