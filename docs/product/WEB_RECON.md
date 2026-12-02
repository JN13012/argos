# Reconnaissance Nmap → Gobuster → ffuf

Lot validé localement le 23 novembre 2026. Le pipeline CLI enchaîne Nmap,
découverte HTML et des scripts publics, Gobuster `dir`, ffuf sur chemins de fichiers, puis exploration
des liens nouvellement trouvés. Ce sont des observations, jamais des
vulnérabilités confirmées. La [décision d’intégration](../architecture/adr/0003-recon-tool-relay.md)
décrit le relais et ses limites.

## Utilisation

Créer la mission web avec `argos web init --config fichier.json`. Une cible de
laboratoire doit utiliser le profil signé `evaluation_private` et des réseaux
locaux explicites ; le profil public refuse les IP privées. Voir la
[configuration](WEB_CONFIG.md) et la
[signature hors ligne](WEB_CLI_DISCOVERY.md#préparer-le-grant-initial).
Le répertoire de base est privé, mode 0700 ; bases et approbations sont en 0600.

Si Nmap fait partie du mandat, créer aussi sa mission IP dans la même base :

```bash
python -m argos recon network-init --target-ip 127.0.0.1 --reference laboratoire-local
```

Faire revoir et signer séparément les deux missions par l’autorité hors ligne,
puis activer chaque UUID avec la commande `web activate` existante. Le CLI de
reconnaissance ne fabrique pas lui-même une approbation. Exemple d’exécution,
après activation, sur le port du serveur de laboratoire :

```bash
python -m argos recon run \
  --mission-id UUID_WEB --network-mission-id UUID_IP \
  --target-ip 127.0.0.1 --ports 8080 \
  --public-key /chemin/prive/reviewer.pub.pem \
  --wordlist /chemin/prive/directories.txt \
  --ffuf-wordlist /chemin/prive/files.txt
```

`--db` permet de choisir la base. Le défaut dans le clone est
`data/missions/missions.sqlite3` ([configuration](M351_DATA_ARCHITECTURE.md)).
`recon plan --mission-id UUID_WEB` est hors réseau.
`recon report --run-id UUID_RECON` relit le bilan JSON enregistré.
Le bilan contient l’UUID de découverte, utilisable avec les commandes existantes
`web report` et `web stop`. SIGINT/SIGTERM arrêtent l’exécution courante.
Codes de sortie : 0 terminé sur la liste bornée, 3 partiel, 130 signal reçu,
1 erreur d’exécution/stockage, 2 entrée ou autorisation invalide.

Sans mission IP explicite, Nmap est bloqué et le bilan global est partiel.
L’étape web reste utilisable. Une découverte ou un port ouvert n’élargit jamais
les autorisations. Une mission web déjà explorée ne peut pas être relancée
implicitement ; aucun replay automatique n’est ajouté.

## Contrats et options

| Option Nmap | Prise en charge actuelle |
| --- | --- |
| `-sT` | Oui, TCP connect imposé, avec `--unprivileged -Pn -n -T2` |
| `-sV` | Facultatif via `--identify-versions`, mandat `service_identification` requis ; `--version-light` |
| `-sS` | Non : pas de paquets raw/capabilities |
| `-sC` | Non : aucun NSE intégré |
| `-p-` | Non : 1–32 ports explicites avec `--ports` |
| `-O` | Non : détection OS non intégrée |
| `-sU` | Non : UDP interdit par ce worker |

Un seul IP littéral ; `-6` ajouté pour IPv6. Pas d’arguments libres. Nmap a une
échéance de 75 s et `--host-timeout 60s`, une seule tentative supplémentaire.
Gobuster/ffuf ont un thread, une limite worker de 120 s, un tmpfs privé, des
quotas cgroup et des sorties bornées. Le jeton et les listes sont transmis par
un descripteur privé, sans apparaître dans les arguments des processus.
Chaque wordlist accepte au plus 256
chemins relatifs et 32 Kio ; options, URL, paramètres et traversées refusés.
Les listes intégrées sont une sélection courte, pas un corpus exhaustif.
Le nombre de requêtes du relais est borné à la taille de liste + 4 ; les
budgets et le débit signés de la mission s’appliquent en plus à tous les GET.
Les réponses 404/403/3xx restent des observations, les réponses génériques et
les requêtes manquantes restent explicites dans la couverture partielle.

Les profils d’outil, empreintes des binaires/listes et sorties, codes de sortie,
états HTTP et références de preuves sont conservés dans la base privée. Les
sorties brutes des énumérateurs sont seulement hachées, pas archivées ; aucun
contenu HTTP, cookie ou secret n’est imprimé. Le XML brut Nmap et son reçu
restent dans le magasin de preuves privé existant. La remise HTTP lie le corps
et les en-têtes expurgés au reçu avant consommation par l’outil.

## Prérequis et limites

Linux avec namespaces utilisateur/réseau, systemd utilisateur, cgroups v2,
bubblewrap, nftables, iproute2, slirp4netns et libslirp. Aucun repli sans isolation.
Les chemins des deux dernières dépendances sont configurables avec `--slirp`
et `--slirp-library`, le bundle CA avec `--ca-bundle`. Les trois exécutables
système sont attendus sous `/usr/bin` ; aucun binaire n’est embarqué dans Git.

Versions exercées sur cet hôte Ubuntu/WSL amd64 : Nmap 7.98 (`7.98+dfsg-1`),
Gobuster 3.8.2 (`3.8.2-1`), ffuf 2.1.0-dev (`2.1.0-1ubuntu0.24.04.3`).
Notices des paquets installés : Nmap `nmap-GPL-2` avec dispositions propres ;
Gobuster Apache-2.0 ; ffuf MIT. Nmap dépend notamment de liblinear/BLAS, Lua,
OpenSSL, libpcap, libssh2, PCRE2 et zlib ; les outils Go utilisent leurs paquets
système. Voir `/usr/share/doc/{nmap,gobuster,ffuf}/copyright` sur cet hôte et les
références officielles [Nmap](https://nmap.org/book/man-briefoptions.html),
[Gobuster](https://github.com/OJ/gobuster), [ffuf](https://github.com/ffuf/ffuf).

Le correctif BLAS utilise l’architecture MULTIARCH du système, recrée uniquement
le lien d’alternative vers une bibliothèque sous `/usr` en lecture seule et
lie son empreinte au profil. Le XML accepte uniquement UTF-8 et la déclaration
vide exacte `<!DOCTYPE nmaprun>` ; entités, DTD externe et sous-ensemble refusés.
La portabilité ARM est contrôlée par tests simulés, pas qualifiée sur matériel.
Windows natif et macOS ne disposent pas du worker d’isolation nécessaire.

Cette tranche ne rend pas le navigateur, ne gère pas de sessions ni de comptes,
ne découvre pas les sous-domaines/vhosts et ne fuzz pas les paramètres ou corps.
Pas de scan externe ou de qualification de couverture universelle. Les étapes
sont séquentielles ; les quotas ne sont pas globaux entre plusieurs bases.

## Validation de consolidation

Les tests `test_recon.py`, `test_recon_network.py` et les
[tests de projection Nmap](../../tests/test_nmap_capture_projection.py)
couvrent contrats, preuves, vrais binaires, CLI complet, chemins exclus,
redirection hors origine, DNS mixte refusé, budget partagé, timeout/annulation,
réponse générique, reprise sans replay, BLAS et XML. Les suites existantes
couvrent aussi concurrence, révocation, DNS épinglé, HTTP/TLS et isolation hôte.
Le timeout hôte ou un `finished exit="error"` de Nmap refuse un succès ; le XML
borné reste consultable dans les preuves d’échec. La fermeture normale du CLI
retourne 0, distinct d’un signal reçu. La fin d’un énumérateur annule son ticket
HTTP encore actif. Les plafonds de requêtes et de frontière restent partagés.

| Vérification finale | Résultat |
| --- | --- |
| Suite complète Python 3.12.15, essais hôte activés | 1 107 réussis, 0 échec, 0 ignoré ; 589,93 s |
| Suite complète Python 3.14.6, essais hôte activés | 1 107 réussis, 0 échec, 0 ignoré ; 586,03 s |
| Pipeline CLI de la wheel, hors checkout, sur serveur local | 1 réussi, 0 échec, 0 ignoré ; 10,12 s |
| Ruff, formatage, Pyright et liens locaux | Validés ; aucune erreur de typage |
| Wheel et sdist hors ligne | Construits ; sources Python de la wheel comparées au dépôt |

Commandes : reprendre les variables d’environnement de la
[validation hôte W4.2a](WEB_BROWSER_RUNTIME.md#validation-w42a), puis :

```bash
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/pyright
.venv/bin/python -m pytest -xq -o faulthandler_timeout=30
/tmp/argos-stabilization-py312/bin/python -m pytest -xq -o faulthandler_timeout=30
git diff --check
```

Les trois options `ARGOS_TEST_ISOLATION=1 ARGOS_TEST_NETWORK=1
ARGOS_TEST_BROWSER=1` sont activées pour les suites finales, sans tests ignorés.
Les essais ciblés du pipeline comptent huit cas hôte, inclus dans chaque suite.
Pour le paquet : `UV_CACHE_DIR=/tmp/argos-uv-cache uv build --offline --wheel
--sdist --out-dir /tmp/argos-recon-dist`, puis rejouer
`test_recon_network.py::test_real_nmap_gobuster_ffuf_pipeline` depuis `/tmp`,
avec la wheel extraite en tête de `PYTHONPATH`. Les chemins `/tmp` désignent
les dépendances préparées sur cet hôte. Aucun scan externe, CI distante,
qualification native ARM/Windows/macOS ni taux de découverte client n’est déduit
de ces essais. Le frontend n’a pas été modifié.

## M2.1 — Découverte statique et SPA

La racine qui partage le HTML du contrôle aléatoire reste un shell observé,
pas un soft 404. Les scripts/modulepreloads déclarés et imports JS littéraux
passent par les tickets HTTP existants. Analyse MIME explicite, sans exécution,
limitée à 2 Mio et 256 références par réponse, capture de 64 Kio. Les lectures
GET explicites et certaines propriétés locales constantes sont candidates à
vérification ; routes client, paramètres et préfixes de templates restent
statiques. Pas de résolution générale des expressions JavaScript. OpenAPI JSON
v3/Swagger v2 : chemins GET littéraux, sans YAML ni résolution des `$ref`.

Les routes dédupliquées gardent jusqu’à huit origines HTML, JavaScript,
wordlist ou OpenAPI, liées aux reçus sources. Les références statiques et
exclues issues des scripts/spécifications occupent chacune au plus un quart
de la frontière signée ; les captures sources conservent les références dans
leur propre plafond. Les limites sont explicites et les métadonnées consomment
le budget de preuves. Une extraction statique n’est pas une réponse HTTP
vérifiée ; une réponse HTTP n’est pas une vulnérabilité.

Qualification Juice Shop locale sans liste d’endpoints fournie, avec les mêmes
plafonds qu’au passage initial (150 requêtes, 100 routes, profondeur 3) : 49
reçus HTTP vérifiés, 18 scripts, 25 références statiques sans appel et sept
ressources non HTML en HTTP 200 contre deux initialement. Trois candidats JS
renvoient le shell générique et restent non confirmés. Gobuster reste partiel
sur le wildcard ; ffuf termine. Limites d’analyse/provenance atteintes ; les
quatre endpoints précédemment guidés par wordlist ne sont pas retrouvés en
HTTP. Aucun exploit ni accès hors origine ; laboratoire arrêté et mandats
révoqués. Les archives privées précédentes restent inchangées.

Validation M2.1 : suite régulière complète, **1 045 réussis, 0 échec et 94
ignorés sous chacun de Python 3.12 et 3.14**. Les 94 cas hôte ne sont pas tous
qualifiés par cette suite ; séparément, `ARGOS_TEST_NETWORK=1` avec les chemins
slirp ci-dessus et `pytest -q tests/test_recon_network.py` donne **8 réussis,
0 échec, 0 ignoré sous chaque version**, dont HTML → modules JS → route publique,
budgets, périmètre, redirection, timeout et annulation. Ruff, formatage et
Pyright passent. Aucune modification du frontend ou dépendance ajoutée.

## M2.1.1 — Registre administrateur et diagnostic

Le registre TOML version 1 est optionnel, chargé exclusivement depuis
`ARGOS_TOOL_REGISTRY` (ou `doctor --registry`). Aucun chargement depuis une
mission, une cible, le modèle ou un `.env` automatique. Sans configuration,
les adaptateurs utilisent les installations `/usr/bin`, indépendamment du PATH.
Avec un registre explicite, un outil absent/modifié ne choisit aucun repli.
Les anciens reçus et la baseline Juice Shop restent inchangés.

```toml
schema_version = 1
[tools.gobuster]
path = "gobuster/gobuster" # relatif au registre, ou chemin absolu administrateur
version = "3.8.2"
source = "https://github.com/OJ/gobuster"
binary_sha256 = "REMPLACER_PAR_64_CHIFFRES_HEXADECIMAUX"
data_directory = "gobuster"
```

Les métadonnées supplémentaires du registre d'installation sont conservables.
Seuls les cinq identifiants connus sont admis. Le fichier doit être régulier,
appartenir à l'administrateur courant/root et ne pas être remplaçable par un
autre compte via ses permissions ou celles de ses parents. Les chemins relatifs
et `~` sont supportés ; aucun chemin personnel n'est intégré au moteur.

Nmap, Gobuster et ffuf sont les seuls outils opérationnels. Hashcat/John sont
inventoriés avec leur empreinte, sans adaptateur d'attaque. Pour Nmap,
`data_directory` désigne le répertoire de données de son installation : bases
services/probes, moteur NSE, scripts de catégorie **version** nécessaires au
`-sV` existant et bibliothèques Lua/données. Cela n'ajoute ni `-sC`, ni arguments
libres. Le registre épingle les données à son chargement, les profils/preuves
conservent les empreintes avant lancement ; chaque ressource est revérifiée
lors de la création des instantanés scellés montés en lecture seule.
Voir la [décision de montage](../architecture/adr/0003-recon-tool-relay.md).

```bash
export ARGOS_TOOL_REGISTRY=/chemin/admin/tools/registry.toml
export ARGOS_WORDLIST_HOME=/chemin/admin/wordlists
python -m argos doctor
# Les options --slirp et --slirp-library réutilisent les dépendances réseau
# configurables du CLI recon, si elles ne sont pas aux emplacements système.
```

`doctor` produit du JSON lisible et ne lance ni outil recensé, ni scan, ni
requête réseau. Versions déclarées par le registre (ou métadonnées du paquet
système), SHA-256, données, dépendances ELF directes et prérequis sont affichés.
`readelf`/`ldconfig` inspectent les dépendances sans exécuter le binaire examiné.
Une compatibilité d'adaptateur n'est pas une qualification de tous les backends,
des dépendances transitives, du GPU ou des namespaces. Les bibliothèques hors
`/usr` ne sont pas ajoutées aux montages des trois adaptateurs opérationnels.
`ARGOS_WORDLIST_HOME` indique seulement la présence du corpus ; la sélection
reste explicite via les deux options wordlist existantes et leurs bornes.

Les paquets système restent installés. Avant suppression : qualifier les trois
adaptateurs, `-sV`, leurs données, arrêt/révocation, budgets et confinement avec
les installations choisies ; vérifier les autres consommateurs du poste et la
stratégie de déploiement. Les nouvelles versions des outils doivent être
séparées de tout effet du moteur dans une future comparaison de couverture.

Validation M2.1.1 (24 novembre 2026) : **1 097 réussis, 0 échec, 98 ignorés**
pour la suite régulière sous chacun de Python 3.12/3.14 ; les cas hôte optionnels
ne sont pas tous activés par cette suite. Séparément, **86 réussis, 0 échec,
0 ignoré par version** sur `test_tool_registry.py`, `test_recon_network.py`,
`test_network_worker.py` et `test_isolated_worker.py`, avec
`ARGOS_TEST_ISOLATION=1 ARGOS_TEST_NETWORK=1 ARGOS_TEST_TOOL_REGISTRY=<registre>`
et les deux chemins slirp configurés. Les quatre variantes pipeline utilisent
les binaires système/manuels et avec/sans `-sV`, sur une fixture locale signée.
Les assertions hôte contrôlent aussi FSIZE/NOFILE effectifs après préparation,
les montages scellés et l'absence d'accès aux fichiers privés.

Installations manuelles exercées : Nmap 7.992 (NPSL 0.95, fichier LICENSE de
l'archive officielle), Gobuster 3.8.2 (Apache-2.0) et ffuf 2.3.0 (MIT) ; leurs
sources, versions et empreintes sont dans le registre administrateur, non dans
une mission. Hashcat 8.0.0 et John Jumbo figé sont seulement vérifiés par
inventaire. Ruff, formatage et Pyright passent. Les 73 fichiers du manifeste
M2.0.1 sont identiques ; aucun nouveau scan Juice Shop, test externe ou gain de
couverture attribué au moteur. Aucun paquet système désinstallé.

## M2.1.2 — Environnement local permanent

Le lanceur `scripts/argos`, lié depuis `~/.local/bin/argos`, résout le dépôt
sans changer le répertoire courant et exécute exclusivement `.venv/bin/python
-I -m argos`. La venv doit être installée en mode éditable ; après déplacement
du dépôt, actualiser son installation et le lien. Aucun environnement Python
extérieur n'est activé. Le lanceur charge explicitement la configuration
administrateur privée `${XDG_CONFIG_HOME:-$HOME/.config}/argos/environment.sh`.
Ne jamais y placer du contenu provenant d'une cible.

Cette configuration exporte `ARGOS_TOOL_REGISTRY`, `ARGOS_WORDLIST_HOME`,
`ARGOS_SLIRP_PATH` et `ARGOS_SLIRP_LIBRARY`. Les trois CLI `doctor`, `recon` et
`web` utilisent ces helpers par défaut ; les options CLI explicites priment.
Les valeurs système restent disponibles sans configuration. Les wordlists
restent sélectionnées explicitement par mission, sans agrandissement implicite.
Les chemins personnels restent hors Git. Installation utilisateur du lanceur :

```bash
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/scripts/argos" "$HOME/.local/bin/argos"
# Avec la configuration administrateur locale et ~/.local/bin dans PATH :
argos doctor
```

Les helpers figés slirp4netns **1.3.3** / libslirp **4.9.1**, avec licences,
paquets d'origine et SHA-256, sont conservés dans le répertoire utilisateur
permanent `~/.local/share/argos/network-tools` ; aucun chemin `/tmp` n'est
nécessaire au lanceur. Le guardian conserve son chargement privé de libslirp,
sans variable LD_LIBRARY_PATH globale.

La nouvelle baseline privée `.argos/benchmarks/m212/qualification.{json,html}`
reprend l'image, les budgets, exclusions, wordlists et contrôles M2.0.1 sur une
application entièrement réextraite. Résultat identique : 44 preuves HTTP,
93 routes, 15 JS, 25 références statiques, 5/37 chemins GET du référentiel
partiel, deux changements d'état officiels et aucune vulnérabilité confirmée.
Gobuster/wildcard et exploration bornée restent partiels (CLI code 3 attendu).
L'isolation globale de l'agent reste non qualifiée, comme dans M2.0.1 ; les
33 filtres HTTP, cinq fichiers privés et 31 rejets de politique passent.
Les 73 fichiers de l'ancien manifeste restent identiques. Nmap 7.98 → 7.992,
ffuf 2.1.0 système → 2.3.0, Gobuster 3.8.2 inchangé : cette mesure ne démontre
aucun gain du moteur ni comparaison de vitesse contrôlée.

Validation : Python 3.12 et 3.14, **1 099 réussis, 0 échec, 98 ignorés** par
version ; qualification hôte distincte **88 réussis, 0 échec, 0 ignoré** par
version, dont vrais adaptateurs, confinement, timeouts et annulation. Ruff,
formatage et Pyright passent. Les cas hôte optionnels de la suite régulière ne
sont pas tous qualifiés. Aucun test externe ni changement frontend/moteur.

## M2.2.1 — Fiabilité

Après retrait des paquets APT, 84 essais hôte passent ; les deux variantes
système sont explicitement ignorées. La calibration HTTP déjà archivée fournit
aux filtres de sortie natifs Gobuster/ffuf une longueur bornée et traçable.
Toutes les réponses passent néanmoins par le relais et la classification par
empreinte : une vraie page de même taille reste conservée. La racine SPA reste
un shell ; ses copies sont `spa_generic`, distinctes des soft 404 suspectés.
Les interruptions/timeouts restent des états explicites, avec nombres d'entrées
sans réponse, erreurs, profils et horodatages. Validation ciblée : 94 réussis,
deux variantes système ignorées ; témoin réel de même taille : un réussi.
Les budgets signés et le confinement restent inchangés.

## M2.2.2 — Wordlists locales

`argos recon wordlists` inventorie hors réseau SecLists `Discovery/Web-Content`
et Assetnote sous `ARGOS_WORDLIST_HOME` (ou `--wordlist-home`) : catégorie,
source déclarée, octets/lignes, SHA-256, compatibilité et rejets. Les collections
de mots de passe sont exclues ; les listes nommées Passwords sont inéligibles.
Inventaire local : 383 fichiers, 231 839 675 octets ; aucun original modifié.

`recon plan/run --wordlist-profile quick|standard|deep` sélectionne des
sous-ensembles déterministes en mémoire. Quick conserve les listes intégrées ;
Standard utilise SecLists common + Assetnote txt ; Deep utilise Raft small
répertoires + Assetnote API. `--wordlist`/`--ffuf-wordlist` remplacent ces choix.

| Profil | Entrées par outil | Enveloppe maximale de mission HTTP / durée |
| --- | --- | --- |
| quick | 32 | 150 / 900 s |
| standard | 128 | 1 000 / 1 800 s |
| deep | 256 | 5 000 / 7 200 s |

Une mission signée dépassant cette enveloppe est refusée ; aucun budget n'est
augmenté. Les autres limites signées restent effectives et peuvent arrêter plus
tôt. Ce ne sont pas des parcours exhaustifs des corpus. Le préfixe `/` unique
est converti en chemin relatif au seed ; URLs, paramètres, traversées et lignes
invalides sont rejetés et comptés. SHA source/sélection, troncature et provenance
sont archivés dans le bilan recon. Aucun téléchargement ni fichier dérivé.
Validation ciblée : 29 réussis ; limites, intégrité, profils et CLI hors réseau.

## M2.2.3 — Extraction et résultats centralisés

Scripts inline HTML et preload JavaScript sont analysés statiquement. Les
lectures explicites sont prioritaires avant modules/littéraux, les références
JS dédupliquées par URL conservent leur forme la plus vérifiable. Constantes
locales simples et préfixes de templates sont distingués ; méthodes fetch
dynamiques, objets d'options ambigus et écritures restent statiques. Aucun JS
n'est exécuté. OpenAPI résout uniquement les références JSON locales de path
items (huit sauts, cycles refusés), conserve les références distantes sans les
charger et privilégie les opérations GET littérales ; overrides de serveurs
ambigus restent non vérifiés.

Les captures liées aux reçus ajoutent taille/complétude de l'entrée, références
retenues/omises et références statiques. Ces compteurs sont visibles dans le
bilan détaillé existant ; une réponse incomplète marque une limite de couverture.
La frontière SQLite reste le point de centralisation/déduplication HTML, JS,
OpenAPI et wordlists, avec source Gobuster/ffuf distinguée dans la provenance.
Aucun nouveau stockage, service, framework ou composant frontend.

Qualification finale M2.2 : mêmes binaires/configuration signée/image/exclusions
et listes intégrées que M2.1.2. Les sous-quotas de références statiques/exclues
passent chacun de 1/4 à **1/8** de `max_urls`, sans augmenter son total. Les
captures sources conservent les références omises de la frontière. Le pilote
avec 1/4 est conservé : il épuisait les 100 places avant ffuf.

Résultat : **62 tickets HTTP / 150**, 62 reçus intègres (61 réponses complètes,
une partielle), 58 URL distinctes avec réponse complète hors contrôles contre
41 ; Gobuster 16/17 contre 0/17, ffuf 15/15 inchangé. Le référentiel GET partiel
reste **5/37** ; cinq ressources non HTML 200 et 15 JS restent inchangés.
Les captures contiennent 124 références même origine distinctes contre 116 ;
ces références ne prouvent pas des endpoints. Frontière 84/100, dont 12
références statiques ; limites d'extraction/provenance toujours atteintes.
Temps 96,35 s contre 80,15 s, essais uniques sans conclusion de vitesse.
Aucune interruption ; `protocol_failed` sur `/.well-known` (200 incomplet,
cause non établie sans trame brute). Gobuster et le bilan restent partiels.
Les témoins SPA/même taille passent ; taux global de faux positifs non mesurable
avec ce référentiel partiel. Deux deltas officiels, zéro vulnérabilité confirmée.

Python 3.12/3.14 : **1 110 réussis, 0 échec, 98 ignorés** par version ; essais
hôte distincts : **91 réussis, deux variantes APT ignorées** par version.
Le sous-quota final est vérifié par fixture et laboratoire réel. Ruff, formatage,
Pyright et intégrité des 383 wordlists/M2.0.1/M2.1.2 passent. Les 33 filtres,
cinq fichiers privés et 31 rejets de politique passent ; aucune sortie réseau
observée, isolation globale toujours non qualifiée comme précédemment.
Archives privées : `.argos/benchmarks/m22-final/qualification.{json,html}` et
`comparison.json` ; pilote dans `m22/`. Laboratoires arrêtés, grants révoqués.
Aucune qualification universelle, aucun merge/push, M2.3/M3 non commencés.

## M2.2.4 — Couverture effective

Le protocole M2.2 n'avait aucun `--wordlist-profile`, `--wordlist` ou
`--ffuf-wordlist` : il utilisait les 17/15 entrées intégrées, sans profil actif.
Quick explicite conserve ces mêmes listes (32 est un plafond par outil).
Standard sélectionne les 128 premiers chemins compatibles de SecLists common
et Assetnote txt ; Deep en sélectionne 256 dans Raft small directories et
Assetnote API. Ces profils remplacent les listes Quick ; leur couverture n'est
pas cumulative. L'inventaire de 383 listes n'est pas une sélection automatique.

Le résolveur de listes est maintenant utilisé même en mode historique, dont
le contenu reste identique. Le bilan enregistre mode, sources, tailles et SHA
effectifs, et refuse un SHA de sélection incompatible avec l'entrée adaptateur.
Le plan affiche les plafonds signés et le nombre d'entrées prévues ; le bilan
expose tickets utilisés/restants, frontière, limites et motifs d'arrêt. Les
profils ne relèvent aucun mandat, débit, concurrence ou budget.

Les 62 tickets M2.2 se décomposent en 27 explorations initiales, 19 appels
Gobuster (dont deux précontrôles), 15 ffuf et une expansion. La frontière n'a
plus d'URL en attente : 84/100 lignes, 18 visitées, 54 bloquées, 12 exclues.
Les 88 tickets restants ne provoquent ni changement automatique de liste ni
nouvelle passe. Le taux global de faux positifs n'est pas mesurable sur les
37 chemins du référentiel partiel ; les SPA restent des observations génériques.

Diagnostic évaluateur isolé : sur les 32 chemins non appariés, 30 n'ont aucun
candidat/référence archivé, un est un préfixe de template non vérifié et un a
une variante avec slash final. Les 15 bundles publics déjà observés reproduisent
l'extraction archivée. Les six flags parser correspondent notamment à des
chaînes dépassant 8 192 caractères ; aucune référence n'est omise par le
plafond de capture dans ces données. Dix-neuf des 30 chemins absents apparaissent
comme sous-chaînes des artefacts, ce qui ne prouve pas des lectures GET sûres.
Aucun document OpenAPI n'a été observé. Le lexer reste heuristique, sans AST,
exécution JS, authentification ou reconstruction générale d'expressions.

Un défaut du relais a été reproduit : une fermeture du client outil pouvait
arrêter toute la mission après un timeout local. La remise d'une réponse déjà
vérifiée, ou d'une erreur de ticket déjà enregistrée, traite maintenant cette
fermeture comme `tool_disconnected`. Arrêt explicite, révocation et échecs
d'intégrité restent bloquants. Fixtures réelles : trois profils CLI et deux
cas de fermeture/annulation réussis sous chacun de Python 3.12/3.14.

Comparaison locale, mêmes outils et protections, débit 10/s et concurrence 1 :

| Profil | Plafonds HTTP / URL | Sélection G/F | Tickets | Réponses G/F | GET exacts |
| --- | --- | --- | --- | --- | --- |
| Quick | 150 / 100 | 17 / 15 | 62 | 16 / 15 | 5/37 |
| Standard corrigé | 150 / 100 | 128 / 128 | 78 | 49 / 0 | 5/37 |
| Deep corrigé | 150 / 100 | 256 / 256 | 77 | 47 / 0 | 5/37 |
| Standard élargi | 1 000 / 500 | 128 / 128 | 109 | 49 / 30 | 5/37 |
| Deep élargi | 5 000 / 1 000 | 256 / 256 | 109 | 48 / 30 | 5/37 |

À 100 URL, la frontière empêche les requêtes ffuf vers la cible. À 500/1 000,
Gobuster atteint 120 s ; ffuf sort avec code 0 mais une couverture incomplète,
compatible avec son plafond natif 110 s. Les plafonds HTTP ne sont pas atteints.
Les deux essais élargis ont 108 réponses complètes et un ticket annulé, tous
les reçus vérifiés ; un doublon HTTP de précontrôle par essai. Les 81/58 réponses
SPA et 4/27 erreurs HTTP restent distinctes des endpoints confirmés. Durées
observées 280,06/287,52 s ; essais uniques, charge hôte variable, sans conclusion
de vitesse. Quick précède le correctif socket et n'avait pas cette déconnexion ;
les profils affectés ont été rejoués. Les pilotes sont conservés.

L'analyse postérieure de l'évaluateur trouve zéro chemin exact du référentiel
dans les sélections Quick/Standard et deux dans Deep, aux positions 135/240 de
la liste répertoires, non vérifiés pendant ces passes écourtées. Aucun chemin
attendu n'a guidé les listes, l'extraction ou une relance. Aucun gain GET sur le
référentiel n'est démontré ; les prochaines limites sont composition/séquencement
des listes, coût des tickets/temps adaptateur et lexer statique générique.

Validation finale par Python 3.12/3.14 : **1 112 réussis, 0 échec, 103 ignorés** ;
qualification ciblée hôte **5 réussis, 0 échec, 0 ignoré** par version. Ruff,
formatage et Pyright passent. Les quatre anciennes baselines et les 383 listes
sont SHA-identiques. Sept essais mesurés, instances réinitialisées, contrôles
anti-cheat réappliqués, processus arrêtés et grants révoqués ; isolation globale
reste non qualifiée. Bilan privé `.argos/qualifications/m224/report.{json,html}`.
Aucun changement frontend, scan externe, exploitation, merge ou push.

## Consolidation M2.2

Base revue : `7ea93d3`, arbre initial propre. M2.2 est une amélioration bornée de
la reconnaissance web ; aucun gain sur le référentiel GET partiel n'est démontré.
Les profils ne sont pas cumulatifs ; frontière et délais peuvent interrompre
l'énumération avant son budget HTTP. L'extraction JS reste heuristique, sans AST,
sessions ou résolution générale. L'isolation globale de l'agent n'est pas
qualifiée. Ces limites restent ouvertes ; aucune optimisation supplémentaire
spécifique à Juice Shop n'est engagée. La suite est M2.3, sur les mêmes
jobs, autorisations, workers et preuves, sans commencer le fingerprinting M2.4.

Revalidation de consolidation le 24 novembre 2026 : suite régulière complète
**1 112 réussis, 103 ignorés** sous Python 3.14 (205,28 s) et 3.12 (204,17 s),
avec la configuration administrateur permanente. Qualification hôte M2.2 sous
3.14 : `ARGOS_TEST_NETWORK=1 ARGOS_TEST_TOOL_REGISTRY=... pytest -q
 tests/test_recon_network.py -o faulthandler_timeout=30` : **14 réussis, deux
variantes APT ignorées**, 196,90 s. Les preuves précédentes sous 3.12 restent
celles du bilan M2.2.4, sans nouvelle qualification hôte 3.12 de consolidation.
Ruff, formatage, Pyright et `git diff --check` passent. Les premiers essais dans
le sandbox, privés de sockets locales, ont été arrêtés et remplacés par ces
exécutions hôte. Aucun nouvel essai Juice Shop, scan externe ou frontend.
