# M4.3d.1.8.1 — Consolidation des performances du lecteur Nmap

**Bilan validé fonctionnellement hors ligne.** M4.3d.1.8 est validé
fonctionnellement sur son périmètre hors ligne. La CI du commit de
départ `e00dc124508b89d16559d6f8165e78c06ea1c48e` passe sur Python
3.12, Python 3.14 et frontend/navigateur. La porte de coût de l’ancien
chemin reste distincte de l’adoption fonctionnelle du lecteur canonique.
[CI initiale](https://github.com/JN13012/argos/actions/runs/46810023316) ·
[Bilan M4.3d.1.8 et premiers relevés](NMAP_UNIFIED_READER.md)

Les seuils, mesures et propositions ci-dessous sont ceux de la
campagne originale. La [décision et le rejeu .1.8.2](NMAP_UNIFIED_READER_READINESS.md)
consignent l’arbitrage approuvé et l’explication de la médiane à froid.

## Coûts et optimisations

Le profil instrumenté découpe une lecture et sa restitution en
prévalidation UTF-8/DTD, décodage XML natif et préparation du parseur,
callbacks structurels, construction de l’arbre, normalisation,
constructeurs du modèle typé, emballage de la projection, mesure de
sa taille et sérialisation finale. Les durées de sous-appels sont
soustraites de leurs parents. Le temps résiduel de normalisation
comprend notamment la libération de l’arbre. Les durées cProfile
incluent le coût de l’instrumentation. Les verdicts de performance
reposent sur le banc apparié sans profilage.
[Banc de profilage](../../benchmarks/recon_v2/nmap_profile.py)

Le document près de la limite contient 49 970 éléments, dont 49 900
éléments de remplissage. L’événement XML de chaque élément garde les
mêmes contrôles de profondeur, cardinalité, attributs, texte et
XInclude. Seules les sections utiles au modèle sont construites.
Un marqueur préserve la première section ignorée et un autre préserve
la détection d’une section après la fin. Les compteurs de texte sont
réutilisés par niveau et comptent les octets UTF-8, y compris dans
les sous-arbres ignorés. Les contrôles structurels gardent leur
priorité sur la validation de la fin de document.

Pour les projections privées, la mesure UTF-8 du plafond JSON utilise
le même encodage sans trier les clés. La restitution conserve son
ordre canonique. Le chemin archive réutilise les empreintes des
octets déjà vérifiés par le store propriétaire. La vérification
SHA-256 et les contrôles d’appartenance au job restent exécutés.
La référence au plan est construite sans copie récursive par
`asdict`. Aucun artefact ni cache n’est créé sur le chemin de lecture.
Le modèle canonique et les schémas de restitution restent inchangés.
[Entrée XML](../../argos/backend/attack/pentest/nmap_xml_input.py) ·
[Projection et preuves](../../argos/backend/attack/pentest/nmap_extended.py)

## Comparaisons et protocole

Comparer les trois variantes dans le même bloc pour chaque charge,
mode et vue. L’ordre `60dcd27 → e00dc12 → candidat` s’inverse au bloc
suivant. Chaque paire partage l’échantillon du candidat.

- **Garanties équivalentes.** Le témoin canonique `e00dc12` applique
  les mêmes limites et produit le même modèle, y compris pour
  l’adaptation `ScanObservation` exercée hors runtime.
- **Références approuvées en .1.7.** `60dcd27` utilise le lecteur
  étendu borné pour les vues de consultation et son parseur historique
  pour `ScanObservation`. Ce dernier vérifie la taille globale et
  certains invariants de contenu. Il n’applique pas les plafonds
  par élément et attribut, le décompte des hôtes fermés sur coupure,
  la restriction de position de la fin, ni le modèle canonique.
  Le comparatif historique reste évalué suivant les seuils validés.

Quatre charges, cinq chemins, deux modes et 60 paires par combinaison
et version. Chaque échantillon à froid est la première lecture d’un
processus dédié après le chargement du harnais. Les échantillons à
chaud suivent cinq lectures dans ce processus. La mesure comprend
la sérialisation, avec validation d’empreinte hors chronomètre.
Les tests de qualification hérités exécutent en plus les refus,
les observations historiques et les six verdicts.
[Protocole M4.3d.1.7](NMAP_QUALIFICATION_CONTRACTS.md#seuils-avant-refactorisation) ·
[Banc apparié](../../benchmarks/recon_v2/nmap_extended.py)

```bash
mkdir -p /tmp/argos-nmap-old /tmp/argos-nmap-equivalent
git archive 60dcd27 argos | tar -xf - -C /tmp/argos-nmap-old
git archive e00dc12 argos | tar -xf - -C /tmp/argos-nmap-equivalent
taskset -c 4 python -B -m benchmarks.recon_v2.nmap_extended \
  --baseline /tmp/argos-nmap-old --equivalent /tmp/argos-nmap-equivalent
taskset -c 6 python -B -m benchmarks.recon_v2.nmap_profile
```

La campagne utilise Linux WSL2 x86_64 et AMD Ryzen 7 7735HS, Python
3.12.15 sur CPU 8 et 3.14.6 sur CPU 4. Les essais à 32 ports avec
observations d’origine dans le reçu synthétique utilisent CPU 10
pour les deux versions et les options
`--case 32_ports --view full --view summary --mode warm --populated-archive`.

## Profil instrumenté

30 lectures par cas après cinq lectures de préparation, sur CPU 6.
Temps moyens instrumentés arrondis en ms par lecture. B désigne le
lecteur canonique de `e00dc12`, C le candidat.

| Étape | Dense Python 3.12 B → C | Dense Python 3.14 B → C | 32 ports Python 3.12 B → C | 32 ports Python 3.14 B → C |
| --- | ---: | ---: | ---: | ---: |
| Prévalidation UTF-8/DTD | 0,62 → 0,62 | 0,69 → 0,79 | 0,027 → 0,018 | 0,029 → 0,017 |
| Décodage natif et préparation | 55,68 → 50,76 | 64,36 → 59,66 | 0,212 → 0,161 | 0,200 → 0,142 |
| Callbacks structurels | 169,34 → 80,95 | 187,84 → 85,50 | 0,390 → 0,254 | 0,380 → 0,216 |
| Construction de l’arbre | 25,02 → 0,05 | 24,86 → 0,05 | 0,044 → 0,037 | 0,042 → 0,033 |
| Normalisation et libération de l’arbre | 6,91 → 0,61 | 6,60 → 0,66 | 0,587 → 0,474 | 0,570 → 0,432 |
| Constructeurs du modèle | 0,120 → 0,115 | 0,112 → 0,112 | 0,108 → 0,087 | 0,095 → 0,061 |
| Projections et enveloppe | 1,99 → 0,73 | 2,18 → 0,75 | 0,352 → 0,222 | 0,343 → 0,204 |
| Sérialisation de mesure du plafond | 0,358 → 0,267 | 0,380 → 0,271 | 0,390 → 0,213 | 0,346 → 0,179 |
| Sérialisation finale | 0,335 → 0,332 | 0,338 → 0,336 | 0,380 → 0,287 | 0,307 → 0,244 |

Le nombre d’appels au constructeur de nœuds passe de 49 970 à 71
sur le cas dense, avec 41 constructions typées dans les deux versions.
À 32 ports, les deux lecteurs construisent 70 nœuds XML et 40 objets
du modèle. Le gain dense provient donc du filtrage de l’arbre et de
son effet sur les callbacks et sa libération. Le décodeur reçoit
toujours les 49 970 événements d’ouverture. La charge restante se
situe principalement dans le décodage natif et les callbacks, avant
la construction des objets typés. Les fluctuations du profil
instrumenté à cette échelle ne constituent pas des verdicts de seuil.

## Stabilité à 32 ports

Le contrôle complémentaire contient un reçu avec les 32 observations
stockées, selon la charge du banc d’archive historique. Deux séries
indépendantes, avec 60 paires par vue et par interpréteur, utilisent
des processus distincts. La première série coïncide avec la suite
régulière sur d’autres cœurs. La seconde est réalisée après la suite
régulière, alors que les campagnes appariées restent en cours sur
leurs cœurs dédiés.

| Version | Archive privée p95 A / B (ms) | Résumé expurgé p95 A / B (ms) |
| --- | ---: | ---: |
| Python 3.12.15 | 3,52 / 3,02 | 3,37 / 2,89 |
| Python 3.14.6 | 3,19 / 3,01 | 3,06 / 2,92 |

Les huit combinaisons passent les seuils de latence, CPU, RSS et de
taille vis-à-vis des deux références. Le maximum mesuré de 3,52 ms
laisse 0,48 ms avant le plafond de 4 ms. Cette stabilité est mesurée
pour des consultations unitaires hors transport. Le seuil reste
applicable lors de la qualification de concurrence prévue.

## Résultats de la campagne principale

Les 40 combinaisons par interpréteur conservent les mêmes empreintes
d’entrée, de reçu et de contenu restitué, à la révision déclarée près.
Huit combinaisons par interpréteur vérifient seulement le reçu et
servent de témoins. Les seuils de RSS et de taille de sortie passent
sur les 32 comparaisons qualifiantes de chaque version. Les relevés
bruts conservent les deux références, les refus de seuil, le rejeu
ciblé, les profils et le test initial à deux paires.
[Données brutes](../../benchmarks/recon_v2/nmap_reader_performance_samples.json)

| Référence | Python 3.12 | Python 3.14 |
| --- | ---: | ---: |
| `e00dc12`, mêmes garanties | 31/32 | 32/32 |
| `60dcd27`, référence validée .1.7 | 24/32 | 28/32 |

P95 de latence en ms, dans l’ordre `60dcd27 / e00dc12 / candidat`.

| Cas | Python 3.12 | Python 3.14 |
| --- | ---: | ---: |
| Adaptation historique, dense à froid | 47,16 / 105,50 / 86,66 | 48,05 / 119,57 / 86,99 |
| Adaptation historique, dense à chaud | 41,51 / 104,48 / 83,36 | 49,51 / 104,57 / 83,22 |
| Projection étendue isolée, dense à chaud | 149,45 / 104,27 / 88,25 | 139,75 / 108,80 / 83,34 |
| Archive privée, dense à chaud | 142,05 / 101,27 / 91,04 | 148,85 / 109,35 / 87,97 |
| Résumé expurgé, dense à chaud | 159,34 / 109,15 / 89,02 | 146,53 / 99,35 / 79,47 |
| Archive privée, 32 ports à chaud | 2,94 / 2,96 / 2,95 | 2,96 / 3,04 / 2,82 |
| Résumé expurgé, 32 ports à chaud | 2,83 / 2,99 / 3,18 | 2,82 / 2,98 / 2,77 |

Le p95 CPU de l’adaptation historique dense à chaud passe de
104,46 à 83,37 ms sous Python 3.12 et de 104,59 à 83,24 ms sous
Python 3.14, soit environ 20 % de gain à garanties égales. Le p95
RSS correspondant passe de 27 412 à 23 032 Kio et de 30 012 à
25 512 Kio. Les vues d’archive respectent les plafonds absolus en
campagne principale et lors des séries à 32 ports sur reçus peuplés.

### Écarts et rejeu

- Face à `60dcd27`, sept combinaisons de l’adaptation historique
  dépassent le seuil de latence ou de CPU sous Python 3.12 et
  quatre le dépassent sous 3.14. Le plateau dense est au-delà du
  seuil à froid et à chaud sur les deux versions.
- Sous Python 3.12, la consultation privée de la petite fixture à
  froid dépasse initialement de 0,02 ms le seuil de CPU médian
  face à `60dcd27`. Le rejeu de 60 paires sur CPU 8 passe pour
  cette vue. Les deux relevés sont conservés.
- Sous Python 3.12, l’adaptation de la petite fixture à froid
  dépasse aussi le seuil médian à garanties égales. Le rejeu
  confirme une médiane de 4,85 ms pour une référence à 2,99 ms
  et un plafond relatif de 3,53 ms. Le p95 passe sur les deux
  séries. Le profil de lecture chaude ne permet pas d’attribuer
  cet écart médian à une étape à froid précise.

### Arbitrage proposé

Les seuils M4.3d.1.7 restent en vigueur et la bascule reste ouverte.
À chaud sur le XML dense, le p95 admissible face au parseur historique
vaut 47,83 ms sous Python 3.12 et 57,04 ms sous Python 3.14. Il
reste à économiser respectivement **35,53 et 26,18 ms** à garanties
inchangées. L’essentiel du coût restant se trouve dans le décodage
et la validation de chaque événement XML. Le modèle typé représente
41 constructions sur ce cas. Le gain déjà obtenu sur l’arbre indique
le rendement limité d’une nouvelle réduction des objets canoniques
sur cette fixture.

Deux choix restent à valider. Maintenir le comparateur historique
implique de rechercher ces gains dans les callbacks et le décodage
borné. Une qualification suivant les garanties du lecteur canonique
pourrait conserver le ratio de 1,15 et les planchers approuvés,
référencer `e00dc12` et ajouter un plafond explicite de **100 ms
p95 de latence et de CPU** pour l’adaptation sur le témoin dense.
Le pire p95 observé sur ce témoin est de 87,00 ms, avec une marge de
13 ms. Cette option conserve les plafonds absolus de consultation
de 4 et 175 ms et ne résout pas la médiane de la petite fixture à
froid sous Python 3.12. Cette dernière porte doit être traitée
quelle que soit la référence retenue.

## Vérifications hors ligne

Les six verdicts canoniques, les identifiants de preuves historiques,
les cas de saturation et d’interruption ainsi que les frontières
d’accès sont vérifiés par la suite régulière. Trois témoins ciblés
ajoutent une section ignorée après la fin et vérifient que l’ordre
et les refus structurels gardent leur priorité, y compris pour le
plafond UTF-8 et XInclude dans un sous-arbre ignoré.

| Contrôle | Résultat |
| --- | --- |
| Python 3.12.15 | 1 623 réussis, 122 ignorés. |
| Python 3.14.6 | 1 623 réussis, 122 ignorés. |
| Ruff, formatage, Pyright avec bancs ciblés, liens locaux, `git diff --check` | Réussite. |

```bash
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
pyright benchmarks/recon_v2/nmap_archive.py benchmarks/recon_v2/nmap_extended.py \
  benchmarks/recon_v2/nmap_profile.py
git diff --check
```

Le runtime reste sur son parseur historique. Le banc concerne les
lectures de fixtures et de reçus synthétiques.
