# M4.3d.1.11 — Nmap dans Application Mapping

**Qualification fonctionnelle validée sur fixtures et reçus synthétiques.**
M4.3d.1.10 est validé sur son périmètre de lecture. La CI du commit
`ede33ab6ca862a796fe05643a091a87bab8cc82a` passe les jobs Python 3.12,
Python 3.14 et frontend/navigateur.
[CI du commit de départ](https://github.com/JN13012/argos/actions/runs/46873103015) ·
[Oracles de qualification .1.7](NMAP_QUALIFICATION_CONTRACTS.md) ·
[Contrat Application Mapping](APPLICATION_MAPPING.md)

## Contrat de la carte

Les nouvelles cartes portent la version `application-map-v2`. Elles
réutilisent les nœuds, relations, assertions et références du graphe
existant dans ReconStore. La version `application-map-v1` conserve sa
projection historique pour la relecture. Ses données et empreintes
ne sont pas réécrites. Pour chaque version, le rapport vérifie ses
sources et recalcule la projection selon la version enregistrée.

| Donnée du lecteur canonique | Restitution V2 |
| --- | --- |
| État explicite connu | Assertion `port_state` observée avec sélecteurs d’hôte et de port. L’exposition Nmap exige un état explicite `open` et l’absence d’états Nmap distincts connus sur ce même endpoint. |
| Attribution d’un agrégat | Assertion inférée liée à l’agrégat, à sa règle et à l’empreinte du plan. Elle n’établit aucune exposition. |
| État non déclaré, inconnu, non pris en charge ou non résolu | Assertion de valeur nulle, état `unknown` et motif associé. Une absence de port observé ne prouve ni fermeture ni absence de service. |
| États Nmap connus distincts pour le même endpoint | Les assertions restent distinctes par reçu. Le nœud est `contradictory` pour `port_state`. Aucune relation Nmap d’exposition ou de correspondance HTTP n’est créée pour cet endpoint. |
| Capture interrompue, saturée, XML incomplet/rejeté ou hôte absent | Limitation explicite et référence au reçu disponible. Aucun service ou endpoint reconstruit à partir de cette seule capture. |
| Nom de service sur un port explicite ouvert | Nom rapporté. La méthode `probed` donne un nom observé et les autres méthodes un nom inféré. La vue ne déduit ni produit confirmé, ni vulnérabilité, ni autorisation de ce nom. |

Les preuves HTTP conservent leurs ressources, opérations, statuts et
relations propres. Une correspondance `network_endpoint` est une
inférence renseignée par les deux reçus. Elle exige une preuve HTTP
terminée avec profil épinglé à la même adresse logique et au même
port qu’une exposition TCP Nmap éligible. Un HTTP terminé et un état
Nmap fermé, filtré ou inconnu peuvent coexister, car ils attestent
des faits différents à leurs instants de mesure. Le lien IP/port
ne fusionne ni les origines HTTP ni les missions.

## Filiation et réutilisation

Le snapshot du run réseau et les jobs associés sont lus dans une
transaction SQLite en lecture seule. La vérification contrôle la
mission, la cible, les ports, le reçu lorsqu’il est référencé par le
snapshot et l’observation historique. Les sources HTTP et réseau
sont sélectionnées par les identifiants explicites de la commande
de cartographie. Chaque reçu conserve sa propre mission et son
empreinte, même lorsque la commande combine volontairement une
mission Web et un run réseau distinct.

La cartographie et la consultation privée utilisent le même contrôle
de cible logique et effective du profil d’isolation. La cartographie
V2 décode une fois chaque reçu terminal éligible et projette les
assertions utiles en mémoire. Les références communes au graphe et
à la corrélation technologique sont réutilisées. Les octets XML et
le modèle canonique complet ne sont pas copiés dans la carte.
Les annotations XML/NSE et les noms nouveaux de service ne servent
pas de nouveaux signaux d’exécution. La corrélation technologique
réutilise les signaux historiques seulement si l’endpoint est aussi
éligible dans le modèle canonique. Les signaux HTTP indépendants
restent disponibles. Aucun nouveau cache ni stockage de graphes
n’est introduit.
[Source réseau vérifiée](../../argos/backend/attack/recon/network.py) ·
[Projection Nmap V2](../../argos/backend/attack/recon/application_network.py) ·
[Versions du rapport](../../argos/backend/attack/recon/application_mapping.py)

## Qualification hors ligne

Les six cas de l’oracle .1.7 conservent leurs attentes `base_*` pour la
relecture d’une carte V1 sauvegardée et `expected_*` pour la carte V2.
Les relations comptées par ces oracles sont les relations portant une
source Nmap. Les assertions indépendantes vérifient la conservation
des réponses HTTP pour les cas fermé, filtré et inconnu.

| Contrôle | Attendu vérifié |
| --- | --- |
| Oracle .1.7 | Six cas sur six. Port ouvert apparié, fermé, filtré, inconnu, interruption après un hôte fermé et adresse HTTP différente. |
| États et limites | Agrégat inféré, port non résolu, états incompatibles, XML interrompu et stdout saturé. Les cas inéligibles ne créent pas d’exposition. |
| Cloisonnement et intégrité | Reçu d’une autre mission, révision du run avec empreinte différente et altération des octets XML refusés. Les sources HTTP et Nmap gardent leurs propres empreintes. |
| Compatibilité | Relecture V1 identique, sans décodage XML. Vérification du recalcul V2 et contrôle d’un seul décodage par reçu, y compris si le run le référence plusieurs fois. |

[Fixtures et oracles](../../tests/fixtures/nmap_qualification/contracts/consumers.json) ·
[Tests de cartographie](../../tests/test_application_mapping.py)

## Protocole transmis à la qualification intégrée .1.12

Les essais et les limites sont consignés dans le [bilan .1.12](NMAP_INTEGRATED_QUALIFICATION.md).

- **Parcours bénins de bout en bout.** Utiliser les services locaux de
  qualification autorisés et des réponses HTTP déterministes, avec une
  vérité terrain indépendante de leurs reçus. Comparer les sources
  mission/archive, la cartographie V2 et les références lors d’une
  restauration. Vérifier la préservation des HTTP terminés lorsque
  le réseau est indisponible ou que les données ne concordent pas.
  Les interruptions, altérations, saturations et conflits sont
  reproductibles sur fixtures sans exécution réseau.
- **Concurrence.** Rejouer le banc apparié existant et mesurer quatre
  consultations concurrentes selon le contrat .1.7, avec vues privée
  et expurgée et plusieurs relectures du même reçu. Distinguer
  vérification de la preuve, lecture et projection. Relever latence
  médiane/p95, CPU, RSS, empreintes et écritures inattendues. Conserver
  les seuils .1.8.2 de 4 ms et 175 ms en consultation, de 100 ms pour
  le p95 latence/CPU de l’adaptation dense et les seuils relatifs du
  protocole. Les chiffres de lecture hors ligne ne se substituent
  pas à la mesure de contention intégrée.
- **Migration.** Rejouer les six verdicts canoniques, les reçus
  historiques et les projections V1/V2 dans les deux versions de
  Python. Comparer hors ligne les voies de capture historiques
  avec la projection de compatibilité canonique sur processus
  synthétiques. Vérifier révision, plan logique/effectif, états
  terminaux et retour vers la version précédente avant un retrait
  approuvé du parseur historique. Tout écart de fidélité ou de
  contrôle bloque la migration.

Ce lot ne qualifie ni concurrence intégrée, ni migration, ni
parcours hôte actif. Les bancs et résultats de lecture .1.8.2
restent épinglés.
[ADR 0009](../architecture/adr/0009-nmap-reader.md) ·
[Seuils et protocole](NMAP_UNIFIED_READER_READINESS.md)

## Reproduction et vérifications

```bash
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30 \
  tests/test_application_mapping.py tests/test_network_recon.py \
  tests/test_nmap_archive_consultation.py tests/test_fingerprinting.py \
  tests/test_nmap_contracts.py
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
git diff --check
```

Le rejeu ciblé passe **71 tests** sur les deux versions. Les modes hôte
optionnels sont désactivés.

| Vérification | Résultat |
| --- | --- |
| Suite complète Python 3.12.15 | 1 647 réussis, 122 ignorés. |
| Suite complète Python 3.14.6 | 1 647 réussis, 122 ignorés. |
| Ruff, formatage, Pyright et `git diff --check` | Réussite. |
| Liens et ancres locaux | Réussite. |
