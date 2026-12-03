# Recon V2

Base `32b418d38f881405a0fbaf2ed46e5e0a9711ff41`. La qualification M4
reprend les [essais M2.7](RECON_QUALIFICATION.md) et
[la consolidation M2.7.1](RECON_CONSOLIDATION.md).

## M4.1 — Corpus préparé

Le [catalogue](../../benchmarks/recon_v2/corpus.json) fixe six applications
et les empreintes des manifestes historiques. Pour Juice Shop 19, crAPI v1 et
DVWA, réutiliser la composition privée M2.7.1 et ses relais. Le catalogue
contient les digests des services, auxiliaires compris. La recette conservée
dans `.argos/qualifications/m271/compose.lock.json` reste privée. Avant une
campagne, contrôler la recette et les images locales, créer un projet et des
volumes distincts, vérifier réseau interne, écoute locale, état initial et
readiness. Le projet historique et ses volumes servent d'archives. La
qualification du reset et de l'isolation appartient à M4.2b. L'inspection
Docker locale a retrouvé les 11 images amd64 par digest pour les 13 services.

Les trois [applications WSGI](../../benchmarks/recon_v2/fixtures.py) sont
indépendantes et utilisent uniquement la bibliothèque standard. Le portail
couvre les liens relatifs et un refus d'identité. La SPA couvre un shell
générique, un appel JSON et un lien généré dans le DOM. Le catalogue REST
publie un contrat OpenAPI et un refus d'identité. Les refus sont simulés sans
comptes ni transactions. Chaque instance future doit servir un seul callable,
sur sa propre origine de test. Leur contrat HTTP peut être vérifié en mémoire
avant tout essai hôte.

Le référentiel est un fichier de l'évaluateur, distinct du code des fixtures et
des entrées de mission. Pour chaque chemin, l'installation, l'exposition, la
visibilité et l'authentification sont des dimensions indépendantes. Une règle
de proxy de préfixe ne confirme pas une route feuille. Les états `unknown`
restent hors des dénominateurs qui exigent une preuve. L'échantillon historique
de 33 chemins et ses témoins négatifs sont conservés. Une réponse HTTP,
y compris un 401 ou un shell 200, demeure une mesure différente de la
présence d'un endpoint.

Après les six applications initiales, viser trois applications locales
admissibles et trois applications réservées originales. Les variantes d'un
même build, les profils TLS et les pannes ne comptent pas comme des applications
supplémentaires. Les jeux de développement et de réserve sont séparés par
application. Les sessions authentifiées restent liées à W4.3c.

## M4.2a — Diagnostic hors ligne

Le [gel historique](../../benchmarks/recon_v2/baseline.json) fixe l'ensemble
des 17 chemins ayant une réponse et des 16 omissions des bras contextuels
M2.7 et M2.7.1. Le [lecteur](../../benchmarks/recon_v2/audit.py) contrôle
les manifestes (135 et 176 entrées). Il recalcule les rapports Network,
Context, Fingerprint et Application Map, relit les reçus et rapproche les
références, candidats, réponses et nœuds. Les diagnostics détaillés sont
privés. La lecture ne lance aucun navigateur, worker, modèle ou outil réseau.

```bash
umask 077
sortie=$(mktemp -d data/qualification/m42a.XXXXXX)
.venv/bin/python -B -m benchmarks.recon_v2.audit \
  --archives .argos/qualifications > "$sortie/report.json"
```

Le GET de `/api/Products` reste un cas historique de mesure. La source
archivée atteste un POST protégé. Elle ne permet pas de qualifier le GET.

Les 16 omissions relatives au référentiel exact ont zéro ticket sur les
chemins attendus. Elles se répartissent comme suit.

| Classe | Nombre | Preuve ou limite |
| --- | ---: | --- |
| Token JavaScript trop long | 2 | Les littéraux `/api/Products` et `/rest/products/search` sont présents dans le bundle principal Juice Shop. Le tokenizer les englobe dans un token de 23 478 caractères, au-delà de la limite de 8 192. Le rejeu ne produit aucune référence exacte. |
| Sélection | 2 | `/robots.txt` de Juice Shop et crAPI figure dans le plan avec `candidate_budget`. Les deux autres stratégies l'ont reçu en HTTP 200. |
| Référence serveur Juice Shop | 1 | Route de version attestée dans les sources historiques. Visibilité anonyme indéterminée. |
| Assets crAPI et DVWA | 4 | Présents dans les références historiques, sans candidat exact. La visibilité des deux assets crAPI et des deux assets DVWA doit être établie. |
| Préfixes du proxy crAPI | 3 | Le proxy atteste des préfixes. L'exposition des routes feuilles reste à vérifier. |
| Frontière de connexion DVWA | 4 | La collecte s'arrête sur la page de connexion. Le besoin d'identité de chaque ressource demeure indéterminé. |

Les rapports contextuels conservent les **54** états
`generic_response_suspected`, avec un reçu par URL. Les cartes finales
exposent les **54** ressources comme `observed`. L'état générique reste donc
disponible dans le ledger, mais le nœud seul ne restitue pas cette nuance. Le
rapport W6 et ses exports sont reconstruits sur chacun des six essais.
L'index W6 de la découverte contient 24, 4 et 3 reçus par campagne sur les
trois applications. **Aucun des 54 reçus d'énumération concernés n'est dans
cet index**. La conservation de l'incertitude dans une restitution qui
agrège découverte et énumération reste une porte ouverte.

| Composant M2.7.1 | Contribution sur les trois essais contextuels | Coût archivé |
| --- | --- | --- |
| Nmap | Trois couples IP/port observés ouverts | 14,58 / 24,53 / 14,48 s. Paquets non mesurés. |
| Collecte HTTP et extraction | 10 premières réponses de référence | 24 / 4 / 3 tickets. 23,42 / 10,60 / 2,84 s. |
| Cartes et fingerprinting | 17 relations de l'échantillon. Six des sept technologies du référentiel commun. | Carte initiale 0,06–0,24 s, fingerprinting 0,09–0,19 s, carte finale 0,24–0,67 s. |
| Gobuster | 73 candidats avec réponse, zéro première réponse du référentiel | 79 tickets avec ses contrôles. |
| ffuf | 23 candidats avec réponse, sept premières réponses du référentiel | 23 tickets sur ces essais. |
| Énumération totale | 96 candidats et six tickets de contrôle | 121,10 / 38,73 / 38,73 s. |
| DOM | Zéro navigation | Non mesuré. |
| API | Comptage des opérations projetées dans le graphe | Couverture API non mesurée. |

Le coût wall-clock par outil natif, le temps du tokenizer pendant la mission
et le trafic physique ne sont pas reconstructibles à partir des traces
actuelles. Le lecteur ajoute des chronomètres pour les projections hors
ligne. Ces valeurs incluent leurs propres vérifications et ne sont pas
additives. Les premières réponses sont attribuées selon l'ordre archivé.
Elles ne mesurent pas l'effet de retirer une étape.

## Portes M4.2b — À valider avant exécution

| Axe | Contrôle et seuil |
| --- | --- |
| Reproductibilité | Vérifier digests, montage, état initial, reset et fin propre. Trois répétitions appariées par cellule avec les mêmes binaires, stratégies et enveloppes signées. Séparer les phases de mise en place et d'exécution. |
| Réseau | Compter les couples IP/port soumis, observés et non résolus. Mesurer séparément durée et coût réseau si les compteurs d'hôte sont disponibles. Zéro sortie hors mandat. |
| HTTP | Préserver les 17 chemins historiques exacts et attribuer chaque écart à un stade, ou à une preuve manquante documentée. Distinguer réponse, accès, ressource référencée et endpoint confirmé. |
| DOM et API | Sur la SPA, suivre le document, le script, l'appel JSON et le lien DOM. Sur l'API, distinguer contrat OpenAPI et échange attesté par méthode et chemin. Aucun dénominateur commun avec les chemins HTTP. |
| Technologies | Préserver les 6/7 historiques à référentiel constant. Évaluer les versions attestées à part. Garder les déclarations et les contradictions. |
| Incertitude | Aucun témoin absent ni shell générique confirmé dans une vue de qualification. Contrôler ledger, carte et W6 selon leur portée. Les 54 divergences sont une dette connue et restent visibles tant que la projection n'est pas corrigée. |
| Intégrité et reprise | 100 % des renvois de preuve vérifiables. Refus, annulation, révocation, crash et nettoyage ont un résultat explicite. Zéro rejeu d'action incertaine. |
| Performance | Mesurer par étape avec les mêmes entrées, en ajoutant des horodatages autour des adaptateurs et de l'extraction dans le banc de qualification. Collecter tickets, répétitions, octets et CPU/RAM attribuables. Publier médiane et plage. P95 seulement à partir de 30 mesures comparables. |

Les tests hors ligne couvrent le contrat des fixtures, le refus d'archives
altérées et le diagnostic d'un token trop long. Les essais hôte réutiliseront
les fixtures existantes dans les tests de transport, navigateur et
reconnaissance, sous Python 3.12 et 3.14. Les résultats de suite ignorés
restent distincts de la qualification hôte. Les éventuelles corrections
du produit relèvent de M4.2c, après mesure à comportement constant.
Après une correction de l'extracteur, conserver ce diagnostic avec sa
révision de code et mesurer le nouveau comportement dans un rejeu distinct.

## Validation de cette tranche

Les trois fixtures ont fait l'objet de 15 vérifications de réponse en mémoire.
Les cinq tests ciblés `tests/test_recon_v2_audit.py` passent sous Python
3.12.15 et 3.14.6. Les six rapports de mission recalculés donnent les mêmes
projections avec les deux interpréteurs, hors chronométrage. Ruff, le contrôle
de formatage, Pyright sur le dépôt et le banc, les liens locaux et
`git diff --check` passent. Les contrôles Docker se limitent aux métadonnées
des images présentes.
La suite régulière `python -m pytest -q -o faulthandler_timeout=30` passe
sous les deux versions avec 1 457 réussites et 121 tests ignorés chacune
(140,79 s en 3.12 et 144,59 s en 3.14). Une première exécution sous sandbox
est interrompue après un blocage AnyIO. La relance hôte conserve les essais
optionnels réseau, navigateur et isolation désactivés. La qualification de
ces chemins, le reset des laboratoires et la mesure des durées propres aux
adaptateurs pendant une mission restent à faire en M4.2b.

## M4.2b — Qualification partielle

Base `0d8d0bb`. Le [banc](../../benchmarks/recon_v2/qualify_baseline.py)
vérifie l'empreinte SHA-256 du catalogue
`f4e73d282a321671a842fc175cf70cdc9281d5448443e3968a03f20c97d66a5f`.
Les dénominateurs restent 11 chemins historiques par application, et cinq
contrats HTTP par fixture. Un 401 ou un shell générique HTTP 200 représente
une réponse de référence. Le refus et la nature générique restent visibles
dans la notation. Le banc exécute des requêtes fixes sur ses propres serveurs
WSGI, bornés à la boucle locale. Son mode archives ne fait aucun trafic.

```bash
umask 077
sortie=$(mktemp -d data/qualification/m42b.XXXXXX)
.venv/bin/python -B -m benchmarks.recon_v2.qualify_baseline > "$sortie/fixtures.json"
.venv/bin/python -B -m benchmarks.recon_v2.qualify_baseline \
  --archives .argos/qualifications > "$sortie/archives.json"
```

| Environnement | HTTP | DOM et API | Réseau et cycle de vie |
| --- | --- | --- | --- |
| Juice Shop | 7/11 sur archives | DOM et API non mesurés | Archives et métadonnées Docker vérifiées. Campagne active non exécutée. |
| crAPI | 5/11 sur archives | DOM et API non mesurés | Archives et métadonnées Docker vérifiées. Campagne active non exécutée. |
| DVWA | 5/11 sur archives | DOM et API non mesurés | Archives et métadonnées Docker vérifiées. Campagne active non exécutée. |
| Portail WSGI | 5/5 par répétition | Défi d'authentification HTTP simulé, sans session | Boucle locale et fermeture du listener vérifiées sur trois répétitions par Python. |
| SPA WSGI | 5/5 par répétition. Le témoin absent retourne le même shell 200 que la racine. | Réponse JSON et route liées au contrat HTTP. Rendu contrôlé dans les essais Chromium séparés. | Même contrôle de cycle de vie que le portail. |
| API WSGI | 5/5 par répétition | GET `/v1/books` déclaré dans OpenAPI et observé par HTTP. Défi d'authentification du profil observé séparément. | Même contrôle de cycle de vie que le portail. |

Les trois fixtures sont sans état. Chaque répétition ouvre un listener neuf
et vérifie les statuts et empreintes de corps, identiques sur les trois essais.
Les neuf listeners ferment sous chaque Python. Cela vérifie la boucle locale
et le nettoyage du banc. Les essais d'isolation du worker couvrent séparément
la protection du fichier hôte, du réseau de l'hôte et la fin des descendants.
Le moteur d'inventaire TCP et la mesure du trafic physique restent non qualifiés.

Docker expose les 11 digests amd64 pour les 13 services historiques.
L'inspection du projet historique trouve 13 conteneurs arrêtés, zéro liaison de
port publiée par Docker et trois réseaux marqués internes. Les états initiaux,
la santé, le trafic, le reset et le nettoyage d'une nouvelle campagne dans les
trois piles historiques restent non mesurés.

### Coût des archives et portée de W6

| Application | Temps total M2.7 → M2.7.1 | Énumération | Tickets HTTP | CPU enfants | Pic RSS par processus enfant |
| --- | ---: | ---: | ---: | ---: | ---: |
| Juice Shop | 55,37 → 163,65 s | 7,15 → 121,10 s | 28 → 58 | 0,510 → 1,082 s | 70 484 → 70 536 Kio |
| crAPI | 25,95 → 79,36 s | 7,67 → 38,73 s | 11 → 38 | 0,171 → 0,556 s | 66 052 → 67 032 Kio |
| DVWA | 53,71 → 57,38 s | 35,74 → 38,73 s | 37 → 37 | 0,498 → 0,521 s | 57 852 → 56 956 Kio |

Au total, 76 → 133 tickets pour les mêmes 17 chemins du référentiel examinés.
Le temps passe de 135,03 à 300,39 s. L'énumération représente 147,98 s des
165,36 s supplémentaires. Juice Shop et crAPI passent d'une énumération
partielle à une exécution complète du plan. crAPI ajoute aussi 10,32 s
de réseau et 7,36 s de collecte. DVWA conserve le même nombre de tickets
et présente un écart de 2,98 s sur l'énumération. Ces différences localisent
le coût par phase. Les traces historiques ne permettent pas de l'attribuer
à un adaptateur, à une modification ou à la charge hôte de manière causale.
Le pic par processus enfant n'est pas la RAM cumulée de la mission.

Sur la qualification WSGI, la médiane de cinq requêtes par répétition est
comprise entre 6,75 et 8,96 ms selon la cellule Python/application. La plage
observée est 6,22–17,29 ms. Le CPU par répétition est de 8,13–22,25 ms, dont
démarrage et arrêt du serveur dans le même processus. Le pic RSS du processus
est de 30 708–37 088 Kio, cumulatif au cours du processus. Mesures
descriptives avec charge concurrente de validation. Ces observations
n'établissent aucun p95 et ne comparent pas les stratégies. Les appels HTTP
directs du banc n'émettent aucun ticket Argos. Les durées de préparation,
des échanges et de fermeture sont enregistrées séparément.

Le rapprochement est fait par identifiant de reçu. En M2.7.1, W6 indexe 31
reçus de découverte au total, soit 24, 4 et 3. Les 102 reçus
d'énumération sont en dehors de cet index. M2.7 présente 45 reçus
d'énumération hors index. Les 54 états génériques de M2.7.1 restent liés aux
preuves dans le rapport contextuel et apparaissent comme `observed` dans
la carte. La portée actuelle de W6 explique leur absence de l'index. Une vue
qui englobe l'énumération devra restituer la classification et sa provenance.

### Contrôles du worker Chromium et du runtime

Le test de worker existant exerce une fixture SPA distincte des callables
WSGI. Il vérifie, pour HTTP et TLS, trois reçus liés au document, au script
et à l'appel JSON, puis un lien DOM. Les trois répétitions par couple
Python/transport réussissent (12/12). Le temps du cas de test complet
inclut démarrage, capture, preuves et fermeture.

| Python | HTTP, médiane [min–max] | TLS, médiane [min–max] |
| --- | ---: | ---: |
| 3.12 | 11,02 [10,70–11,95] s | 11,56 [11,36–11,60] s |
| 3.14 | 11,31 [11,20–14,82] s | 11,65 [10,94–12,48] s |

Les essais séparés sur le worker
confirment le refus d'un certificat hors confiance, l'annulation pendant
un échange imbriqué et le nettoyage des processus après arrêt de leur
propriétaire. Les quatre contrôles hôte d'isolation, révocation et rollback
passent sous les deux Python. Les indicateurs de temps CPU et de pic mémoire
des groupes de tests se trouvent dans les fichiers `*.cost`. Leurs valeurs
agrègent pytest et ses enfants et ne sont pas des mesures par composant.

### Anomalies confirmées et recommandations M4.2c

- **CLI SPA**. Les trois essais CLI échouent sur les deux versions de
  Python avant le lancement du navigateur. La collecte initiale termine
  `partial/coverage_partial` et le CLI renvoie 3. Sur les bases de test
  conservées, le script est visité et la réponse API JSON est classée
  `non_html` sur HTTP et TLS. Le cas de réponse retenue expire pendant
  cette collecte statique. Les trois cas enregistrent quatre tickets et
  zéro navigation. Il faut trancher le contrat entre collecte partielle,
  preuve API non HTML et passage explicite au navigateur. Préserver le
  résultat partiel, les refus et la reprise sans rejeu dans les tests.
- **Incertitude de présence**. Conserver la preuve de transport des 54
  réponses génériques tout en faisant apparaître leur ambiguïté dans la
  carte. L'index W6 garde un périmètre explicite. Toute extension exige
  un dénominateur et des renvois de preuve vérifiables.
- **Coûts natifs**. Les mesures historiques justifient de séparer
  lancement, précontrôle, HTTP et finalisation dans les futures traces de
  qualification. Préserver les états partiels. Éviter de faire passer le
  surcoût observé pour une régression imputée à un seul composant.
- **Omissions historiques**. Conserver les deux pertes lexicales et les
  deux exclusions par plafond comme cas de référence. Pour les 12
  absences de candidat, maintenir les préconditions inconnues.

Les rapports et journaux sont conservés sous `data/qualification/m42b.*`,
hors Git. La qualification à six environnements demeure partielle. Les
stratégies, outils et budgets restent ceux de la base.

### Validation M4.2b

- Rejeu des deux manifestes d'archives, 135 et 176 fichiers, sous Python
  3.12.15 et 3.14.6. Les projections sont identiques hors chronométrage.
- Le banc HTTP ferme les neuf listeners sur chacun des deux Python.
  Les tests existants du lecteur passent (5/5 par version).
- Les suites régulières passent sous les deux versions avec 1 457 réussites
  et 121 tests ignorés chacune (122,02 s en 3.12 et 131,80 s en 3.14).
  Le premier essai 3.14 avait deux échecs liés à l'umask 077 hérité dans
  les tests de permissions. L'essai 3.12 associé a été interrompu.
  Les relances utilisent l'umask 022 dans le processus de test et
  conservent les journaux dans un répertoire privé.
- Les essais hôte restent séparés de la suite régulière. Le lot
  CLI/isolation/runtime donne trois échecs et quatre réussites par Python.
  Le lot worker Chromium donne cinq réussites par Python, puis quatre
  réussites supplémentaires par Python sur les deux répétitions HTTP/TLS.
- Ruff, formatage, Pyright sur le dépôt et le banc, liens locaux et
  `git diff --check` passent. Aucun scan externe, lancement de scanner
  ou changement de stratégie, d'outil ou de budget.

## M4.2c — Fiabilité et restitution

Base `e2493de`. L'exécution active des trois laboratoires historiques reste
non qualifiée. Les changements portent sur le passage HTTP/navigateur dans
le CLI et la restitution des preuves locales. La stratégie, les outils, les
quotas, la configuration signée et les baselines historiques restent
identiques.

| Contrôle | Avant M4.2c | Après M4.2c |
| --- | --- | --- |
| Collecte CLI sur la fixture SPA | L'essai attendait le code 0. La collecte statique atteignait le JSON et terminait partielle avec quatre tickets, ce qui empêchait le test de poursuivre vers Chromium. | Le code 3 conserve `partial/coverage_partial` et le motif `non_html`. L'essai interprète l'état puis appelle explicitement le navigateur. Sur HTTP et TLS, deux navigations et une observation API sont restituées. Neuf tickets et neuf reçus sont vérifiés. Le rapport reste partiel. |
| Arrêt et reprise | La fixture retenait la réponse JSON dès la collecte statique. Le scénario d'arrêt ne s'exécutait pas au bon stade. | La fixture retient maintenant la lecture du navigateur. Arrêt, refus de reprise implicite et reprise explicite sans rejeu sont vérifiés. |
| Arrêts de sécurité | `browse` pouvait remplacer un motif d'arrêt de sécurité par `browser_discovery`. | Les trois motifs persistés sont rendus tels quels avant toute nouvelle navigation ou requête, avec ou sans `--resume`. |
| Projection de l'incertitude | 54 cas génériques dans les ledgers M2.7.1. La carte seule expose des ressources `observed`. | `map-report --context-run-id` relie les 54 cas à la carte, à la source et au reçu exact. Les états sans lien restent dans le ledger. La carte historique demeure inchangée. |
| Périmètre W6 | 31 reçus de découverte et zéro des 102 reçus d'énumération. | Mêmes dénominateurs. Les preuves de la vue contexte/carte restent dans une restitution explicite avec leurs liens. |
| Lexique JavaScript | Deux omissions liées au token long du bundle historique. | Les omissions historiques restent reproductibles. Les tests synthétiques vérifient limite de token, commentaire ou chaîne incomplets, octet UTF-8 invalide et absence d'expansion du front sur un reçu tronqué. Une chaîne malformée peut encore produire une référence vérifiable. Ce cas connu fait l'objet d'un `xfail(strict=True)`. |

Les trois essais CLI passent sous chaque Python (81,69 s en 3.14 et
72,28 s en 3.12). Le journal 3.14 conserve une trace de diagnostic
`faulthandler` à 30 s pendant le test hôte, lequel finit avec succès.
L'enveloppe signée n'a pas été relevée. L'explication du statut partiel est
émise sur stderr et le JSON conserve son contrat. Le passage au navigateur
reste une action explicite. Voir le
[contrat navigateur](WEB_BROWSER_RUNTIME.md) et l'[index W6](WEB_CLIENT_REPORT.md).

La vue contextuelle vérifie les deux rapports et exige une même mission et
un ledger terminal. L'association à un nœud requiert le même identifiant
de reçu, la même empreinte et une source portée par le nœud. Les cartes
existantes sont vérifiées selon leur projection d'origine. Le nouveau champ
de restitution reste optionnel. Le rejeu des 135 et 176 fichiers des
baselines produit les mêmes composantes sémantiques qu'en M4.2b, avec les
54 liens supplémentaires dans la vue contextuelle.

### Coûts observables

Le banc relève le temps écoulé et le temps CPU de chaque lecteur hors ligne,
y compris Network, Context, plan, Fingerprint, carte, reçus et exports W6.
La vue combinée prend 1,299–1,308 s pour Juice Shop, 0,526–0,531 s pour
crAPI et 0,376–0,393 s pour DVWA sur les deux rejeux locaux. Ce temps inclut
les deux vérifications. Il ne mesure pas le seul coût du rapprochement.

Pour les étapes natives, les archives fournissent des marqueurs de fin
mais pas les heures de début de chaque adaptateur. Le banc expose les
intervalles entre marqueurs en tant que tels. Exemple M2.7.1 sur Juice
Shop : 112,855 s de la création du run à la fin de la première étape puis
7,563 s jusqu'à la fin de la suivante. Ces intervalles peuvent contenir
l'attente et les coûts du runtime. La durée native et le coût CPU/RAM par
adaptateur pendant une mission restent non mesurés.

### Limites et recommandations

- Maintenir l'état `partial` et ses raisons dans les intégrations qui
  enchaînent explicitement collecte et navigateur. Le retour 3 exige une
  interprétation du rapport. Les arrêts de sécurité conservent leur
  terminalité et le budget reste celui du mandat.
- Étudier séparément un traitement prudent des chaînes malformées et du
  signal `parser_limited`. Les tests ajoutés reproduisent le défaut sans
  changer la sélection des références.
- Conserver la séparation entre les preuves W6 et celles de l'énumération.
  Étendre un rendu uniquement avec des liens d'intégrité explicites.
- Les essais actifs sur les laboratoires historiques, leur reset et leur
  nettoyage, l'inventaire TCP actif, le coût des adaptateurs et le trafic
  physique restent hors de la qualification de cette tranche.

Les résultats détaillés et journaux sont privés sous
`data/qualification/m42c.*`.

### Validation M4.2c

Les suites régulières `python -m pytest -q -o faulthandler_timeout=30`
donnent **1 466 réussites, 121 ignorés et un échec attendu** sous Python
3.12.15 et 3.14.6 (125,14 s et 128,76 s). La sélection hôte
`tests/test_web_browser_cli_network.py` donne trois réussites par Python.
Les deux rejeux archivés conservent les empreintes, les 17 chemins examinés,
les 16 omissions et le périmètre historique de W6. Ruff, formatage, Pyright
sur le dépôt et le banc, liens locaux et `git diff --check` passent.

## M4.2d — Délimitation lexicale et consolidation

Base `9490819`. Le tokenizer garde ses règles d'extraction. La couche de
lecture traite comme ambigu un délimiteur de chaîne laissé hors des tokens,
un saut de ligne non échappé dans une chaîne simple, un commentaire de bloc
non clos ou un flux UTF-8 invalide. Dans ces cas, le script marque
`parser_limited` et aucune de ses références ne peut être programmée.
La collecte garde le reçu source, sa classification et l'état partiel.

Un token bien délimité qui dépasse la limite existante est ignoré avec
`parser_limited`. Les autres tokens valides du script restent exploitables
selon les mêmes règles qu'avant. Un reçu tronqué garde
`response_incomplete`. Les références JavaScript retenues sur son préfixe
restent des observations statiques et le front ne s'étend pas. Les tests
vérifient les cas malformés avec et sans guillemet final, les commentaires
incomplets, l'UTF-8 invalide, une continuation CRLF correctement échappée
et un template multiligne simple.

La lecture reste une analyse lexicale limitée. Elle ne valide pas la
grammaire complète de JavaScript ni les expressions régulières et templates
arbitraires. Une construction que le tokenizer ne sait pas délimiter peut
réduire la couverture. Aucun seuil ni budget signé ne change.

### Comparaison avant et après

Le [banc lexical](../../benchmarks/recon_v2/lexical.py) relit les trois
bundles archivés après vérification du manifeste, et cinq cas synthétiques
identiques de part et d'autre de la correction. Chaque cellule contient
15 mesures de temps écoulé et de CPU, avec médiane et plage dans le rapport
privé. Le banc ne réexécute aucune mission. Il vérifie la stabilité des
sorties entre répétitions et enregistre des empreintes plutôt que des URL.
Les huit empreintes d'entrée concordent sous chaque Python. Aucune nouvelle
référence vérifiable n'apparaît dans ce corpus.

```bash
umask 077
sortie=$(mktemp -d data/qualification/m42d.XXXXXX)
.venv/bin/python -B -m benchmarks.recon_v2.lexical \
  --archives .argos/qualifications > "$sortie/lexical.json"
```

| Entrée | Références vérifiables avant → après | Temps écoulé médian Python 3.12 | Temps écoulé médian Python 3.14 |
| --- | ---: | ---: | ---: |
| Synthétique ordinaire | 1 → 1 | 0,038 → 0,032 ms | 0,063 → 0,076 ms |
| Synthétique long, près de 2 Mio | 1 → 1, analyse limitée des deux côtés | 513,63 → 497,27 ms | 482,75 → 491,45 ms |
| Chaîne malformée | 1 → 0 | 0,057 → 0,008 ms | 0,050 → 0,013 ms |
| Chaîne tronquée après un appel | 1 → 0 | 0,035 → 0,023 ms | 0,026 → 0,047 ms |
| Octet UTF-8 invalide | 1 → 0 | 0,040 → 0,003 ms | 0,022 → 0,005 ms |
| Juice Shop, bundle principal | 25 → 25 | 196,41 → 211,26 ms | 190,97 → 200,79 ms |
| Juice Shop, bundle vendor | 0 → 0 | 279,80 → 288,08 ms | 295,61 → 303,15 ms |
| crAPI, bundle vendor | 0 → 0 | 174,19 → 178,45 ms | 185,85 → 180,45 ms |

Les trois cas ambigus passent de `parser_limited=false` à
`parser_limited=true`. Les trois bundles gardent respectivement 107, 5 et
1 références totales. Les écarts de temps sont descriptifs. La médiane du
bundle principal augmente d'environ 5 à 8 % selon l'interpréteur. Ces mesures
ne permettent pas d'estimer un p95 ni le coût d'une mission.

Les deux manifestes historiques (135 et 176 entrées) restent valides.
La comparaison des projections hors ligne confirme les 17 chemins
examinés, les 16 omissions, les 54 liens contextuels et l'index W6 de
31 reçus de découverte, avec les 102 reçus d'énumération hors index.
Le rejeu lexical conserve les deux omissions historiques liées au token
trop long. Les rapports privés sont rangés sous
`data/qualification/m42d.*`.

### Bilan consolidé et intégration

| Lot | Résultat consolidé |
| --- | --- |
| M4.1 | Corpus de trois laboratoires historiques et trois fixtures bénignes, images et références indépendantes figées. |
| M4.2a | Localisation des 16 omissions et des 54 divergences entre ledger et carte. Rejeu reproductible des preuves. |
| M4.2b | Qualification partielle. Fixtures HTTP, worker DOM/API et contrôles d'isolation exercés. Trois échecs CLI par Python consignés. |
| M4.2c | Trois essais CLI réussis par Python avec état partiel conservé. Arrêts de sécurité maintenus. Vue de carte avec contexte, limites W6 et mesures des lecteurs hors ligne. |
| M4.2d | Anomalie de délimitation reproduite puis corrigée. Cas ambigu limité sans référence vérifiable. Comparaison du même corpus avant et après, preuves et baselines intactes. |

Les campagnes actives sur les trois laboratoires historiques, leur état
initial et leur remise à zéro, l'inventaire TCP actif et les mesures natives
par adaptateur ou par paquet restent non qualifiés. Un résultat partiel
reste partiel dans les rapports et dans la roadmap.

Le 28 novembre 2026, `main` a avancé de
`32b418d38f881405a0fbaf2ed46e5e0a9711ff41` à
`98228f21b557f05c460c01a91ac1d2f3a337db93` après vérification de
l'ascendance, de la tête distante et de l'arbre de travail. La branche
locale `feat/m4-recon-v2` a été supprimée après la réussite des trois jobs
sur le SHA publié. La branche n'existait pas sur le distant. Les archives
privées et rapports de mesure restent hors Git.
[CI du commit publié](https://github.com/JN13012/argos/actions/runs/46148360775)

### Validation M4.2d

Les suites régulières `python -m pytest -q -o faulthandler_timeout=30`
passent avec **1 475 réussites et 121 ignorés** sous Python 3.14.6
(127,58 s) et 3.12.15 (121,82 s). L'échec initial 3.12 sur le test de
reprise après crash est conservé. Le processus enfant s'est arrêté avant
`running` et son stderr n'a pas été remonté par le test. Une tentative de
rejeu a ensuite révélé une installation `pluggy` incomplète dans
l'environnement sous `/tmp`. Le test isolé et la suite complète passent
après reconstruction d'un environnement privé à partir des distributions
locales aux versions verrouillées, sans accès réseau.

Ruff, formatage, Pyright sur le dépôt et le banc, liens locaux et
`git diff --check` passent. Les essais hôte optionnels n'ont pas été
réexécutés dans cette tranche.

## M4.3a/b — Qualification quantitative de la couverture

Base publiée `98228f2`. Mesures soumises à validation sur
`feat/m4-recon-coverage`. Le [catalogue gelé](../../benchmarks/recon_v2/corpus.json)
et les référentiels M2.7/M2.7.1 restent inchangés. Les deux rejeux ont vérifié
les 135 et 176 empreintes des manifestes ainsi que l'empreinte de la
composition historique. Les trois laboratoires historiques ont été évalués
sur archives. Les essais actifs se limitent aux requêtes fixes des
fixtures WSGI sur boucle locale et à Chromium isolé sur réponses en mémoire.

### Unités de mesure

- Les archives HTTP sont notées par origine, méthode et chemin exact, requête
  comprise lorsqu'elle existe. Le rappel est la part des 33 couples
  échantillonnés qui ont reçu une réponse, indépendamment du statut. La
  sous-population `configured` exprime la configuration déclarée. Pour mesurer
  la présence réelle, il manque le statut indépendant des sorties hors
  référentiel et l'exposition exacte de plusieurs routes.
- Les réponses WSGI sont notées contre le statut et le défi d'authentification
  attendus. La capture statique en mémoire note séparément chaque référence
  vérifiable par triplet source, destination et provenance. Les témoins
  négatifs restent dans les mesures HTTP et sont isolés du score d'extraction.
- Le DOM est noté sur les liens exacts restitués par le worker. L'API est
  évaluée séparément comme déclaration OpenAPI, référence JS, appel observé
  au navigateur et échange HTTP. Une déclaration seule ne prouve pas l'appel.
- La précision vaut TP/(TP+FP) sur le périmètre étiqueté. Un dénominateur
  vide ou une vérité terrain insuffisante donne « n. m. ». Le réseau historique
  vérifie le plan de ports explicite et sa restitution. Il ne fournit pas un
  référentiel d'inventaire TCP. Le score de technologies porte sur les noms
  probables ou confirmés et distingue installation et déclaration de version.

### Matrice quantitative

| Environnement | HTTP | DOM et API | Réseau | Technologies M2.7.1 |
| --- | --- | --- | --- | --- |
| Juice Shop, archive | 7/11 (63,6 %), 4 omissions, 27 reçus ambigus | 0 navigation, couverture DOM/API n. m. | 1/1 couple TCP prévu observé ouvert | Rappel 2/3, précision 2/2. Express omis |
| crAPI, archive | 5/11 (45,5 %), 6 omissions, 27 reçus ambigus | 0 navigation, couverture DOM/API n. m. | 1/1 couple TCP prévu observé ouvert | Rappel 3/3, précision 3/3. OpenResty et nginx désignent la distribution et son cœur |
| DVWA, archive | 5/11 (45,5 %), 6 omissions, 6/6 témoins répondent 404 | 0 navigation, couverture DOM/API n. m. | 1/1 couple TCP prévu observé ouvert | Rappel 2/2, précision 2/2 |
| Portail WSGI | 5/5 contrats et 2/2 références HTML par répétition | DOM et API n. m. | 3/3 listeners ouverts sur boucle locale puis fermés par Python | n. m. |
| SPA WSGI | 5/5 contrats par répétition, dont 1 shell générique témoin. 1/1 référence HTML et 1/1 référence JS | DOM 1/1 et API 1/1 dans le worker isolé par Python. Aucun lien DOM émis par la capture statique du JSON | 3/3 listeners ouverts sur boucle locale puis fermés par Python | n. m. |
| Catalogue REST WSGI | 5/5 contrats et 1/1 référence HTML par répétition | API 1/1 opération déclarée et extraite. Deux réponses API du contrat observées, dont un 401. DOM n. m. | 3/3 listeners ouverts sur boucle locale puis fermés par Python | n. m. |

Résultats stables sous Python 3.12 et 3.14. HTTP WSGI **90/90 contrats**
sur les deux versions, dont **18/18 témoins**. Les 36 références
statiques positives sur 36 attendues sont les seules émises depuis les
sources positives. Précision et rappel de cette extraction de fixture à
100 %. Le témoin SPA fait aussi émettre la référence au script de son shell.
Ce lien figure réellement dans la réponse. L'empreinte de contenu égale à
celle de la racine identifie l'ambiguïté sur l'existence de la route. Les
deux 401 restent `authentication_required`. Le rendu isolé n'effectue
aucune navigation vers le lien DOM. Il médie exactement trois offres
document/script/fetch et crée zéro ticket HTTP de mission. Le profil REST
protégé est exercé par requête fixe. Le document OpenAPI n'y fait pas référence.

Chaque bras contextuel historique retrouve **17/33 (51,5 %)** couples échantillonnés
et **10/14 (71,4 %)** couples configurés. Il reçoit **6/15** témoins absents,
tous 404. M2.7 compte 50 couples répondus hors référentiel et témoins.
M2.7.1 en compte 107. La précision de présence ne peut pas être établie.
Le graphe DVWA porte les six 404 témoins comme `observed`, état de réception
HTTP. En M2.7.1, la vue contexte/carte relie les **54/54** reçus génériques
au ledger et aux nœuds. L'index W6 contient **31** reçus de découverte et
**0/102** reçus d'énumération, conformément à sa portée.
Le compteur d'ambiguïtés compte les classifications produites dans
l'archive. M2.7 ne fournit pas les mêmes classifications génériques.

Technologies sur le référentiel commun aux deux campagnes, **2/7 → 6/7**
(28,6 % → 85,7 %). Avec OpenResty inclus selon la référence M2.7.1, **7/8**
(87,5 %, précision 7/7 sur ce panel). Trois des quatre versions installées
de référence sont retrouvées, Apache, PHP et OpenResty. La version jQuery de
référence est déclarée, et l'archive ne fournit pas de version Angular
installée indépendante pour noter la valeur détectée.

### Localisation et niveau de confiance

| Signal | Stade constaté | Attribution et preuve restante |
| --- | --- | --- |
| 2 omissions Juice Shop | Extraction JS avant sélection | **Démontré** sur les octets conservés. Les deux littéraux sont dans un token au-delà de la limite. La méthode GET de `/api/Products` reste indéterminée. |
| 2 omissions `robots.txt` | Sélection, avant ticket | **Démontré** par `candidate_budget`. Les autres bras historiques ont répondu 200. |
| 4 assets et 1 route serveur | Aucun candidat exact ni reçu | **Indéterminé**. Les captures disponibles ne délimitent pas découverte, exposition et rétention. Il faut la réponse source, son statut de complétude et des liens de provenance jusqu'au plan. |
| 3 feuilles crAPI | Pas de candidat exact | **Indéterminé**. Les préfixes prouvent la configuration de routage. Une référence indépendante par méthode et feuille manque avant de chiffrer un défaut. |
| 4 chemins DVWA | Pas de candidat après la frontière de connexion | **Probable** que la frontière réduise l'observabilité. Le besoin d'identité par chemin reste **indéterminé**. Il faut un référentiel d'exposition par rôle et les preuves de redirection. |
| 54 réponses génériques et 6 témoins 404 | Classification puis projection | **Démontré**. Les preuves détaillées distinguent les réponses et leur nature. Le nœud `observed` seul perd cette information pour le lecteur. |
| Lien SPA absent en capture statique du JSON | Classificateur, avant cartographie | **Démontré**. Le JSON de données est `non_html`. Le rendu génère le lien attendu, séparément de l'offre réseau API. |
| Express non émis | Fingerprinting | **Démontré** au stade de la sortie. La cause amont reste **indéterminée**. Il manque une trace des indices éligibles, retenus ou rejetés par règle et reçu. |

### Coûts disponibles

| Composant ou phase | Mesures |
| --- | --- |
| Réseau historique, trois bras | 43,00 → 53,58 s pour trois couples. Comptage de paquets indisponible |
| Collecte historique | 36,78 → 36,86 s. En M2.7.1, 31 tickets et 10 premières réponses du référentiel |
| Énumération historique | 50,57 → 198,55 s. En M2.7.1, 102 tickets dont six contrôles, et sept premières réponses. Gobuster ajoute zéro première réponse aux trois essais M2.7.1. Ce comptage chronologique ne prouve pas l'effet d'une suppression |
| Cartes initiale et finale, fingerprinting | 1,15 → 1,66 s pour les deux cartes, 0,23 → 0,38 s pour le fingerprinting |
| Mission historique, trois bras | 135,03 → 300,39 s et 76 → 133 tickets. CPU enfants 1,179 → 2,159 s. Maximum des pics RSS individuels observés 70 484 → 70 536 Kio |
| HTTP WSGI isolé | Médianes de cinq échanges 6,18–7,19 ms. CPU par répétition 7,20–17,04 ms et pic RSS du processus 34 632–38 148 Kio |
| Capture statique des fixtures | Médianes de cinq réponses 0,20–0,96 ms écoulées et 0,20–0,97 ms CPU. Trois répétitions par cellule |
| DOM/API SPA isolés | 8,04 s en 3.12 et 7,78 s en 3.14, CPU agrégé 1,63–1,65 s, pic RSS observé par `time` 50 564–56 972 Kio. Démarrage et fermeture compris |

Les durées de phase sont celles des archives. Les lecteurs hors ligne
exposent séparément temps écoulé et CPU par composant. Les intervalles entre
marqueurs de fin d'adaptateurs ne mesurent pas leurs durées natives. Les
pics de processus et les octets de réponse conservés ne représentent ni
la mémoire cumulée de la mission ni le trafic physique.
Sur les deux rejeux M2.7.1, les lecteurs prennent 6–8 ms pour le réseau,
65–182 ms pour le fingerprinting, 118–710 ms pour l'énumération et
330–1 358 ms pour la vue carte/contexte. Le banc complet, contrôles
d'intégrité inclus, s'exécute en 11,32–13,39 s avec 78 564–81 076 Kio de
pic RSS. Ces durées sont descriptives et n'estiment pas un p95.

### Corrections proposées pour M4.3c, soumises à validation

1. **P1 — Restituer la nature de l'observation à côté de `observed`.** Préparer
   les assertions sur les 54 cas ambigus et les six témoins 404. Conserver
   l'identifiant du reçu, le résultat agrégé et la projection historique.
2. **P1 — Instrumenter les écarts avant de toucher à la sélection.** Tracer
   par phase la référence bornée, la décision et son motif, le ticket et le
   reçu, puis le nœud. Enregistrer début et fin monotones par adaptateur,
   attente, temps CPU et pic RSS avec leur périmètre. Le journal privé doit
   permettre une réconciliation des totaux même en cas d'interruption.
3. **P2 — Compléter les référentiels et les diagnostics d'extraction.** Sur
   fixtures dédiées, figer l'accès par méthode et rôle, des coquilles
   génériques et des routes réellement absentes. Compter les tokens bornés
   et les indices du fingerprinting par motif, avec références de preuve
   expurgées. Évaluer le gain sur un jeu réservé avant tout changement.

Pour accepter une correction de restitution, conserver les états partiels,
les rapprochements de reçus et le périmètre W6, et vérifier que les 54 cas
ambigus et les six témoins 404 ont un libellé distinct de la présence
attestée. L'instrumentation doit rendre chaque écart attribuable à un stade
ou porter un motif d'indétermination. Les sorties déterministes et les
contrôles de périmètre, budget et arrêt servent de tests de non-régression.

Restent non qualifiés la campagne active des trois piles historiques,
leur reset, l'inventaire TCP, les comptes et sessions, le coût natif par
adaptateur et la couverture API/DOM historique. L'extension du corpus et
les corrections produit attendent validation.

### Reproduction

```bash
umask 077
sortie=$(mktemp -d data/qualification/m43ab.XXXXXX)
.venv/bin/python -B -m benchmarks.recon_v2.coverage \
  --archives .argos/qualifications > "$sortie/coverage.json"
.venv/bin/python -B -m benchmarks.recon_v2.qualify_baseline > "$sortie/fixtures.json"
```

Rejouer avec Python 3.12 et 3.14. Le test opt-in
`test_recon_v2_spa_dom_and_api_match_reference` dans
[`test_web_browser_isolation.py`](../../tests/test_web_browser_isolation.py)
utilise l'installation existante et les variables documentées par
[W4.1](WEB_BROWSER_WORKER.md). Les journaux, mesures et résultats détaillés
restent dans le dossier privé ignoré `data/qualification/m43ab.*`.

Les deux suites régulières sur l'hôte passent avec 1 475 réussites et 122
ignorés par Python. Le test Chromium est ignoré dans ces suites et réussit
sous les deux versions lorsqu'il est activé séparément. Le premier essai
3.14 dans le bac à sable a été interrompu après un blocage AnyIO. Son
journal partiel est conservé. Ruff, formatage, Pyright, liens locaux et
`git diff --check` passent.

## M4.3c — Restitution et traçabilité

Base `f017b9d`. M4.3a/b est validé comme qualification partielle.
Les stratégies, budgets, outils, signatures et contrôles d'arrêt sont
ceux de cette base. Les essais de M4.3c sont des lectures d'archives et
des tests sur échanges synthétiques en mémoire.

### Contrat de restitution

La vue `map-report` porte une classification par reçu. Les 404 et 410
sont `not_found`. Avec le contexte explicite, la classification
`generic_response_suspected` s'applique au reçu exact classé par le ledger.
Les autres réponses sont `response_received`. La méthode, le statut et
les liens de preuve restent consultables pour chaque échange, même si
plusieurs reçus partagent une ressource et une opération. Le graphe
archivé continue de se vérifier selon son format d'origine.

Le plan vérifié rattache la base de la décision à une carte de référence,
avec les identifiants de sources et de nœuds lorsqu'ils existent. La vue
relie chaque candidat à ses requêtes à partir du ledger, puis vérifie
mission, URL, méthode, empreinte de reçu et réservation. Elle relie la
ressource et l'opération lorsque le reçu exact figure dans la carte
consultée. Les cas sans référence exploitable, sans ticket, sans reçu ou
hors de l'instantané restent explicites. L'index W6 garde sa portée.

### Résultats avant et après

| Dimension | Avant | Après |
| --- | --- | --- |
| Couverture historique HTTP | 17/33 couples examinés, 10/14 configurés, 16 omissions | Identique sur les deux archives contextuelles |
| Précision de restitution, génériques M2.7.1 | 54/54 dans le ledger, 0/54 classés par reçu dans la vue carte | 54/54 classés et liés par reçu. Aucun classement générique supplémentaire |
| Précision de restitution, témoins DVWA | 6/6 statuts 404 dans les reçus, 0/6 classés par reçu dans la vue carte | 6/6 classés `not_found` dans chacun des deux bras. 28 réponses 404 classées par bras, dont ces six témoins |
| Fiabilité de la chaîne, M2.7.1 | Ledger et liens de carte disponibles séparément du plan et de la réservation | 249 décisions restituées. 127 références de requête dans les traces, 127 réservations vérifiées et 127 liaisons à une opération |
| Performance de la vue combinée, M2.7.1 | 1,241 / 0,515 / 0,347 s | 1,408 / 0,511 / 0,431 s, respectivement Juice Shop, crAPI et DVWA |

Les durées sont deux relevés descriptifs sur les mêmes entrées en
Python 3.14, sans estimation de dispersion. Les deux rejeux vérifient
les 311 empreintes et conservent les scores, les phases et coûts archivés,
ainsi que les 31 reçus W6 de découverte et les 102 reçus d'énumération hors
de cet index. La précision de présence sur les sorties historiques hors
référentiel reste indéterminée. Les mesures historiques DOM, API, inventaire
TCP actif, sessions et coûts natifs n'ont pas de nouveaux dénominateurs.

Le [complément indépendant](../../benchmarks/recon_v2/reliability_reference.json)
décrit les couples méthode/visibilité/préconditions là où cette distinction
change le verdict. Pour `/api/Products`, seule la méthode POST est attestée
par la source, sous garde d'autorisation. Le GET demeure un échantillon
historique indéterminé. Le cas synthétique `schedule` vérifie trois reçus
404, 410 et 200 sur une même opération cartographiée, ainsi que l'expurgation
des valeurs de requête. Le cas `shell` vérifie la classification générique,
la décision sans requête et le refus d'une empreinte incohérente.

### Diagnostic ciblé et M4.3d

- **Express.** Le banc relit les 58 reçus HTTP d'entrée du fingerprinting
  M2.7.1 sur Juice Shop. Les 58 contiennent un bundle, un bundle est limité,
  et aucun ne contient d'indice Express. L'absence est donc localisée
  avant corrélation pour le flux HTTP enregistré. Les en-têtes bruts
  manquent pour distinguer suppression à la source et filtrage par règle.
- **Douze omissions sans candidat.** Les 31 captures de découverte
  conservées en M2.7.1 comprennent deux captures limitées côté parser,
  toutes deux sur Juice Shop. Aucune n'indique un corps incomplet.
  L'absence de capture sur les autres reçus ne permet pas de conclure
  sur les sources manquantes ni de relier une limite à une omission.
- **Priorité M4.3d.** Figer des témoins bénins dont la méthode, la visibilité
  et le rôle sont indépendamment attestés. Pour Express, tester les motifs
  « en-tête absent », « en-tête écarté par la règle » et « indice retenu »
  sans conserver de valeur brute. Pour les routes encore indéterminées,
  relever uniquement la complétude et la provenance des sources candidates.
  Le coût individuel des outils exige des marques de début et de fin
  au point d'exécution avant toute attribution causale.

Reproduction avec `python -B -m benchmarks.recon_v2.coverage --archives
.argos/qualifications` en Python 3.12 et 3.14. Consulter les deux modes de
`map-report` et les [tests synthétiques](../../tests/test_application_mapping.py).
Les résultats détaillés restent dans le dossier privé `data/qualification/m43c.*`.

Sur l'hôte, les suites régulières passent avec **1 476 réussites et 122
ignorés** sous Python 3.12 et 3.14. Ruff, formatage, Pyright, liens locaux
et `git diff --check` passent. Les deux modes de `map-report` ont été
exercés sur la base DVWA archivée. Les essais hôte optionnels de réseau
et de navigateur restent hors de cette validation.

## M4.3d.0 — Observabilité et cycle de vie

Le [contrat d’architecture](../architecture/OBSERVABILITY_LIFECYCLE.md)
porte formats, invariants et protocole de mesure. La
[roadmap](ROADMAP.md#séquence-de-consolidation-pentest) porte les statuts,
l’ordre et les liens GAP. Les bilans [C.1](../architecture/OBSERVABILITY_C1_QUALIFICATION.md),
[C.1.1](../architecture/OBSERVABILITY_C11_PERFORMANCE.md) et
[C.2](../architecture/OBSERVABILITY_C2_QUALIFICATION.md) restent les
témoins datés. La validation fonctionnelle de C.2 porte sur les
périmètres testés.

**M4.3d.0 est clôturé fonctionnellement avec réserves de performance.**
SQLite partagé reste la topologie de référence et le passage à une base
par mission est reporté. Le format local par défaut reste `plain`,
avec `gzip` en option. Le coût résiduel des révisions Recon est accepté
provisoirement. Les seuils de lecture non atteints et les autres dettes
restent ouverts. [Décisions et limites](../architecture/OBSERVABILITY_F_QUALIFICATION.md#validation-de-clôture)

| Lot | Livrable | Critère d’acceptation |
| --- | --- | --- |
| M4.3d.0-D | [Inventaire et simulation en lecture seule](../architecture/OBSERVABILITY_D_QUALIFICATION.md), validés sur le périmètre testé. Racines autorisées, autorités, versions, dépendances, protections et compatibilités. | Zéro mutation et ouverture hors racine sur les fixtures. Verdicts lecture/écriture distincts, origines et inconnues explicites. Actifs, interrompus, épinglés, référencés et états indéterminés exclus de toute proposition de retrait. Contrôler les chemins par défaut et explicites. |
| M4.3d.0-E | [Manifestes, archives et restauration isolée](../architecture/OBSERVABILITY_E_QUALIFICATION.md), validés sur le périmètre testé. Parité du store partagé sur 12 missions et du pilote sur 6 missions à fermeture vérifiée. | Manifeste et fermeture vérifiés, parité des lecteurs propriétaires et contrôles W6/M4.3c/V2 sur le même état. Tester collisions et dépendances manquantes, coupures, saturation et deux reprises. Zéro perte de faits obligatoires commis, mutation d’original ou rejeu implicite. Éprouver les cas de retour pré-C.2 et la barrière d’ouverture. |
| M4.3d.0-F | [Qualification de reprise, charge et performance](../architecture/OBSERVABILITY_F_QUALIFICATION.md), validée fonctionnellement avec réserves de performance. Maintien de SQLite partagé. | Conserver les 311 empreintes par emplacement et la parité des projections sur les 12 missions témoins C.2. Vérifier preuves et références, absence de fuite et régressions d’autorité, et documenter CPU, RSS, disque, mesures natives et p95 avec incertitude. Une éventuelle bascule reste conditionnée par une garde effective, une restauration paritaire et une enveloppe validée. |

### Qualification des outils et consolidation Recon

**M4.3d.1 — Qualification individuelle des outils.** L’[audit de l’adaptateur Nmap](NMAP_ADAPTER_QUALIFICATION.md)
documente le contrat, les contrôles d’exécution et la restitution sur
fixtures hors ligne. Les [corrections M4.3d.1.1](NMAP_ADAPTER_QUALIFICATION.md#m43d11--qualification-des-corrections)
ont été exercées sur fixtures et processus synthétiques. Leurs résultats
hors ligne sont validés.

La [revue statique Nmap M4.3d.1.2](NMAP_CAPABILITY_REVIEW.md) est validée
sur le plan documentaire. La [conception M4.3d.1.3](NMAP_EXTENDED_DATA_MODEL.md)
propose le modèle étendu et le protocole de qualification hors ligne.
Elle est validée sur le plan architectural. La
[qualification M4.3d.1.4](NMAP_EXTENDED_XML_QUALIFICATION.md) compare
les deux lecteurs du prototype A et est validée hors ligne. La
[consolidation M4.3d.1.5](NMAP_CONSOLIDATION.md) retient l’arbre et
documente les vues de consultation sur reçus et leur qualification.

La consultation .1.5 est validée sur son périmètre synthétique. La
[revue comparative M4.3d.1.6](NMAP_COVERAGE_REVIEW.md),
l’[ADR 0009](../architecture/adr/0009-nmap-reader.md) et les principes
du [cadre transversal](TOOL_QUALIFICATION_FRAMEWORK.md) sont validés
sur le plan architectural. Les
[contrats et oracles M4.3d.1.7](NMAP_QUALIFICATION_CONTRACTS.md) fixent
les six écarts, les seuils de passage et les critères de retrait du
code historique. Ils sont validés. Le
[lecteur canonique de consultation M4.3d.1.8](NMAP_UNIFIED_READER.md)
est validé fonctionnellement hors ligne. La
[consolidation des performances M4.3d.1.8.1](NMAP_UNIFIED_READER_PERFORMANCE.md)
mesure les coûts séparément pour les chemins de consultation et
l’adaptation historique et est validée fonctionnellement.
Le lot [.1.8.2](NMAP_UNIFIED_READER_READINESS.md) consigne l’arbitrage à
garanties équivalentes, l’écart de mesure à froid et les préconditions
de migration. Il est validé hors ligne. La [parité .1.9](NMAP_CONSULTATION_PARITY.md)
raccorde la consultation de mission et d’archive au lecteur commun et
est validée fonctionnellement sur son périmètre synthétique. La
[couverture XML et NSE .1.10](NMAP_XML_NSE_COVERAGE.md) ajoute des
annexes privées au lecteur canonique. Elle est validée sur son
périmètre de lecture. La [cartographie Nmap .1.11](NMAP_APPLICATION_MAPPING.md)
est validée fonctionnellement sur son périmètre synthétique. Le
[bilan intégré .1.12](NMAP_INTEGRATED_QUALIFICATION.md) est validé sur
son périmètre synthétique avec réserves opérationnelles. Le
[bilan final .1.13](NMAP_FINAL_CONSOLIDATION.md) clôture Nmap sur son
périmètre qualifié. Quick a réussi sur WSL après la bascule. Le reçu
natif de révision 3 et les reçus synthétiques se rouvrent sous
`4b2c4df`. Capture et consultation partagent le lecteur canonique et
le parseur historique a été retiré.

**M4.3d.2 — Gobuster est clôturé sur les fixtures locales WSL
qualifiées.** La [campagne native et ses réserves](GOBUSTER_QUALIFICATION.md#état-hôte-et-conditions-de-clôture)
complètent le bilan hors ligne. **M4.3d.3 — ffuf** est la prochaine
qualification individuelle, avec réemploi du lecteur de preuves et du banc.

Qualifier individuellement les outils déjà intégrés sur des fixtures
contrôlées. Pour chaque outil et voie, figer l’identité et les paramètres,
le mandat, la fixture et la vérité terrain indépendante. Relever portée,
apports, omissions, motifs d’arrêt et coûts attribuables. Qualifier les
préconditions hôte et l’isolement des données d’évaluation. Un outil dont
une mesure est indisponible le déclare avec sa cause. Un contrôle
d’installation, un essai intégré et une qualification de couverture
restent des résultats distincts.

Après la qualification individuelle des outils, étudier le
[Mission Profile Engine](MISSION_PROFILE_ENGINE.md). Ce chantier précède
la consolidation Recon V2 et porte sur la résolution et la provenance
des réglages à travers la mission, les phases et les outils.

La consolidation M4.3d compare les résultats par outil et les parcours
Recon V2 appariés aux témoins M4.3a/b/c. Elle vérifie la filiation des
reçus, les omissions et états bloqués ou non testés, et la parité de
restitution. Les diagnostics ciblés ci-dessus restent ouverts lorsqu’un
témoin ou une source manque. Les résultats des fixtures bornent le
périmètre annoncé. La campagne active historique, le TCP actif et les
sessions authentifiées exigent leurs qualifications propres. Voir
[ordre des travaux](ROADMAP.md#séquence-de-consolidation-pentest).

#### M4.3d.3 — Audit et protocole ffuf

**3 décembre 2026 · Revue statique et protocole F01 à F07 validé.**
L’audit initial portait sur `761d562`. La PR Gobuster #2 a intégré
`7914526` dans `main` à `ce552a4` après les trois jobs de validation.
Ce SHA intégré sert de référence pour la qualification hors ligne de
ffuf. Les mentions de la branche Gobuster ci-dessous décrivent le
delta audité depuis `761d562`.
[Clôture Gobuster et réserves](GOBUSTER_QUALIFICATION.md#état-hôte-et-conditions-de-clôture)

##### Identité et architecture amont

Le registre administrateur déclare l’archive officielle Linux amd64 de
ffuf **2.3.0**, révision `256c1b02499f5f8672af965d4ad7a321d606bc65`.
Le binaire est un ELF x86-64 statique et stripped de 10 571 936 octets.
`ffuf -V` confirme la version. Les chaînes de métadonnées Go embarquées
indiquent le même module, tag et commit, `vcs.modified=false` et
`go1.27.1`. Le `go 1.20` de `go.mod` est la directive source.
L’empreinte binaire mesurée concorde avec le registre et `doctor` :
`4b52c335d166cfb9a7ed0f1d8c5626f00d0c8510c3aeb4097bd60acba94ea52f`.
Le registre déclare pour l’archive
`b2a3c725fcb9da175159682f54d6e9149f2905b00d84d155e7efc5d599975ceb`.
L’archive et son manifeste officiel restent à comparer indépendamment.
La qualification historique du paquet système 2.1.0-dev dans
[Web Recon](WEB_RECON.md) porte sur une installation antérieure.
[Publication 2.3.0](https://github.com/ffuf/ffuf/releases/tag/v2.3.0) ·
[Licence MIT](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/LICENSE) ·
[Dépendances Go](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/go.mod)

ffuf assemble un fournisseur d’entrées, un moteur de jobs, un client
HTTP Go, des matchers et filtres, puis un producteur de résultats.
Le moteur borne les goroutines et cadence leurs lancements. Le retry
interne après une erreur du client constitue une seconde tentative
possible dans la même tâche. Le code délègue le verdict de match au
gestionnaire de filtres et distingue les durées du job et du processus.
Le client borne les en-têtes à 1 Mio et la lecture du corps à 5 Mio,
y compris après décompression. Au-delà de la borne du corps décodé,
le résultat est marqué annulé côté client. Ces limites s’ajoutent aux
bornes de réponse du runtime Argos.
Les dépendances directes couvrent notamment extraction HTML, répertoires
XDG, Brotli, encodages et TOML. Les options de la version incluent des
requêtes avant et après le test avec extraction de variables.
[Documentation du tag](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/README.md) ·
[Fournisseurs](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/pkg/input/input.go) ·
[Moteur](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/pkg/engine/job.go) ·
[Client HTTP](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/pkg/runner/simple.go)

| Capacité ou limite native | Utilisation et restriction chez Argos |
| --- | --- |
| Substitution dans la requête HTTP, entrées fichier ou générateur, combinaisons de listes, encodages et extensions | Une liste de chemins relatifs littéraux, une substitution dans le chemin d’un GET anonyme par graine. Déduplication, 1 à 256 entrées, 32 Kio et 200 caractères par entrée. Le CLI expose le choix de liste. |
| Vhosts HTTP, paramètres, méthodes et corps, requête brute, en-têtes, cookies, TLS, proxies, suivi de redirections et récursion | Capacités hors de la surface montée. Aucun argument libre. Le client natif voit le relais local et le runtime Argos décide du transport distant et du périmètre. |
| Matchers et exclusions par statut, taille, mots, lignes, regex ou temps, composition et autocalibration | Tous les statuts sont admis par le matcher natif. Jusqu’à quatre tailles sont exclues à partir de contrôles HTTP Argos vérifiés. Les autres filtres et l’autocalibration ffuf restent hors de la commande montée. Le filtre de taille s’applique aux octets reçus du relais. |
| Cadence, concurrence, timeout client, limites de durée, pauses et arrêts sur erreurs | Un thread, 10 lancements de tâches par seconde, timeout client 15 s, durée ffuf 110 s, mode non interactif. Les 10 lancements/s n’incluent pas nécessairement les tentatives internes. Le worker impose séparément 120 s et le runtime applique les budgets et l’autorité de mission. |
| Sorties texte, JSON ligne par ligne, fichiers JSON/eJSON/CSV/eCSV/HTML/Markdown, journal et sauvegarde des réponses | Le texte en mode silencieux donne l’entrée retenue seule. Argos garde le SHA-256 des deux flux capturés. Aucun parseur natif, fichier natif de résultats ou audit log configuré. Le reçu HTTP est la source de restitution. |

Sources de la matrice : [README amont](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/README.md) ·
[Sortie stdout](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/pkg/output/stdout.go) ·
[Sorties JSON/eJSON](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/pkg/output/file_json.go) ·
[Adaptateur Argos](../../argos/backend/attack/recon/tools.py).

##### Frontière de sécurité, preuve et fiabilité

- [Le registre](../../argos/backend/core/tool_registry.py) vérifie
  l’identité des fichiers. Le profil de lancement lie notamment
  l’installation, le bootstrap, les helpers, les règles réseau et les
  limites. Le bootstrap relit le SHA du binaire avant exécution. Le
  [worker réseau](../../argos/backend/core/network_worker.py) limite
  l’accès au port du relais loopback. Le
  [guardian](../../argos/backend/core/worker_guardian.py) efface
  l’environnement et fixe `HOME=/work` dans un tmpfs privé. Comme ffuf
  sait charger une configuration locale, l’absence d’héritage des fichiers
  de configuration et proxies hôte reste un invariant d’acceptation.
- [Le pipeline](../../argos/backend/attack/recon/pipeline.py) appelle
  `enumerate_paths` pour chaque graine, après Gobuster.
  [L’exécution contextuelle](../../argos/backend/attack/recon/context_execution.py)
  emploie le même appel avec liste stricte et contrôle d’admission.
  La voie historique valide la syntaxe des chemins au relais, puis
  délègue le périmètre et les limites au runtime HTTP. Sa liste
  d’entrées ne sert pas de règle d’admission stricte du relais. Le
  plafond local commun est le nombre d’entrées + 4. Les tickets HTTP,
  la frontière et l’arrêt de mission ont leurs propres contrôles.
- [Le relais](../../argos/backend/attack/recon/relay.py) transmet le
  statut et les octets retenus avec une longueur recalculée, sans les
  en-têtes de la cible. Un statut local de refus est distinct d’un
  statut distant prouvé. Les tailles, métriques temporelles et détails
  de redirection natifs décrivent le dialogue local. Les
  [contrôles de calibration](../../argos/backend/attack/recon/calibration.py)
  proviennent du runtime, indépendamment de ffuf. Une réponse distincte
  de la même taille peut être absente de stdout et rester consultable
  via son reçu.
- La sortie du worker, le code natif, le motif d’étape et les erreurs
  de relais décrivent des événements séparés. Un code zéro peut
  accompagner une couverture incomplète. Le compteur d’entrées avec
  réponse est incrémenté avant l’écriture sur le socket. Le plafond
  de capture est de 1 Mio par flux. L’empreinte engage le préfixe
  effectivement capturé et un dépassement peut apparaître comme
  `failed`. Sur la branche Gobuster, les champs partagés
  `enumeration_role` et `delivery` distinguent notamment l’écriture
  réussie de la remise interrompue. La lecture par ffuf demeure
  inconnue après une écriture réussie.
- Le [store Recon](../../argos/backend/attack/recon/store.py) archive
  les références et le [WebStore](../../argos/backend/attack/web/store.py)
  détient les reçus. La branche Gobuster ajoute des vérifications
  partagées des liens HTTP et une restitution API expurgée. Le
  diagnostic `wildcard_precheck` appartient à Gobuster. Les traces
  natives de la campagne Gobuster donnent des empreintes de flux, avec
  des limites de fidélité ligne à ligne et de diagnostic. Leur verdict
  de huit cas hôte et de 43 reçus couvre les fixtures documentées.

##### Coût, complémentarité et redondance

Gobuster `dir` et ffuf couvrent tous deux les GET sur des chemins
littéraux avec des budgets communs. Gobuster a un précontrôle propre des
réponses génériques. La séparation répertoires/fichiers est un choix de
listes et d’attribution Argos. Le catalogue natif de ffuf est plus vaste
que la voie montée. Les doublons entre listes et les routes déjà prouvées
par HTML rendent l’attribution de la première preuve importante. Un
budget partagé peut laisser moins de tickets ou de places à ffuf du
seul fait de l’ordre des étapes.

Sur les essais historiques M2.2.4, Quick a relevé 15 entrées ffuf avec
réponse. Standard et Deep ont relevé zéro à la frontière initiale,
puis 30 chacun avec les plafonds élargis. Les essais restent à 5/37 sur
le référentiel GET partiel. Le tableau existant compte des observations
et décrit la saturation. Il ne chiffre pas un apport causal, un CPU,
un RSS ou une latence p95 native attribuable à ffuf. Le débit réel
dépend aussi du relais série, du runtime HTTP, du stockage et des
délais de la fixture.
[Résultats et limites M2.2.4](WEB_RECON.md#m224--couverture-effective)

##### Plan de qualification validé

Appliquer le [cadre commun](TOOL_QUALIFICATION_FRAMEWORK.md). Réutiliser
du chantier Nmap l’épinglage du producteur, le manifeste, les oracles
indépendants et la séparation acquisition/consultation. Réutiliser de
Gobuster le registre, le worker, le relais, les reçus propriétaires,
les assertions de relecture et la cadence du banc apparié. Les bancs
Gobuster et le lecteur Nmap restent propres à leurs formats. Figer les
fixtures, les assertions et les plafonds d’évaluation avant la campagne.
Les attentes sont écrites à partir des données de fixture et restent
hors des entrées de mission. Les verdicts distinguent les assertions
hors ligne et les témoins hôte.

| Cas | Test ou témoin proposé | Critère d’acceptation |
| --- | --- | --- |
| F01 · Identité et isolation | `test_tool_registry.py`, identité de l’installation et témoin d’isolation en lecture seule. Comparer version, commit et SHA au registre et à la publication. Vérifier les montages, l’environnement et les destinataires autorisés du worker. | Concordance de toutes les identités disponibles. Zéro montage privé hôte, configuration héritée, effet hors autorité ou repli. Identité divergente bloquée avant dispatch. Provenance de l’archive déclarée tant que son empreinte officielle reste indisponible. |
| F02 · Contrat et formats | Fixtures de sortie texte, JSON ligne par ligne et JSON/eJSON, avec cas vide, invalide et tronqué. Comparer trois témoins indépendants sur un corpus HTTP bénin : résultat natif privé, journal de fixture et reçu HTTP. | 100 % des assertions déterministes sur l’entrée retenue en texte. Vérifier également statut et longueur remise quand le format les porte. Chaque écart porte une cause ou un état inconnu. Zéro promotion d’une ligne, d’un résultat vide ou d’un refus local en observation HTTP vérifiée. Aucune sortie brute vers l’API ou Git. |
| F03 · Filtres et classification | Réponses distinctes de même taille, corps générique, 404, redirection et réponses de refus locales. Réutiliser les assertions de classification de `test_recon_network.py` et les transposer en oracles hors ligne. | La preuve HTTP et sa classification restent explicables pour chaque réponse, même si stdout est vide. Distinction maintenue entre contrôle de calibration Argos et entrée ffuf. Zéro constat confirmé. |
| F04 · Périmètre et budgets | Réutiliser `test_context_execution.py`, les fixtures de relais et les journaux bénins existants pour exclusions, redirection hors origine, liste stricte, doublon, limite de tickets et frontière. Exercer séparément les deux voies. | Zéro accès exclu dans le témoin serveur. Aucun dépassement des bornes signées et aucune demande distante sans ticket. Stade, refus local et reçus attribués. Les différences de contrat entre voies restent explicites. |
| F05 · Arrêt et intégrité | Simuler refus de lancement, timeout natif et worker, révocation, annulation pendant une réponse, sortie au plafond et arrêt brutal. Contrôler les états avec `test_context_execution.py` et les assertions de reprise de `test_recon.py`. | Toutes les fins sont bornées et les états sont justifiés par les témoins. Zéro demande pendante après réconciliation, preuve commise perdue ou rejeu implicite. Distinguer réponse disponible, écriture sur le socket et réception inconnue. |
| F06 · Archives et restitution | Inventorier d’abord les archives stables, par version et voie. Vérifier en lecture seule via `WebStore.verified_observation`, rapport Recon et projection API. Inclure une référence altérée et des états historiques incomplets. | Toutes les références exercées concordent avec leur demande et leur mission. L’altération est refusée, l’archive conserve son SHA et les champs historiques manquants restent inconnus. La projection publique exclut les données privées. |
| F07 · Coût et doublons | Rejouer hors ligne les traces gelées et mesurer à garanties égales le coût de vérification et de restitution. Décrire les ensembles de reçus communs et propres à chaque outil, les omissions et le coût par réponse. Sur un corpus identique, la contribution descriptive est stratifiée par ordre et état des budgets. | Publier effectifs, dénominateurs, médiane/p95, dispersion et ressources mesurables. Fixer pour une comparaison de lecture 3 blocs de chauffe et 10 blocs appariés par charge. Les seuils de régression et budgets absolus sont à approuver avant mesure. Toute ressource non instrumentée reste indisponible. |

La tranche hors ligne est la première porte. La preuve hôte de la
frontière d’isolation est distincte. Le test Quick existant
`test_cli_profiles_are_consumed_by_real_adapters[quick]` atteste une
seule entrée ffuf avec réponse lorsqu’il passe. Les cas historiques
d’arrêt du même fichier invoquent Gobuster et n’attestent pas l’arrêt
du producteur ffuf. Un cas ignoré ou un prérequis
indisponible laisse la garantie correspondante ouverte. Le résultat
final doit consigner SHA du code et du binaire, environnement, états,
tests exécutés, reçus vérifiés, limites et résultats bruts minimisés
chez l’évaluateur. Les mesures de ce lot renseignent la revue Recon
existante sans engager de refonte des listes, profils ou ressources.

Les contrôles locaux exécutés sont `git status --short`, la comparaison
des références GitHub, `file`, `sha256sum`, la lecture ciblée des
métadonnées embarquées, `ffuf -V` et `scripts/argos doctor`. Ce dernier
indique `no_scan=true`, installation compatible et helpers disponibles.
La documentation et le code amont ont été consultés au commit épinglé.
Les liens locaux ajoutés et `git diff --check` passent.
Aucune campagne réseau ni mesure de performance n’a été exécutée.

##### Première tranche hors ligne

La révision intégrée `ce552a4` et le commit de fusion `4904a1e`
ont le même code de production. Les examens ci-dessous portent sur
ce socle et sur des fixtures indépendantes des décisions du runtime.
Les tests ajoutés étendent les fixtures du chantier Gobuster au
registre et aux références attribuées à ffuf.

| Cas | Verdict de la tranche |
| --- | --- |
| F01 | **Partiel.** Version affichée et SHA-256 du binaire concordent avec `doctor` et le registre. La fixture ffuf avec ELF altéré est refusée par le registre avant toute exécution. Le manifeste amont de l’archive et l’isolation du producteur restent à vérifier. |
| F02 | **Partiel.** Cas synthétique avec SHA de stdout vide et réponse HTTP 500 préexistante. Les lecteurs CLI et API vérifient la référence, l’API garde l’erreur HTTP et l’état de remise. Les témoins natifs texte et formats structurés restent ouverts. |
| F03 | **Partiel.** Le classement synthétique reste `http_error` et le reçu reste disponible malgré stdout vide. La paire native de corps distincts de même taille et le diagnostic des filtres ffuf restent ouverts. |
| F04 et F05 | Les tests communs d’arrêt, de révocation avant lancement, de reprise et de falsification ont été rejoués avec des fixtures synthétiques. La matrice propre au producteur ffuf reste ouverte. |
| F06 | **PASS sur le corpus relu et les fixtures de restitution.** Sept archives M2.2.4 et le témoin Quick de la campagne Gobuster. Les tests de projection refusent aussi les références historiques ffuf altérées. |
| F07 | **Partiel.** Inventaire descriptif des références avec réponse. Aucun recouvrement par empreinte d’URL exacte entre ffuf et Gobuster dans les six archives où les deux étapes portent une liste explicite de références. Trois de ces six archives n’ont aucune référence ffuf. Ce corpus ne permet aucune conclusion causale. Benchmarks et seuils de performance restent à traiter. |

La relecture réemploie le [banc Gobuster](../../benchmarks/recon_v2/gobuster_archive.py)
pour la vérification propriétaire des observations et des calibrations.
Les fichiers SQLite ont été ouverts en mode immuable et en lecture
seule, avec contrôle d’absence de sidecars, `quick_check`,
`foreign_key_check` et comparaison du SHA-256 avant et après. Pour
chaque rapport, le lecteur Recon, la vérification CLI et l’API de
résultats concordent sur les références ffuf présentes. Les résultats
agrégés se lisent sans publier les bases.

- Les sept archives M2.2.4 contiennent **75 références vérifiées**,
  soit 15 pour Quick et 30 pour chacun des témoins Standard et Deep
  élargis. Les 75 portent une liaison au corps HTTP. Les rôles et
  états de remise historiques restent `unknown`. Six étapes attestent
  la version 2.3.0 et le SHA binaire du registre. Le premier passage
  du banc, écrit pour Gobuster, s’est arrêté sur la clé `requests`
  absente d’une étape Standard bloquée. La reprise a traité cette
  liste et l’identité de l’étape comme indisponibles, sans erreur des
  lecteurs ni modification de l’archive.
- Le témoin Quick scellé dans la [campagne Gobuster](GOBUSTER_QUALIFICATION.md#état-hôte-et-conditions-de-clôture)
  ajoute **un reçu HTTP 200** correspondant à la fixture. La référence
  est de rôle `entry`, avec état `socket_written` et la même
  identité binaire. Sa base concorde avec le manifeste et garde son
  empreinte. La lecture par ffuf demeure inconnue.

Les tests ciblés `test_results_api.py`, `test_tool_registry.py`,
`test_context_execution.py` et `test_recon.py` réussissent avec
**81 réussites et un cas d’isolation hôte ignoré**. La suite régulière
`python -m pytest -q -o faulthandler_timeout=30` donne **1 698 réussites
et 125 ignorés** sous Python 3.12.15 et 3.14.6. Ruff, contrôle de
formatage, Pyright, liens locaux modifiés et `git diff --check`
passent. Aucun nouveau processus d’énumération ffuf n’a été lancé.

##### Provenance et contrôles défensifs

Le manifeste publié `ffuf_2.3.0_checksums.txt` a été téléchargé et
son SHA-256 concorde avec le digest de l’actif GitHub
`e23603e903d40453c8bd477561466d494db0e502f2dccbd93926378fead9d0f0`.
Le SHA-256 de l’archive Linux amd64 concorde avec le manifeste,
les métadonnées GitHub et le registre administrateur. Le membre ELF
de l’archive a été comparé bit à bit au binaire installé, sans extraction
sur disque ni exécution du téléchargement. L’objet tag aboutit au commit
`256c1b02499f5f8672af965d4ad7a321d606bc65`. La signature détachée du
manifeste indique l’empreinte déclarée
`D4060D6A12CE425E19693F3EF860001E7E0108E9`. L’association entre cette
clé et le projet, ainsi que la validité cryptographique de la signature,
restent à vérifier.
[Actifs et métadonnées officiels](https://api.github.com/repos/ffuf/ffuf/releases/tags/v2.3.0) ·
[Configuration amont de signature](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/.goreleaser.yml)

| Cas | Garantie vérifiée | Reste ouvert |
| --- | --- | --- |
| F01 | Concordance octet par octet et refus avant lancement d’une identité ffuf falsifiée. Le constructeur de sandbox refuse le lancement direct et monte un seul ELF scellé pour ffuf. Une fixture hôte distincte, sans réseau, vérifie l’effacement d’une variable sentinelle, le répertoire privé et les plafonds de fichiers du worker commun. | Signature du manifeste et isolation du producteur dans le worker réseau. Le premier essai sous `OfflineWorker` a confirmé que cette voie refuse un exécutable enregistré comme ffuf. Les vérifications suivantes ont utilisé le constructeur pour ffuf et la fixture hôte partagée pour l’isolation sans réseau. |
| F02 et F03 | Deux corps différents de 12 octets donnent deux empreintes et conservent leurs statuts 200 et 404. La projection publique conserve les états `unverified` et `http_error`, indépendamment de l’état du producteur. Le worker simulé garde les empreintes des flux et omet les octets bruts. | Concordance ligne à ligne de la sortie du producteur, diagnostic effectif du filtre et formats structurés sur un témoin natif. |
| F04 | Relais local attribué à ffuf avec transport distant simulé. Chemin hors liste et doublon refusés, seconde entrée planifiée refusée au plafond d’admission, une seule requête transmise. Le reçu de cette requête possède le statut 200, le ticket et l’empreinte attendus. | Garanties propres à la combinaison producteur natif, politique réseau et budgets signés, sur les deux voies. |
| F05 | Les états synthétiques `failed`, `cancelled` et `timed_out` gardent leur code, état et empreintes. Le diagnostic spécifique à Gobuster n’est pas attribué à ffuf. Les tests de délai, d’arrêt et de plafonds du worker commun exercent des processus de test inertes. | Révocation et fin de tâche pendant le dialogue avec le vrai producteur, diagnostic d’une troncature native. |

###### F07 — Pilote de relecture appariée

Le témoin Quick archivé contient les deux outils dans la même mission
et la même base. La projection API a été utilisée avant chronométrage
pour distinguer les entrées des contrôles. Chaque outil a une entrée
avec reçu 200. Gobuster porte en plus deux contrôles, avec reçus 200
et 404. Le premier essai exigeait à tort exactement deux références
Gobuster. La reprise a gardé le contrôle 200 supplémentaire. Les deux
listes de ce témoin couvrent des entrées différentes.

Le [lecteur réutilisé](../../benchmarks/recon_v2/gobuster_archive.py)
vérifie chaque groupe sur la même base SQLite immuable. Trois passages
de chauffe précèdent dix blocs appariés en ordre alterné. Le vecteur
des références et l’empreinte de la base restent stables. Sur ce
pilote, la latence de relecture médiane et p95 est de 3,390 et
4,224 ms pour trois références Gobuster, et de 1,797 et 3,326 ms
pour une référence ffuf. À dix blocs, le p95 par rang est le maximum
observé. Les charges diffèrent. Aucune mesure du producteur, de
couverture comparative ou de régression à charge égale ne découle
de ce pilote.

Pour une comparaison de lecture à charge égale, geler un corpus
local de reçus synthétiques dont seuls les libellés de provenance
diffèrent entre les deux séries. Exiger la parité des statuts,
empreintes, états de remise et décisions de projection avant
chronométrage. Publier séparément le coût de vérification des
reçus, celui de la projection et le nombre de contrôles, avec
effectif, médiane, p95 et dispersion. Figer les seuils avant la
mesure de qualification.

La suite régulière `python -m pytest -q -o faulthandler_timeout=30`
donne **1 707 réussites et 125 cas ignorés** sous Python 3.12.15 et
3.14.6. Ruff, contrôle de formatage, Pyright, liens locaux modifiés
et `git diff --check` passent. La sélection hôte exécutée avec
`ARGOS_TEST_ISOLATION=1` sur `test_tool_registry.py` et
`test_isolated_worker.py` donne **47 réussites**. Avec
`ARGOS_TEST_NETWORK=1`, les **deux cas** de `test_context_relay_host.py`
passent avec transport simulé. La preuve disponible porte sur ces
contrôles et sur la relecture des archives. La qualification native
de l’énumération reste ouverte.

##### Proposition de clôture partielle M4.3d.3

La clôture proposée couvre la provenance par empreintes, les contrôles
défensifs et la restitution sur les corpus exercés. Les tests de
`704aebd` et `ffa9713` sont validés sur ces périmètres.

Le [workflow de publication au commit du tag](https://github.com/ffuf/ffuf/blob/256c1b02499f5f8672af965d4ad7a321d606bc65/.github/workflows/release.yml#L23-L29)
épingle la sous-clé `D4060D6A12CE425E19693F3EF860001E7E0108E9`,
également annoncée par la signature détachée. Le SHA-256 de cette
signature concorde avec le digest de l’actif GitHub. Les certificats
consultés sur le profil du mainteneur, les serveurs de clés et via
WKD ne fournissent pas cette sous-clé. GnuPG, dans un trousseau
temporaire et avec récupération automatique désactivée, renvoie
`NO_PUBKEY F860001E7E0108E9`. L’association de l’empreinte au
workflow est établie. La validation cryptographique du manifeste
reste **non vérifiée**, faute de clé publique correspondante.
[Épinglage de la sous-clé](https://github.com/ffuf/ffuf/pull/899) ·
[Métadonnées de la publication](https://api.github.com/repos/ffuf/ffuf/releases/tags/v2.3.0)

| Cas | Verdict | Garantie démontrée et réserve |
| --- | --- | --- |
| F01 | **Partiel** | Concordance octet par octet du binaire installé avec l’archive officielle, refus d’identité falsifiée, montage scellé et isolation exercée sur le worker générique sans réseau. Signature GPG et isolation effective du producteur dans le worker réseau non vérifiées. |
| F02 | **Partiel** | Les lecteurs préservent les reçus indépendamment des sorties simulées. Les empreintes restent consultables et les octets bruts sont absents de la projection. Fidélité des lignes, formats natifs et troncature non vérifiés. |
| F03 | **Partiel** | Deux réponses de même longueur restent distinguées par statut, empreinte et classement dans les fixtures. Les décisions du filtre natif et la concordance ligne à ligne restent non vérifiées. |
| F04 | **Partiel** | Le relais à transport simulé refuse les requêtes hors liste, les doublons et les demandes au-delà du plafond d’admission. L’unique requête admise a un ticket. L’articulation du producteur natif avec la politique réseau et les budgets signés reste non vérifiée. |
| F05 | **Partiel** | La simulation vérifie la restitution des états terminaux et la fixture hôte commune exerce délai, annulation et plafonds. Révocation, arrêt et fidélité des diagnostics sous le producteur natif restent non vérifiés. |
| F06 | **Démontré sur le corpus** | 76 reçus revérifiés sans mutation des archives, dont 75 références historiques et un reçu du témoin Quick Gobuster. Les tests refusent les références altérées et conservent les données historiques inconnues. |
| F07 | **Démontré pour la parité synthétique** | Mesure de lecture et de restitution à charge égale sur deux tailles. La comparaison native, l’apport causal de chaque outil et un seuil de performance opérationnel restent non vérifiés. |

###### F07 — Relecture à charge égale

Le [banc apparié](../../benchmarks/recon_v2/enumeration_paired.py) se
rejoue avec `.venv/bin/python -m benchmarks.recon_v2.enumeration_paired`.
Il fabrique des reçus HTTP avec résolution et transport simulés.
Toute ouverture de socket ou création de sous-processus fait échouer
l’essai. À chaque taille, il duplique la même base de reçus puis ajoute
une étape identique, attribuée à Gobuster ou à ffuf. Chaque groupe
contient autant de réponses 200 que de réponses 404, toutes de rôle
`entry` avec remise inconnue. Le nombre de contrôles est nul dans
les deux groupes.

Avant le chronométrage, le lecteur CLI vérifie toutes les références.
Le banc vérifie aussi la projection API contre les statuts et
classifications attendus, puis compare les projections complètes à
l’exception du libellé de l’outil. Les archives sont relues en mode
immuable, avec SHA-256 inchangés. Trois blocs de chauffe précèdent
dix blocs mesurés dans un ordre alterné. La vérification des reçus
et la projection API complète sont chronométrées séparément.

Mesure sous WSL2 Linux 6.18.58.1 x86-64 et Python 3.14.6. Chaque
cellule indique médiane, p95 et écart maximum–minimum en millisecondes.
Avec dix blocs, le p95 par rang est le maximum observé. Les médianes
CPU mesurées diffèrent des médianes murales de moins de 0,02 ms sur
ce relevé.

| Reçus par outil | Opération | Gobuster | ffuf |
| ---: | --- | ---: | ---: |
| 16 | Vérification des reçus | 5,81 / 8,81 / 3,75 | 6,47 / 9,11 / 3,53 |
| 16 | Projection API | 7,53 / 10,76 / 4,76 | 7,24 / 9,65 / 3,69 |
| 128 | Vérification des reçus | 50,43 / 60,73 / 17,58 | 49,51 / 59,63 / 15,86 |
| 128 | Projection API | 57,59 / 74,97 / 26,54 | 55,42 / 66,12 / 18,81 |

Les écarts de médiane sont inférieurs à la dispersion de chaque
série. Le classement change selon la charge pour la vérification
des reçus. Ces mesures décrivent le coût local des lecteurs sur
deux charges synthétiques. Aucun seuil opérationnel ou avantage
de performance par outil n’est validé.

###### Comparaison Gobuster et ffuf

Les deux outils alimentent les mêmes lecteurs d’Argos. La
[clôture Gobuster](GOBUSTER_QUALIFICATION.md#état-hôte-et-conditions-de-clôture)
couvre huit cas sur des fixtures WSL et la relecture propriétaire
de 43 reçus de mission, dont 14 références Gobuster dans les rapports.
Ses sept archives historiques contenaient 309 références Gobuster.
Les 76 reçus revérifiés pour ffuf attestent la restitution sur ce
corpus, avec un seul témoin ffuf natif Quick conservé par cette
campagne. Les deux ensembles ont des conditions différentes et leurs
effectifs ne mesurent ni rappel, ni exhaustivité, ni avantage comparatif.

Dans le témoin Quick commun, les deux étapes ont une entrée avec
réponse et Gobuster porte deux contrôles supplémentaires. Les
listes distinctes et les budgets partagés empêchent d’attribuer un
gain de découverte à l’un des outils. Le banc synthétique compare
le coût des mêmes lecteurs et vérifie leur parité à données égales.
Il n’établit aucun classement des producteurs, ni une décision
de retrait, de remplacement ou de changement de priorité.

Le banc synthétique réussit sous Python 3.12.15 et 3.14.6. La suite
régulière `python -m pytest -q -o faulthandler_timeout=30` donne
**1 707 réussites et 125 cas ignorés** sur chaque version. Ruff,
formatage, Pyright, liens locaux modifiés et `git diff --check`
passent. Les essais natifs optionnels restent désactivés pour
cette clôture.

###### Revue de la clôture partielle et contrôle des oracles

Le 3 décembre 2026, la branche `feat/m4-ffuf-qualification` part de
`ce38616`, au même SHA que sa référence de suivi locale. Depuis le
socle Gobuster `ce552a4`, le lot ffuf apporte des tests, un banc et
de la documentation. Le code de production est identique à ce socle.
Le bilan des 76 reçus et les essais hôte précédents sont repris sur
leurs périmètres respectifs.

La revue de l’[adaptateur](../../argos/backend/attack/recon/tools.py),
du [constructeur de sandbox](../../argos/backend/core/tool_sandbox.py)
et du [contrat des reçus](../../argos/backend/attack/recon/evidence.py)
confirme que la sortie du producteur et l’observation HTTP sont traitées
séparément. L’API vérifie la référence contre le reçu propriétaire et
reprend l’attribution d’étape, le rôle et la remise consignés dans le
rapport. `response_available` établit la présence d’une réponse HTTP
vérifiée. `socket_written` décrit l’écriture côté relais. La réception
par le producteur reste inconnue.

Le banc synthétique vérifie désormais sur chaque archive `quick_check`,
`foreign_key_check`, puis chaque longueur et empreinte de corps à partir
des octets de fixture. Il vérifie aussi le rattachement de la projection
au reçu, l’étape, le rôle `entry`, la remise `unknown` et la disponibilité
de la réponse. Ces contrôles s’effectuent avant le chronométrage. La
parité intégrale à l’exception de l’attribution et la stabilité des
empreintes des bases restent vérifiées.

Le banc réussit sous Python 3.12.15 et 3.14.6 sur WSL2 Linux
6.18.58.1 x86-64. Les mesures murales locales ci-dessous sont données
en millisecondes, dans l’ordre médiane, p95 et écart maximum–minimum,
avec trois blocs de chauffe et dix blocs mesurés. Le p95 est le maximum
sur cet effectif.

| Python | Reçus par outil | Opération | Gobuster | ffuf |
| --- | ---: | --- | ---: | ---: |
| 3.12.15 | 16 | Vérification | 7,13 / 10,55 / 4,15 | 6,79 / 7,83 / 1,55 |
| 3.12.15 | 16 | Projection API | 7,27 / 7,95 / 0,90 | 7,62 / 8,60 / 1,49 |
| 3.12.15 | 128 | Vérification | 60,49 / 71,10 / 17,07 | 65,72 / 74,58 / 22,13 |
| 3.12.15 | 128 | Projection API | 63,67 / 68,01 / 11,05 | 73,85 / 86,76 / 23,30 |
| 3.14.6 | 16 | Vérification | 11,93 / 16,57 / 9,38 | 9,33 / 12,97 / 4,87 |
| 3.14.6 | 16 | Projection API | 11,24 / 14,43 / 5,75 | 11,82 / 14,90 / 5,36 |
| 3.14.6 | 128 | Vérification | 55,24 / 64,22 / 13,63 | 53,22 / 63,95 / 14,53 |
| 3.14.6 | 128 | Projection API | 62,61 / 92,00 / 36,92 | 60,87 / 67,77 / 11,38 |

Les médianes CPU et murales diffèrent d’au plus 2,01 ms. Les mesures
ont démarré avec les vérifications locales en parallèle. Le classement
à 128 reçus change selon la version de Python. Les valeurs restent
des mesures descriptives du lecteur. Le RSS n’est pas instrumenté
et les seuils opérationnels restent à approuver.

Sur chaque version, 13 cas ciblés de `test_results_api.py` et
`test_tool_registry.py` passent avec la sélection `-k 'enumeration_projection
or ffuf or tampered or same_length'`. Les six cas de `test_recon.py`
sélectionnés par `-k 'enumerator_inputs_and_outputs_are_private and ffuf'`
passent avec le worker simulé. Ruff, contrôle de formatage et Pyright
passent. La suite régulière complète et les campagnes hôte déjà
consignées n’ont pas été rejouées pour cet ajout au banc.

La proposition de clôture reste partielle. La signature GPG reste en
attente de la sous-clé publique correspondante. Les formats et filtres
natifs, l’isolation du producteur, la révocation en cours d’exécution
et les garanties de périmètre et de budgets avec le vrai producteur
sur les deux voies restent non vérifiés pour ce lot.
