# Argos — Architecture Review V2

**Architecture cible proposée · 3 décembre 2026.** Argos se développe
désormais par incréments de l’architecture pérenne. Le premier périmètre
qualifié peut rester étroit. Chaque incrément livre un usage complet dans
ce périmètre, avec ses interfaces, ses garanties, ses preuves et son
chemin de retour. La consolidation de Nmap, Gobuster et ffuf précède
l’intégration de tout nouvel outil. La [roadmap](../../product/ROADMAP.md#incréments-vers-larchitecture-cible)
porte l’ordre de réalisation. Le [scope](../../product/SCOPE.md) porte
l’offre Web/API depuis le CLI.

La cible est proposée pour arbitrage. Elle réutilise la
[comparaison des quatre projets](COMPARISON.md), les
[écarts R&D.5](GAP_ANALYSIS.md), [les décisions R&D.6](TARGET_ARCHITECTURE.md)
et l’[étude ARTEX/Norma](../references/artex/EXECUTION_AND_TRUST.md).
La redondance reprise ci-dessous a été établie sur Argos à `ce552a4`.
Le chantier ffuf a été consulté séparément à `88b72e2`. Les qualifications
existantes gardent leur portée et les coûts restent des hypothèses.

## Architecture cible

**Un monolithe modulaire local-first.** Conserver une distribution Python
et les services métier du CLI. L’API et l’interface de consultation
consomment les mêmes contrats de lecture en appliquant leurs droits.
SQLite reste le support transactionnel de référence. Les processus
isolés correspondent aux frontières de confiance des workers et du
fournisseur de modèles. Le déploiement d’un composant autonome exige un
besoin mesuré de séparation opérationnelle ou matérielle.
[ADR 0001](../../architecture/adr/0001-modular-monolith.md) ·
[ADR 0008](../../architecture/adr/0008-observability-lifecycle.md)

| Responsabilité | Propriétaire et contrat cible | Frontière |
| --- | --- | --- |
| Connaissances | Knowledge possède corpus, versions, index et citations. Un catalogue de méthodes éventuel réutilise ce contrat. Memory conserve des références d’observations sous leur portée. Context assemble une vue bornée pour un usage. Review possède sa restitution et son journal. | Une source documentaire, une donnée de cible ou un résultat de modèle a une provenance et des droits de lecture. La configuration et le mandat ont leurs propres autorités. |
| Configuration | Les paramètres métier typés et les choix opératoires restent dans leurs domaines. Le registre d’installation possède l’identité des binaires et ressources. La configuration effective d’une opération est résolue de façon déterministe et liée à sa version. | Un preset choisit des valeurs dans les limites applicables. L’opérateur peut expliquer leur origine et leur unité. Le mandat signé fixe les droits. Les secrets restent dans leurs supports privés. |
| Politique | Le mandat propriétaire établit identité, périmètre, effets, plafonds et état de révocation. Les points d’application restent auprès de la ressource et de la voie qu’ils protègent. | Les entrées non fiables et options du fournisseur ne peuvent élargir les droits. Les contrôles d’admission, de destination et d’arrêt ont chacun leur moment d’application et leurs épreuves. |
| Exécution et état | Chaque domaine possède l’état de son opération. Le superviseur existant porte les invariants réellement communs de cycle de vie des processus. Les adaptateurs portent leur transport, leur capacité déclarée et leurs préconditions. | HTTP, navigateur, TCP et connecteurs gardent les garanties propres à leurs voies. Une précondition manquante produit un refus stable. Un effet dont l’état est inconnu reste explicite après interruption. |
| Preuves et restitution | Le producteur possède ses transactions, reçus, lecteurs et règles de vérification. La restitution rapproche des références validées et indique le niveau attesté. Archives, exports et index sont régis par le cycle de vie existant. | Distinguer identité, intégrité des octets, présence de la source, remise et justification métier. La publication applique ses droits et l’expurgation. Les données privées restent sous la responsabilité du producteur. |

Les surfaces dépendent des contrats du domaine. Les domaines réutilisent
les primitives communes à leur frontière. Les primitives restent
indépendantes des surfaces, des fournisseurs de modèles et des types de
preuve métier. Les dépendances extérieures réutilisent une interface
existante et bornée. Éviter les accès directs des vues aux tables dont un
domaine possède la sémantique. Les lectures qui rapprochent plusieurs
sources conservent leur transaction ou déclarent les générations lues
et les écarts détectés. Un modèle ou un SDK relève du parcours qui le
consomme. Son remplacement conserve les autorités des autres parcours.
[Architecture actuelle](../../architecture/ARCHITECTURE.md) ·
[Contexte consultatif](../../architecture/adr/0007-consultative-context.md)

### Règles d’évolution

- **KISS.** Réutiliser la distribution, les magasins et les chaînes de
  qualification existants. Un nouveau service doit résoudre une limite
  observée et justifier son installation, son diagnostic et sa restauration.
- **DRY.** Un propriétaire par règle métier ou décision de lecture. Deux
  validations à des frontières de confiance distinctes répondent à deux
  risques différents. Mutualiser la règle seulement si ses entrées, sa
  sémantique et ses observables concordent.
- **YAGNI.** Un contrat partagé répond à plusieurs usages concrets de la
  tranche ou à une exigence de sûreté démontrée. Décrire le cas manquant,
  le témoin et le coût complet avant de créer une abstraction. Une
  capacité livrée conserve ses garanties de bout en bout.
- **Séparation des responsabilités.** Évaluer séparément catalogue,
  configuration, mandat, cycle de l’opération et preuve. Une modification
  de format, de stratégie ou de présentation doit avoir un propriétaire
  identifiable et un périmètre de requalification prévisible.
- **Formats et composants éprouvés.** Réutiliser TOML pour la configuration
  d’installation existante, JSON versionné aux frontières déjà établies,
  XML natif Nmap comme entrée du lecteur canonique, SHA-256 pour les
  liaisons d’intégrité et SQLite pour les transactions. Respecter les
  schémas, encodages et droits propres à chaque usage. Une empreinte
  dépend de sa référence. Un format standard ne dispense pas de qualifier
  le composant qui l’interprète.

## Décisions historiques à conserver ou réviser

| Décision | Conserver | Révision proposée |
| --- | --- | --- |
| [D06-05](TARGET_ARCHITECTURE.md#d06-05--interfaces-et-dépendances) et [GAP-003](GAP_ANALYSIS.md#gap-003) | CLI, mandat sous autorité du code, interfaces typées, transports distincts, refus en cas d’isolement indisponible, Ollama local pour la consultation. | Rendre le contrat commun explicite pour l’identité de la capacité, l’aptitude, le résultat, la disponibilité et la référence de preuve. Les champs et effets propres à chaque transport gardent leur vérificateur. Comparer les dépendances sur les responsabilités effectivement remplacées. |
| [D06-06](TARGET_ARCHITECTURE.md#d06-06--contexte-mémoire-et-acquis) et [GAP-009](GAP_ANALYSIS.md#gap-009) | Autorités distinctes pour Knowledge, Memory, Context et Review. Skill Engine complet et Learning reportés. | Préciser le catalogue consultatif envisagé en R&D.7. Évaluer des documents de méthode au travers du lecteur Knowledge existant, avec versions, droits et budget de Context. Cette possibilité dépend d’un besoin répété et d’un gain indépendant. |
| [D06-07](TARGET_ARCHITECTURE.md#d06-07--qualification-et-responsabilité-dacceptation) | D/E/F, revue d’acceptation, évaluateur indépendant, qualification hôte par voie et portes W8. | Factoriser les épreuves invariantes et leurs oracles. Réutiliser un résultat de qualification quand ses préconditions, implémentations pertinentes et observables sont identiques et attestés. Les changements et les écarts de transport ont leurs propres épreuves. |
| [ADR 0003](../../architecture/adr/0003-recon-tool-relay.md) | Pour les voies actuellement supportées, le relais réutilise l’autorité HTTP et les reçus. Nmap garde sa voie réseau autorisée distincte. | Juger séparément le coût du handoff, l’intérêt de chaque dépendance native et les restrictions du contrat GET. Toute modification d’une frontière ferait l’objet d’un ADR et d’une qualification dédiée. |
| D06-01 à D06-04 et [ADR 0008](../../architecture/adr/0008-observability-lifecycle.md) | SQLite partagé, stores propriétaires, versions des writers, intégrité des références, lecture fédérée et retour sur copies. | Relier la preuve à sa génération dans le lecteur commun. Inscrire les réserves de performance F au bilan de comparaison, avec leurs périmètres. |

La roadmap plaçait l’étude Recon après la qualification individuelle de
ffuf. Cette revue documentaire démarre avant son achèvement. Les
réserves de la branche ffuf et la porte d’une éventuelle bascule
restent distinctes de cet arbitrage. [Roadmap](../../product/ROADMAP.md#dette-technique-et-revue-de-larchitecture-recon)

## Inventaire de la redondance

| Responsabilité observée | Preuve dans Argos | Décision proposée |
| --- | --- | --- |
| Rapprocher une étape Recon de ses reçus HTTP. | Le CLI parcourt les étapes, repère les références dupliquées et valide la calibration. L’API reconstruit un index d’étapes et effectue les mêmes vérifications de portée commune. La couverture du plan effectue sa propre jointure avec l’HTTP puis vérifie l’appartenance au groupe. Les trois appellent déjà `verify_stage_request` pour les mêmes liaisons. [CLI](../../../argos/backend/attack/recon/cli.py#L42) · [API](../../../argos/backend/api/routes/results.py#L151) · [Couverture](../../../argos/backend/attack/recon/context_execution.py#L37) · [Vérificateur](../../../argos/backend/attack/recon/evidence.py#L18) | **Redondance démontrée** pour le rapprochement des références et le contrôle de doublons dans une même portée, ainsi que l’appel de calibration CLI/API. Mutualiser la partie commune, en explicitant la portée entre runs et les motifs d’absence. Garder les assertions de plan et les règles de projection propres aux consommateurs. |
| Vérifier le snapshot Recon dans la consultation. | L’API lit `recon_runs` et compare ID et SHA. `ReconStore` possède le contrôle du snapshot et la vérification distincte des révisions et de leur tête. [API](../../../argos/backend/api/routes/results.py#L151) · [Store Recon](../../../argos/backend/attack/recon/store.py) | **Redondance démontrée** pour la lecture et le contrôle de l’instantané. Faire porter l’opération au domaine Recon. Déclarer explicitement le niveau de vérification, les formats anciens et la cohérence de la lecture dans la transaction courante. |
| Démarrer et surveiller une étape d’énumération. | Le pipeline et le plan contextuel appellent déjà `enumerate_paths`, qui rassemble le worker, le relais et le checkpoint. Ils relisent tous deux la configuration de mission dans leur prédicat d’activité, avec des règles d’arrêt et effets de journalisation propres. [Pipeline](../../../argos/backend/attack/recon/pipeline.py) · [Plan contextuel](../../../argos/backend/attack/recon/context_execution.py) | **Recouvrement partiel.** Inventorier la revalidation de configuration et ses erreurs. Garder la frontière de découverte, l’échéance contextuelle et les motifs d’arrêt. Maintenir les contrôles au point d’effet, même si la lecture de configuration est partagée. |
| Installer et confiner un outil. | `ToolRegistry` fournit déjà l’identité d’installation. `NetworkWorker` réemploie le superviseur de `OfflineWorker`. Le navigateur conserve son assemblage et sa politique propres. [Registre](../../../argos/backend/core/tool_registry.py) · [Worker réseau](../../../argos/backend/core/network_worker.py) · [Worker hors ligne](../../../argos/backend/core/isolated_worker.py) · [Navigateur](../../../argos/backend/core/browser_sandbox.py) | **Mutualisation existante.** Partager les diagnostics d’aptitude qui disent quelle précondition manque. Les permissions, quotas, arrêt et confinement propres à chaque voie gardent leurs points d’application. |
| Intégrer Gobuster et ffuf. | Le bootstrap a deux variantes. Le worker, le relais et la source des observations HTTP sont communs. Les précontrôles et la calibration ont des comportements propres, et la sélection du pipeline attribue actuellement des listes différentes. [Adaptateur](../../../argos/backend/attack/recon/tools.py) · [Relais](../../../argos/backend/attack/recon/relay.py) · [Qualification Gobuster](../../product/GOBUSTER_QUALIFICATION.md#état-hôte-et-conditions-de-clôture) | **Redondance fonctionnelle indéterminée.** L’intersection des observations se mesure à listes et conditions égales. La contribution marginale se mesure aussi sous les profils réels et sur les cas partiels. Le coût natif et la charge de maintenance de la dépendance entrent dans la décision. |
| Lire ou empreinter des données de preuve. | Le lecteur Nmap est déjà partagé par plusieurs voies. Web, Recon et consultation n’ont pas tous la même sérialisation ni les mêmes invariants. Par exemple, la sérialisation du contexte échappe les chevrons ouvrants et refuse les NaN. [Lecteur Nmap](../../../argos/backend/attack/pentest/nmap_reader.py) · [Reçus Web](../../../argos/backend/attack/web/receipts.py) · [Contexte](../../../argos/backend/consultation/context.py) | Conserver les vérificateurs des octets et versions. Mutualiser la lecture des métadonnées utiles aux consommateurs après vérification. Le retrait du parseur historique Nmap est le précédent documenté. [Bilan Nmap](../../product/NMAP_FINAL_CONSOLIDATION.md) |

## Application à la consultation et à la qualification

**Une lecture commune des faits vérifiés.** Dans le monolithe existant,
réutiliser les interfaces qui attestent le snapshot, le reçu HTTP et la
capture Nmap. Rapprocher les références dans le domaine producteur avant
la projection. Le résultat commun identifie le domaine, la version du
contrat et la référence de génération lorsqu’elle existe. Il indique
l’état et la portée réellement vérifiés, le motif d’indisponibilité et
la variante de lecture historique. Chaque projection applique ses
droits et son niveau d’expurgation. Les reçus restent liés aux
transactions propriétaires. Conserver les distinctions entre demande,
réponse, remise, effet et preuve de constat.

**Un contrat commun de qualification par capacité et par voie.** Réutiliser
la description existante de l’installation et la fiche d’aptitude pour
exposer famille de transport, dépendances épinglées, profil effectif,
limites attestées, état d’aptitude et périmètre des tests. La fiche de
qualification est une projection reconstruisible. L’unification de cette
lecture conserve les points de contrôle de périmètre, effets, quotas et
révocation à leur frontière d’exécution. Une précondition manquante
conserve le motif du refus. L’intégrité d’un reçu établi localement
dépend de sa référence propriétaire et de l’accès au store.

**Un catalogue de méthodes consultatif, si utile.** Essayer un petit corpus
de procédures de revue d’archives et de vérification de preuves, en
lecture seule, dans une collection Knowledge existante. Une entrée
déclare identité, révision, source, auteur ou responsable de revue, état
de publication et références citables. Context sélectionne des unités
à budget fixé sous les mêmes droits que le témoin. Une version retirée
cesse d’être proposée et reste résoluble pour les citations historiques
sur les copies et sous les droits applicables. La reprise revalide les
versions et les droits. Les métadonnées d’invocation, les ressources
exécutables et les connexions dynamiques illustrées par ARTEX resteraient
des frontières supplémentaires à évaluer. Le pilote documentaire
consomme uniquement des documents. Le stockage de Memory et le journal
de Review gardent leurs contrats. [Contrat consultatif](../../architecture/adr/0007-consultative-context.md)

## Dépendances et abstractions à justifier

| Candidat | Valeur établie et décision proposée | Condition de réouverture ou de retrait |
| --- | --- | --- |
| Mission Profile Engine autonome | Les profils existants ont des unités et des portées différentes. La valeur d’un moteur transversal, de nouveaux profils ou d’un store commun reste à établir. Préserver les profils livrés et retenir l’inventaire comme outil de diagnostic. | Un même conflit de résolution apparaît sur plusieurs parcours, avec une règle commune vérifiable. Parité des valeurs, motifs, droits et archives. [Inventaire](../../product/MISSION_PROFILE_ENGINE.md) |
| Resource & Wordlist Manager et installation automatique | Le registre, le catalogue et les diagnostics couvrent déjà des responsabilités distinctes. La valeur d’un gestionnaire combiné et d’une matrice native/conteneur supplémentaire reste à établir. | Échecs d’installation récurrents et réduction vérifiée des interventions et du temps de reprise à périmètre égal. |
| Harness tiers, registre dynamique et MCP | ARTEX montre la réutilisation d’une interface d’appel et d’une session Norma. Strix montre l’intérêt d’un dossier de run et de traces par tentative. Hermes montre les bénéfices et coûts des profils et extensions. Aucun gain de maintenance comparable n’a été démontré pour Argos. Conserver les interfaces locales déjà éprouvées, dont l’adaptateur Ollama consultatif. | Un problème récurrent de session ou d’intégration est documenté. Un essai isolé de lecture ou de consultation démontre un gain après prise en compte du cycle d’upgrade, de reprise, des licences et des frontières de données. Le protocole MCP est un contrat d’interopérabilité dont la valeur dépend d’un consommateur identifié. |
| Skill Engine complet et Learning | Le catalogue consultatif a un support existant dans Knowledge. Un moteur distinct, la promotion automatique, l’activation dynamique et la persistance supplémentaire n’ont aucun gain établi sur ce parcours. | Gain indépendant sur corpus de revue, droits et provenance vérifiés, retrait de version et retour démontrés. |
| Dual Graph, event store et base par mission | Les vues graphe et rapports peuvent lire les faits détenus par les domaines. L’autorité transactionnelle SQLite est établie et M4.3d.0-F conserve des réserves de performance. La valeur d’un second writer, d’un moteur de graphe ou d’une nouvelle topologie reste à établir sur les charges concernées. | Cas d’usage répétable, contention ou coût de requête mesurés, restauration et parité démontrées sur copies. Décompter les coûts de synchronisation, de migration et de retour. |
| Adaptateurs Gobuster et ffuf | Partage du worker et du relais établi. Redondance fonctionnelle encore indéterminée. Le retrait du parseur historique Nmap est un précédent déjà qualifié sur son périmètre. | Mesurer contribution marginale par voie, omissions, états partiels et coût total. Préserver les preuves, archives et profils annoncés avant toute modification du support. |

Pour chaque dépendance retenue, documenter responsable, version et licence,
origine et verrouillage, dépendances transitives pertinentes, droits
système, données reçues et destinataires, coût d’une mise à jour et de sa
qualification, procédure de retour et condition de retrait. Réutiliser les
verrous, manifestes et diagnostics existants pour cette information.
La séparation de session de Norma, celle du run dans Strix et les
extensions de Hermes éclairent ces coûts sans justifier un nouveau
composant par elles-mêmes. [ARTEX/Norma](../references/artex/EXECUTION_AND_TRUST.md) ·
[Strix](../references/strix/RECOMMENDATIONS.md) ·
[Hermes](../references/hermes/RECOMMENDATIONS.md)

## Comparaison des coûts

Les niveaux relatifs ci-dessous sont des hypothèses pour le même
périmètre livré. Le coût initial couvre l’implémentation et la transition.
Le coût récurrent couvre versions, installation, incidents, corrections
et extension du corpus. La qualification inclut les heures d’opérateur,
les variantes hôte et les preuves à revoir.

| Option | Développement initial | Maintenance récurrente | Qualification et arbitrage |
| --- | --- | --- | --- |
| A · Spécialisation actuelle | Faible. Préserve les contrats livrés et les parcours natifs. | Moyen à élevé. Rapprochements et diagnostics répliqués. Chaque nouveau cas oblige à retrouver les différents lecteurs et variantes. | Témoin nécessaire. Les preuves existantes restent réutilisables à leur périmètre. Mesurer le coût incrémental d’une évolution commune dans plusieurs consommateurs. |
| B · Monolithe modulaire par incréments | Moyen. Fixer les autorités et les interfaces dans les lots concernés. Le premier incrément commun porte sur la lecture et la qualification Recon. | Gain attendu sur l’entretien des contrôles et les changements qui traversent plusieurs consommateurs. Les transports gardent leurs propres coûts et versions de contrat. | Moyen à la transition. Exercer le tronc commun et les variantes affectées. Quantifier les économies de requalification sur une deuxième évolution documentée. **Option proposée.** |
| C · Dépendance de harness telle que Norma | Élevé. Intégration Go/Python, cycle de session, fournisseur, hooks, formats et compatibilité des versions. | Coût délégué sur le dialogue et les outils SDK. Coût additionnel de mise à jour, provenance, revue des fonctionnalités par défaut et exploitation du composant. | Élevé. Ajouter la frontière du SDK et son comportement en reprise aux portes des backends et des preuves. Aucun gain étayé pour la lecture de preuves Argos. |
| D · Reprise large d’un harness et de son modèle de données (ARTEX, Strix, Hermes) | Très élevé. Nouveaux contrats de session, de stockage, de confidentialité et de distribution, avec migration ou cohabitation. | Élevé et différent selon les dépendances, images et plugins. Les responsabilités de mandat et de preuve exigent encore un propriétaire et un opérateur identifiés. | Très élevé. Refaire la parité des données et des garanties. ARTEX fournit des mécanismes de preuve métier plus proches du besoin. Strix fournit des références de capture et des exports de run. Hermes fournit des reçus de tour et des frontières de profil. Ces périmètres demandent des comparaisons distinctes. |

Sur le même lot de changement, relever heures de développement et de
qualification, nombre de modules dépendants touchés, chemins de refus
et contextes hôte rejoués, versions à maintenir, interventions
opérateur et durée de restauration. Séparer temps par opération,
lecture froide et chaude, médiane/p95, RSS et octets, avec
dénominateurs et incertitude. Publier les coûts effectivement déplacés
vers un consommateur ou une dépendance. Pour le catalogue, mesurer
rappel d’assertions utiles, omissions, références erronées, tokens et
latence à corpus réservé et à sélection ou entrée contrôlée selon
l’ablation. Geler les seuils de gain et les enveloppes avant essai.
[Cadre existant](../../product/TOOL_QUALIFICATION_FRAMEWORK.md) ·
[Strix](../references/strix/RECOMMENDATIONS.md) ·
[Hermes](../references/hermes/RECOMMENDATIONS.md)

## Migration réversible

| Tranche soumise à arbitrage | Porte de sortie | Retour |
| --- | --- | --- |
| 0 · Établir le témoin | Épingler sources, profils, versions de règles, générations, droits de lecture et corpus. Inventorier appels CLI/API et lecteurs de couverture. Geler oracles indépendants et seuils. Réutiliser les témoins Nmap, Gobuster et D/E/F dans leurs périmètres. ffuf garde les verdicts de sa propre branche et de ses essais. | Les archives et témoins restent lisibles avec les lecteurs et writers compatibles recensés. |
| 1 · Comparer deux lecteurs en lecture seule sur copies | Rejouer les assertions de consultation avec et sans le rapprochement commun. Couvrir référence manquante, dupliquée ou étrangère, empreinte altérée, données partielles, version ancienne, échec de lecture et projection expurgée. Un oracle distinct contrôle les niveaux affichés. L’ancien lecteur sert de témoin de compatibilité. Toute divergence intentionnelle exige un arbitrage consigné. | Désactiver le lecteur comparatif. Le résultat parallèle reste dérivé, avec sa génération et son verdict. |
| 2 · Basculer un consommateur à la fois | Vérifier les champs, refus, erreurs et compteurs convenus dans le CLI, l’API et la couverture. Exiger zéro élargissement de droit, fuite, écriture inattendue ou perte de filiation. Comparer les coûts au témoin à garanties égales. Une voie qui change de contrat de sécurité doit repasser ses épreuves applicables, y compris d’hôte si concernée. | Sélectionner le lecteur précédent compatible sans rejouer d’effet. Si une évolution ultérieure exige un writer différent, protéger les écritures par la barrière D/E et restaurer sur copie vérifiée avant tout retour de données. Le retour pré-C.2 reste soumis aux incompatibilités documentées. |
| 3 · Simplifier après preuve | Supprimer les fragments redondants après inventaire des appelants, parité, revue des écarts et exercice de retour. Mesurer séparément la valeur hors ligne de chaque outil, à corpus apparié puis sous les profils livrés. Le catalogue consultatif peut être évalué indépendamment sur un lot autonome. | Conserver le commit de référence, le corpus et les lecteurs des formats historiques. Retirer le catalogue de la sélection en conservant la résolution des références attestées. |

### Critères mesurables par incrément

| Axe | Mesure et seuil d’acceptation proposé |
| --- | --- |
| Autorisation et isolation | 100 % des contrôles obligatoires de la matrice applicable réussis sur les versions et voies annoncées. Zéro accès ou effet hors mandat, dépassement de plafond signé ou exécution de repli. Une combinaison hôte non attestée ne peut être incluse dans le support annoncé. |
| Révocation et reprise | Zéro nouvel effet admis après prise en compte du retrait, zéro rejeu implicite et zéro tâche persistée comme réussie sans résultat attesté. Toutes les opérations interrompues dans le corpus sont réconciliées ou explicitement indéterminées. Mesurer délai d’arrêt et extinction des descendants face à l’enveloppe approuvée par voie. |
| Confidentialité | Zéro franchissement de portée ou canari privé dans les sorties publiques, journaux ordinaires et données destinées à un fournisseur non autorisé. Contrôler chaque surface et chaque destination inscrites dans la matrice. |
| Preuves et compatibilité | 100 % des assertions déterministes obligatoires satisfaites sur les versions supportées du corpus, zéro preuve altérée acceptée, zéro référence vérifiée perdue et zéro promotion d’un état inconnu. Correspondance exacte des champs publics stables et des empreintes attendues. Toute évolution intentionnelle possède sa version et son résultat de relecture. |
| Retour | Une bascule et un retour exercés sur chaque génération supportée affectée. La source conserve son empreinte en lecture seule. Pour une transition d’écriture, restaurer sur copie, comparer les preuves et vérifier le refus d’ouverture par un writer incompatible. |
| Simplicité et coût | Sur le même changement témoin, compter propriétaires de la règle, modules à modifier, variantes à requalifier, étapes d’installation, heures opérateur et délai de diagnostic. Une mutualisation doit réduire au moins un coût récurrent mesuré et aboutir à un seul propriétaire par règle partagée. Publier les coûts déplacés et le coût de migration. |
| Performance | Comparer temps de lecture froid/chaud, médiane, p95, RSS et octets persistés à garanties et unités égales. Appliquer les seuils déjà validés à leur périmètre. Pour un cas nouveau, geler avant la mesure la charge, les répétitions, la marge de régression et le plafond absolu justifiés par le témoin et le besoin opérateur. |

La mesure comprend les dénominateurs et l’état de chaque cas. Pour une
porte obligatoire, une mesure manquante, bloquée ou non concluante empêche
l’acceptation. Les critères d’intégrité et de sécurité sont éliminatoires.
Les budgets chiffrés d’un nouvel environnement
restent à arbitrer avant campagne. [Méthode](../../product/TOOL_QUALIFICATION_FRAMEWORK.md)

Le mainteneur tient le protocole et le dossier reproductible. L’opérateur
atteste les versions, copies et droits sur les données. Le réviseur
indépendant vérifie les oracles et la portée. Le responsable produit
arbitre les divergences et accepte chaque tranche. Les personnes et
seuils restent à fixer. Un résultat ignoré, bloqué ou non réalisé
conserve son statut. Les tests de contrat peuvent utiliser des
processus synthétiques et des archives autorisées. Les résultats
d’isolation, de révocation, de compatibilité hôte et de W8 gardent
leurs portes propres. [D/E/F](../../product/ROADMAP.md#séquence-de-consolidation-pentest) ·
[Cadre par outil](../../product/TOOL_QUALIFICATION_FRAMEWORK.md)

## Retraits justifiés et retraits conditionnels

- **Candidats justifiés par lecture du code.** Le contrôle local
  ID/empreinte du snapshot dans la consultation API et les boucles
  redondantes de détection de doublons et de rapprochement observation
  par observation peuvent disparaître après transfert au lecteur
  propriétaire et démonstration de parité. Supprimer des fragments
  ciblés préserve les consommateurs et leurs règles propres.
- **Candidat conditionnel.** Rendre Gobuster facultatif, ou retirer un
  adaptateur natif, exige une contribution marginale absente sur le
  périmètre promis, un gain de coût mesuré, une lecture historique
  préservée et une décision explicite sur le support. Les précontrôles,
  les droits et les états partiels entrent dans la comparaison.
- **Responsabilités distinctes.** Le relais et le runtime HTTP, les
  autorisations Web et TCP, le superviseur et le contrôle de réseau,
  les vérificateurs des producteurs et les projections consommateurs
  ont des invariants complémentaires. Les épreuves de contrôle
  répètent volontairement certaines validations à des frontières
  distinctes. Préserver ces contrôles.
- **Retrait déjà attesté.** Le parseur Nmap historique a été retiré
  après la bascule vers le lecteur canonique. Le bilan documente la
  réouverture native. Il sert de précédent pour les critères de
  retrait, à son périmètre. [Clôture Nmap](../../product/NMAP_FINAL_CONSOLIDATION.md)

L’arbitrage porte d’abord sur la mutualisation en lecture seule, la matrice
de consolidation des trois outils et le premier incrément de lecture. Une adoption de dépendance, un
changement de transport, une suppression d’adaptateur et toute évolution
d’un writer exigent chacun un dossier de décision propre.
