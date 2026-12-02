# M4.3d.1.2 — Nmap Capability Review

**Revue statique du 30 novembre 2026, sur `d1ba2cc`, validée sur le plan
documentaire le 1er décembre 2026.** Cette note prépare
la couverture des formats et données. La [qualification M4.3d.1.1](NMAP_ADAPTER_QUALIFICATION.md#m43d11--qualification-des-corrections)
reste la référence pour les captures et reçus déjà exercés. Les options
de conception ci-dessous sont provisoires.

## Contrat observé

- La voie Recon supervisée reçoit un plan borné et un mandat signé. Chaque
  job vise une IP littérale et au plus 32 ports TCP. Le parseur lit un XML
  UTF-8 d’au plus 2 000 000 octets, exige un marqueur de succès explicite
  et vérifie l’unicité de l’hôte et le rattachement au plan. Le brut
  partiel peut être conservé avec un état terminal distinct. Voir le
  [plan](../../argos/backend/attack/pentest/planner.py), la
  [préparation autorisée](../../argos/backend/attack/pentest/authorized_execution.py)
  et le [parseur](https://github.com/JN13012/argos/blob/65e9895/argos/backend/attack/pentest/nmap_parser.py).
- La projection normalisée conserve cible, état et raison de l’hôte,
  port, état, raison et quelques attributs de service, dont la méthode
  et la confiance. Elle peut attribuer une classe agrégée unique aux
  ports restants lorsque le compte correspond exactement. Elle ne
  conserve pas l’origine explicite ou agrégée de chaque état. Le
  [modèle](../../argos/backend/attack/pentest/models.py) et le
  [reçu](../../argos/backend/attack/pentest/evidence_store.py) portent
  des informations distinctes. Les versions déclarées, le format XML
  et le temps de supervision ont leurs propres sources.
- Les [projections Pentest](../../argos/backend/attack/pentest/observability.py)
  et [Recon](../../argos/backend/attack/recon/observability.py) relisent
  les reçus propriétaires et respectent les frontières de mission.
  Le [cycle de vie](../architecture/OBSERVABILITY_LIFECYCLE.md) conserve
  la preuve et sa filiation. Les lecteurs historiques utilisent les
  observations déjà persistées.

## Formats et priorité de traitement

| Famille | Rôle proposé | Critère |
| --- | --- | --- |
| XML natif complet, capture ou archive autorisée | Format canonique pour les données structurées. Distinguer capture locale, archive vérifiée et document externe au reçu Argos. | Version du format et du parseur identifiées si disponibles, cohérence des hôtes et du plan, absence de résolution externe. Un document externe garde sa provenance et ne crée pas de reçu d’exécution Argos. |
| XML partiel, interrompu ou malformé | Conserver le brut dans les limites existantes. Étudier une lecture de diagnostic, y compris si un élément hôte a été entièrement décodé avant la coupure. | L’état du travail, la complétude du document et la couverture demeurent explicites. Un diagnostic ne devient ni observation normalisée confirmée ni preuve d’un effet. |
| Normal, interactif, grepable, sortie stylisée | Formats de consultation. Le grepable historique est déprécié par Nmap. | Documenter les pertes de champs. Évaluer une lecture hors ligne limitée si un besoin d’interopérabilité est démontré. |
| HTML dérivé, lots multifichiers, JSON/CSV dérivés | Sorties de présentation ou d’échange. Plusieurs sorties d’une même capture décrivent une seule exécution. | L’export référence le reçu et la version de projection. Aucun chargement de feuille de style ou de ressource référencée. Un conteneur ou une conversion conserve la provenance des pièces. |

Le [manuel Nmap sur les sorties](https://nmap.org/book/man-output.html)
donne les formats natifs. Le [chapitre XML](https://nmap.org/book/output-formats-xml-output.html)
et la [DTD](https://nmap.org/book/nmap-dtd.html) servent de références pour
la matrice des champs. La DTD est une référence de conception. Les
lecteurs de mission n’ont pas à la charger depuis le document.

## Matrice des données

| Données | État au SHA examiné | Projection à étudier |
| --- | --- | --- |
| En-tête, `scaninfo`, `runstats`, progression | Succès XML contrôlé. Version numérique et mesures bornées du superviseur projetées quand enregistrées. Les compteurs et horaires rapportés par le producteur ne sont pas normalisés. | Séparer relevé du producteur, mesures propres à Argos et couverture prouvée. Signaler les désaccords sans recomposer un résultat absent. |
| Hôte, IPv4/IPv6, noms et alias, MAC et constructeur | IP vérifiée contre la cible. État et raison conservés. Noms et MAC absents du modèle d’observation. | Lier les noms à leur source et à leur type. MAC et alias restent des attributs d’inventaire soumis à la politique de diffusion. |
| Ports explicites, agrégats, raisons | TCP et états explicites. Exactitude d’attribution limitée à une classe agrégée de cardinalité exacte. | Préserver le protocole comme dimension de preuve pour les documents étudiés hors ligne. Distinguer port explicite, état déduit, agrégat sans attribution et port non résolu. |
| Service, produit, version, tunnel, méthode, confiance, CPE | Plusieurs attributs de service normalisés. CPE et autres enrichissements non projetés. | Conserver des valeurs multiples bornées et leur source. CPE, nom et confiance restent des indices d’identification. |
| OS et précision, latence, distance, topologie, sorties structurées de scripts | Hors du modèle normalisé. Des éléments peuvent exister dans une archive XML autorisée. | Étudier des champs typés en lecture seule et selon leur utilité démontrée. Garder les identifiants de script, les valeurs inconnues et les textes libres hors des décisions. Aucune hypothèse de support en exécution. |

## Enseignements d’ARTEX

L’instantané `becc47a58fa8859274a9fcd5cd9e599173f5445b` lit le XML
hôte par hôte, borne l’entrée et la quantité de résultats, sépare les
champs typés du détail textuel et expose des compteurs de rejet ou de
troncature. Le lecteur exploite aussi les noms, les correspondances OS et
les CPE. Ce sont des pistes concrètes pour séparer preuve native, données
normalisées et restitution concise. [Parseur ARTEX](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/scan_ingest.go) ·
[Frontière de lecture ARTEX](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/scan_ingest_tool.go)

ARTEX privilégie un inventaire de services ouverts et peut conserver les
hôtes entièrement lus avant une coupure. Argos a besoin d’états fermés,
filtrés et indéterminés pour justifier sa couverture. Il conserverait donc
la complétude de capture comme condition de promotion, même avec une
lecture incrémentale. La distinction ARTEX entre nom fourni et PTR est
utile pour la provenance. Toute mention de cible, de nom ou de service
dans un résultat reste une donnée sans autorité sur le mandat.
La comparaison porte sur les pratiques, sans reprise de code ni
dépendance au projet étudié. [Analyse des frontières ARTEX](../research/references/artex/ARCHITECTURE.md#frontières-de-confiance)

## Proposition pour une prochaine décision

1. Étendre d’abord le modèle de lecture du XML canonique pour la provenance
   des états agrégés, les noms et les CPE, sous version explicite. Comparer
   l’arbre borné actuel à une lecture incrémentale sur les mêmes fixtures
   avant de modifier le lecteur. Fixer des limites de taille, profondeur,
   cardinalité, texte et coût de projection.
2. Relier chaque fait à la capture, au reçu applicable et à son origine
   exacte dans le document. Séparer preuves natives, interprétations et
   exports. Conserver les anciens reçus et projections en lecture et
   qualifier toute nouvelle projection sans recalcul rétroactif.
3. Définir un corpus hors ligne avec oracle indépendant pour versions
   distinctes, champs absents, témoins IPv4/IPv6, noms non autorisants,
   agrégats ambigus, conflit de protocole ou d’hôte, XML tronqué avant et
   après un hôte complet, dépassements de limites et références externes.
   Vérifier intégrité, cloisonnement des vues et indisponibilité explicite.
   Reporter les lecteurs de formats secondaires à un besoin documenté.

La revue a comparé le code Argos, les [fixtures existantes](../../tests/fixtures/nmap_qualification),
la documentation Nmap et le code épinglé d’ARTEX. Le résultat est une
proposition de conception. Aucune nouvelle capacité, exécution, fixture
ou qualification hôte n’en découle.

La [conception M4.3d.1.3](NMAP_EXTENDED_DATA_MODEL.md) précise le schéma
cible, la compatibilité des reçus et le protocole hors ligne proposé.
