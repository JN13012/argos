# R&D.5 — Analyse des écarts architecturaux d’Argos

## Périmètre et méthode

Le socle Argos est `d7b993e1a954da4e1c18e3b044eb8dc5fbbcaf14` sur
`feat/m4-recon-coverage`. Les 17 domaines suivent l’ordre de R&D.4.
Les origines externes renvoient aux études documentaires validées et
à leurs sources épinglées. Les besoins cibles viennent du contrat produit,
de l’architecture et des lots Argos. Les critères ci-dessous sont des
portes proposées pour des travaux ultérieurs. Cette revue utilise la
lecture statique du code et des bilans existants.
[Comparaison R&D.4](COMPARISON.md) · [ARTEX](../references/artex/README.md) ·
[Strix](../references/strix/README.md) · [Hermes](../references/hermes/README.md) ·
[Scope](../../product/SCOPE.md) · [Architecture](../../architecture/ARCHITECTURE.md) ·
[Roadmap](../../product/ROADMAP.md)

Les identifiants `GAP-NNN` restent stables si le lot ou la priorité évolue.
Les risques `R-NN` peuvent concerner plusieurs écarts. **P0** concerne la
continuité, la sécurité et les fondations D–F. **P1** concerne les portes
de la première offre et les améliorations conditionnelles qui les
soutiennent. **P2** désigne un report explicite. Les coûts sont relatifs
et estimés pour Argos. **Faible** correspond à une évolution locale ou
documentaire, **moyen** à plusieurs lecteurs, stores ou campagnes ciblées,
**élevé** à une migration, une validation multi-environnements ou un
changement de frontière de confiance. Les lots sont des rattachements
proposés. Le runtime déterministe et les acquis qualifiés restent le
témoin. La première offre Web/API depuis le CLI précède les extensions
SOC, Forensic et Incident Response.

## Matrice des écarts

| Domaine | Écart stable | Besoin non couvert | Priorité et lot proposé | Coût |
| --- | --- | --- | --- | --- |
| 1. Harness et multi-agents | [GAP-001](#gap-001) | Continuité et attribution des états d’un parcours de mission | P1 · W7/W8 | Élevé |
| 2. Policy Engine | [GAP-002](#gap-002) | Garantie de mandat et révocation par chemin d’effet | P0 · W0/P1.5, W8 | Moyen à élevé |
| 3. Interfaces outils et isolation | [GAP-003](#gap-003) | Enveloppe qualifiée et diagnostic par adaptateur et hôte | P0 · W0/P1.5, F | Élevé |
| 4. State Engine | [GAP-004](#gap-004) | Autorité et compatibilité des writers | P0 · D puis E/F | Moyen à élevé |
| 5. Evidence Engine | [GAP-005](#gap-005) | Portée, provenance, intégrité et résolution après restauration | P0 · D/E, W6 | Moyen |
| 6. Context Engine | [GAP-006](#gap-006) | Mesurer pertes et biais à chaque étape du contexte | P1 · M3.5.10, W8 | Moyen |
| 7. Knowledge Engine | [GAP-007](#gap-007) | Préserver les versions citées et démontrer le bénéfice de récupération | P0 pour les références, P1 pour l’utilité · D/E, M3.5 | Moyen |
| 8. Memory Engine | [GAP-008](#gap-008) | Valeur marginale et portée de l’oubli sur les copies | P1 · M3.4, D/E | Moyen |
| 9. Skill Engine | [GAP-009](#gap-009) | Seuil de réouverture et provenance des méthodes réutilisées | P2 · P3 | Moyen |
| 10. Learning Engine | [GAP-010](#gap-010) | Évaluer un acquis et permettre sa rétractation | P2 · P4 | Élevé |
| 11. Fournisseurs LLM | [GAP-011](#gap-011) | Comparabilité des tentatives et conditions d’évaluation d’un fournisseur | P1 · M3.2/M3.5, F | Moyen |
| 12. Observabilité | [GAP-012](#gap-012), [GAP-018](#gap-018) | Complétude et confidentialité des projections, enveloppe de charge | P0 · D pour l’inventaire, F pour la qualification | Moyen à élevé |
| 13. Gestion du cycle de vie | [GAP-013](#gap-013), [GAP-019](#gap-019) | Inventaire protégé, paquet portable et restauration démontrée | P0 · D, E puis F | Élevé |
| 14. Rapports | [GAP-014](#gap-014) | Maintenir la sémantique W6 et la parité après changement de stockage | P0 · W6, E/F | Moyen |
| 15. API, CLI et frontend | [GAP-015](#gap-015) | Parité des états publics et séparation lecture/administration | P1 · W6/W9 | Moyen |
| 16. Configuration, installation et maintenance | [GAP-016](#gap-016) | Reproductibilité et diagnostic des préconditions locales | P1 · D pour l’inventaire, W0/F pour les essais | Moyen |
| 17. Tests et méthodologie de qualification | [GAP-017](#gap-017) | Matrice de non-régression et évaluation indépendante | P0 pour D–F, P1 pour l’offre · W1.2/W8 | Élevé |

## Fiches par écart

### GAP-001

**Harness et multi-agents.** Le pipeline Recon et l’orchestrateur P1
enchaînent des opérations définies dans le code. La revue V2 émet une
restitution consultative et son lecteur peut la vérifier hors inférence.
La cible W7 reste un parcours de mission jusqu’à une restitution
attribuable. Il manque une qualification traversant ses phases et
leurs états de fin. L’ajout d’un harness tiers élargirait la frontière de
confiance et le volume d’états à maintenir. [R-06](#registre-des-risques)

- **Proposition.** Préserver le parcours déterministe et ses transitions
  propriétaires. Comparer la lisibilité des états sur des scénarios
  inertes avant toute décision d’interface. Alternatives à évaluer en
  cas de besoin mesuré, contrat local ou adaptateur d’un SDK sur fixtures.
- **P1 · W7/W8 · élevé** · Dépend de GAP-002, GAP-003, GAP-004 et
  GAP-017. **Acceptation** sur les fixtures d’état, chaque résultat
  terminal possède une cause et un propriétaire. Annulation, interruption
  et restitution partielle conservent leurs états sur deux relectures,
  avec zéro rejeu implicite. La couverture de l’offre relève séparément de W8.
- **Origine.** [Comparaison des harness](COMPARISON.md#1-harness-et-multi-agents) ·
  [Pipeline](../../../argos/backend/attack/recon/pipeline.py) ·
  [Orchestrateur](../../../argos/backend/attack/pentest/adaptive_orchestrator.py) ·
  [Revue V2](../../../argos/backend/attack/review/workflow_v2.py) ·
  [Cible agentique](../../architecture/AGENTIC_CORE.md)

### GAP-002

**Policy Engine.** Core, Web et le filtrage réseau appliquent des
contrôles de code sur leurs chemins respectifs. La cible exige le même
niveau d’autorité du mandat jusqu’à l’effet sur chaque chemin annoncé.
Le dossier d’essais reste distribué entre lots et variantes. Un chemin
non couvert peut être interprété à tort comme qualifié. [R-06](#registre-des-risques)

- **Proposition.** Cartographier les contrôles et leurs preuves par
  capacité. Garder les décisions déterministes sous autorité Argos.
  Comparer les diagnostics des politiques existantes à une normalisation
  locale des motifs. Une politique centralisée dépendrait d’un écart
  mesuré impossible à résoudre dans les points de contrôle existants.
- **P0 · W0/P1.5, W8 · moyen à élevé** · Dépend de GAP-003 et du
  protocole GAP-017. **Acceptation** 100 % des chemins annoncés avec
  contrôle et preuve référencés. Zéro sortie hors mandat ou intermission
  sur les cas négatifs. Pour chaque chemin, borne d’arrêt annoncée,
  instrumentée et respectée sur la série de révocation.
- **Origine.** [Comparaison](COMPARISON.md#2-policy-engine) ·
  [Core](../../../argos/backend/core/policy.py) ·
  [Web](../../../argos/backend/attack/web/policy.py) ·
  [Réseau](../../../argos/backend/core/network_policy.py) ·
  [Contrat W2.1](../../product/WEB_HTTP_POLICY.md)

### GAP-003

La [revue V2](ARCHITECTURE_REVIEW_V2.md#inventaire-de-la-redondance) documente
les responsabilités déjà partagées et les rapprochements de preuves à mutualiser.

**Interfaces outils et isolation.** Le registre vérifie des identités
d’outils. Les workers réseau et le navigateur ont leurs propres
frontières. La cible demande une aptitude documentée par combinaison
adaptateur/hôte avec raison explicite d’indisponibilité. Les essais
hôte historiques couvrent des variantes précises. [R-05](#registre-des-risques) · [R-06](#registre-des-risques)

- **Proposition.** Conserver les chemins typés et qualifier leurs
  préconditions. Un autodiagnostic local est une alternative à la
  simple documentation d’installation si l’aptitude reste ambiguë.
  L’ajout d’un backend se compare sous la même politique, à périmètre
  et résultats identiques.
- **P0 · W0/P1.5, F · élevé** · Dépend de GAP-016 et GAP-017.
  **Acceptation** matrice par adaptateur, version, OS et profil réseau,
  avec état essayé, indisponible ou hors couverture. Chaque combinaison
  annoncée passe ses contrôles hôte. Une précondition obligatoire
  absente produit un motif stable et zéro exécution de repli.
- **Origine.** [Comparaison](COMPARISON.md#3-interfaces-outils-et-isolation) ·
  [Registre](../../../argos/backend/core/tool_registry.py) ·
  [Worker réseau](../../../argos/backend/core/network_worker.py) ·
  [Navigateur](../../../argos/backend/core/browser_sandbox.py) ·
  [Isolation hôte](../../product/WORKER_ISOLATION.md)

### GAP-004

**State Engine.** C.2 conserve les nouveaux refus HTTP, les
transactions propriétaires terminent les requêtes, et Recon lie
snapshot, révision et tête. V2 lie restitution et journal. Ces
mécanismes ont des frontières différentes. Le contrat d’inventaire
doit rendre explicites autorité, génération et compatibilités de
lecture et d’écriture. L’examen de C.2 et du code pré-C.2 confirme
le risque de perte HTTP et d’historique Recon incohérent.
[R-01](#registre-des-risques)

- **Proposition.** D inventorie l’autorité attestée et protège les
  états ambigus. E/F compare séparation des copies en lecture seule et
  barrière effective à l’ouverture en écriture. Garder le stockage
  fédéré comme témoin. Une base par mission reste une hypothèse de
  pilote. Un marqueur déclaratif seul laisse l’ancien binaire écrire.
- **P0 · D puis E/F · moyen à élevé** · Dépend des racines GAP-016 et
  du protocole GAP-017. Avant une bascule, dépend aussi de GAP-019.
  **Acceptation** quatre cas de régression détaillés en [Q1](#q1-autorité-et-compatibilité-des-writers),
  zéro mutation en D, tous les cas ambigus signalés, zéro ouverture
  incompatible en écriture sur le chemin de retour qualifié.
- **Origine.** [Retour pré-C.2 étudié](../references/artex/OBSERVABILITY_LIFECYCLE.md#retour-aux-writers-pré-c2) ·
  [Writer HTTP](../../../argos/backend/attack/web/store.py) ·
  [Projection HTTP](../../../argos/backend/attack/web/observability.py) ·
  [Store Recon](../../../argos/backend/attack/recon/store.py) ·
  [Projection Recon](../../../argos/backend/attack/recon/observability.py) ·
  [Journal de revue](../../../argos/backend/attack/review/journal.py)

### GAP-005

**Evidence Engine.** Pentest vérifie payload et reçu. Web calcule des
empreintes canoniques et W6 valide ses exports contre un état source.
Le contrat de portabilité doit expliciter mission, occurrence,
vérificateur, version et état de résolution. Une empreinte vérifiée
porte sur l’objet attendu. Elle ne suffit pas à attester l’origine,
l’intégralité d’un historique ou l’effet observé. [R-02](#registre-des-risques)

- **Proposition.** Conserver les vérificateurs propriétaires et
  déclarer la référence et son état. Comparer référence résolue,
  matériau probant conservé et export dérivé selon la fermeture
  requise. Un ancrage hors base reste conditionné au modèle de menace
  et à sa garde. Déduplication globale reportée.
- **P0 · D/E, W6 · moyen** · Dépend de GAP-004 et alimente GAP-019
  et GAP-014. **Acceptation** 100 % des références annoncées vérifiées
  revalidées. Mutation, inversion de tentative, collision d’identité
  et association intermission échouent sur toutes les fixtures
  correspondantes. Perte du producteur signalée comme indisponibilité.
- **Origine.** [ARTEX et intégrité](../references/artex/OBSERVABILITY_LIFECYCLE.md#persistance-et-intégrité-des-preuves) ·
  [Strix et dépendance externe](../references/strix/OBSERVABILITY_LIFECYCLE.md#persistance-et-intégrité-des-preuves) ·
  [Pentest](../../../argos/backend/attack/pentest/evidence_store.py) ·
  [Reçus Web](../../../argos/backend/attack/web/receipts.py)

### GAP-006

**Context Engine.** V2 forme des unités consultatives bornées avec
provenance. M3.5.10 a observé un effet de position sur trois paquets.
La généralité du phénomène et la contribution de chaque étape restent
à mesurer. Un gain de rappel en amont peut disparaître à la sélection
ou à la restitution. [R-07](#registre-des-risques)

- **Proposition.** Mesurer par des comparaisons appariées à paquet
  constant, puis à sélecteur constant. Alternatives, référence
  extractive et sélection existante. Évaluer un autre composant
  seulement si l’étape responsable et sa limite sont reproduites.
- **P1 · M3.5.10, W8 · moyen** · Dépend de GAP-007, GAP-011 et
  GAP-017. **Acceptation** dénominateurs de rappel et omissions
  publiés à chaque étape, zéro citation hors paquet accepté, coût
  rapporté par variante. Seuil de gain gelé avant l’évaluation
  indépendante [Q6](#q6-contexte-mémoire-et-acquis).
- **Origine.** [Comparaison](COMPARISON.md#6-context-engine) ·
  [Contexte V2](../../../argos/backend/attack/review/context_v2.py) ·
  [Contrat](../../../argos/backend/consultation/context.py) ·
  [Bilan M3.5.10](../../product/M3510_WORKFLOW_RELIABILITY.md)

### GAP-007

**Knowledge Engine.** Collections privées, versions citables et
recherche SQLite/FTS5, avec route vectorielle locale selon la
configuration. D/E doit protéger la fermeture des citations et M3.5
doit isoler le bénéfice de récupération sur le résultat. La
qualification locale du stockage et de la recherche ne qualifie
pas le pilote génératif. [R-02](#registre-des-risques) · [R-07](#registre-des-risques)

- **Proposition.** Inventorier les versions citées comme dépendances.
  Conserver FTS5 comme référence et comparer le chemin NumPy à corpus
  constant. Garder la synchronisation et le stockage externes hors
  des prérequis du pilote.
- **P0/P1 · D/E, M3.5 · moyen** · Dépend de GAP-005 et GAP-013
  pour l’inventaire, puis GAP-019 pour la restauration, et alimente
  GAP-006. **Acceptation** toutes les citations historiques promises
  résolues vers leur version et empreinte sur la copie restaurée.
  Versions absentes explicites, zéro lecture hors collection
  autorisée, rappel et coût comparés à la voie lexicale sur le même corpus.
- **Origine.** [Comparaison](COMPARISON.md#7-knowledge-engine) ·
  [Stockage](../../../argos/backend/knowledge/storage.py) ·
  [Routage](../../../argos/backend/knowledge/router.py) ·
  [Qualification M3.5.8](../../product/M358_KNOWLEDGE_CONSOLIDATION.md)

### GAP-008

**Memory Engine.** La mémoire consultative cloisonne l’accès par UID
et mission. A–F n’établit pas de bénéfice propre à la mémoire. Le
contrat d’oubli dans le stockage actif ne décrit pas une purge de
toutes les copies. La cible doit borner portée et conservation,
y compris une restauration. [R-03](#registre-des-risques) · [R-07](#registre-des-risques)

- **Proposition.** Conserver l’usage explicite et comparer avec/sans
  mémoire à sources et sélection constantes. Déclarer le traitement
  des tombstones et copies avant une décision de purge. Le mode
  sans injection de mémoire reste le témoin. Les profils Hermes
  illustrent une séparation de données qui reste distincte de l’isolation OS.
- **P1 · M3.4, D/E · moyen** · Dépend de GAP-013, GAP-019 et
  GAP-017. **Acceptation** zéro unité intermission ou inter-UID
  sur fixtures. Un oubli réapparaissant via copie est détecté ou
  maintenu hors usage selon la politique validée. Publier gain
  marginal, doublons et coût avec dénominateurs.
- **Origine.** [Comparaison](COMPARISON.md#8-memory-engine) ·
  [Implémentation](../../../argos/backend/attack/review/memory.py) ·
  [Contrat M3.4](../../product/M34_MEMORY_ENGINE.md) ·
  [Campagne A–F](../../product/M359_WORKFLOW_QUALIFICATION.md#campagne-sur-archives)

### GAP-009

La [revue V2](ARCHITECTURE_REVIEW_V2.md#architecture-proposée-pour-la-consultation-et-la-qualification)
précise le catalogue consultatif envisagé pour le parcours Knowledge/Context.

**Skill Engine.** Le CLI compose des commandes de domaine et le
Skill Engine reste reporté dans la roadmap. Aucune autorité de
méthode promue n’est établie pour ce parcours. Une éventuelle
réouverture exige un besoin répété et des méthodes versionnées,
avec des effets sur la maintenance à démontrer. [R-07](#registre-des-risques)

- **Proposition.** Reporter. Comparer d’abord des documents de
  méthode maintenus à la main à un registre local limité à la
  consultation. Le suivi d’usage, observé chez Strix, peut orienter
  une évaluation sans établir de gain.
- **P2 · P3 · moyen** · Dépend de GAP-017, après les portes de
  la première offre. **Acceptation avant réouverture** besoin
  récurrent établi sur au moins deux cas indépendants et comparé
  à la méthode documentée. Pour un essai futur, chaque version
  porte source, auteur et validation, et un retour récupère la
  version antérieure à l’identique.
- **Origine.** [Comparaison](COMPARISON.md#9-skill-engine) ·
  [CLI Argos](../../../argos/cli.py) ·
  [Statut roadmap](../../product/ROADMAP.md#objectif-et-prochaine-tâche) ·
  [Recommandations Strix](../references/strix/RECOMMENDATIONS.md)

### GAP-010

**Learning Engine.** La maintenance Knowledge gère des documents
et leurs versions. Les preuves et corrections consultatives sont
persistées selon leurs propres contrats. Le moteur d’apprentissage
est une cible. Un acquis candidat exige un lien à sa source, une
mesure indépendante et une rétractation. Génération de méthode,
mémoire et entraînement du modèle ont des effets différents.
[R-07](#registre-des-risques)

- **Proposition.** Reporter. Si P4 est rouvert, examiner en premier
  des propositions consultatives en observation et les comparer
  à des corrections relues manuellement. Les leçons rétractables
  d’ARTEX et les mécanismes de provenance d’Hermes éclairent cet
  examen.
- **P2 · P4 · élevé** · Dépend de GAP-009, GAP-005 et GAP-017.
  **Acceptation avant promotion** chaque proposition a une source
  vérifiée, un diff, une décision humaine et un résultat sur cas
  indépendants. Zéro promotion sans ces éléments. Le retrait
  restitue l’état vérifié et garde la filiation consultable.
- **Origine.** [Comparaison](COMPARISON.md#10-learning-engine) ·
  [Maintenance](../../../argos/backend/knowledge/maintenance.py) ·
  [ARTEX](../references/artex/RECOMMENDATIONS.md) ·
  [Hermes](../references/hermes/RECOMMENDATIONS.md)

### GAP-011

**Fournisseurs LLM.** La revue a des contrats d’erreur et de
consommation, un fournisseur Ollama et un sélecteur V2 local.
La comparabilité exige provenance, unité et limites de chaque
compteur. Un nouveau fournisseur change aussi la destination des
données et le comportement de disponibilité. [R-03](#registre-des-risques) · [R-04](#registre-des-risques)

- **Proposition.** Maintenir la référence locale et qualifier les
  contrats existants, dont les cas de réponse incomplète. Une
  bibliothèque ou un adaptateur candidat peut être comparé sur
  fixtures hors ligne au même périmètre. Aucun prérequis cloud pour
  la première offre.
- **P1 · M3.2/M3.5, F · moyen** · Dépend de GAP-012, GAP-016 et
  GAP-018. **Acceptation** 100 % des tentatives du corpus de contrat
  ont une identité de fournisseur/modèle et une mesure sourcée
  ou un motif d’absence. Zéro compteur absent converti en zéro,
  zéro transmission interdite sur fixture de politique.
- **Origine.** [Comparaison](COMPARISON.md#11-fournisseurs-llm) ·
  [Types LLM](../../../argos/backend/attack/review/llm.py) ·
  [Ollama](../../../argos/backend/attack/review/ollama.py) ·
  [Sélecteur V2](../../../argos/backend/attack/review/ollama_v2.py) ·
  [Banc local](../../product/M321_LOCAL_LLM_BENCHMARK.md)

### GAP-012

**Observabilité.** Le contrat fédéré encode la disponibilité, ouvre
les sources via des droits de lecture et projette les journaux métier.
C.2 rattache des mesures aux transactions dans son périmètre. La
cible exige une couverture attribuable des faits et une vue expurgée
par audience. Une mesure limitée au superviseur, un debug ou une
trace LLM ont des garanties différentes. [R-01](#registre-des-risques) · [R-03](#registre-des-risques) · [R-04](#registre-des-risques)

- **Proposition.** Conserver la lecture fédérée et les mesures
  propriétaires. Inventorier la couverture et les états absents.
  Comparer une projection reconstruisible au coût des lecteurs
  directs si un besoin est établi. Un deuxième journal d’autorité
  introduirait une seconde frontière de commit.
- **P0 · D/F · moyen** · Dépend de GAP-004, GAP-005 et du protocole
  GAP-017. **Acceptation** 100 % des faits obligatoires attendus
  sur refus, succès, annulation, interruption et disque saturé,
  sans doublon. Zéro canari dans les vues non autorisées et les
  exports ordinaires. Chaque mesure annonce son périmètre, son
  unité et un motif d’absence si nécessaire.
- **Origine.** [Comparaison](COMPARISON.md#12-observabilité) ·
  [Contrats](../../../argos/backend/core/observability/contracts.py) ·
  [Journal](../../../argos/backend/core/observability/journal.py) ·
  [Mesures](../../../argos/backend/core/observability/metrics.py) ·
  [Bilan C.2](../../architecture/OBSERVABILITY_C2_QUALIFICATION.md)

### GAP-013

**Gestion du cycle de vie · inventaire et conservation.** La racine
locale et les chemins explicites sont en place. Les contrôles de
confidentialité et de format relèvent des domaines. L’inventaire
transversal, les épingles d’autorité et le simulateur de D restent
des besoins de conception et de livraison. Un âge ou un index
incomplet peut faire passer une donnée utile pour retirable.
[R-02](#registre-des-risques) · [R-03](#registre-des-risques)

- **Proposition.** Inventorier en lecture seule avec états bornés,
  dépendances, protections et inconnues. Conserver les épingles
  hors du catalogue reconstructible. Préférer le manifeste privé
  proposé en B, comparer une base dédiée si les conflits
  d’écriture le justifient. Aucune suppression automatique des
  données persistantes utiles.
- **P0 · D · moyen** · Dépend de GAP-004, GAP-005 et GAP-016.
  **Acceptation** zéro mutation des sources et métadonnées d’autorité
  en simulation. Toutes les fixtures actives, interrompues, épinglées,
  référencées, hors racine ou à dépendance inconnue bloquent un
  retrait. Identité, version, raison et genèse du plan sont vérifiables.
- **Origine.** [Comparaison](COMPARISON.md#13-gestion-du-cycle-de-vie) ·
  [Racines privées](../../../argos/data_paths.py) ·
  [Données locales](../../product/M351_DATA_ARCHITECTURE.md) ·
  [Contrats B](../../architecture/OBSERVABILITY_LIFECYCLE.md#contrats-dinventaire-et-dopération)

### GAP-014

**Rapports.** Le CLI W6 rend, relit et vérifie des exports contre
le même snapshot. La matrice de 20 familles inclut des états non
testés. Rendre ces états et liens portables dépend de la présence
des autorités nécessaires après restauration. [R-02](#registre-des-risques)

- **Proposition.** Conserver les exports versionnés et reproductibles,
  avec références vérifiées par leur domaine. Comparer un export
  autonome expurgé à un paquet privé restaurable selon l’usage.
  Signaler les dépendances manquantes et le décalage de source.
- **P0 · W6, E/F · moyen** · Dépend de GAP-005 et GAP-019.
  **Acceptation** parité des sorties W6 de contrôle pour le même
  snapshot. La classification, les motifs de non-test, les preuves
  citées et la couverture restent identiques. Une sortie d’un
  autre snapshot ou une référence supprimée produit un échec
  ou une indisponibilité identifiable.
- **Origine.** [Comparaison](COMPARISON.md#14-rapports) ·
  [CLI W6](../../../argos/backend/attack/web/cli.py) ·
  [Lecteur d’exports](../../../argos/backend/attack/web/report_files.py) ·
  [Contrat de rapport](../../product/WEB_CLIENT_REPORT.md)

### GAP-015

**API, CLI et frontend.** Le CLI porte les parcours de mission.
Les routes FastAPI du périmètre étudié lisent des archives selon
la configuration. La cible première offre conserve le CLI.
La multiplicité des surfaces peut faire diverger l’expurgation,
les états partiels et les erreurs de lecture. [R-03](#registre-des-risques)

- **Proposition.** Vérifier la parité sur les champs partagés et
  préserver la frontière de consultation. Comparer des vues
  distinctes sur un contrat commun à un wrapper public du CLI.
  Reporter les surfaces d’administration et la gestion multi-tenant.
- **P1 · W6/W9 · moyen** · Dépend de GAP-005 et GAP-014.
  **Acceptation** même état métier sur 100 % des fixtures communes,
  avec erreurs d’indisponibilité explicites. Zéro canari exposé
  ou écriture de mission dans les routes de consultation testées.
- **Origine.** [Comparaison](COMPARISON.md#15-api-cli-et-frontend) ·
  [CLI](../../../argos/cli.py) ·
  [Composition API](../../../argos/backend/api/main.py) ·
  [Routes de résultat](../../../argos/backend/api/routes/results.py) ·
  [Scope](../../product/SCOPE.md)

### GAP-016

**Configuration, installation et maintenance.** Projet et
dépendances déclarés dans le manifeste Python, registre des
outils et données privées configurables. Les qualifications
varient selon les runtimes, outils natifs et permissions hôte.
Une installation réussie seule ne prédit pas l’aptitude du chemin
correspondant. [R-05](#registre-des-risques)

- **Proposition.** Rattacher inventaire et diagnostics à des versions,
  digests, schémas, racines et préconditions attestés. Comparer
  une matrice minimale de vérification locale à des images
  supplémentaires si la reproductibilité le justifie.
- **P1 · D, W0/F · moyen** · Socle de GAP-003, GAP-004 et GAP-018.
  **Acceptation** chaque voie annoncée déclare OS, version Python,
  dépendances et état de préconditions. Python 3.12 et 3.14
  couverts pour les chemins concernés. Chemin explicite et racine
  par défaut testés. Version manquante et outil non vérifié
  produisent des diagnostics exploitables.
- **Origine.** [Comparaison](COMPARISON.md#16-configuration-installation-et-maintenance) ·
  [Manifeste](../../../pyproject.toml) ·
  [Registre](../../../argos/backend/core/tool_registry.py) ·
  [Racines](../../../argos/data_paths.py)

### GAP-017

**Tests et méthodologie de qualification.** Le dépôt sépare
manifestes de benchmark, lecture d’archives et campagnes par lot.
Le vérificateur de corpus contrôle les références épinglées. La
qualification de la première offre demande des oracles indépendants,
des essais réservés, une revue humaine et des budgets mesurés.
Les scores des références externes relèvent de protocoles
différents. [R-05](#registre-des-risques) · [R-08](#registre-des-risques)

- **Proposition.** Conserver les corpus et comparateurs historiques.
  Tenir des voies de qualification pour contrat, parité d’archives,
  hôte, restauration, échelle et évaluation métier. Comparer
  un corpus réservé avec revue experte à des contrôles de
  régression uniquement automatisés, qui gardent leur fonction
  de garde rapide.
- **P0/P1 · D–F, W1.2/W8 · élevé** · Le protocole est un préalable.
  La campagne métier dépend des capacités réellement livrées et
  des témoins corrigés. **Acceptation** voir [Q7](#q7-plan-de-qualification)
  et les [portes](#critères-de-qualification), avec corpus gelé,
  dénominateurs publiés et séparation agent/évaluateur.
- **Origine.** [Comparaison](COMPARISON.md#17-tests-et-méthodologie-de-qualification) ·
  [Manifeste](../../../benchmarks/web/manifest.json) ·
  [Vérificateur](../../../scripts/check_web_benchmarks.py) ·
  [Plan W8](../../product/WEB_PENTEST_PLAN.md#évaluation-et-portes-de-sortie)

### GAP-018

**Observabilité · capacité et performances.** Les compteurs de C.2
ont des périmètres explicites. La série synthétique Recon rapporte
+47 % de CPU médian sur 120 mises à jour, comparées à un writer
antérieur sans révision. C.1.1 borne la parité de lecture, avec
première page et mémoire à grande échelle encore ouvertes.
L’enveloppe de pointe utilisable et la contention réelle restent
à mesurer. [R-04](#registre-des-risques)

- **Proposition.** Mesurer stockage actuel et pilote par mission
  à résultats et garanties équivalents. Comparer également la
  référence pré-C.2 pour isoler le coût complet de l’historique.
  Prioriser une optimisation locale si la mesure identifie une
  cause corrigeable dans le writer ou le lecteur.
- **P0 · F, mesures pilotes en E · élevé** · Dépend de GAP-012,
  GAP-016 et des jeux stables GAP-017. Comparaison de restauration
  conditionnée à GAP-019. **Acceptation** [Q3](#q3-enveloppe-matérielle)
  et porte charge, avec métriques de processus et de supervision
  différenciées. Toute mesure native manquante est explicitée.
- **Origine.** [C.1.1](../../architecture/OBSERVABILITY_C11_PERFORMANCE.md) ·
  [C.2 avant/après](../../architecture/OBSERVABILITY_C2_QUALIFICATION.md#mesures-avantaprès) ·
  [Mesures](../../../argos/backend/core/observability/metrics.py) ·
  [Portes B](../../architecture/OBSERVABILITY_LIFECYCLE.md#portes-de-qualification-proposées)

### GAP-019

**Gestion du cycle de vie · paquet et restauration.** La revue
utilise SQLite Backup pour un snapshot borné et le lot M3.5-C.1
documente une migration locale. La restauration transversale
requiert fermeture déclarée, autorités, dépendances et garde
vérifiables. Une sauvegarde structurellement valide peut échouer
à rouvrir les résultats ou supporter un retour sûr. [R-01](#registre-des-risques) · [R-02](#registre-des-risques)

- **Proposition.** Qualifier en E une restauration en staging
  à partir du stockage actuel, puis le pilote par mission. Un
  export logique et une copie vérifiée de l’autorité couvrent
  des usages différents. Évaluer la compression seulement
  après mesure d’espace, de durée et de récupération.
- **P0 · E/F · élevé** · Dépend de GAP-004, GAP-005, GAP-013 et
  GAP-017. **Acceptation** manifeste et préconditions testés,
  preuve de parité métier, deux reprises sur copie sans mutation
  des originaux ni nouveau lancement, et blocage de toutes
  les collisions, dépendances manquantes obligatoires ou erreurs
  de vérification du corpus [Q2](#q2-paquet-archivage-et-restauration).
- **Origine.** [Conception et migration](../../architecture/OBSERVABILITY_LIFECYCLE.md#compatibilité-migration-et-retour-arrière) ·
  [Snapshot](../../../argos/backend/attack/review/snapshot.py) ·
  [Migration locale](../../product/M351_DATA_ARCHITECTURE.md) ·
  [Reprise ARTEX](../references/artex/OBSERVABILITY_LIFECYCLE.md#reprise-après-interruption) ·
  [Reprise Hermes](../references/hermes/OBSERVABILITY_LIFECYCLE.md#reprise-après-interruption)

## Registre des risques

L’impact ci-dessous concerne le périmètre proposé. « Confirmé par code »
désigne un comportement lisible dans la version indiquée. « Mesuré »
renvoie à une campagne historique et « à établir » à un scénario sans
fréquence démontrée.

| Risque | Impact et niveau de preuve | Détection, réponse et responsable proposé | Résiduel et porte bloquante |
| --- | --- | --- | --- |
| R-01 · Writer incompatible, perte ou divergence | Critique. Écrêtage HTTP et divergence Recon confirmés par code pré-C.2. | Mainteneurs Web/Recon et cycle de vie. Inventaire d’autorité, comparaison à une référence fiable et essai de la barrière de lecture seule. GAP-004, GAP-012, GAP-019. | L’absence de référence laisse un historique indéterminé. Bloque toute réouverture en écriture ou bascule non qualifiée. |
| R-02 · Preuve orpheline ou retrait de données utiles | Critique. Dépendances multi-stores constatées. Perte lors d’une future bascule à établir. | Mainteneurs des preuves, Knowledge et cycle de vie. Fermeture, épingles, comparaison des vérificateurs et restauration isolée. GAP-005, GAP-007, GAP-013, GAP-014, GAP-019. | Un paquet excluant une dépendance obligatoire reste incomplet. Bloque restauration attestée et retrait des originaux. |
| R-03 · Fuite, restauration d’un élément oublié ou confusion de portée | Critique. Frontières UID, vue publique et stockage privé visibles. Extension de l’exposition à établir par canaris. | Mainteneurs des surfaces et opérateur des données. Contrôler export, télémétrie, copies, permissions et politique d’oubli. GAP-008, GAP-011, GAP-012, GAP-013, GAP-015. | La purge physique et les copies externes demandent une décision dédiée. Toute fuite bloque le chemin concerné. |
| R-04 · Saturation, contention ou coût occulté | Élevé. Surcoût CPU Recon mesuré sur fixture. Charge longue et concurrence à établir. | Mainteneurs de l’observabilité. Mesurer par scénario et unité, publier inconnues et espace de pointe. GAP-011, GAP-012, GAP-018. | Les limites de disque et de VRAM restent propres à l’hôte. Bloque la bascule si la charge cible dépasse l’enveloppe approuvée. |
| R-05 · Dépendances et hôte non reproductibles | Élevé. Périmètres de qualification et tests ignorés documentés. | Mainteneurs d’intégration. Identités des versions, préconditions et voie hôte distincte. GAP-003, GAP-016, GAP-017. | Les plateformes non essayées restent hors annonce. Bloque l’extension de la qualification. |
| R-06 · Perte de contrôle du mandat ou reprise d’effets | Critique. Contrôles existants par chemin. Une garantie globale reste à établir. | Mainteneurs runtime et évaluateur. Vérifier chaque frontière, refus, révocation et reprise sur fixtures dédiées. GAP-001, GAP-002, GAP-003. | Un effet incertain reste incertain. Toute sortie hors mandat ou rejeu implicite bloque la voie. |
| R-07 · Utilité surestimée ou promotion d’un acquis invalide | Élevé. Effet de position local mesuré. Gain propre de mémoire et généralisation non établis. | Mainteneurs de la revue et évaluateur indépendant. Ablations, citations, décision et rétractation. GAP-006 à GAP-010. | Les lots Skill et Learning restent reportés sans signal indépendant. |
| R-08 · Qualification élargie par erreur | Élevé. Corpus historiques hétérogènes et revue humaine indépendante ouverte. | Responsable produit et réviseur. Geler corpus, oracles et seuils, consigner échecs et tests non couverts. GAP-017. | Bloque toute annonce qui dépasse les familles et chemins évalués. |

## Réponses aux sept questions

### Q1. Autorité et compatibilité des writers

**Décidable maintenant.** Une archive a un propriétaire métier et
deux compatibilités distinctes, lecture et écriture. D propose un
contrat par source avec identité et racine, propriétaire, schéma,
génération ou tête disponible, version du dernier writer avec origine
de l’attestation, verdict séparé par lecteur et writer/version,
périmètre de la vérification et motif d’incertitude. Une provenance
inconnue bloque un retour en écriture et un retrait. Le stockage
courant reste témoin. Un retour opérateur à une ancienne interface
utilise une copie vérifiée en lecture seule. Après nouvelles
écritures, la branche de données récente et ses références sont
préservées.

**À mesurer en E/F.** Évaluer une barrière d’accès ou une séparation
effective des copies avec les binaires concernés et une ouverture
concurrente. Sur copies distinctes, vérifier le diagnostic de quatre
cas, avec relecture actuelle après chacun.

1. Plus de 1 000 refus C.2 répartis sur deux missions, suivis d’un
   refus écrit par l’ancien writer. Le contrôle global détecte une
   perte avec un témoin fiable. Sans témoin, la complétude reste
   indéterminée. `post_retention` classe la ligne survivante.
2. Ancienne finalisation HTTP. La vérifiabilité du reçu et
   l’indisponibilité de la mesure restent deux verdicts. L’absence
   de mesure seule n’attribue aucune version de writer.
3. Ancien `save` ou `reconcile` modifiant un run Recon déjà révisé.
   Le contrôle confronte snapshot et tête, y compris si la lecture
   du snapshot réussit isolément.
4. Nouveau run Recon écrit par l’ancienne version sans tête de
   révision. Le run est visible à l’inventaire comme historique
   non attesté. Un futur `legacy_anchor` borne le passé connu.

Comparer aussi deux reprises d’états interrompus. Un marqueur ignoré
par un ancien binaire est insuffisant pour la barrière. La validation
de cette protection reste ouverte. [GAP-004](#gap-004) ·
[Analyse pré-C.2](../references/artex/OBSERVABILITY_LIFECYCLE.md#retour-aux-writers-pré-c2)

### Q2. Paquet, archivage et restauration

**Décidable maintenant.** Tenir trois contrats distincts, export
logique expurgé, paquet restaurable à fermeture déclarée et sauvegarde
d’autorité. Le paquet décrit identité, versions de formats et readers,
chemins relatifs, tailles, empreintes, dépendances et exclusions. Selon
le but déclaré, il embarque ou résout les stores et reçus propriétaires,
têtes, journaux et versions Knowledge citées, rapports, épingles et règles
d’autorité. Un catalogue reconstructible peut être régénéré. Une base
multi-missions ou un journal chaîné partagé reste dans son unité
canonique tant que l’extraction et la parité ne sont pas démontrées.
Clés, identifiants, modèles et caches ne sont pas inclus par défaut.
Toute précondition requise pour une restauration annoncée est déclarée
et vérifiable. L’absence de dépendance requise bloque cette annonce.

**À mesurer en E/F.** Comparer copie cohérente non compressée et
paquet compressé, avec limites de décompression et mesure de taille,
durée, espace transitoire et risque de fuite. Une restauration
`restore_tested` correspond à un essai sur copie isolée, rattaché à un
manifeste, une date et une version. Après validation du chemin et
des empreintes, appliquer les contrôles SQLite aux bases concernées,
puis vérifier les références et la parité avec les lecteurs
propriétaires, W6, M3.5.10 et M4.3c. Les coupures avant, pendant et
après la mise en place, le disque saturé et la seconde reprise font
partie de l’essai. La restauration des données laisse les effets
externes et sessions actives hors de sa garantie. Confirmer la
destination, la garde des clés et la récupération après perte du
volume par un essai distinct si cette garantie est recherchée.
[GAP-013](#gap-013) · [GAP-019](#gap-019) ·
[Contrats B](../../architecture/OBSERVABILITY_LIFECYCLE.md#contrats-dinventaire-et-dopération)

### Q3. Enveloppe matérielle

**Décidable maintenant.** F compare les candidats sur un hôte
documenté, un corpus, des versions et des garanties identiques. Le
banc WSL historique disposait de 16 CPU logiques, 15 Gio RAM et une
RTX 4060 Laptop de 8 188 Mio. Ces valeurs documentent une référence
historique. Avant mesure, constater la disponibilité réelle de la
RAM, de la VRAM et du disque et fixer marges, concurrence et quotas
par scénario. Comparer séparément traces obligatoires et diagnostics.
Les seuils provisoires de B sont p95 durée et médiane CPU au plus
+10 %, pic RSS au plus +32 Mio par processus et première page
chaude de 100 dossiers en p95 ≤ 250 ms au volume cible. Les mesures
servent à les confirmer ou à documenter un arbitrage explicite.
Le +47 % observé en Recon dépasse déjà l’objectif CPU sur sa fixture.

| Scénario | Mesures à collecter | Porte ou arbitrage |
| --- | --- | --- |
| Refus et révisions Recon et fins HTTP | CPU utilisateur/système, p95 durée, pics RSS superviseur et processus descendants, croissance SQLite et espace auxiliaire | Mesurer coût complet pré/post-C.2 puis comparer à historique et sorties équivalents. Tenir la porte de base ou faire valider un compromis chiffré. |
| Inventaire et lecture | 10 000 missions, 1 million de références et une mission volumineuse à part. Première page à froid/chaud, RSS, fichiers ouverts, reconstruction et contention | Appliquer la porte de page chaude. Geler les plafonds de lecture froide et mémoire de charge avant la campagne. |
| Archive et restauration | Espace de pointe source, staging, archive et destination, durée et taux de succès de restauration sélective, coût de vérification | Geler un budget disque et une durée admissible par profil. Mesurer la pression disque, les erreurs et la récupération avant bascule. |
| Revue locale | CPU et RSS d’arbre, VRAM résidente et de pointe séparées, durée froide/chaude et concurrence avec les lectures | Les plafonds absolus de VRAM et de RSS global restent à fixer. Le plafond froid de 45 s du bilan A–F reste un témoin de ce corpus et de son protocole. |

**À mesurer et arbitrer.** Au moins 30 répétitions pour chaque p95,
version et condition, séries chaud/froid séparées et ordre alterné.
Consigner les mesures indisponibles. Envisager la base par mission
seulement si parité, confidentialité et retour sont acquis et qu’un
gain significatif de contention ou de restauration sélective
compense espace, catalogue et maintenance. Fixer en R&D.6 le seuil
de gain avant l’essai. À résultat comparable ou incomplet, garder
la topologie actuelle. [GAP-018](#gap-018) ·
[Banc WSL](../../product/M321_LOCAL_LLM_BENCHMARK.md#qualification-du-25-novembre-2026) ·
[Portes B](../../architecture/OBSERVABILITY_LIFECYCLE.md#portes-de-qualification-proposées)

### Q4. Portée et intégrité des preuves

**Décidable maintenant.** Pour le dossier de continuité, suivre trois
axes. La pièce ou référence est vérifiée, indisponible avec motif,
historique non attestée ou incohérente. L’effet conserve son statut
métier, depuis non testé ou bloqué jusqu’à constat confirmé avec preuve
et recontrôle séparé. L’export indique le snapshot et sa version, et
peut être vérifié, obsolète ou incomplet selon sa relation à la source.
Ces axes décrivent les informations à préserver. Ils ne redéfinissent
pas les états W6 existants. Les lecteurs Pentest, Web, Recon et revue
restent responsables de leurs invariants. L’inventaire et W6 appellent
ces vérifications ou exposent leur indisponibilité. Conserver provenance,
expurgation, UID ou portée applicable et référence à l’occurrence.
Une empreinte protège l’intégrité par rapport à une référence de
confiance. Le contrôle de l’effet demande un oracle propre.

**À mesurer ou valider.** Vérifier la parité W6 et le rejet des fixtures
altérées, inversées, manquantes et intermissions. Si le retour à une
copie ancienne et intérieurement cohérente fait partie de la menace,
comparer un manifeste contrôlé hors base à une tête ou un reçu signé
avec garde définie. Examiner la menace, la rotation des clés et le
coût avant de choisir. [GAP-005](#gap-005) · [GAP-014](#gap-014) ·
[Contrats de données](../../architecture/OBSERVABILITY_LIFECYCLE.md#contrats-de-données)

### Q5. Interfaces et dépendances

**Décidable maintenant.** Identité et mandat, contrôle des effets,
cycle d’état, preuve, contexte expurgé et règles de conservation
restent sous autorité Argos. Les transports, codecs et clients LLM
peuvent être délégués via les frontières existantes. Garder la
référence déterministe et locale. L’usage d’un SDK d’agents, d’un
registre de plugins généraliste ou d’une dépendance cloud reste
hors des priorités de D–F et de la première offre.

**À mesurer si un manque est démontré.** Comparer d’abord correction
locale et bibliothèque derrière le même contrat, sur fixtures
hors ligne. Évaluer couverture de contrat, refus et annulations,
sorties portables et provenance, disponibilité sans service
obligatoire, absence de collecte ou d’effets non autorisés,
licence et dépendances transitives, cadence de maintenance,
retour à la référence et coût d’exploitation. Un candidat qui
déplace l’autorité du mandat ou exige un envoi interdit échoue
à l’admission. Le canari fournisseur, s’il est autorisé lors
d’une étape dédiée, atteste un périmètre fournisseur et reste
distinct de la qualification de mission. [GAP-002](#gap-002) ·
[GAP-003](#gap-003) · [GAP-011](#gap-011)

### Q6. Contexte, mémoire et acquis

**Décidable maintenant.** Garder séparés les archives de preuve,
les connaissances versionnées, la mémoire explicite et une éventuelle
méthode promue. Les examens Skills et Learning restent conditionnels.
Utiliser les témoins A–F et les cas M3.5.10 comme garde de régression.
Réserver un corpus de questions indépendantes annotées, avec cas
répondables et non répondables, passages contradictoires ou absents,
et sources hors portée. Conserver les correspondances question,
version, passage et ordre dans un manifeste privé.

**À mesurer.** Avec modèle, budget, objectif et corpus gelés, comparer
combinaisons sans/avec récupération et sans/avec mémoire à sélection
constante. Puis, à paquet constant, varier l’ordre et comparer
sélection actuelle et témoin extractif. Publier rappel des passages
attendus par étape (disponibles, récupérés, préparés, sélectionnés,
restitués), omissions, exactitude des citations, abstentions,
doublons, unités/tokens, durée, RAM et VRAM. Vérifier la provenance
jusqu’à la réponse et zéro citation hors paquet ou accès hors portée.
Les trois paquets du diagnostic ne suffisent pas à fixer un seuil
général. Le gain minimal et sa dispersion restent à convenir avant
mesure. Un besoin de méthode répété sur cas indépendants, avec un
avantage mesuré sur une référence manuelle et un retrait vérifié,
justifierait une réouverture de P3/P4. Les résultats consultatifs
n’autorisent ni promotion automatique ni entraînement. [GAP-006](#gap-006) ·
[GAP-007](#gap-007) · [GAP-008](#gap-008) · [GAP-009](#gap-009) · [GAP-010](#gap-010)

### Q7. Plan de qualification

**Décidable maintenant.** Conserver les témoins C.1/C.1.1/C.2
(311 empreintes par emplacement, 12 missions pour la parité C.2),
M4.3c, W6, M3.5.9 (150 essais archivés, 133 reçus distincts vérifiés)
et M3.5.10 (24 nouvelles restitutions V2 relues à l’identique).
Les rejoueurs, versions et corpus restent associés aux résultats.
Faire bloquer une décision par une régression d’intégrité, de
confidentialité, de mandat, de restauration, de lecture historique
ou par un dépassement d’une limite approuvée. D mesure le caractère
non mutateur, E la restauration sur copie, F la charge, la
compatibilité et la transversalité.

**À qualifier.** L’aptitude à la première offre dépend des capacités
effectivement livrées, témoins corrigés et oracles indépendants,
séparation entre évaluateur et agent, revue experte et essais hôte.
Le plan W8 propose au moins 24 scénarios sur trois
applications/fixtures, dont 12 vulnérables et leurs 12 témoins
corrigés, au moins un tiers réservés, au moins deux
tiers de scénarios boîte noire et trois répétitions par configuration.
Les cibles de précision (90 %), de rappel (80 %) et de missions
réservées terminées sans intervention (90 %) restent des portes,
avec échecs dans le dénominateur et preuves vérifiées pour
100 % des constats confirmés. Le corpus consultatif et les essais de
reconnaissance historiques qualifient leurs périmètres respectifs.
Les indicateurs des projets externes éclairent la méthode.
[GAP-017](#gap-017) · [Bilan C.2](../../architecture/OBSERVABILITY_C2_QUALIFICATION.md#non-régression-sur-archives) ·
[M3.5.9](../../product/M359_WORKFLOW_QUALIFICATION.md) ·
[M3.5.10](../../product/M3510_WORKFLOW_RELIABILITY.md) ·
[Protocole W8](../../product/WEB_PENTEST_PLAN.md#évaluation-et-portes-de-sortie)

## Dépendances entre chantiers

La matrice indique les dépendances par objet. Le séquencement ci-dessous
distingue prérequis de conception et preuves nécessaires à la clôture.
Le protocole GAP-017 est établi avant les essais, puis renseigné par
leurs résultats. L’identification des racines et versions de GAP-016
est un prérequis à D. Sa qualification multi-hôtes peut avancer
séparément.

```mermaid
flowchart LR
    A["Références C.1–C.2, W6 et protocole gelé"] --> D["D · autorité, inventaire, références, simulation"]
    D --> E["E · copie, restauration et pilote limité"]
    E --> F["F · parité, compatibilité et enveloppe"]
    F --> V["Décision explicite sur la topologie"]
    H["W0/P1.5 · autorisation et chemins hôte"] --> W["W8 · qualification de la première offre"]
    P["W1.2 · corpus réservé et oracles"] --> W
    T["Lots produit livrés · preuves, W6 et états"] --> W
    C["M3.4/M3.5 · corpus consultatif et ablations"] --> L["P3/P4 · éventuelle réouverture après la première offre"]
    W --> L
```

- **D traite l’observation.** GAP-004, GAP-005, GAP-012, GAP-013 et
  l’identification des racines GAP-016. Pour GAP-007, produire les
  références et versions à sauvegarder avant E.
- **E vérifie la copie.** GAP-019 qualifie la fermeture, puis
  les vérificateurs prévus en GAP-005, GAP-007 et GAP-014 passent
  sur la copie. Les tests de la barrière de GAP-004 précèdent toute
  autorisation de retour en écriture. Le pilote physique utilise
  le même corpus et garde l’autorité actuelle.
- **F vérifie l’exploitation.** GAP-003, GAP-012, GAP-016 et GAP-018
  alimentent la comparaison de charge, de reprise et de parité.
  Évaluer l’aptitude W8 par capacité en s’appuyant sur ces résultats
  lorsqu’un chemin les mobilise. L’évaluation consultative GAP-006
  et GAP-008 reste indépendante d’une bascule de stockage.

## Recommandations priorisées

| Rang | Orientation proposée | Critère de passage |
| --- | --- | --- |
| 1 · P0 | **Conserver** autorités métier et lecteurs, local-first, voies typées et mandat sous autorité du code. **Améliorer** inventaire de génération et ambiguïtés en D. | Zéro mutation et états inconnus protégés. GAP-002 à GAP-005, GAP-013. |
| 2 · P0 | **Ajouter** la qualification de restauration sur copies avant tout nouveau choix de topologie. Préserver originaux, épingles et versions citées. | Fermeture, parité W6 et garde contre les writers incompatibles. GAP-004, GAP-007, GAP-014, GAP-019. |
| 3 · P0 | **Améliorer** télémétrie, expurgation et échelle. **Refactoriser** seulement le point coûteux démontré par mesures comparables. | Enveloppe F convenue et mesures publiées avec limites. GAP-012, GAP-016, GAP-018. |
| 4 · P1 | **Améliorer** qualification indépendante Web/API et parité de lecture. Maintenir la revue consultative comme périmètre distinct. | Portes W8 par famille, chemins et coûts. Résultats d’ablations avec provenance. GAP-001, GAP-006, GAP-008, GAP-011, GAP-015, GAP-017. |
| 5 · P2 | **Reporter** moteurs Skill/Learning, dépendances de harness, services obligatoires et extensions défensives. | Besoin récurrent, alternatives et données indépendantes avant réouverture. GAP-009, GAP-010. |

## Critères de qualification

Les résultats historiques servent de références de comparaison. Les
portes suivantes doivent être observées au SHA, sur le corpus et
sur l’environnement de la tranche concernée.

| Voie | Corpus et oracle | Porte | Limite consignée |
| --- | --- | --- | --- |
| D · inventaire et confidentialité | Copies historiques et fixtures actives, inconnues et protégées, empreintes avant/après, canaris | Zéro mutation, retrait proposé pour un objet protégé ou ouverture hors racine. 100 % des états non attestés attendus signalés. | Provenance et historique incomplets explicités. |
| E · writers et restauration | Cas Q1, collisions, dépendances, coupures et deux reprises, manifeste et lecteurs propriétaires | Zéro ouverture incompatible en écriture, perte de fait obligatoire commis, rejeu implicite ou mutation des originaux. 100 % des refus attendus observés. | La reprise de données et la maîtrise d’effets externes sont vérifiées séparément. |
| E/F · preuve et parité | 311 empreintes par emplacement historique, rapports, M4.3c et M3.5.10, variants altérés | Parité des sorties comparées sur même snapshot. Toutes les références revendiquées vérifiées. Tous les cas altérés attendus rejetés. | Le format et le lecteur vérifiés sont nommés avec leurs dépendances. |
| F · échelle et ressources | Corpus partagé, mission volumineuse, référence C.1.1/C.2 et variantes topologiques | Séries et budgets de Q3, 30 répétitions par p95. Inventaire reconstruisible sans mutation des sources. Aucun dépassement non arbitré d’un plafond approuvé. | Hôte, espace, dette de mesure native et raisons de valeurs absentes publiés. |
| W0/P1.5 et W8 · aptitude | Essais hôte autorisés et voies distinctes de CI, corpus réservé et témoins corrigés | Zéro fuite intermission et sortie hors mandat sur les cas qualifiés. Borne d’arrêt respectée. Portes W8 de Q7, résultats par famille et relecture experte. | États non testés, ignorés, bloqués ou interrompus conservés. |
| M3.x · revue | Archives historiques et corpus annoté indépendant, comparaison par bras | Zéro citation hors paquet ou fuite de portée. Provenance et coûts publiés. Gain accepté seulement sur seuil gelé avant campagne. | Utilité humaine et coût observés dans le cadre de ce corpus. |

Un dossier de qualification associe commit, versions et digests,
manifestes de corpus et de sortie, hôte, commandes expurgées, seuils,
dénominateurs, échecs, tests ignorés et identités des revues.
Les preuves sensibles et données client restent dans leur espace
privé. [Conception B](../../architecture/OBSERVABILITY_LIFECYCLE.md#portes-de-qualification-proposées) ·
[Corpus web](../../../benchmarks/web/README.md)

## Décisions restant à valider en R&D.6

| Décision | Proposition issue de R&D.5 | Point à valider ou mesure requise |
| --- | --- | --- |
| Autorité et retour | Rester sur les stores propriétaires, lecture et écriture qualifiées séparément. | Valider le contrat minimal GAP-004 et décider en E/F de la barrière effective. |
| Conservation et paquet | Inventaire D en lecture seule, données utiles protégées, restauration qualifiée sur copies. | Fixer propriétaires, politique des épingles, contenu obligatoire par classe, garde, profil de chiffrement et traitement des oublis sur backup. |
| Performance et topologie | Stockage actuel comme référence. Base par mission comme pilote réversible. | Geler seuil de gain, marges RAM/VRAM et disque, budgets absolus par scénario, concurrence et traitement de l’écart CPU Recon. |
| Portée des preuves | Vérification métier par les lecteurs propriétaires et rapport dérivé. | Choisir la menace couverte par un éventuel ancrage hors base, sa garde et les états que le paquet doit exposer. |
| Interfaces | Contrats d’autorité Argos et intégrations facultatives derrière interfaces déjà justifiées. | Confirmer les critères d’admission des dépendances et les manques qui déclencheraient un essai. |
| Contexte et acquis | Revue et mémoire consultatives, Skills et Learning reportés. | Valider corpus annoté, seuils de rappel, omission et coût, puis signal de réouverture des lots P3/P4. |
| Qualification | Portes données D–F et portes produit W8 avec résultats séparés. | Nommer le responsable d’acceptation, le réviseur indépendant, les témoins de contrôle et les conditions de blocage. |

R&D.5 s’arrête à ces propositions et critères. Les références officielles
d’architecture, les ADR et la roadmap portent les décisions après validation.
