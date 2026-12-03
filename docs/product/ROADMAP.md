# Argos — Roadmap de référence

Cette page porte les statuts et l’ordre des incréments. Le
[scope](SCOPE.md) décrit le périmètre produit. Le
[plan web](WEB_PENTEST_PLAN.md) organise la réalisation et le
[catalogue](WEB_CAPABILITIES.md) définit les capacités et preuves à construire.
Les documents des lots portent leurs tâches et bilans détaillés.

## Objectif et prochaine tâche

**Priorité active — [consolidation de Nmap, Gobuster et ffuf](#incréments-vers-larchitecture-cible).**
Le prochain travail porte sur les réserves de
[M4.3d.3 · Qualification de ffuf](RECON_V2.md#qualification-des-outils-et-consolidation-recon)
et sur la définition du périmètre commun à consolider.

L’[audit Nmap](NMAP_ADAPTER_QUALIFICATION.md) et les
[corrections M4.3d.1.1](NMAP_ADAPTER_QUALIFICATION.md#m43d11--qualification-des-corrections)
sont validés hors ligne. La [revue Nmap M4.3d.1.2](NMAP_CAPABILITY_REVIEW.md)
est validée sur le plan documentaire. La
[conception M4.3d.1.3](NMAP_EXTENDED_DATA_MODEL.md) est validée sur le plan
architectural. Le [lecteur M4.3d.1.4](NMAP_EXTENDED_XML_QUALIFICATION.md)
est validé hors ligne. Le [bilan de consolidation Nmap M4.3d.1.5](NMAP_CONSOLIDATION.md)
est validé sur son périmètre synthétique. La
[revue comparative M4.3d.1.6](NMAP_COVERAGE_REVIEW.md), l’ADR 0009 et les
principes du [cadre de qualification](TOOL_QUALIFICATION_FRAMEWORK.md)
sont validés sur le plan architectural. Les
[contrats et oracles M4.3d.1.7](NMAP_QUALIFICATION_CONTRACTS.md) sont
validés. Le [lecteur canonique M4.3d.1.8](NMAP_UNIFIED_READER.md) est
validé fonctionnellement hors ligne. La
[consolidation de performance M4.3d.1.8.1](NMAP_UNIFIED_READER_PERFORMANCE.md)
est validée fonctionnellement. L’[arbitrage et la préparation de la
migration M4.3d.1.8.2](NMAP_UNIFIED_READER_READINESS.md) emploient
`e00dc12` comme référence à garanties égales et isolent l’effet du
ramasse-miettes du banc. Le bilan et les seuils de .1.8.2 sont validés
hors ligne. La [parité de consultation M4.3d.1.9](NMAP_CONSULTATION_PARITY.md)
est validée fonctionnellement sur son périmètre synthétique. La
[couverture XML et NSE passive M4.3d.1.10](NMAP_XML_NSE_COVERAGE.md)
est validée sur son périmètre de lecture. La
[cartographie Nmap M4.3d.1.11](NMAP_APPLICATION_MAPPING.md) est validée
fonctionnellement sur son périmètre synthétique. Le
[bilan intégré .1.12](NMAP_INTEGRATED_QUALIFICATION.md) est validé
fonctionnellement sur son périmètre synthétique avec réserves
opérationnelles. Le [bilan final Nmap .1.13](NMAP_FINAL_CONSOLIDATION.md)
clôture Nmap sur son périmètre qualifié. Le scénario Quick a réussi
avant et après la bascule. Le reçu de révision 3 se rouvre sous
`4b2c4df`. Les trois voies de capture et la consultation partagent le
lecteur canonique. Le parseur historique a été retiré.

**M4.3d.2 — Gobuster est clôturé sur les fixtures locales WSL
qualifiées.** La [campagne opérateur](GOBUSTER_QUALIFICATION.md#état-hôte-et-conditions-de-clôture)
sur `d5b8223` a validé les huit cas. Les reçus et rapports ont été
revérifiés sur une archive privée hors Git. Les limites de qualification
restent consignées dans le lot. La
[branche ffuf à `88b72e2`](https://github.com/JN13012/argos/blob/88b72e26b5db748b37d535f2dedcd63c92a5aebf/docs/product/RECON_V2.md#proposition-de-cl%C3%B4ture-partielle-m43d3)
propose une clôture partielle et documente la restitution synthétique
ainsi que les réserves natives. Ce dossier appartient à sa branche de
qualification. La [cible d’architecture](../research/synthesis/ARCHITECTURE_REVIEW_V2.md)
est soumise à arbitrage.

**M4.3d.0 est clôturé fonctionnellement avec réserves de performance.**
SQLite partagé reste l’autorité. La migration vers une base par mission
est reportée. Les seuils de lecture à grande échelle restent ouverts.
[Bilan de clôture et dettes](../architecture/OBSERVABILITY_F_QUALIFICATION.md#validation-de-clôture)

[Recon V2](RECON_V2.md) a livré M4.1–M4.2d sur `main` au commit
`98228f2`, avec [CI verte](https://github.com/JN13012/argos/actions/runs/46148360775).
[M4.3a/b](RECON_V2.md#m43ab--qualification-quantitative-de-la-couverture)
est validé comme qualification partielle. [M4.3c](RECON_V2.md#m43c--restitution-et-traçabilité)
ajoute la classification par reçu et la traçabilité du plan vers la carte
sur `feat/m4-recon-coverage`. **M4.3d.0-A/B** est validé sur le plan
architectural avec l’[ADR 0008](../architecture/adr/0008-observability-lifecycle.md).
[C.1](../architecture/OBSERVABILITY_C1_QUALIFICATION.md) est validé
fonctionnellement sur archives Pentest et Web.
[C.1.1](../architecture/OBSERVABILITY_C11_PERFORMANCE.md) est validé
sur sorties équivalentes. [C.2](../architecture/OBSERVABILITY_C2_QUALIFICATION.md)
est validé fonctionnellement sur son périmètre testé, pour les refus HTTP,
les révisions Recon et les mesures de supervision couvertes. F reprend
le surcoût d’écriture Recon, la première page et la mémoire à grande
échelle et les limites des mesures natives. La campagne active des trois
laboratoires historiques, l’inventaire TCP actif et les sessions
authentifiées restent non qualifiés.

Première offre : **pentest web/API autonome, boîte noire externe depuis le CLI**.
La mission commence avec une URL ou un domaine, sans compte ni documentation.
Les comptes accessibles ou fournis enrichissent les tests. L’agent devra
explorer, choisir ses hypothèses, exécuter, vérifier et produire rapport/recontrôle
sans validation humaine entre les actions comprises dans sa configuration.

Le [premier rapport client W6](WEB_CLIENT_REPORT.md) est disponible en Markdown
à partir d’une exécution enregistrée, avec preuves, recontrôle et matrice de
couverture des 20 familles du catalogue Argos. La même matrice est disponible
en [JSON versionné](WEB_CLIENT_REPORT.md#export-json-de-la-couverture), avec
[comparaison hors ligne](WEB_CLIENT_REPORT.md#comparer-deux-exports) de deux
exports de la même exécution. Un [index des preuves HTTP](WEB_CLIENT_REPORT.md#index-des-preuves-http)
relie les reçus aux routes, navigations et contrôles enregistrés. La
[consultation d’un reçu](WEB_CLIENT_REPORT.md#consulter-un-reçu) permet de
vérifier son empreinte et d’afficher son résultat expurgé. La
[vérification d’un index archivé](WEB_CLIENT_REPORT.md#vérifier-un-index-archivé)
contrôle en une commande que l’index correspond aux preuves de l’exécution
dans la base privée. L’[export JSON des constats](WEB_CLIENT_REPORT.md#exporter-les-constats-pour-suivre-les-corrections)
fournit des identifiants stables, les preuves de la première confirmation
et le dernier recontrôle pour le suivi des corrections. La
[comparaison des constats](WEB_CLIENT_REPORT.md#comparer-les-constats-avant-et-après-un-recontrôle)
repère les changements d’état et les nouveaux recontrôles entre deux exports
de la même exécution. La [vérification groupée des exports](WEB_CLIENT_REPORT.md#vérifier-les-trois-exports-dun-rapport)
compare la couverture, les constats et l’index des preuves au même instantané
de la base privée, avant la remise du rapport.

**M2.7.1 validé localement : [fingerprinting et énumération consolidés](RECON_CONSOLIDATION.md)**,
après la [qualification M2.7](RECON_QUALIFICATION.md), sur
`feat/m27-recon-qualification`. Signaux génériques versionnés, calibration
partagée et arrêts explicites ; requalification 3.12/3.14 terminée avant livraison.
Les baselines M2.2 à M2.7 sont conservées. Intégration fast-forward et
publication de main autorisées pour M2.7.1 après validation, puis CI du SHA
poussé.

Les [fondations M3.1](M31_FOUNDATIONS.md) sont validées localement. Elles
couvrent le snapshot hors ligne (B), l'inventaire descriptif (C), le journal
opérateur (D) et la revue consultative compacte (E), après l'[audit
préalable](DECISION_ENGINE_AUDIT.md). Le moteur décisionnel autonome reste
non implémenté. [M3.2](M32_LOCAL_LLM_ANALYST.md) ajoute un analyste local
consultatif pour les missions archivées. Le [benchmark M3.2.1](M321_LOCAL_LLM_BENCHMARK.md)
est qualifié localement sur cinq modèles CUDA, avec des limites de pertinence
explicites et une recommandation consultative. Sa consolidation conserve durablement les traces privées et les modèles hors Git,
avec archivage complet des futurs essais ; intégré et publié sur main après
validations locales et CI verte. M3.3 est intégré sur main par fast-forward, avec CI verte :
[workflow de revue supervisée](M33_SUPERVISED_REVIEW.md), sans moteur autonome.
[M3.4](M34_MEMORY_ENGINE.md) est intégré sur main par fast-forward, avec
[CI verte](https://github.com/JN13012/argos/actions/runs/45694650557).
[M3.5-C.1](M351_DATA_ARCHITECTURE.md) centralise le stockage local et documente
sa migration.
[M3.5-E](M35_RETRIEVAL_BENCHMARK.md) qualifie localement FTS5, trois modèles
d'embeddings, RRF et trois moteurs exacts. La consolidation vérifie le
rejeu hors ligne, les licences et la séparation des installations Ollama.
Les choix du pilote restent provisoires. Les [fondations M3.5.1](KNOWLEDGE_ENGINE_SPEC.md)
implémentent le catalogue de sources et le stockage documentaire versionné et
cloisonné. M3.5.2 ajoute l'ingestion normalisée et trois découpages citables,
avec mesures sur le corpus MDN local. M3.5.3 ajoute les index SQL et FTS5
transactionnels et la recherche documentaire locale. M3.5.4 ajoute le cache
Float32, la recherche NumPy exacte et le routeur. V2 extractif et la maintenance documentaire ont été consolidés sur main en
M3.5.8. Le pilote génératif reste non qualifié.

**Dépendance des futurs parcours de session — W4.3c, formulaires et sessions.**
W4.3b apporte les redirections navigateur sous configuration v5 signée :
interception CDP de chaque saut, preuve avant remise, URL finale réelle et
plafonds. Le [lot W4.3](WEB_INTERACTIONS.md) et
[l'ADR](../architecture/adr/0002-browser-redirect-interception.md) portent les
contrats et limites. Les missions v1 à v4 gardent leurs représentations et
comportements ; v3/v4 continuent de refuser les 3xx au rendu. W4.3c doit ajouter
les actions de formulaire et les sessions anonymes puis identités séparées,
sans confondre une requête exécutée et une transaction métier vérifiée.

## Capacités disponibles et limites

| Capacité | État réel |
| --- | --- |
| CLI web | Configuration, activation, découverte HTML et navigateur (`browse`), arrêt/reprise explicite, `request`/`request-status`, status/report JSON, vérification et recontrôle du premier oracle |
| Runtime HTTP | GET/HEAD historique ; requêtes structurées anonymes v4 (GET/HEAD/OPTIONS/POST/PUT/PATCH/DELETE), méthodes/corps/en-têtes bornés, écritures explicites, tickets et preuves ; pas de sessions |
| Découverte HTML | Liens et paramètres observés, frontière persistante, raisons de refus et états partiels |
| Premier oracle web | Redirection externe pilotée par un paramètre découvert : référence, deux marqueurs et recontrôle ; impact métier à qualifier |
| Navigateur | Chromium → HTTP/TLS depuis le CLI ; redirections document/script/API en v5 avec preuve par saut, URL finale et liens DOM ; GET/HEAD, même origine, sans sessions |
| Reconnaissance par outils | [Pipeline Nmap → Gobuster → ffuf](WEB_RECON.md) validé localement sous Python 3.12/3.14 avec les vrais binaires ; énumération de chemins GET, extraction statique JavaScript/OpenAPI et provenance ; shell SPA distinct des soft 404, sans couverture universelle ; M2.1.1/M2.1.2 : registre administrateur, outils locaux isolés, `doctor`, lanceur et helpers permanents ; baseline locale renouvelée à découvertes identiques ; M2.2.1–3 : calibration SPA, inventaire web local et profils wordlists bornés, extraction statique priorisée et limites traçables ; qualification des profils et limites effectives documentées dans le lot recon (M2.2.4) |
| Cartographie réseau M2.3 | [Profils et inventaire TCP multi-hôtes explicites](NETWORK_RECON.md), validés sur fixtures et laboratoire TCP local IPv4/IPv6 ; mêmes jobs, preuves et worker isolé, sans expansion du scope ; limites et validation détaillées dans le lot |
| Fingerprinting M2.4 | [Identification passive et corrélation liées aux preuves](FINGERPRINTING.md), validées localement ; états et versions explicites, catalogue limité, aucun trafic ajouté par le moteur ; faux positifs/manques mesurés dans le lot |
| Cartographie applicative M2.5 | [Graphe hors ligne lié aux preuves](APPLICATION_MAPPING.md) : hôtes/services/applications, ressources, formulaires, API/méthodes/paramètres attestés ou déclarés, technologies, relations et consultation ; états et limites explicites, aucune nouvelle capacité active |
| Énumération contextuelle M2.6 | [Plans déterministes et couverture vérifiée](CONTEXTUAL_ENUMERATION.md), comparaison aux listes prédéfinies sur laboratoires locaux ; mêmes relais/workers et plafonds, aucun LLM ni expansion de scope |
| Qualification M2.7 | [Missions complètes comparées](RECON_QUALIFICATION.md) sur trois applications locales réelles, référentiels séparés ; validé localement sous 3.12/3.14 sur la branche, couverture limitée, variantes système absentes non qualifiées et aucune qualification universelle |
| Consolidation M2.7.1 | [Signaux génériques et calibration partagée](RECON_CONSOLIDATION.md), 6/7 technologies du référentiel commun reconnues ; quotas inchangés, anciennes projections conservées, versions et états partiels explicites |
| Fondations M3.1 | [Revue et contexte de mission](M31_FOUNDATIONS.md), qualifiés hors ligne sur trois archives ; journal des décisions explicites de l'opérateur |
| Mémoire consultative M3.4 | [Mémoire SQLite par UID/mission, recherche et contexte borné](M34_MEMORY_ENGINE.md), validé sur fixtures et trois archives, intégré sur main avec CI verte |
| Revue supervisée M3.3 | [Cycle persistant et validation opérateur](M33_SUPERVISED_REVIEW.md), qualifié hors ligne et sur trois archives via Ollama local ; intégré sur main et CI verte |
| Analyste local M3.2 | [Synthèse consultative sur preuves archivées](M32_LOCAL_LLM_ANALYST.md) via Ollama en boucle locale, avec références et états vérifiés |
| Autres outils web | ZAP, Nuclei, SQLmap et Katana restent des candidats sans adaptateur de mission livré |
| Agent autonome | Architecture conçue, aucune boucle d'exécution pilotée par un LLM |
| Restitution client | Premier export Markdown de la découverte et du contrôle existant ; rapport multi-familles à construire |
| OSINT / Nmap | CLI SIRENE livré ; Nmap réel exercé via le pipeline sur un laboratoire TCP local ; qualification externe/production encore ouverte |
| API et interface | M1.2/M1.3 : dashboard SOC responsive, recherche de missions, journal des transactions/preuves archivées et consultation locale en lecture seule des missions SQLite autorisées, ports Nmap, transactions HTTP et reçus vérifiés ; téléchargements de rapports explicitement configurés. Aucun lancement de mission depuis l’interface |
| Enum2Root / PromptLab | Références étudiées, sans intégration fonctionnelle complète |

**Argos n’effectue pas encore un pentest web complet.** Les nouveaux parcours
CLI relient réellement Chromium aux workers HTTP/TLS locaux et suivent une
page créée par JavaScript. Le bilan de validation W4.3b est détaillé dans le
[lot](WEB_INTERACTIONS.md#bilan-w43b) : 1 044 réussites sous chaque
interpréteur Python 3.12/3.14, dont 86 essais hôte activés. Ce bilan est une preuve
de régression/isolation datée, pas une mesure du taux
de failles détectées. Le corpus de 12 cas W1.2 est préparé, non exécuté.
Les résultats de CI distante ne sont pas revérifiés par cette mise à jour.

## Lots livrés et références

| Lot | Statut et référence |
| --- | --- |
| P0 | Validé localement ; [bilan de fiabilisation](FIABILISATION_P0.md) |
| P1.1–P1.4 | Livrés et qualifiés localement ; [exécution](EXECUTION_P1.md), [worker](WORKER_ISOLATION.md), [réseau](MISSION_NETWORK.md) |
| W1.1 / W1.3 | [Configuration](WEB_CONFIG.md) livrée ; [spécification HTTP](WEB_HTTP_EXECUTION.md) de référence |
| W1.2 | [Corpus préparé](../../benchmarks/web/README.md) ; images, témoins et notation encore à qualifier |
| W2.1–W2.3 | [Politique](WEB_HTTP_POLICY.md), [transport](WEB_HTTP_TRANSPORT.md) et [runtime HTTP](WEB_HTTP_RUNTIME.md) livrés et validés localement |
| W3.1–W3.2 | [CLI/découverte](WEB_CLI_DISCOVERY.md) et [oracle/recontrôle](WEB_OPEN_REDIRECT.md) livrés et validés localement |
| W4.1 | [Navigateur isolé](WEB_BROWSER_WORKER.md) livré et qualifié sur les fixtures décrites, sans ouverture aux missions CLI |

## Incréments vers l’architecture cible

La stratégie de développement passe du MVP à des incréments durables
de la [cible proposée](../research/synthesis/ARCHITECTURE_REVIEW_V2.md#architecture-cible).
Chaque incrément possède une entrée utilisable, un périmètre annoncé,
des garanties vérifiables, des preuves et un retour exercé. Les lots
existants portent le détail des travaux et les dossiers de preuve.
La qualification et la restitution accompagnent chaque incrément.

| Ordre | Incrément et résultat | Porte de sortie |
| --- | --- | --- |
| 1 · Qualification individuelle | Consolider le périmètre qualifié Nmap et Gobuster et instruire les réserves ffuf dans M4.3d.3. Établir la matrice commune outil, version, voie, profil et hôte. | Verdict explicite par épreuve et combinaison. Pour chaque voie annoncée, 100 % des contrôles obligatoires passent et les preuves sont relisibles. Les variantes bloquées ou non essayées restent identifiées. |
| 2 · Consolidation Recon V2 M4.3d | Figer le contrat de lecture des observations et de leur filiation, aligner la restitution des trois outils et mesurer l’apport et le coût de chaque dépendance sur les corpus comparables. Lever uniquement les divergences démontrées. | Parité des champs stables et des références sur le corpus gelé. Zéro perte d’une preuve vérifiée et zéro promotion d’un état inconnu. Retour sur copies exercé. Les décisions de support documentent leur périmètre et leur coût de qualification. |
| 3 · Incréments Web/API | Étendre les parcours du [plan Web](WEB_PENTEST_PLAN.md) selon leurs dépendances en réutilisant les frontières et preuves consolidées. Des travaux indépendants peuvent être préparés pendant Recon. | Chaque périmètre livré passe ses portes W6 de restitution et les contrôles de politique et de confidentialité applicables. Tout nouvel outil attend la clôture de la consolidation des trois outils et un besoin qualifié dans un lot existant. |
| 4 · Qualification et exploitation | Étendre les dossiers W8 puis W9 avec installation reproductible, gestion des secrets, conservation et restauration contrôlée. | Corpus et revue indépendants pour W8, reprise et support démontrés pour le périmètre annoncé en W9. Les limites des lots antérieurs restent attribuées à leur version. |

Les [critères mesurables](../research/synthesis/ARCHITECTURE_REVIEW_V2.md#critères-mesurables-par-incrément)
complètent le [cadre de qualification](TOOL_QUALIFICATION_FRAMEWORK.md)
par les contrôles de compatibilité, de coût et de retour. Un ADR
consigne les arbitrages d’architecture adoptés. Les résultats
historiques et les décisions de support conservent leurs référents.

## Séquence de consolidation Pentest

Ce tableau rattache les dossiers historiques et les lots aux écarts R&D.
L’[ordre actif](#incréments-vers-larchitecture-cible) est défini ci-dessus.
Les critères détaillés sont dans les documents de lot liés. Les GAP
désignent les écarts de la [grille R&D.5](../research/synthesis/GAP_ANALYSIS.md#matrice-des-écarts).
Un rattachement identifie le lot qui traite la part de l’écart indiquée.
La validation documentaire R&D n’est pas une qualification d’exécution.

| Rang et chantier | Dépendances et état | Porte de sortie et GAP |
| --- | --- | --- |
| 1 · M4.3d.0-D | C.1/C.1.1/C.2 et ADR 0008. **Validé sur son périmètre testé.** [Qualification](../architecture/OBSERVABILITY_D_QUALIFICATION.md). | [Inventaire en lecture seule](RECON_V2.md#m43d0--observabilité-et-cycle-de-vie), avec verdicts de compatibilité distincts et protections. [004](../research/synthesis/GAP_ANALYSIS.md#gap-004), [005](../research/synthesis/GAP_ANALYSIS.md#gap-005), [007](../research/synthesis/GAP_ANALYSIS.md#gap-007), [012](../research/synthesis/GAP_ANALYSIS.md#gap-012), [013](../research/synthesis/GAP_ANALYSIS.md#gap-013), [016](../research/synthesis/GAP_ANALYSIS.md#gap-016). |
| 2 · M4.3d.0-E | **Validé sur son périmètre testé.** [Qualification et limite du pilote](../architecture/OBSERVABILITY_E_QUALIFICATION.md). | [Archive, restauration et retour](RECON_V2.md#m43d0--observabilité-et-cycle-de-vie). Fermeture, invariants propriétaires et parité. [004](../research/synthesis/GAP_ANALYSIS.md#gap-004), [005](../research/synthesis/GAP_ANALYSIS.md#gap-005), [007](../research/synthesis/GAP_ANALYSIS.md#gap-007), [008](../research/synthesis/GAP_ANALYSIS.md#gap-008), [013](../research/synthesis/GAP_ANALYSIS.md#gap-013), [014](../research/synthesis/GAP_ANALYSIS.md#gap-014), [019](../research/synthesis/GAP_ANALYSIS.md#gap-019). |
| 3 · M4.3d.0-F | **Validé fonctionnellement avec réserves de performance.** [Bilan](../architecture/OBSERVABILITY_F_QUALIFICATION.md). SQLite partagé reste la référence. | [Qualification transversale et performances](RECON_V2.md#m43d0--observabilité-et-cycle-de-vie), avec témoins historiques, mesures natives et incertitude. [004](../research/synthesis/GAP_ANALYSIS.md#gap-004), [011](../research/synthesis/GAP_ANALYSIS.md#gap-011), [012](../research/synthesis/GAP_ANALYSIS.md#gap-012), [016](../research/synthesis/GAP_ANALYSIS.md#gap-016), [017](../research/synthesis/GAP_ANALYSIS.md#gap-017), [018](../research/synthesis/GAP_ANALYSIS.md#gap-018), [019](../research/synthesis/GAP_ANALYSIS.md#gap-019). |
| 4 · M4.3d.1 à M4.3d.3 — Qualification individuelle des outils | **Audit et M4.3d.1.1 validés hors ligne.** [Matrice et résultats](NMAP_ADAPTER_QUALIFICATION.md). [M4.3d.1.2](NMAP_CAPABILITY_REVIEW.md) **validé sur le plan documentaire**. [M4.3d.1.3](NMAP_EXTENDED_DATA_MODEL.md) **validé sur le plan architectural**. [M4.3d.1.4](NMAP_EXTENDED_XML_QUALIFICATION.md) **validé hors ligne**. [M4.3d.1.5](NMAP_CONSOLIDATION.md) **validé sur archives synthétiques**. [M4.3d.1.6](NMAP_COVERAGE_REVIEW.md) **architecture validée**. [M4.3d.1.7](NMAP_QUALIFICATION_CONTRACTS.md) **contrats, oracles et seuils validés**. [M4.3d.1.8](NMAP_UNIFIED_READER.md) **validé fonctionnellement hors ligne**. [M4.3d.1.8.1](NMAP_UNIFIED_READER_PERFORMANCE.md) **validé fonctionnellement hors ligne**. [M4.3d.1.8.2](NMAP_UNIFIED_READER_READINESS.md) **validé hors ligne, seuils atteints**. [M4.3d.1.9](NMAP_CONSULTATION_PARITY.md) **validé fonctionnellement sur son périmètre synthétique**. [M4.3d.1.10](NMAP_XML_NSE_COVERAGE.md) **validé sur son périmètre de lecture**. [M4.3d.1.11](NMAP_APPLICATION_MAPPING.md) **validé fonctionnellement sur son périmètre synthétique**. [M4.3d.1.12](NMAP_INTEGRATED_QUALIFICATION.md) **validé synthétiquement avec réserves opérationnelles**. [M4.3d.1.13](NMAP_FINAL_CONSOLIDATION.md) **Nmap clôturé sur son périmètre qualifié**. Quick post-bascule, réouverture native et retrait du parseur historique vérifiés. **M4.3d.2 — Gobuster clôturé sur les fixtures WSL.** [Campagne native, archive et réserves](GOBUSTER_QUALIFICATION.md#état-hôte-et-conditions-de-clôture). **M4.3d.3 — ffuf** en clôture partielle proposée sur sa branche, réserves natives ouvertes. | [Qualification individuelle](RECON_V2.md#qualification-des-outils-et-consolidation-recon). Isoler l’apport et le coût par outil, vérifier refus, révocation et isolation par voie. [002](../research/synthesis/GAP_ANALYSIS.md#gap-002), [003](../research/synthesis/GAP_ANALYSIS.md#gap-003), [016](../research/synthesis/GAP_ANALYSIS.md#gap-016), [017](../research/synthesis/GAP_ANALYSIS.md#gap-017). |
| 5 · Revue d’architecture | **Cible pérenne proposée pour arbitrage.** [Architecture Review V2](../research/synthesis/ARCHITECTURE_REVIEW_V2.md) · [Inventaire de profils](MISSION_PROFILE_ENGINE.md). | Responsabilités, dépendances et seuils d’incrément. La consolidation réutilise les profils livrés et mesure la valeur d’une éventuelle abstraction. |
| 6 · Recon V2 M4.3d | Témoins M4.3a/b/c, résultats des outils mobilisés et contrats de la V2 arbitrés. | [Consolidation Recon](RECON_V2.md#qualification-des-outils-et-consolidation-recon), omissions, états de couverture et filiation des preuves. [003](../research/synthesis/GAP_ANALYSIS.md#gap-003), [005](../research/synthesis/GAP_ANALYSIS.md#gap-005), [012](../research/synthesis/GAP_ANALYSIS.md#gap-012), [017](../research/synthesis/GAP_ANALYSIS.md#gap-017). |
| 7 · Première offre Pentest Web/API | [Ordre Web/API](#ordre-de-réalisation-restant). W1.2 et les cas Web qui ne dépendent pas de Recon peuvent être préparés pendant M4. Après consolidation Recon V2, les [études R&D rattachées à W7/W8](#études-rd-rattachées-à-w7w8) alimentent ces lots. | [Portes W8](WEB_PENTEST_PLAN.md#évaluation-et-portes-de-sortie) puis W9. [001](../research/synthesis/GAP_ANALYSIS.md#gap-001), [002](../research/synthesis/GAP_ANALYSIS.md#gap-002), [003](../research/synthesis/GAP_ANALYSIS.md#gap-003), [005](../research/synthesis/GAP_ANALYSIS.md#gap-005), [014](../research/synthesis/GAP_ANALYSIS.md#gap-014), [015](../research/synthesis/GAP_ANALYSIS.md#gap-015), [017](../research/synthesis/GAP_ANALYSIS.md#gap-017). |
| Appui · M3.x consultatif | Travaux bornés aux besoins démontrés, indépendants de la bascule de stockage. | [Frontières et qualification](../architecture/AGENTIC_CORE.md#memory-context-and-learning). Mesurer rappel, omissions, fidélité et coût. [006](../research/synthesis/GAP_ANALYSIS.md#gap-006), [007](../research/synthesis/GAP_ANALYSIS.md#gap-007), [008](../research/synthesis/GAP_ANALYSIS.md#gap-008), [011](../research/synthesis/GAP_ANALYSIS.md#gap-011). |
| Hors chemin critique · P3/P4 | Skill Engine complet hors chemin critique, Learning reporté. Catalogue documentaire facultatif avant la première offre si utilité démontrée. | [Conditions Skills/Learning](../architecture/AGENTIC_CORE.md#memory-context-and-learning). [009](../research/synthesis/GAP_ANALYSIS.md#gap-009), [010](../research/synthesis/GAP_ANALYSIS.md#gap-010). |

### Dette technique et revue de l’architecture Recon

La [revue V2](../research/synthesis/ARCHITECTURE_REVIEW_V2.md) propose
les frontières pérennes. Les résultats individuels alimenteront les
décisions de support, en tenant compte de
l’[inventaire des profils](MISSION_PROFILE_ENGINE.md).

#### Origine et dépendances des plafonds de listes

Le commit `caabc12` introduit les plafonds de **256 entrées uniques** et
**32 Kio** dans l’adaptateur commun Argos. L’[ADR du relais](../architecture/adr/0003-recon-tool-relay.md)
justifie l’entrée privée et l’exécution bornée. L’historique consulté ne
donne pas de mesure justifiant ces deux valeurs, ni de limite native
Gobuster ou ffuf qui les impose. `8712219` les propage au catalogue et
aux profils, puis `1aaae6e` au plan contextuel.

| Couche | Limite actuelle et dépendance |
| --- | --- |
| Entrées de l’adaptateur | `words()` déduplique puis vérifie de 1 à 256 entrées et au plus 32 Kio sérialisés, saut de ligne compris. Le contrat impose des chemins relatifs littéraux, 200 caractères au plus par entrée et aucun segment de traversée. `load_words()` vérifie également 32 Kio sur le fichier **brut avant** décodage et déduplication. [Validateur et chargeur](../../argos/backend/attack/recon/tools.py#L82) |
| Catalogue et sélection | `analyze()` borne séparément le fichier source à 64 Mio et la lecture d’une ligne à 8 192 octets. L’inventaire évalue un extrait borné par défaut à 256 entrées et 32 Kio. Les profils sélectionnent dans l’ordre du fichier, normalisent un slash initial unique et appliquent leur plafond d’entrées ainsi que les 32 Kio. Les listes explicites peuvent être choisies en dehors des corpus configurés. En mode historique, elles empruntent un autre chargeur. Les deux voies convergent vers `words()`. [Catalogue et profils](../../argos/backend/attack/recon/wordlists.py) |
| Profils et CLI | Quick, Standard et Deep exposent 32/128/256 entrées par outil, avec des plafonds opérationnels de 150/1 000/5 000 requêtes et 900/1 800/7 200 s. Quick utilise les listes intégrées en l’absence de fichier explicite. Le mode historique sans profil applique ses limites de liste et le mandat signé. Le CLI annonce 256 entrées et estime les entrées par graine et outil avant tout trafic, ce qui exclut le coût des contrôles et les refus réels. [Sélection et enveloppes](../../argos/backend/attack/recon/wordlists.py) · [Plan CLI](../../argos/backend/attack/recon/cli.py#L407) |
| Plan contextuel | La compilation applique le plafond d’entrées du profil et les 32 Kio à chaque groupe graine/outil, avec des motifs distincts `tool_entry_limit` et `tool_wordlist_bytes`. S’y ajoutent les plafonds de 2 048 candidats considérés, jusqu’à 512 sélectionnés et 8 192 demandes historiques. La réservation conservatrice compte quatre demandes par groupe en plus des entrées. Le lecteur recompile le plan archivé avec les règles courantes. Une modification implicite des règles peut donc changer le verdict de relecture d’un plan existant. [Compilation et relecture](../../argos/backend/attack/recon/context_plan.py) |
| Transmission privée et worker | L’adaptateur vérifie à nouveau la sélection et remet un JSON privé au worker. Le plafond de **64 Kio porte sur le JSON complet**, y compris les métadonnées et la syntaxe JSON. Le bootstrap écrit dans un tmpfs privé de 8 Mio par défaut, dont la borne est distincte. Les plafonds du worker, dont 120 s et ses quotas de ressources, s’appliquent en plus des limites propres aux outils et à leurs échanges HTTP. [Transport](../../argos/backend/core/network_worker.py#L147) · [Worker](../../argos/backend/attack/recon/tools.py#L107) |
| Relais, exécution et couverture | Le pipeline monte aujourd’hui les deux outils, par graine et en un passage. Le relais borne chaque étape à `len(entries) + 4`, contrôles compris, et chaque demande réseau garde son ticket HTTP. Le filtre de calibration borne séparément les longueurs retenues à quatre. Le plan contextuel contrôle les entrées admises et la couverture vérifie les reçus du groupe. La frontière, l’échéance, le débit et les budgets de requêtes et de preuves peuvent arrêter le travail avant la fin de la liste. Une entrée retenue, une demande admise, une réponse disponible et une remise sont des états distincts. [Pipeline](../../argos/backend/attack/recon/pipeline.py) · [Relais](../../argos/backend/attack/recon/relay.py) · [Couverture contextuelle](../../argos/backend/attack/recon/context_execution.py) |
| Archivage et consommateurs | La sélection et le profil lient l’identité de la source, le nombre d’entrées et des empreintes. Le SHA du texte de la sélection, avec fins de ligne, et le digest canonique du groupe stocké ont des représentations différentes. Les rapports CLI et API, l’interface de résultats et les bancs consomment les compteurs ou les empreintes des étapes. Vérifier la compatibilité des snapshots, des plans versionnés et des reçus avant toute modification. Les [tests de profils](../../tests/test_recon_wordlists.py), [de l’adaptateur](../../tests/test_recon.py) et [du plan](../../tests/test_context_plan.py) figent les comportements actuels. [Projection API](../../argos/backend/api/routes/results.py) · [Vue de résultats](../../argos/frontend/src/features/results/ResultsPanel.tsx) |

Les homonymes numériques utilisés pour les descripteurs du worker,
l’inventaire réseau, le fingerprinting ou la cartographie relèvent de
leurs contrats propres. Ils ne constituent pas le plafond des listes. Les mesures historiques
M2.2.4 montrent que le délai du worker et la frontière réduisent déjà
la couverture sous le plafond de sélection. Le témoin Deep élargi a
obtenu 48 réponses Gobuster pour 256 entrées sélectionnées. Ce résultat
ne justifie à lui seul aucune nouvelle valeur. [Bilan M2.2.4](WEB_RECON.md#m224--couverture-effective)

#### Évolutions conditionnées par les résultats

- Étudier le support de Gobuster et de ffuf à partir des contributions
  et coûts appariés. Maintenir les archives, les droits et la restitution
  des profils annoncés avant toute évolution de support.
- Conserver les plafonds existants jusqu’à caractérisation consolidée
  de leurs dépendances, de leur effet sur les profils et de la capacité
  de relecture des plans. Distinguer limites techniques, budgets
  opératoires et droits signés.
- Reporter l’intégration de BBOT, Katana et de tout nouvel outil après
  consolidation des trois outils livrés. Le dossier d’un futur candidat
  identifiera le besoin, l’apport vérifié et le coût de maintien.
- Garder le registre et le catalogue existants pour l’aptitude,
  l’intégrité et la provenance. Un gestionnaire transversal de ressources,
  un moteur de profils et de nouveaux profils restent des
  [candidats à justifier](../research/synthesis/ARCHITECTURE_REVIEW_V2.md#dépendances-et-abstractions-à-justifier).

## Ordre de réalisation restant

| Lot | Statut | Livrable observable et critère de sortie |
| --- | --- | --- |
| W4.2a | Validé localement | Configuration v3, budgets et états navigateur ; anciennes configurations et signatures inchangées, aucun trafic ajouté |
| W4.2b | Validé localement | Relais vers le runtime HTTP, ticket par ressource, remise après commit et deadlines ; panne de preuve = aucune remise au navigateur |
| W4.2c | Validé localement | Commande `browse`, frontière DOM/API, provenance et vues ; chaîne HTML → JS → API → lien dynamique sur HTTP/TLS réel, avec arrêt/reprise testés |
| W4.3a | Validé localement | Requêtes structurées anonymes, v4 signée, limites et écritures explicites, preuves et consultation CLI ; HTTP/TLS, arrêt et récupération sans replay |
| W4.3b | Validé localement | Interception de chaque redirection navigateur, URL visible exacte, périmètre, cycles, budgets et preuve par saut |
| W4.3c | À détailler | Actions de formulaire et sessions anonymes puis identités optionnelles séparées ; parcours, reprise et nettoyage sans fuite |
| W5.1 + W6 initial | [Rapport et matrice par famille validés localement](WEB_CLIENT_REPORT.md#matrice-de-couverture-w51) | Restituer les observations, les contrôles et les lacunes par famille. Le registre détaillé des cas reste à étendre. |
| W5.2–W5.3 + W6 | À détailler | Premier ensemble anonyme multi-familles puis accès/sessions/API selon les identités disponibles ; témoins corrigés, effet reproduit et rapport utile |
| W7 · premier incrément | À détailler après les premiers cas W5/W6 | Périmètre initial limité aux capacités vérifiées, sous les contrats durables de mandat, de preuve, d’arrêt et de reprise |
| W5.4–W5.6 + W6/W7 | À détailler | Fichiers, traitements serveur, SSRF/XXE, logique métier et approfondissements ; enrichir le catalogue et l’agent avec mesures par famille |
| W8 | [M2.0/M2.0.1 : évaluateur minimal et première mesure Juice Shop isolée localement](../../benchmarks/web/README.md#m201--première-mesure-locale-23-novembre-2026) ; isolation complète à qualifier | Image OCI figée, états avant/après, mesures distinctes recon/constats/delta officiel, exports JSON/HTML et filtre testé ; corpus complet, témoins corrigés et comparaison experte restent à faire |
| W9 | À faire après W8 | Livraison opérable, installation/secrets, rétention, sauvegarde/restauration, support et pilotes clients ; périmètre annoncé conforme aux capacités démontrées |

W4.3c précède les cas qui dépendent de sessions et d’identités, dont
W5.3. W1.2 fournit les témoins corrigés et le corpus réservé avant W8.
Le premier incrément W7 s’appuie sur les premiers cas W5/W6 vérifiés et un protocole W8
gelé. W8 qualifie la tranche annoncée avec revue experte indépendante.
W9 prépare l’offre opérable une fois cette qualification obtenue.

W6 et l’évaluation accompagnent chaque capacité. W7 n’attend pas un catalogue
exhaustif ; son premier périmètre reste limité aux capacités réellement
vérifiées. Préparer un lot dépendant ne le déclare pas exécutable. Après la consolidation de
Nmap, Gobuster et ffuf, une nouvelle intégration d’outil s’inscrit
dans le lot W5 concerné avec son dossier de qualification.

### Études R&D rattachées à W7/W8

Les études d’ARTEX, Norma, Strix et Hermes fournissent le
[référentiel de comparaison](../research/synthesis/ARCHITECTURE_REVIEW_V2.md#dépendances-et-abstractions-à-justifier).
Une étude de harness, de MCP ou de double graphe se réouvre si un
besoin mesuré la justifie, avec un témoin et un coût de maintenance.
Les résultats rejoignent les lots concernés et leurs portes de sortie.

## Travaux complémentaires et extensions

- **W0/P1.5** : qualification Nmap réelle, installation et revue du socle.
  Les contrôles nécessaires à une capacité web restent obligatoires ; le
  complément Nmap ne bloque pas une tranche HTTP indépendante.
- **P2 API/UI** : après le parcours CLI validé. Réutiliser les mêmes services,
  ajouter identités, accès aux missions et séparation des données ; requis
  avant une offre en libre-service multi-utilisateur.
- **A1–A5** : noms historiques des fonctions agent. Connaissance/outils/état
  correspondent à W1–W6, autonomie à W7 et mesure à W8. Aucun second backlog.
- **Extensions produit** : OSINT élargi, infrastructure/AD, cloud, DEFEND/GRC,
  sécurité des LLM, délégation multi-agent, SOC, Forensic et Incident Response
  après la finalisation de la première offre Pentest Web/API. Les fondations existantes restent conservées.

## Sens des statuts

- `Préparé` : résultat, dépendances et critères écrits ; pas une implémentation.
- `En cours` : travail d’implémentation effectivement commencé.
- `Validé localement` : code et essais indiqués dans le lot ; limites déclarées.
- `Qualifié sur ...` : environnement et protocole précisément nommés, jamais
  qualification universelle déduite d’une fixture.
- `Bloqué` : raison et dépendance explicites ; ne signifie pas « sûr » ou « terminé ».

À chaque livraison : mettre à jour la ligne concernée, le bilan du lot et les
contrats ou références affectés. Les critères professionnels et métriques
restent au [plan web](WEB_PENTEST_PLAN.md), le contrat de restitution au
[lot rapport client](WEB_CLIENT_REPORT.md). Les seuils proposés ne constituent pas
une certification de niveau senior ni une promesse commerciale déjà tenue.


## M3.5 — Connaissances et RAG

| Étape | Statut | Porte d'acceptation |
| --- | --- | --- |
| M3.5.1 Fondations | Implémentées dans main, qualification locale | Identité et permissions, cycle de vie, intégrité et reprise transactionnelle sous Python 3.12 et 3.14. |
| M3.5.2 Ingestion et fragments | Implémentés dans main, qualification locale | Migration SQLite v2, trois formats et stratégies, repères de citation, transactions et mesures sur corpus local. |
| M3.5.3 SQL exact et FTS5 | Implémentés dans main, qualification locale | Migration v3, retraits transactionnels, cloisonnement, citations, corpus historique MDN et charge de 100 000 fragments. |
| M3.5.4 Embeddings et NumPy | Implémentés dans main, qualification locale | Migration v4, cache par collection et espace, reprise, MDN historique, abstention calibrée, repli lexical et 100 000 vecteurs synthétiques. |
| M3.5.4.1 Performance vectorielle | Implémentée dans main, qualification locale | Vue NumPy par génération, lectures concurrentes, retrait et mesures 512D et 768D jusqu'à 100 000 vecteurs. |
| M3.5.5 Contexte et revue V2 | Implémentés dans main, qualification locale limitée | Assemblage et restitution extractive, validation des citations, compatibilité V1, interruption et mesures sur les deux runtimes Ollama. |
| M3.5.6 Qualification du pilote | [Exécutée localement](M356_RAG_EVALUATION.md), pilote génératif non accepté | 115 cas appariés et trois archives réelles. Gain RAG, absence de gain mémoire et portes de qualité générative manquées. |
| M3.5.6.1 Fiabilité de l’analyse | [Exécutée localement](M3561_RAG_RELIABILITY.md), pilote génératif non accepté | Appui typé et abstention stricte. Les verdicts utiles et la précision des citations reculent sur le jeu de stress indépendant. |
| M3.5.6.2 Appui par proposition | [Exécuté localement](M3562_PROPOSITION_VALIDATION.md), pilote génératif non qualifié | V2 déterministe résout 5 des 11 cas répondables, tous exacts. Les questions libres, la précision des citations et l’abstention restent à qualifier. |
| M3.5.7 Maintenance documentaire | [Livrée et qualifiée localement](M357_KNOWLEDGE_MAINTENANCE.md) | Obsidian sur fixtures, lots transactionnels et synchronisation publique simulée. Fournisseurs réels reportés. |
| M3.5.8 Consolidation | Consolidation intégrée dans main, [bilan local](M358_KNOWLEDGE_CONSOLIDATION.md) | Parcours extractif complet, reprise des schémas v1 à v6, non-régression V1 et contrôles de confidentialité. Le pilote génératif reste non qualifié. |
| M3.5.9 Qualification intégrée | [Bilan local](M359_WORKFLOW_QUALIFICATION.md) | Intégrité et comparaison A–F sur trois archives, reprise sur fixtures et anomalies de restitution. |
| M3.5.10 Fiabilité intégrée | Clôture technique sur main, [bilan local](M3510_WORKFLOW_RELIABILITY.md). Utilité consultative encore ouverte | Persistance privée V2, cycle de tentative, comparaison avant/après et diagnostic de sélection. |

## Dépendances M3 et W0–W9

| Priorité | Dépendance et livrable |
| --- | --- |
| P0 | M3.5.9 s'appuie sur W0–W4 livrés, les exports W6, et M3.1–M3.5.8. W1.2 et W8 fournissent la discipline de mesure indépendante. W4.3c reste hors du chemin critique de cette qualification. |
| P1 | M3.5.10 traite les ruptures de restitution et de suivi des échecs M3.5.9. Les compléments W0/P1.5 concernent les chemins effectivement mobilisés. |
| P2 | Consolider les référentiels W1.2/W8 et la restitution W6. Les parcours authentifiés de W5.3 dépendent de W4.3c. W7 reste une cible dépendante de W5/W6 vérifiés et d'un protocole W8 gelé. |
| P3 | Skill Engine complet hors chemin critique. Un catalogue documentaire versionné et consultatif peut être retenu avant la première offre selon les [critères d’utilité et de provenance](../architecture/AGENTIC_CORE.md#memory-context-and-learning). |
| P4 | Learning Engine reporté. Réexamen après la première offre et selon les [conditions d’évaluation et de retrait](../architecture/AGENTIC_CORE.md#memory-context-and-learning). |
