# ARTEX — Composants et maturité

## 1. Périmètre et niveau de preuve

Synthèse actualisée pour Argos V2, consolidant l'étude historique et les études complémentaires. Le corpus ARTEX est épinglé au commit `becc47a58fa8859274a9fcd5cd9e599173f5445b`. La dépendance Norma effectivement résolue est `BaaRai/Norma v0.4.12`, au commit `6f8b270a424f028cd4657b6a91dd92277b13163b`.

L'[étude initiale conservée dans l'archive V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/artex/COMPONENTS.md) reste la référence historique pour les comparaisons avec Argos V1. Le présent document décrit ARTEX ; les propositions pour Argos V2 sont centralisées dans [RECOMMENDATIONS.md](RECOMMENDATIONS.md).

| Niveau | Signification |
| --- | --- |
| Implémenté | Chemin logiciel et support identifiés dans le corpus étudié. |
| Documenté | Fonctionnement décrit par l'amont ; pas nécessairement vérifié intégralement dans le code. |
| Facultatif / expérimental | Fonction existante dont l'activation ou l'efficacité dépend du mode et de la configuration. |
| Tests présents | Assertions ou bancs lisibles dans les sources, sans présumer leur résultat. |
| Qualification rapportée | Résultat et méthode attribués à une source, dans un périmètre explicite. |
| Non démontré | Garantie, gain ou capacité que les sources examinées ne permettent pas d'établir. |

Ces niveaux sont indépendants. Aucun test ni benchmark n'a été exécuté dans le cadre de cette synthèse.

## 2. Socle technique et infrastructure agentique

| Composant | Responsabilité | Maturité et limites |
| --- | --- | --- |
| Serveur Go | API, assemblage des services, cycle de vie applicatif | Implémenté ; le serveur n'est pas un moteur distribué. |
| Norma SDK | Sessions, modèles, messages, outils et extensions génériques | Dépendance intégrée ; toutes les fonctions du SDK ne sont pas nécessairement utilisées. |
| Engine | Gestion du cycle de vie des travaux et interruptions | Implémenté ; reprise exacte des effets externes non démontrée. |
| Fournisseurs LLM | Adaptation des formats et gestion des profils | Implémenté ; interchangeabilité et parité des compteurs non démontrées. |
| Context | Contexte métier et conversationnel, compaction | Implémenté en plusieurs couches ; fidélité des résumés et gains de cache à mesurer. |
| Sessions | Historique des échanges et reprise de conversation | Implémenté ; transcript JSONL distinct de l'état métier. |

ARTEX emploie des rôles LLM spécialisés : Goals (objectifs), Planner (organisation des travaux), Worker (traitement), Main Agent (interaction) et Retester (réévaluation des constats). Engine et Norma sont des composants logiciels, pas des agents LLM supplémentaires. La présence de ces rôles ne démontre ni leur efficacité comparative ni leur isolation mutuelle.

**Études détaillées :** [Architecture générale](ARCHITECTURE_V0.md), [Norma SDK](NORMA_SDK.md), [Architecture des agents](AGENT_ARCHITECTURE.md).

## 3. État métier, double graphe et couverture

| Composant | Responsabilité | Support et limites |
| --- | --- | --- |
| Asset Graph | Inventaire des actifs et relations | PostgreSQL ; inventaire connu, non représentation exhaustive de l'environnement. |
| Exploration Graph | Historique des travaux et observations | PostgreSQL ; distinct des échanges LLM et de leur état technique. |
| Coverage Ledger | Conservation des informations de couverture et des lacunes | PostgreSQL ; les indications déclarées ne démontrent pas une couverture exhaustive. |
| Findings | Conservation des constats et de leurs statuts | PostgreSQL ; un constat enregistré n'est pas nécessairement vérifié. |
| Activity | Journal des activités métier | PostgreSQL ; la politique d'abandon de l'outbox après échec limite les garanties d'exhaustivité. |

Les deux graphes sont implémentés dans la base relationnelle, sans dépendance à une base graphe dédiée. Les ancres relient les données métier. Les migrations SQL sont numérotées et associées à des empreintes. L'état des processus, les transactions SQL et les fichiers restent des frontières distinctes.

**Étude détaillée :** [Double Graph & Coverage](DOUBLE_GRAPH.md). Voir aussi [schéma SQL](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/schema.sql) et [outbox](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/activity_outbox.go).

## 4. Outils, ressources et interopérabilité

| Composant | Responsabilité | Maturité et limites |
| --- | --- | --- |
| Programmes externes | Logiciels spécialisés et utilitaires embarqués dans l'image Docker | Présence vérifiée dans la recette ; installation et fonctionnement effectifs non testés ici. |
| Catalogue d'outils | Métadonnées, schémas et visibilité des interfaces | Implémenté ; visibilité, disponibilité et autorisation restent distinctes. |
| Import de résultats | Lecture de certains formats structurés | Support documenté ; aucune parité universelle avec tous les formats des outils. |
| MCP | Interopérabilité avec des services configurés | Intégré ; comportement et garanties dépendants du transport, du serveur et du déploiement. |
| Ressources | Bibliothèques de templates, documents et ressources associées | Versions et provenance à distinguer de celles des programmes. |

Le Dockerfile contient des dépendances explicitement versionnées, des vérifications d'empreintes et des contrôles de construction. Les dépendances indirectes, notamment celles de BBOT, ne sont pas intégralement inventoriées. La présence d'un programme dans l'image ne démontre ni sa disponibilité dans une installation native, ni une utilisation effective, ni son efficacité.

**Étude détaillée :** [Tools & MCP](TOOLS.md).

## 5. Connaissances, skills et mémoire

| Composant | Responsabilité | Support et limites |
| --- | --- | --- |
| Knowledge Pack | Taxonomies ATT&CK, WSTG, CWE | JSON embarqué ; 1 795 entrées au total selon le manifeste du 24 novembre 2026. |
| Knowledge Lookup | Consultation locale en lecture seule | Recherche exacte et lexicale implémentée ; pas de RAG vectoriel pour ce pack. |
| Skills | Instructions et ressources documentaires réutilisables | `SKILL.md`, front matter YAML, ressources facultatives ; registre fourni par Norma et gestion par ARTEX. |
| Skill Usage / Gaps | Observabilité des usages et besoins documentaires | PostgreSQL ; la fréquence d'usage n'établit pas l'efficacité des contenus. |
| Memory | Conservation d'informations persistantes | Norma fournit des primitives documentaires ; leur utilisation effective dépend de l'intégration. |
| Lessons | Conservation expérimentale d'enseignements et de leurs références | Tables PostgreSQL ; modes facultatifs, rétractation documentée, gain causal non démontré. |
| RSI sur le harness | Auto-amélioration des prompts, skills ou logiciels | Non implémenté d'après `RSI.md` ; ne pas confondre contrat futur et fonctionnalité disponible. |

Le pack Knowledge possède un manifeste de provenance, des licences et un générateur distinct de la consultation. Il ne contient pas une base CVE/NVD ou KEV dynamique. Les taxonomies ne constituent pas une procédure exhaustive. Les imports de skills sont soumis à des contrôles de format et de chemin ; aucun document tiers ne doit conférer de permission. La mémoire, les transcripts et les preuves ont des responsabilités différentes. La rétractation logique d'une leçon ne prouve pas l'effacement physique de toutes ses copies.

**Études détaillées :** [Knowledge & Skills](KNOWLEDGE_AND_SKILLS.md), [Memory & Lessons](MEMORY_AND_LESSONS.md).

## 6. Sécurité et frontières de confiance

| Composant | Responsabilité | Maturité et limites |
| --- | --- | --- |
| Intercept et Guard | Contrôles applicatifs et raccordement aux hooks | Implémentés ; garanties limitées aux chemins effectivement contrôlés. |
| Isolation et egress | Séparation des privilèges et contrôles réseau | Mécanismes distincts ; garanties dépendantes de la plateforme et de la configuration. |
| Frontière de données non fiables | Distinction entre données externes et instructions | Protection documentée ; résistance exhaustive aux injections non démontrée. |
| Secrets et accès | Authentification, contrôle des accès et protection des secrets | Implémentés sur les surfaces étudiées ; pas de garantie générale de multi-tenance. |
| Supply chain | Provenance, versions et vérification des dépendances | Contrôles présents ; audit complet des dépendances non réalisé. |

Le contrôle d'une destination à travers un proxy n'offre pas nécessairement la même garantie qu'une connexion directe. Les hooks et les permissions du SDK ne constituent pas à eux seuls une frontière d'isolation système. Les protections doivent être appréciées selon leur activation, leur couverture et leur indépendance vis-à-vis du modèle.

**Étude détaillée :** [Execution & Trust](EXECUTION_AND_TRUST.md).

## 7. Evidence, observabilité et restitution

| Composant | Responsabilité | Support et limites |
| --- | --- | --- |
| Traffic | Conservation du trafic observé | Stockage distinct des preuves sélectionnées ; confidentialité et rétention à qualifier. |
| Evidence | Conservation des preuves liées aux constats | Références PostgreSQL, contenus privés adressés par SHA-256 ; une empreinte ne démontre pas à elle seule l'authenticité. |
| LLM Recorder | Journalisation et télémétrie des modèles | Données d'usage, tailles et captures détaillées distinctes ; exhaustivité des compteurs non démontrée. |
| Logs | Diagnostic et activité | Stderr, buffers et PostgreSQL ; pertes possibles selon les producteurs et modes. |
| Reports | Restitution des constats et références de preuve | Markdown, CSV, JSON, ZIP selon la surface ; couverture limitée aux données incluses. |
| Archive Store | Archivage, restauration et stockage distant facultatif | Paquets et manifestes, état SQL, adaptateur S3 ; restauration complète sur tous les hôtes non démontrée. |

L'étude initiale a identifié des vérifications de contenu à l'écriture et à la lecture des preuves, ainsi que des scénarios de restauration sur fixtures. Elle relève aussi le risque de fichiers orphelins avant commit SQL et la compatibilité avec des rapports historiques sans attestation de version de preuve. Le trafic source, les références de preuve, les logs et les rapports ne doivent pas être assimilés.

**Étude détaillée :** [Observability & Lifecycle](OBSERVABILITY_LIFECYCLE.md).

## 8. Interfaces et déploiement

| Composant | Responsabilité | Maturité et limites |
| --- | --- | --- |
| API HTTP / SSE | Échanges avec la console opérateur | Implémenté ; contrôles propres aux routes. |
| Frontend | Console Next.js / React | Implémenté ; export statique ou embarquement dans le binaire. |
| CLI | Démarrage et administration du serveur | Implémenté ; ne démontre pas l'existence d'une suite CLI métier complète. |
| Configuration | Réglages, environnement, profils et clés | JSON, environnement et PostgreSQL ; conditions d'hébergement à distinguer. |
| Distribution | Images, scripts et workflows de publication | Recettes présentes ; aucune publication ni parité d'hôtes attribuée à ce SHA sans preuve. |

**Études détaillées :** [Architecture](ARCHITECTURE_V0.md), [Observability & Lifecycle](OBSERVABILITY_LIFECYCLE.md), [installation amont](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/INSTALL.md).

## 9. Tests, benchmarks et maturité globale

| Axe | Éléments identifiés | Réserve |
| --- | --- | --- |
| Qualité logicielle | Suites Go, Web, Python et intégration PostgreSQL | Tests présents ; résultats non exécutés ici, certains cas conditionnels. |
| Concurrence | Race detector sur un sous-ensemble des packages | Couverture non universelle. |
| Sécurité | Tests de frontières, intégrité et cas adversariaux | Ne constituent pas un audit complet. |
| Évaluation produit | Banc L3 et corpus Juice Shop ; support DrostBench documenté | Le protocole ne constitue pas un score publié. |
| Reproductibilité | Vérité terrain, versions de méthode et résultats conservables | Variabilité inter-exécutions et erreur possible du juge LLM reconnues. |

Les résultats rapportés dans l'étude historique concernent des périmètres précis, notamment une fixture de télémétrie du contexte et des scénarios d'archive avec PostgreSQL isolé et S3 simulé. Ils ne permettent pas d'attribuer une performance globale à ARTEX.

**Étude détaillée :** [Benchmarks & Performance](BENCHMARKS.md).

## 10. Lecture transversale et limites de la synthèse

ARTEX associe une infrastructure agentique généraliste, des services métier, une base relationnelle, des ressources documentaires et des mécanismes de preuve. Les appellations « Engine » utilisées lors de l'étude V1 désignent parfois des responsabilités réparties entre plusieurs packages, et non des moteurs autonomes.

Les points forts identifiés sont la séparation de ces responsabilités, la persistance métier, la provenance des connaissances et la traçabilité. Les limites principales concernent la dépendance au modèle et au SDK, les frontières de persistance, la variabilité des analyses, la confidentialité et les garanties liées au déploiement. Ces risques ne sont pas tous des défauts démontrés.

Cette synthèse ne constitue ni une certification de sécurité, ni un benchmark comparatif, ni une spécification de reproduction du produit. Les décisions Argos V2 restent dans [RECOMMENDATIONS.md](RECOMMENDATIONS.md), et l'index du corpus dans [README.md](README.md).
