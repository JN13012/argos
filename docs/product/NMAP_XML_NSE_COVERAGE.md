# M4.3d.1.10 — Couverture des données XML et NSE

**Qualification sur fixtures et reçus synthétiques soumise à validation.**
M4.3d.1.9 est validé fonctionnellement sur son périmètre synthétique.
La CI de `f3197c527f977eb9c745a9cb81af89116b3cad63` passe les jobs
Python 3.12, Python 3.14 et frontend/navigateur.
[CI de départ](https://github.com/JN13012/argos/actions/runs/46865359707) ·
[Écarts C07/C08 et inventaire initial](NMAP_COVERAGE_REVIEW.md#couverture-xml-au-sha-argos) ·
[Parité de consultation](NMAP_CONSULTATION_PARITY.md)

## Contrat de restitution

La révision **3** du lecteur parcourt le même arbre borné et complète
le modèle canonique avec deux annexes privées facultatives. La projection
reste en schéma **1**, avec les mêmes champs historiques et deux champs
additifs. La règle d’attribution et la forme des reçus gardent leur
version. Les empreintes et sélecteurs existants restent vérifiables.

- `reported_xml` préserve des attributs XML déclarés, sous leur forme
  lexicale après décodage XML. Une valeur comme `"0042"` conserve ses
  zéros. Les attributs sont rattachés à leur position dans le reçu.
- `nse` est une liste ordonnée d’occurrences, avec les portées préalable,
  hôte, port et finale. Le script porte un chemin de sélection, son
  identifiant et sa sortie. Un script de port porte aussi son protocole
  et son numéro issus du port déjà validé. Les tables et éléments sont
  des listes ordonnées. Les clés et identifiants dupliqués, les clés
  absentes ou vides et le texte vide restent distincts.
- Les chemins utilisent des indices zéro à partir de la racine par
  élément de même nom sous un parent. Dans une liste de nœuds NSE,
  l’indice est la position de l’enfant, y compris si un autre nœud
  à cette position n’est pas projeté. Le reçu associe le chemin à
  l’empreinte des octets XML originaux.
- Quand le document complet ne contient aucune valeur de l’annexe,
  la clé facultative est absente, soit `not_reported` pour ce cas.
  Lorsqu’une annexe est déclarée mais bloquée par l’état du job, la
  saturation ou son budget, elle porte le motif d’indisponibilité.
  Avec un XML interrompu ou rejeté, aucune annexe n’est reconstruite.
  Le diagnostic et le motif de la projection centrale décrivent ce cas.
- Une structure NSE non reconnue reste dans le brut. Le lecteur émet un
  diagnostic générique et omet le nœud non pris en charge, tout en
  conservant ses voisins interprétables et leurs indices. Un script dans
  du XML hors de la portée prévue ne devient pas une occurrence.

Le CLI privé restitue ces annexes sur les mêmes reçus autorisés. Les
résumés API archive et mission expurgent les deux annexes et leurs
diagnostics privés. Les limites structurelles communes gardent leurs
diagnostics. Les chaînes de scripts restent des données textuelles,
sans exécution, décodage d’un langage embarqué ou corrélation vers une
action, une autorisation, Mapping ou un constat confirmé.
[Modèle canonique](../../argos/backend/attack/pentest/nmap_model.py) ·
[Annotations de l’arbre](../../argos/backend/attack/pentest/nmap_annotations.py) ·
[Projection privée](../../argos/backend/attack/pentest/nmap_extended.py) ·
[Résumé API](../../argos/backend/attack/pentest/nmap_consultation.py)

## Couverture et reports

| Famille | Couverture ajoutée | Conservé dans le brut ou reporté |
| --- | --- | --- |
| Producteur et tâches | `scanner`, `scanflags`, niveaux `verbose` et `debugging`, nom et temps de tâche début/fin, nom et estimations de progression. | Arguments, libellé de profil, dates d’affichage, compléments de tâche, cibles déclarées, hôtes indicatifs et annexes interactives. |
| Hôte, états et services | Horaires d’hôte, TTL et adresse de réponse déclarés, compteur `smurf`, attributs RPC, type OS et appareil déclarés par le service. | Commentaire d’hôte, propriétaire du port et empreinte de service brute. Les sous-listes `extrareasons/@ports` gardent leur représentation déclarative, avec attribution inchangée. |
| OS et topologie | Port OS de référence, ligne du référentiel, durée d’activité et dernier démarrage déclarés, champs `srtt`, `rttvar`, `to`. | Empreinte OS et séquences TCP/IPID/horloge. Les répétitions des mesures couvertes gardent leur position. Les règles historiques de sélection des traces et distances restent applicables. |
| Fin de capture | Le modèle existant conserve l’état global, le temps et les compteurs. | Résumé, message d’erreur et date d’affichage bruts. Une donnée libre n’atteste aucun effet. |
| NSE | `prescript`, `hostscript`, scripts de port, `postscript`, `table` et `elem` imbriqués. | Balises et structures non reconnues, scripts issus d’un port au protocole non interprété. L’identification de la catégorie du script ou de son déclencheur et l’exploitation aval restent hors de cette qualification. |

Le référentiel structurel reste la DTD Nmap 7.98 épinglée dans la
revue C07/C08. Elle n’est pas chargée par le lecteur. Les valeurs des
annexes restent déclaratives. Une adresse de réponse ou un nom d’hôte
n’élargissent aucun périmètre. Certaines sections non prises en charge
produisent un diagnostic générique, notamment les extensions de premier
niveau et les séquences reconnues sous l’hôte.
[Référentiel épinglé](NMAP_COVERAGE_REVIEW.md)

## Limites et non-régression

Les contrôles communs s’appliquent à toute la capture, y compris aux
sections brutes. Ils gardent les limites de 2 000 000 octets, 50 000
éléments, 32 niveaux, 32 attributs par élément et 4 096 octets par
champ selon le contrôle du lecteur borné. DTD externe, entités et
XInclude restent refusés. Les champs texte des éléments NSE ont aussi
un plafond de 4 096 octets UTF-8 quand ils ne contiennent que
des espaces. Les annexes plafonnent à 128 occurrences NSE, 1 024 nœuds
NSE parcourus et 512 enregistrements d’attributs.

Les plafonds propres aux annexes rendent l’annexe concernée indisponible
avec un diagnostic privé. Ils préservent les observations historiques
de la projection centrale. Le plafond de 1 Mio du JSON peut rendre
les annexes indisponibles pour tenir le budget. À la limite exacte du
format historique, la priorité va à la projection centrale. Si cette
projection dépasse à elle seule le plafond, le refus historique
`projection_bytes` s’applique. Les tests exercent cette distinction avec
un port explicite valide et un dépassement propre à NSE ou au JSON.

Les mesures et oracles antérieurs sont conservés. Les tests vérifient
la même empreinte brute pour le corpus NSE, les cinq occurrences de
l’oracle indépendant et les notes de provenance pour plusieurs
conteneurs. Les tests d’intégrité et d’archive rejouent les observations
stockées, le CLI privé, l’expurgation des deux API et la restauration.
Les tests de lecture ne lancent ni Nmap ni un script NSE.
[Oracles indépendants .1.7](NMAP_QUALIFICATION_CONTRACTS.md) ·
[Extension des oracles](../../tests/test_nmap_contracts.py) ·
[Qualification des interfaces](../../tests/test_nmap_archive_consultation.py)

## Reproduction et mesures

Les suites utilisent les fixtures locales, les processus synthétiques
et des copies d’archive isolées. Les modes hôte optionnels sont désactivés.

```bash
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30 \
  tests/test_nmap_contracts.py tests/test_nmap_extended.py \
  tests/test_nmap_archive_consultation.py tests/test_nmap_qualification.py \
  tests/test_results_api.py tests/test_lifecycle_archive.py
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
pyright benchmarks/recon_v2/nmap_archive.py benchmarks/recon_v2/nmap_extended.py \
  benchmarks/recon_v2/nmap_profile.py
git diff --check
```

Le rejeu ciblé final sur Python 3.14.6 passe **133 tests**. Le banc
apparié rejoue, sur CPU 10 sous WSL2 x86_64 et Ryzen 7 7735HS, les
vues privée et expurgée du reçu peuplé à 32 ports à chaud. Chaque
campagne comporte 60 paires. Le cas dense est un contrôle court
à 12 paires sous Python 3.14.6. Ces charges offrent une sortie
comparable aux versions épinglées `e00dc12` et `60dcd27`. Une
fixture avec annexes ajoutées se compare à son oracle de fidélité,
puisque sa forme privée évolue.

```bash
mkdir -p /tmp/argos-nmap-old /tmp/argos-nmap-equivalent
git archive 60dcd27 argos | tar -xf - -C /tmp/argos-nmap-old
git archive e00dc12 argos | tar -xf - -C /tmp/argos-nmap-equivalent
taskset -c 10 python -B -m benchmarks.recon_v2.nmap_extended \
  --baseline /tmp/argos-nmap-old --equivalent /tmp/argos-nmap-equivalent \
  --case 32_ports --view full --view summary --mode warm --populated-archive
taskset -c 10 python -B -m benchmarks.recon_v2.nmap_extended \
  --baseline /tmp/argos-nmap-old --equivalent /tmp/argos-nmap-equivalent \
  --case element_limit --view full --view summary --mode warm --repeats 12
```

| Rejeu | p95 privé (ms) | p95 expurgé (ms) | Plafond |
| --- | ---: | ---: | ---: |
| 32 ports, Python 3.12.15 | 3,74 | 3,44 | 4 ms |
| 32 ports, Python 3.14.6 | 3,35 | 3,41 | 4 ms |
| Dense, Python 3.14.6, contrôle court | 87,74 | 85,66 | 175 ms |

Ces cas passent également les contrôles relatifs du banc et conservent
les empreintes d’entrée, de reçu et de sortie sémantique face aux deux
comparateurs. Ce rejeu vérifie un risque de non-régression sur des
charges existantes. La campagne de référence .1.8.2 et ses données
restent épinglées. La contention et le coût de consultation de charges
NSE volumineuses restent en dehors de ce contrôle.
[Mesures de référence .1.8.2](NMAP_UNIFIED_READER_READINESS.md)

| Vérification | Résultat |
| --- | --- |
| Suite complète Python 3.12.15 | 1 640 réussis, 122 ignorés. |
| Suite complète Python 3.14.6 | 1 640 réussis, 122 ignorés. |
| Ruff, formatage, Pyright, bancs explicitement typés et `git diff --check` | Réussite. |
| Liens et ancres locaux | Réussite. |
