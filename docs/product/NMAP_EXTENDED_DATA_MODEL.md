# M4.3d.1.3 — Nmap Extended Data Model

**Conception validée sur le plan architectural.** La conception
part de `65e9895a767174e86e9f17b8bc6bd299ab0627cd`. Les jobs Python 3.12,
Python 3.14 et frontend/navigateur y sont verts.
[CI du commit de référence](https://github.com/JN13012/argos/actions/runs/46574509273)

Sources de travail.
[Revue des capacités validée](NMAP_CAPABILITY_REVIEW.md) ·
[Qualification hors ligne validée](NMAP_ADAPTER_QUALIFICATION.md#m43d11--qualification-des-corrections) ·
[DTD Nmap](https://nmap.org/book/nmap-dtd.html)

## Contrat de départ

Le [parseur](https://github.com/JN13012/argos/blob/dc69b3c/argos/backend/attack/pentest/nmap_parser.py) exige la
clôture explicite du XML et vérifie l’association cible et ports quand
le plan du job les fournit. La représentation normalisée actuelle
couvre un hôte et les ports TCP. Elle ne distingue plus la provenance
explicite ou agrégée d’un état une fois l’observation construite.
Le [store de preuves](../../argos/backend/attack/pentest/evidence_store.py)
lie les sorties et les observations historiques au reçu de base. Les
métadonnées de capture et le lien d’autorisation ont leurs propres
empreintes de liaison. Le [store des jobs](../../argos/backend/attack/pentest/job_store.py)
vérifie aussi l’état, le plan et le profil d’isolation applicables.

Le lot propose une lecture étendue des données disponibles. Le chemin
d’exécution, la portée du job existant, les budgets signés et le chantier
Mission Profile Engine restent en dehors de cette conception.

## Options architecturales

| Option | Avantage | Coût et limite | Proposition |
| --- | --- | --- | --- |
| A · Projection temporaire depuis les octets vérifiés | Aucun changement des stores. Permet de mesurer le coût et la parité sur les mêmes fixtures. | Coût de lecture répété. Le résultat dépend de la version du lecteur disponible et reste hors d’un manifeste tant qu’il est éphémère. | Premier prototype proposé, après validation, uniquement hors ligne. Versionner le lecteur dans le résultat et conserver les octets inchangés. |
| B · Projection dérivée versionnée liée au reçu | Relecture stable et rattachement à une génération. Une projection peut être conservée ou reconstruite depuis sa source. | Une persistance optionnelle introduit un coût en espace, vérification, reprise et rétention. | Cible proposée si les mesures justifient une persistance. Le store métier reste propriétaire. Une référence non résolue reste indisponible. |
| C · Remplacement du modèle historique dans le reçu | Un modèle unique pour les captures nouvelles et anciennes. | Le changement de représentation modifie les entrées de l’empreinte historique et impose une bascule coordonnée des lecteurs, des exports et de la reprise. | Écartée pour cette tranche. |

Le prototype A éprouverait le contrat cible de B sans écrire en base.
Comparer la lecture actuelle en arbre borné à la lecture
incrémentale par élément sur le même corpus. Une lecture incrémentale
réduit potentiellement le coût mémoire, mais ajoute un tampon de
validation et des risques de promotion prématurée. Elle devrait
attendre l’évaluation de la capture complète avant de publier des
observations. L’exemple ARTEX montre l’intérêt d’un diagnostic tiré
des éléments entièrement lus avant une coupure. Argos séparerait ces
diagnostics des observations normalisées.
[Enseignements ARTEX](NMAP_CAPABILITY_REVIEW.md#enseignements-dartex) ·
[ADR 0008](../architecture/adr/0008-observability-lifecycle.md)

## Contrat cible

Le premier modèle étendu serait identifié par `schema_id=nmap.scan_projection`
et `schema_version=1`. Cette version est indépendante du format XML,
de la révision du parseur, des règles de projection et des versions des
lecteurs historiques. Les versions et références sont issues du lecteur
ou du store propriétaire. Un champ trouvé dans l’en-tête XML porte
uniquement une valeur déclarée par la source. Une version majeure de
projection inconnue est détectée explicitement. Les octets et le reçu
restent consultables par les lecteurs autorisés.

| Objet | Forme proposée | Sémantique |
| --- | --- | --- |
| `source` | `kind` parmi capture vérifiée, document externe et fixture. Pour une capture, identité de mission, identifiant du job, empreintes existantes du reçu, du XML et du profil si disponible. Pour une fixture ou un document externe, identifiant et empreinte propres. | La portée d’une lecture vient du store et de l’autorisation. Un document externe peut alimenter une vue autonome de qualification hors ligne. Il ne crée ni job, ni reçu Argos, ni permission de mission. |
| `raw_evidence` | Références aux octets stdout et stderr effectivement conservés, taille persistée, empreinte, disponibilité, indication connue de préfixe ou de plafond. | Les octets restent dans le store propriétaire. Une capture partielle peut avoir une intégrité vérifiée. Le calcul porte sur les octets conservés, y compris si le document est incomplet. |
| `capture` | État du job, état du document, code de sortie disponible, version Nmap déclarée, format XML, métadonnées du producteur et du superviseur en groupes distincts. | Un code processus, un marqueur XML et la couverture sont des faits distincts. Les horaires, durées et compteurs ont une source, une unité et leur propre disponibilité. |
| `observations` | Section à disponibilité explicite. Si disponible, collection bornée de faits normalisés et rattachés à des sélecteurs XML. | La promotion d’une observation de mission exige un reçu vérifié, une clôture valide et une cohérence du document avec le job et son plan. Une liste vide disponible signifie que la lecture valide n’a trouvé aucun élément de cette catégorie. |
| `diagnostics` | Collection bornée de codes fermés, avec section et position sûre si connue, limite applicable et compte observé si connu. | Explique les incohérences, rejets et limites. Un sous-arbre lu avant une coupure reste diagnostique. Le texte brut et les identifiants étrangers demeurent dans les pièces protégées. |

Pour les valeurs facultatives et les collections, proposer deux variantes.
Une valeur disponible porte une valeur typée et une provenance. Une valeur
indisponible porte un motif sans valeur. Employer au minimum
`not_reported`, `historical_missing`, `unsupported`, `interrupted`,
`limit_exceeded`, `unresolved` et `redacted`. Un compteur disponible à
zéro reste distinct d’un compteur indisponible. Un état `unknown`
explicitement rapporté par le producteur reste distinct d’un champ d’état
absent. La projection publique mappe ces états vers les valeurs admises
par le [contrat Observability](../../argos/backend/core/observability/contracts.py),
ou omet explicitement l’extension non prise en charge.

Un sélecteur de provenance identifie une section prévue, un rang
d’élément dans le document exact et, le cas échéant, un champ reconnu.
Le sélecteur n’exécute aucune requête fournie par le XML. La projection
indique la nature du fait, par exemple `reported` ou `derived`, et
référence l’empreinte des octets sources. Pour une déduction, elle
attache aussi la règle versionnée et les références aux données du plan.
La vérification de ces références atteste la filiation, sans conférer
d’authenticité aux affirmations du producteur.

## Dictionnaire des données

| Section XML | Représentation | Règle de lecture |
| --- | --- | --- |
| `host`, `status`, `address` | Identifiant local à la capture, état, raison, adresses typées IPv4/IPv6/MAC et constructeur facultatif. Pour un reçu Argos, cible logique et adresse effective issues des sources vérifiées du job. | Valider famille et syntaxe. Garder les adresses rapportées distinctes des cibles autorisées. Le profil de job justifie une éventuelle translation loopback. |
| `hostnames`, nom déclaré par un service | Liste bornée de noms avec source, type `user`, `PTR`, service ou type non pris en charge. | Conserver les occurrences utiles et leur provenance. Un nom ne prouve ni équivalence d’identité ni admission au périmètre. Aucune résolution de nom par le lecteur. |
| `ports/port/state` | Clé hôte, protocole, numéro. États portuaires conservés séparément des motifs et de la méthode d’obtention. Prévoir un type distinct pour un numéro de protocole IP. | Valider protocole, domaine numérique, doublons et portée du plan. TCP, UDP, SCTP et IP sont séparés dans les fixtures de conception. Pour un job Argos, seuls les couples du plan existant peuvent alimenter la couverture. Les extensions inconnues ne sont pas converties en TCP. |
| `extraports`, `extrareasons` | Agrégats natifs avec classe, cardinalité, protocole ou sous-ensemble déclaré si disponible. État de port attribué avec provenance `explicit` ou `aggregate_inferred`, ou disponibilité `unresolved`. | Première règle conservative. Déduire uniquement si un agrégat admissible unique couvre exactement les ports encore non attribués dans un plan vérifié et sans conflit. Garder les raisons de groupe au niveau de l’agrégat. Les cas multiples ou ambigus restent groupés. |
| `service`, `cpe` | Occurrence de service liée au port, nom, produit, version, tunnel, méthode, confiance et liste bornée de CPE déclarés. | Conserver le type de détection. Identifier la syntaxe de CPE reconnue sans inventer des composants absents. Préserver les valeurs différentes et leurs sources. Une correspondance reste un indice d’identification. |
| `osmatch`, `osclass`, `trace`, `hop`, `distance` | Candidats OS multiples, score source et unité, classes et CPE propres à chaque candidat. Chemin rapporté avec distance ou sauts ordonnés et délai explicitement disponible. | Aucun classement transformé en certitude. Aucune interpolation des sauts ou délais manquants. Les noms et adresses de transit restent dans la projection protégée et ne deviennent jamais une cible. |
| En-tête, `scaninfo`, `runstats`, progression | Informations déclarées par le producteur avec unités et références séparées des valeurs propres à Argos. | Conserver incohérences et omissions comme diagnostics. Un XML sans succès explicite reste incomplet selon le contrat Argos, même quand un schéma documentaire permet l’absence de cet attribut. |

Les informations libres de script, empreintes de service complètes et
blocs interactifs restent en preuve brute pour le premier pilote. Les
familles d’éléments et les types ci-dessus sont tirés de la
[DTD Nmap](https://nmap.org/book/nmap-dtd.html). Leur présence dans ce
dictionnaire définit une capacité de représentation, sans préjuger de
leur disponibilité dans les captures Argos actuelles.

### Exemple de provenance

Sur la fixture `complete.xml`, le plan de lecture indépendant déclare
les ports TCP 22, 80 et 443 pour `192.0.2.15`. Le 443 ouvert est
`explicit`, lié au premier élément `port`. Les états fermés de 22 et 80
sont `aggregate_inferred`, liés au premier `extraports`, à son compte
de deux et au plan de la fixture. Avec deux agrégats ambigus, les ports
restants sont `unresolved`. Sur `truncated.xml`, la preuve brute et le
motif d’incomplétude peuvent être projetés. Le port 22, même visible
dans le préfixe, n’entre pas dans la collection d’observations.
[Fixtures](../../tests/fixtures/nmap_qualification)

Extrait indicatif de l’observation sur la fixture complète. Les rangs
de provenance commencent à zéro et sont relatifs à la section parente.

```json
{
  "schema_id": "nmap.scan_projection",
  "schema_version": 1,
  "observations": {
    "availability": "available",
    "value": [{
      "host_index": 0,
      "port": {"protocol": "tcp", "number": 22},
      "state": {
        "availability": "available",
        "value": "closed",
        "provenance": {
          "kind": "aggregate_inferred",
          "selector": {"section": "extraports", "index": 0},
          "rule": "single_exact_aggregate",
          "rule_version": 1
        }
      }
    }]
  }
}
```

Le document complet associerait le sélecteur au XML de `source`.
L’empreinte du plan de lecture et les références aux ports explicites
compléteraient les entrées de la règle. Une interruption avant la
clôture remplacerait toute la section des observations par
`{"availability":"unavailable","reason":"interrupted"}` et
conserverait ses diagnostics séparément.

## Intégrité, vues et cycle de vie

- **Historique.** Les observations existantes restent la lecture de
  référence du reçu historique. L’extension ne modifie ni lignes,
  ni empreintes, ni matérialisations d’archives existantes. Si les
  données nécessaires manquent, la nouvelle vue indique
  `historical_missing` ou `unresolved`. Une reconstruction explicite
  hors ligne produit une nouvelle identité de projection.
- **Liaison proposée pour B.** L’identité logique inclut la mission,
  le job et le reçu source, l’empreinte XML et les versions du
  schéma, du lecteur et des règles. La projection persistée porterait
  une empreinte distincte sur une sérialisation canonique versionnée
  du contenu et de ces références. Vérifier la source et la projection
  ensemble. Un résultat manquant redevient indisponible ou
  reconstructible. Une référence incohérente est signalée comme telle.
- **Observability et Recon.** Une projection est demandée via une
  référence typée sous la même portée archive et mission. Les
  événements exposeraient codes, compteurs réellement disponibles et
  références, sans corps bruts. Une mission Web et une mission IP
  distincte conservent leurs propres vues, même quand l’opérateur a
  accès aux deux. Les identifiants et empreintes d’une source hors
  portée restent non divulgués.
  [Journal](../../argos/backend/core/observability/journal.py) ·
  [Projection Recon](../../argos/backend/attack/recon/observability.py)
- **Data Lifecycle.** Une éventuelle projection persistée est un objet
  dérivé et sa dépendance au reçu est explicite. Un export sans cette
  dépendance déclare son caractère incomplet. L’inventaire et le retour
  arrière doivent fonctionner quand l’extension manque. La
  restauration de la projection ne rejoue aucune mission et n’effectue
  aucun accès réseau.
  [Cycle de vie](../architecture/OBSERVABILITY_LIFECYCLE.md)

## Limites de lecture proposées

Les seuils additionnels sont des valeurs initiales de laboratoire.
Leur adoption dépend des mesures comparatives et de la parité avec
le lecteur existant. Ils ne changent aucun plafond d’exécution.

| Garde | Plafond ou comportement proposé |
| --- | --- |
| Octets d’entrée | Garder le maximum actuel de 2 000 000 octets de XML et 65 536 octets de stderr conservé. Vérifier la longueur effective avant interprétation. L’entrée du pilote est du XML brut UTF-8 avec BOM facultatif. |
| Analyse XML | Profondeur 32, 32 attributs par élément, 50 000 éléments par capture. Autoriser uniquement le prologue compatible et la déclaration vide historique. Interdire entités, sous-ensembles DTD, accès aux ressources externes, XInclude et transformations de feuille de style. |
| Cardinalité | Pour un job de mission, IP unique et au plus 32 ports TCP selon le plan. Pour les fixtures de lecture structurelle, étudier au plus 16 hôtes et 1 024 enregistrements de ports au total. Par hôte, commencer à 32 noms, 16 candidats OS et 64 sauts. Par service ou candidat, commencer à 32 CPE. |
| Texte et sortie | Au plus 4 096 octets UTF-8 pour une valeur textuelle normalisée, 1 Mio pour la projection sérialisée et 64 diagnostics. Un champ ignoré ou rejeté compte dans le budget de lecture. En cas de dépassement, produire un diagnostic borné et refuser la publication d’une projection partielle comme complète. |
| Temps et mémoire | Mesurer temps monotone de lecture et RSS max du processus lecteur sur un hôte de référence. Fixer les seuils de qualification après comparaison des deux lecteurs. La restitution assigne explicitement indisponible aux coûts absents. |

## Protocole de qualification hors ligne proposé

1. **Figer les entrées.** Épingler les octets et empreintes des fixtures,
   des reçus synthétiques et de leurs plans. Préparer l’oracle séparément
   du parseur avec état, disponibilité, origine et références attendus
   par cas. Exécuter depuis un répertoire temporaire, hors des données
   de mission et sans résolution externe.
2. **Couvrir le modèle.** Réutiliser les 11 fixtures existantes. Ajouter
   des cas synthétiques pour candidats OS et CPE multiples, noms de
   sources différentes, adresses de transit, états absents et
   explicitement inconnus, protocoles distincts, agrégats incompatibles
   et comptes à zéro. Ajouter des cas aux bornes et au-delà, XML coupé
   avant et après un hôte complet, références externes et champs inconnus.
3. **Vérifier la filiation.** Comparer les vecteurs attendus et obtenus
   champ par champ. Challenger la cohérence avec le plan, une référence
   erronée, un brut altéré, des métadonnées manquantes et l’accès à une
   autre mission. Exiger zéro observation promue depuis un document
   incomplet et zéro référence divulguée hors portée.
4. **Vérifier l’historique et les vues.** Relire des copies synthétiques
   au format historique et étendu. Exiger les mêmes octets et empreintes
   historiques et la parité des vues existantes. Comparer les références
   émises dans Observability et Data Lifecycle. Pour B, ajouter
   restauration avec et sans dépendance, suppression de la projection
   dérivée, réouverture et répétition sans écriture de la source.
5. **Comparer les lecteurs.** Mesurer durée monotone, RSS et octets de
   projection sur les mêmes fixtures, avec environnement et répétitions
   publiés. Exiger la parité du noyau TCP existant et de l’oracle
   étendu, et des rejets stables quels que soient les ordres testés.
   Examiner ensuite les seuils et la nécessité de persister B.

La qualification du prototype A est consignée dans le
[bilan M4.3d.1.4](NMAP_EXTENDED_XML_QUALIFICATION.md). La
[consolidation M4.3d.1.5](NMAP_CONSOLIDATION.md) retient l’arbre pour
la consultation des archives et évalue la persistance.
