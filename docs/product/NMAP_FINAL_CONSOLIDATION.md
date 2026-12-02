# M4.3d.1.13 — Consolidation finale Nmap

**Parité native Quick vérifiée sur le reçu de l’opérateur.** Les
corrections de performance de `fdbe0b7` sont validées. Les trois
interfaces de capture utilisent le lecteur canonique. Quick sur la
version basculée et le retrait du code historique restent à valider. M4.3d.1.12 est validé
fonctionnellement sur son périmètre synthétique, avec réserves opérationnelles. La CI du SHA
`aeb6e82bf02a8400e32562d9b29df869423b46fd` passe les jobs Python 3.12,
Python 3.14 et frontend/navigateur.
[CI de départ](https://github.com/JN13012/argos/actions/runs/46897361903) ·
[Bilan .1.12](NMAP_INTEGRATED_QUALIFICATION.md) ·
[Cadre de qualification](TOOL_QUALIFICATION_FRAMEWORK.md)

## WSL et provenance de l’installation

Contrôles en lecture seule sous Linux `6.18.58.1-microsoft-standard-WSL2`.
Sous Python lancé directement dans la session Codex,
`ARGOS_TOOL_REGISTRY`, `ARGOS_SLIRP_PATH` et `ARGOS_SLIRP_LIBRARY` sont
absents de l’environnement. Le registre par défaut cherche les outils
dans `/usr/bin`. Les paquets système `nmap`, `slirp4netns` et
`libslirp0` sont absents. `nft` est présent sous `/usr/sbin`.
Ce défaut de configuration explique les chemins manquants de .1.12.

| Contrôle | Constat |
| --- | --- |
| Configuration de l’opérateur | `scripts/argos` charge `~/.config/argos/environment.sh`. Le fichier sélectionne le registre administrateur dans `/home/cyber/work/Pentest/tools/registry.toml` et les helpers réseau extraits sous `~/.local/share/argos/network-tools`. |
| Nmap avec le registre existant | `scripts/argos doctor` réussit. Version déclarée 7.992, source épinglée à `0ee561663c1d7d2d4e708cd414dccfd3d9df30d9`, binaire ELF exécutable et SHA-256 `20848c2f312ca418d34b22245cbc00ae385c1a6e5868688d865ec51c9d457174` vérifiés. 236 ressources avec le binaire. Les dépendances ELF directes relevées par `doctor` sont disponibles. |
| Helpers avec la configuration existante | `doctor` vérifie les chemins, l’alias de chargement et les empreintes des fichiers. Les deux empreintes concordent avec le manifeste local. Les métadonnées déclarent slirp4netns 1.3.3-1 et libslirp0 4.9.1-1ubuntu1.1. Les prérequis du worker sont présents. |
| Exécution dans le sandbox Codex standard | Le test HTTP bénin configuré échoue à la création du socket d’écoute `AF_INET` sur loopback avec `EPERM`. Il s’arrête avant l’appel du worker Argos. La restriction est distincte de la sélection du registre et des chemins, réussie par `doctor`. Le démarrage de l’isolation Argos sous cet environnement reste indisponible. |

Le contrôle `doctor` inspecte l’installation et les dépendances
directes. Il affiche `no_scan=true`. La qualification native
historique de Nmap 7.992 et des dépendances provient de M2.1.1 et
M2.1.2. L’essai préparatoire sous Codex s’est arrêté avant le transport.
L’opérateur a ensuite exécuté le scénario Quick dans le laboratoire
isolé WSL. La preuve native et sa relecture sont détaillées ci-dessous.
[Lanceur](../../scripts/argos) ·
[Diagnostic local](../../argos/backend/core/doctor.py) ·
[Registre](../../argos/backend/core/tool_registry.py) ·
[Qualification native historique](WEB_RECON.md#m211--registre-administrateur-et-diagnostic)

### Protocole de qualification native Quick

Ce protocole est réservé à un hôte de qualification autorisé et isolé.
Utiliser le seul scénario `quick` du test hôte existant. Le banc crée
deux services bénins (HTTP et bannière SSH factice) sur des ports éphémères
et réserve un port TCP non écouté. Il lie aussi les deux témoins sur
`::1`. Le parcours Quick ne vise que `127.0.0.1`, avec les trois ports
connus par construction. Il utilise un mandat éphémère, le registre
administrateur et le worker isolé employés par Argos. Conserver cette
sélection précise du test, les limites et l’isolation existantes.

1. Sur l’hôte de qualification, relever le SHA du commit de bascule
   via `git rev-parse HEAD`, l’interpréteur Python, le noyau et la
   configuration des helpers. Depuis la racine
   du dépôt, effectuer le contrôle `scripts/argos doctor`. Le registre
   doit confirmer Nmap 7.992, le SHA-256 attendu et les deux helpers
   réseau. Garder les sorties et les copies SQLite dans l’espace privé
   de qualification de l’opérateur.
2. Charger la configuration administrateur existante pour le lancement
   de pytest. Vérifier la sélection par `--collect-only` avant d’activer
   le test hôte. Un hôte incapable de créer les témoins locaux donne un
   verdict bloqué. Arrêter l’essai sur tout refus d’isolation ou d’accès.

```bash
export ARGOS_PROJECT_HOME="$PWD"
. "${XDG_CONFIG_HOME:-$HOME/.config}/argos/environment.sh"
.venv/bin/python -m pytest --collect-only -q tests/test_network_recon_host.py \
  -k 'test_real_network_profiles_inventory and quick'

umask 077
qual_dir=$(mktemp -d)
ARGOS_TEST_NETWORK=1 .venv/bin/python -m pytest -q -s \
  --basetemp "$qual_dir/pytest" tests/test_network_recon_host.py \
  -k 'test_real_network_profiles_inventory and quick'
```

3. Vérifier que le scénario s’est exécuté et qu’il conclut à deux ports
   ouverts, un fermé, trois paires observées et un job terminé. Les
   deux noms de service attendus sont `http` et `ssh`. Le rapport doit
   se relire depuis le dépôt de preuves et refuser le snapshot altéré
   généré volontairement par le test. Sur le commit de bascule, le test
   vérifie également la révision de parsing `3` et compare le SHA-256 du
   reçu à celui du snapshot. Il affiche la révision et ce SHA-256.
   La révocation du mandat en fin de test fait partie du protocole.
4. Retourner pour validation le SHA exact, le verdict du test, la
   couverture, l’empreinte du reçu et l’identifiant du profil isolé.
   Conserver en privé la preuve brute et le journal complet. Pour le
   rapprochement avec la lecture canonique, consigner le port logique,
   les états confirmés et le résultat de la consultation privée du
   reçu via les interfaces existantes. Relever uniquement les mesures
   attestées, dont le temps de parcours, les octets et la durée
   supervisée disponibles. CPU, RAM et trafic natifs restent
   indisponibles lorsque le banc ne les mesure pas.

[Scénario Quick d’origine](../../tests/test_network_recon_host.py) ·
[Contrats de consultation](NMAP_CONSULTATION_PARITY.md)

### Résultat natif Quick et provenance vérifiée

L’opérateur rapporte `1 passed, 5 deselected in 12.29s` le 2 décembre
2026 sur WSL. Le rapport SQLite conservé confirme **10,206 s** de
parcours, **3/3 paires observées**, deux ports ouverts, un fermé,
deux services identifiés (`http` et `ssh`), un job terminé,
zéro erreur et aucune paire non résolue. `scope_expansion` vaut
`false` et le motif terminal est `explicit_plan_completed`.

Le job lie le loopback logique à l’adresse effective du worker
par son profil `argos-network-v1`. Le profil et sa liaison
au reçu passent les contrôles du store. L’autorisation attachée au
job correspond à une décision positive d’identification de service
sur la cible logique. La signature Ed25519 se vérifie à l’instant de
cette décision avec la clé publique du laboratoire. Le mandat est
enregistré comme révoqué à la fin de l’essai.

| Élément | Valeur attestée |
| --- | --- |
| Producteur et format | Nmap `7.992`, XML `1.05`, révision de parsing de capture `1`. |
| Binaire | `20848c2f312ca418d34b22245cbc00ae385c1a6e5868688d865ec51c9d457174` |
| Reçu | `5edd91ef9a7a3d4f72c79118b3d0a12187330bf1f0b99bd317b8d80252ef1f8c` |
| Profil d’isolation | `4ec99b39ef57a1b04ab0c99e05704acf02181309a722cf09df4f4220f9f012db` |
| Liaison profil–reçu | `d78afb94cd4810bc76cf138a2eb81e118a6657b4cdab68fa1d3fdf1e9cc71062` |
| Fichiers du worker couverts par le profil | `f715457a3fabd446948fdc6e95cf68c08a77f82e0162cd56079bfe98851151fd`, identique à l’arbre contrôlé. Les empreintes des deux helpers concordent aussi avec le profil. |
| XML conservé | 1 805 octets, `4fdb4bb363459f0964922970e922743e25868a36291f660755a9502cf199cdc7` |
| Stderr conservé | 170 octets, `d7c969ece94fbb085bfa1459f3ef0964fbc5fccf7ac4a867e8faf8f14ebfc4b8` |
| Métadonnées de capture | 9,768 s supervisées, aucun plafond de sortie atteint, `2be1a1435945cfa00aed3775176b11f4130c52d6995069240553adbb3f46c8eb` |
| Base privée | SQLite intègre, `3cc8083fdad150409db9cef9d370346da56cba051620e7ab13dac7902f8fcc9a` avant et après lecture. |

Le SHA Git exact du lancement et la version de Python du lancement
ne figurent pas dans les pièces examinées. L’empreinte du worker
couvre les fichiers d’isolation déclarés par le profil. Les arbres
de production de `fdbe0b7` et `c62f03b` sont identiques. La capture,
les identifiants de mission et les fichiers du laboratoire restent
dans le dossier privé. CPU, RAM et trafic natifs ne sont pas mesurés.

La lecture canonique utilise le plan logique/effectif vérifié. Le
document est complet, sans diagnostic, et la projection
`ScanObservation` égale intégralement l’observation historique du
reçu. Les consultations mission et archive concordent hors provenance
de leur source. Observability restitue les états pending, running
et completed, et Data Lifecycle retrouve l’empreinte du reçu. Le
code extrait de `fdbe0b7` vérifie également ce reçu natif de
révision 1. Les lectures laissent le contenu et la liste des fichiers
du dossier source intacts.

## Restitution publique et performance NSE

La route Results des preuves de mission et d’archive demande le
résumé au lecteur de reçus vérifiés. Une seule lecture du XML
construit l’arbre borné et les observations canoniques. Le parcours
des annotations vérifie encore les plafonds de scripts, de nœuds
et de données déclarées, ainsi que les structures et champs.
La restitution publique évite la création des objets privés NSE
et XML, leur projection et leur sérialisation. Les valeurs
privées sont exclues par le même filtre public.

La taille du cœur est calculée selon l’encodage historique.
Les diagnostics internes restent présents à ce calcul pour obtenir
la même décision et le même champ `observed` si le cœur dépasse
1 Mio après écart des annexes. Le filtre public s’applique ensuite.
La restitution privée conserve ses plafonds, ses structures et ses
sélecteurs. Aucun schéma de preuve, mécanisme d’accès ni traitement
d’exécution réseau n’est modifié.
[Lecteur canonique](../../argos/backend/attack/pentest/nmap_reader.py) ·
[Validation des annotations](../../argos/backend/attack/pentest/nmap_annotations.py) ·
[Projection](../../argos/backend/attack/pentest/nmap_extended.py) ·
[Parité, limites et confidentialité](../../tests/test_nmap_contracts.py) ·
[Contrats Results](../../tests/test_nmap_archive_consultation.py)

### Rejeu ciblé des résumés

60 blocs appariés par cas et interpréteur, ordre alterné et cinq
lectures de chauffe, sur WSL2 et CPU 4–7. Les charges sont les 32 ports
et les 128 scripts avec 1 024 nœuds de .1.12. Les voies à quatre
lecteurs fournissent 240 temps de requête par comparateur. Les
empreintes de reçu, d’entrée et de sortie publique sont identiques
entre comparateurs. Le banc confirme l’intégrité des copies SQLite
et l’absence de fichiers auxiliaires après consultation.

| Charge et lecteurs | Python | p95 mur `aeb6e82` → candidat (ms) | p95 mur `e00dc12` (ms) | p95 CPU candidat (ms) | Pic RSS p95 candidat (Mio) |
| --- | --- | ---: | ---: | ---: | ---: |
| 32 ports · 1 | 3.12 | 3,47 → 3,70 | 3,48 | 3,70 | 25,59 |
| 32 ports · 4 | 3.12 | 25,21 → 26,26 | 25,80 | 9,78 | 26,92 |
| NSE dense · 1 | 3.12 | 24,81 → 14,60 | 14,31 | 14,60 | 27,41 |
| NSE dense · 4 | 3.12 | 165,98 → 63,13 | 64,45 | 21,50 | 33,68 |
| 32 ports · 1 | 3.14 | 3,47 → 3,31 | 3,24 | 3,32 | 29,01 |
| 32 ports · 4 | 3.14 | 29,61 → 28,64 | 27,25 | 11,10 | 30,34 |
| NSE dense · 1 | 3.14 | 23,78 → 15,20 | 13,59 | 15,20 | 31,34 |
| NSE dense · 4 | 3.14 | 117,45 → 58,72 | 57,32 | 20,06 | 38,05 |

Les huit cas satisfont les portes relatives face à `e00dc12` et les
plafonds applicables. Le p95 de la lecture unitaire à 32 ports reste sous
4 ms. Les p95 de `aeb6e82` dans le tableau viennent de ce rejeu apparié.
Les données distinctes de .1.12 restent conservées.

Face au témoin historique `60dcd27`, le résumé unitaire à 32 ports
sous Python 3.12 dépasse ses repères relatifs p95. Le temps mur est de
3,70 ms pour un repère de 3,68 ms, et le CPU de 3,70 ms pour 3,54 ms.
Arbitrage proposé : conserver les seuils validés en .1.8.2 et le rôle
comparatif de `60dcd27`. La comparaison de décision `e00dc12` et
le plafond unitaire passent. Le rejeu est limité aux résumés concernés.
Les résultats privés, XML dense et adaptation de .1.12 restent
les références pour leur périmètre.
[Mesures brutes](../../benchmarks/recon_v2/nmap_public_summary_samples.json) ·
[Mesures de .1.12](../../benchmarks/recon_v2/nmap_integrated_samples.json)

## Consolidation et décision de retrait

L’essai préparatoire sous `c62f03b` utilisait les six oracles
déjà épinglés, avec l’adresse de fixture traduite vers le loopback
du processus synthétique. Pour chaque verdict, le gestionnaire persiste une sortie
brute et un reçu avec l’adaptateur canonique injecté. Les trois succès
donnent exactement les observations de l’oracle. Les trois refus
restent terminaux et sans observation, avec sortie brute et diagnostic.

Les six bases sont rouvertes par un processus Python indépendant
qui charge l’arbre de code de `fdbe0b7` vérifié fichier par fichier.
Pendant cette relecture, les appels au parseur historique et au
lancement d’un sous-processus déclenchent un échec. La mission, l’état
terminal, la révision du parseur ainsi que les empreintes du reçu, du
XML, de stderr et des métadonnées concordent. La relecture par
la version courante retrouve ensuite le snapshot et le reçu intacts.
Les voies directes `NmapRunner` et `AuthorizedNmapRunner.execute`
s’appuient sur les six verdicts et le témoin compatible déjà vérifiés
en .1.12. La voie isolée traduite du gestionnaire s’appuie sur les
témoins terminaux déjà validés. Ce complément étend la preuve de
réouverture logicielle sur des données synthétiques.
[Rejeu et réouverture](../../tests/test_nmap_contracts.py) ·
[Matrice des voies .1.12](NMAP_INTEGRATED_QUALIFICATION.md#migration-et-retour-arrière)

| Périmètre | Acquis | Réserve ou limite |
| --- | --- | --- |
| Qualification synthétique | Les trois voies de capture basculées rejouent les six verdicts indépendants. Les douze reçus de la version basculée, voies locale et isolée simulées, se rouvrent avec `4b2c4df` sans relance ni réinterprétation. | Les processus de capture sont synthétiques. |
| Qualification intégrée synthétique | Capture doublée → preuve → normalisation → stockage → Application Mapping → consultation → rapport. HTTP et Nmap gardent leurs propres preuves. Restauration et preuves identiques, droits et expurgation vérifiés. | La vérité terrain HTTP locale de .1.12 vérifie le service indépendamment de la capture. L’exécution Argos de .1.12 reste synthétique. |
| Qualification native | Quick réussi par l’opérateur. Parité intégrale avec la lecture canonique sur ce reçu et filiation d’isolation et d’autorisation vérifiées. | Le reçu a été écrit par la révision 1 du parseur. |
| Compatibilité des consommateurs | V1 conserve les observations historiques. Le reçu Quick de révision 1 se relit avec les mêmes empreintes. Cartographie V2, Results, CLI privé, Observability et Data Lifecycle gardent leur contrat. | Le reçu Quick de révision 3 doit être contrôlé après l’essai de l’opérateur. |
| Unicité et suppression | Les trois interfaces appellent `read_nmap` et projettent son document en `ScanObservation`. Le corps historique est sans appelant de capture. | Le corps historique est conservé comme témoin jusqu’à validation de Quick post-bascule. |

La bascule concerne `NmapRunner.execute`,
`AuthorizedNmapRunner.execute` et `ExecutionManager`. Le gestionnaire
passe l’IP logique et l’IP effective vérifiée au modèle canonique.
Le XML et les arguments gardent l’IP effective. La projection expose
l’IP logique. Les permissions, les paramètres du processus, les délais,
les plafonds de capture, les mécanismes d’isolation et les schémas de
persistance restent inchangés. La révision `3` est inscrite dans les
nouvelles métadonnées quand le parsing a lieu, y compris à l’échec.
Les reçus historiques conservent leur révision et leurs octets.

Le test de retour ouvre le code exact de `4b2c4df` dans un autre
processus Python et vérifie les reçus de la version basculée sur les six
oracles pour chaque voie du gestionnaire. Il bloque le lancement d’un
processus de capture et le parsing historique pendant la relecture.
Il vérifie l’état, l’erreur éventuelle, l’observation stockée et les
empreintes du reçu, du XML, de stderr et des métadonnées de capture.
Les deux runners directs exercent aussi le témoin compatible et les
six verdicts avec leurs réponses de sous-processus simulées.

**Porte restante avant clôture.** L’opérateur doit exécuter Quick sur
le commit de bascule selon le [protocole natif](#protocole-de-qualification-native-quick),
puis transmettre le SHA testé, le verdict et les références du reçu
de révision 3. La validation permettra de retirer le corps historique
et de déplacer les symboles partagés `NmapParseError` et
`numeric_xml_version`. Les oracles et les bancs comparatifs
continueront d’utiliser les révisions témoins épinglées.
Le contrôle final du paquet confirmera alors l’unicité du décodage
et de la normalisation XML.
[ADR 0009](../architecture/adr/0009-nmap-reader.md) ·
[Contrats de retrait](NMAP_QUALIFICATION_CONTRACTS.md#retrait-du-code-redondant)

Reports maintenus : exécution NSE sélectionnable, protocoles réseau
supplémentaires, privilèges raw, détection OS, traceroute et extensions
de périmètre. Les formats secondaires, la persistance des projections sans
besoin démontré et le Mission Profile Engine restent dans leurs décisions
prévues. M4.3d.2 — Gobuster est préparé dans la roadmap sous réserve de
validation de ce bilan et de la décision sur les portes restantes.

## Reproduction et vérification

```bash
scripts/argos doctor

mkdir -p /tmp/argos-nmap-old /tmp/argos-nmap-equivalent /tmp/argos-nmap-previous
git archive 60dcd27 argos | tar -xf - -C /tmp/argos-nmap-old
git archive e00dc12 argos | tar -xf - -C /tmp/argos-nmap-equivalent
git archive aeb6e82 argos | tar -xf - -C /tmp/argos-nmap-previous
taskset -c 4-7 python -B -m benchmarks.recon_v2.nmap_extended \
  --baseline /tmp/argos-nmap-old --equivalent /tmp/argos-nmap-equivalent \
  --previous /tmp/argos-nmap-previous --populated-archive \
  --case nse_heavy --case 32_ports --view summary --view concurrent_summary \
  --mode warm

env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  -u ARGOS_TEST_NMAP_LOOPBACK_TRUTH python -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
git diff --check
```


| Vérification | Résultat |
| --- | --- |
| Python 3.12.15 | 1 677 réussis, 125 ignorés. |
| Python 3.14.6 | 1 677 réussis, 125 ignorés. |
| Ruff, formatage, Pyright, `git diff --check` | Réussite. |
| Liens et ancres de la documentation | Réussite. |

Les modes hôte optionnels sont désactivés dans les suites régulières.
L’essai HTTP hôte configuré et son blocage sont détaillés plus haut.


### Résultats de la qualification précédant la bascule

| Vérification de finalisation | Résultat |
| --- | --- |
| Réouverture sous `fdbe0b7`, Python 3.12.15 et 3.14.6 | Six cas réussis par interpréteur. |
| Suite régulière Python 3.12.15 | 1 683 réussis, 125 ignorés. |
| Suite régulière Python 3.14.6 | 1 683 réussis, 125 ignorés. |
| Collecte du scénario Quick dans Codex | Un seul test sélectionné. L’essai préparatoire sous sandbox s’arrête avec `EPERM`. |
| Exécution native en WSL et revue du reçu | Quick réussi par l’opérateur, parité canonique et provenance vérifiées sur les pièces privées. |
| Ruff, formatage, Pyright, liens locaux, `git diff --check` | Réussite. |

Ce rejeu antérieur utilisait l’adaptateur injecté et l’arbre de
`fdbe0b7`. Les seuils de performance mesurés sur `fdbe0b7`
restent la référence validée.
La revue du reçu natif a rejoué les lecteurs depuis `c62f03b` et
l’arbre de `fdbe0b7`. Les suites régulières rejouées pour cette décision
passent chacune avec 1 683 réussis et 125 ignorés. Ruff, formatage,
Pyright, liens locaux et `git diff --check` passent.



### Vérifications de la bascule

```bash
precedent=$(mktemp -d)
git archive 4b2c4df argos | tar -xf - -C "$precedent"
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  -u ARGOS_TEST_NMAP_LOOPBACK_TRUTH \
  ARGOS_TEST_NMAP_PREVIOUS_CHECKOUT="$precedent" \
  python -m pytest -q -o faulthandler_timeout=30
```

Le rejeu en lecture seule du reçu natif de révision 1 conserve
l’observation, la consultation et les empreintes vérifiées. La méthode
de lecture désormais appelée par `ExecutionManager` produit sur ce XML
la même observation et les mêmes versions du producteur et du format. Quick
post-bascule reste à exécuter par l’opérateur.

| Vérification | Résultat |
| --- | --- |
| Réouverture sous `4b2c4df` | Douze reçus par interpréteur, six par voie du gestionnaire. |
| Suite Python 3.12.15 | 1 681 réussis, 125 ignorés au rejeu seul. |
| Suite Python 3.14.6 | 1 681 réussis, 125 ignorés. |
| Scénario Quick post-bascule | Collecte seule, un test sélectionné. Exécution réservée à l’opérateur. |
| Ruff, formatage, Pyright, liens locaux, `git diff --check` | Réussite. |

Le premier passage parallèle sous 3.12 a donné un échec du témoin
synthétique Web `test_resolver_kills_and_reaps_child[oversize]`.
Le processus a atteint son délai de 100 ms avant le refus de taille
attendu. Le rejeu ciblé puis la suite 3.12 seule ont réussi.
