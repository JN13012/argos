# Mission Profile Engine

**Inventaire pour la consolidation Recon V2.** Les profils livrés
servent de témoins. Le moteur transversal reste une option dont la
valeur doit être démontrée. La
[revue d’architecture V2](../research/synthesis/ARCHITECTURE_REVIEW_V2.md#dépendances-et-abstractions-à-justifier)
fixe le cadre proposé pour réexaminer l’abstraction. La
[roadmap](ROADMAP.md#incréments-vers-larchitecture-cible) porte l’ordre des travaux.

## Inventaire statique des profils et contrats voisins

| Domaine | Contrat existant | Rôle dans l’étude |
| --- | --- | --- |
| Inventaire réseau | `quick`, `standard`, `deep` bornent respectivement les hôtes à 1/4/8, les ports par hôte à 32/128/256, les jobs à 1/16/64 et la fenêtre à 75/300/900 s. Les ports explicites restent répartis en jobs de 32 au plus. [Plan réseau](../../argos/backend/attack/pentest/planner.py) | Profils opératoires de phase, distincts du mandat IP. |
| Plan Nmap | Le plan distingue la phase, les ports explicites et l’option d’identification de service. Le planificateur historique possède des phases nommées pour les ports usuels et l’identification de service. [Plan Nmap](../../argos/backend/attack/pentest/planner.py) · [Contrôles existants](NMAP_CAPABILITY_REVIEW.md#contrat-observé) | Variante typée propre à un outil, dont l’action et l’autorisation restent vérifiées. |
| Énumération Web | Les profils de corpus homonymes fixent 32/128/256 entrées par outil, 150/1 000/5 000 requêtes et 900/1 800/7 200 s. Le pipeline accepte aussi son mode historique. Le plan contextuel réutilise le catalogue et possède ses propres stratégie et demande de budget. [Corpus](../../argos/backend/attack/recon/wordlists.py) · [Plan contextuel](../../argos/backend/attack/recon/context_plan.py) | Distinguer sélection de ressources, choix de stratégie et plafonds. Le même libellé porte des unités et contrats différents selon la phase. |
| Missions Web/API et navigateur | Les limites HTTP, de navigation et de redirection sont typées dans les versions de configuration. Les profils de destination `external` et `evaluation_private` structurent une décision de périmètre, avec réseaux explicites pour l’évaluation privée. [Configuration Web](WEB_CONFIG.md) · [Destinations](../../argos/backend/attack/web/destinations.py) · [Navigateur](../../argos/backend/attack/web/browser_config.py) · [Redirections](../../argos/backend/attack/web/browser_redirects.py) | Paramétrage de travail et autorisation restent des objets et voies de validation distincts. |
| Adaptateurs et workers | Le registre porte l’identité du binaire et des ressources. Les profils d’exécution enregistrent la politique applicable, la configuration et les empreintes. Le worker borne ses ressources. [Registre](../../argos/backend/core/tool_registry.py) · [Worker réseau](../../argos/backend/core/network_worker.py) · [Limites worker](../../argos/backend/core/isolated_worker.py) · [Énumération](../../argos/backend/attack/recon/tools.py) | Attestations et plafonds techniques appartenant aux adaptateurs et au runtime. |
| Consultation et Knowledge | La consultation borne fenêtre, réserve, octets et unités. Les profils d’embeddings fixent identité de modèle, dimensions et prétraitement. [Budget de contexte](../../argos/backend/consultation/context.py) · [Profils d’embeddings](../../argos/backend/knowledge/embeddings.py) | Exemples de ressources et unités propres au domaine. Un changement de modèle ne modifie pas les droits de traitement ou d’envoi. |
| OSINT | Le parcours SIRENE possède son connecteur et son stockage, et n’expose pas les profils Recon. [Découverte](../../argos/backend/intel/osint/discovery.py) · [Contrat OSINT](OSINT.md) | Témoin pour vérifier qu’un domaine sans profils Recon peut rester compatible. |

## Principes provisoires

- **Héritage Mission → Phase → Outil.** La mission pose les préférences et
  l’enveloppe de travail. La phase spécialise ce qui lui est applicable.
  L’outil précise les paramètres de son contrat. Chaque niveau offre une
  personnalisation explicite. Une valeur omise hérite, et une valeur
  explicitement désactivée conserve son sens quand le schéma le permet.
  Une personnalisation incompatible reçoit un motif lisible.
- **Quatre axes indépendants.** La profondeur décrit la couverture visée.
  La vitesse décrit la cadence et la concurrence. Les ressources décrivent
  les corpus, fournisseurs et moyens de calcul admissibles. Les budgets
  décrivent les plafonds consommables et leur unité, par exemple durée,
  octets ou requêtes. Modifier un axe ne change aucun autre axe implicitement.
- **Garanties constantes.** Le mandat signé et les politiques du runtime
  déterminent toujours le périmètre, les effets permis et les plafonds
  applicables. L’isolation, l’arrêt, la révocation, la confidentialité et
  l’intégrité des preuves restent obligatoires pour tout profil. Lorsqu’une
  limite s’applique à plusieurs niveaux, toute valeur effective doit
  respecter la limite du parent et du runtime. La personnalisation peut
  ajuster des préférences à l’intérieur de cette enveloppe. Les capacités
  restent typées et les données de cible ne configurent aucun niveau.
- **Résolution explicable.** Pour chaque valeur, conserver sa valeur
  demandée et sa valeur effective, son niveau d’origine, son unité et
  le motif d’un refus ou d’une borne appliquée. Évaluer une représentation
  versionnée de la configuration effective, liée à la révision du plan
  et aux preuves, et reproductible à partir d’une archive. Un changement
  de profil en cours de mission doit être explicite, attribué, motivé
  et journalisé avec les valeurs demandées et effectives. La révision
  préserve les décisions, reçus, observations et compteurs antérieurs.
  Réutiliser une observation encore valide par référence au reçu
  d’origine, après contrôle de mission, droits, cible, portée et
  fraîcheur. Le runtime revalide les demandes selon les contrôles
  existants. [Exigence proposée en M4.3d.1.6](../architecture/adr/0009-nmap-reader.md#exigence-future-de-changement-de-profil-en-cours-de-mission)
- **Compatibilité interdomaines.** Partager les concepts de résolution,
  provenance et validation. Laisser chaque domaine choisir ses paramètres,
  unités, préconditions et valeurs supportées. Une option étrangère au
  domaine est traitée explicitement. Les premiers témoins peuvent couvrir
  Web/API, réseau et consultation/Knowledge, puis éprouver la compatibilité
  avec OSINT, cloud, infrastructure/AD et DEFEND/GRC selon le
  [périmètre produit](SCOPE.md).

## Dépendances et porte de sortie de l’étude

1. **Contrats des outils qualifiés.** Inventorier paramètres, plafonds,
   unités, identités et absences de données réellement vérifiés par
   adaptateur. La [revue Nmap](NMAP_CAPABILITY_REVIEW.md) fournit le
   premier cas. Distinguer la configuration souhaitée de la couverture
   effectivement observée.
2. **Autorisation, planification et runtime.** Reprendre les
   [approbations](../../argos/backend/core/approvals.py), la
   [politique Core](../../argos/backend/core/policy.py), la
   [politique HTTP](WEB_HTTP_POLICY.md) et les contrôles par transport.
   Étudier les responsabilités de résolution et de comptage avant de
   choisir une représentation. Un plafond commun ne remplace pas les
   compteurs d’admission et d’exécution des domaines.
3. **Observability et Data Lifecycle.** S’appuyer sur les
   [contrats existants](../architecture/OBSERVABILITY_LIFECYCLE.md) et le
   [stockage propriétaire](../architecture/adr/0008-observability-lifecycle.md).
   Comparer les options de provenance et de reprise en lecture sans
   altérer les reçus historiques ni introduire un second magasin d’autorité.
4. **Décision conditionnée à un besoin.** Si l’inventaire et les essais
   révèlent une règle commune mal résolue, présenter les cas de conflit,
   les correspondances de profils et les résultats hors ligne de parité.
   Préserver les bornes, les droits et les références historiques.
   Une décision ultérieure fixe le périmètre d’un éventuel pilote.

L’inventaire et les règles provisoires ne constituent pas une
implémentation. La [roadmap](ROADMAP.md#incréments-vers-larchitecture-cible)
porte l’ordre de réalisation.
