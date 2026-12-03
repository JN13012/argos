# ARTEX — Recommandations pour Argos V2

**Date :** 3 décembre 2026. **Statut :** synthèse R&D soumise à validation, non spécification d'implémentation.

## 1. Périmètre et méthode

Cette synthèse consolide les sept études complémentaires sur ARTEX (`becc47a58fa8859274a9fcd5cd9e599173f5445b`) et Norma (`6f8b270a424f028cd4657b6a91dd92277b13163b`, v0.4.12), ainsi que les études historiques d'architecture, d'observabilité et de sécurité. Elle remplace la synthèse V1 dans le dossier courant ; [la version historique demeure disponible dans l'archive V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/artex/RECOMMENDATIONS.md).

Les conclusions distinguent les observations statiques des propositions pour Argos. Aucun test ou benchmark n'a été exécuté. La présence d'un composant dans ARTEX ne démontre ni sa supériorité ni l'intérêt de le reproduire.

## 2. Principe directeur

Conserver la stack Python, LangChain, LangGraph et PostgreSQL dans un monolithe modulaire. ARTEX est une référence de conception, non un modèle à reproduire intégralement. Privilégier les primitives des bibliothèques, le code Python simple et les responsabilités clairement délimitées. Éviter les moteurs propriétaires, les duplications d'état et les dépendances sans besoin démontré.

Les propositions concernent l'assistance documentaire, l'analyse défensive, la revue supervisée de résultats d'audits existants et la gestion des preuves. Les opérations à effets restent soumises aux garanties indépendantes décrites dans [SECURITY.md](../../../SECURITY.md).

## 3. Synthèse des recommandations

| Sujet | Recommandation | Justification et réserve |
| --- | --- | --- |
| Infrastructure agentique | Conserver LangChain et LangGraph | Réutilisation des primitives natives ; équivalence avec Norma non démontrée |
| Deep Agents | Conditionnel | Dépendance supplémentaire à justifier par un besoin concret |
| Rôles agentiques | Étudier avant de décider | La présence de cinq rôles ARTEX ne justifie pas cinq agents dans Argos |
| Double Graph | Retenir les deux représentations métier | Inventaire fourni et historique des analyses ; aucun moteur graphe dédié imposé |
| Coverage Ledger | Retenir le principe de restitution de la couverture | Distinguer travaux documentés, inconnues et limites ; pas de prétention à l'exhaustivité |
| Tools et MCP | Étudier les interfaces et formats | Interopérabilité, import de résultats, licences et provenance ; disponibilité distincte des permissions |
| Knowledge | Retenir un socle documentaire limité | ATT&CK, WSTG, CWE ; vérifier sources, versions et licences |
| Skills | Retenir Markdown + YAML | Documentation versionnée ; registre natif si adapté |
| RAG | Conditionnel | Recherche exacte ou lexicale suffisante pour les taxonomies |
| Memory | Réutiliser les mécanismes natifs | Distinguer transcript, contexte et mémoire durable |
| Lessons / RSI | Reporter | Gain non démontré ; risque de contamination de la mémoire |
| Evidence et rapports | Conserver | Provenance, intégrité, restitution des constats |
| Traffic et archives | Selon les besoins | Données sensibles, coûts de stockage et restauration |
| Sécurité | Transversale | Contrôles indépendants et proportionnés, non délégués au modèle |
| Benchmarks | Conserver et simplifier | Mesurer la qualité des analyses, sans infrastructure d'évaluation prématurée |

## 4. Framework et responsabilités agentiques

[Norma](NORMA_SDK.md) fournit à ARTEX des primitives de session, messages, fournisseurs, contexte, outils et extensions. Les responsabilités métier appartiennent à ARTEX, pas au SDK. Dans Argos, LangChain et LangGraph doivent être utilisés selon leurs contrats réels ; les garanties de persistance et de confidentialité restent à qualifier.

L'[étude des agents](AGENT_ARCHITECTURE.md) montre que Goals, Planner, Worker, Main Agent et Retester sont des rôles distincts de l'Engine et de Norma. Elle ne justifie pas une reproduction à l'identique. Pour la conception d'Argos, documenter d'abord les besoins d'interaction, de gestion des objectifs, d'organisation du travail documentaire, d'analyse et de revue des constats fournis. Déterminer ensuite si une fonction déterministe, un service applicatif ou un LLM est nécessaire. Le nombre de rôles LLM, leur topologie et la coordination restent ouverts. La valeur d'une séparation doit être mesurée sur des tâches documentaires contrôlées avant toute décision.

## 5. Données et traçabilité

L'[étude du double graphe](DOUBLE_GRAPH.md) confirme que les deux représentations métier d'ARTEX reposent sur PostgreSQL. Pour Argos, conserver les besoins distincts d'inventaire des actifs fournis par l'opérateur et d'historique des analyses documentaires. Le modèle relationnel définitif reste à concevoir. Ne pas ajouter Neo4j ou une autre base spécialisée sans besoin établi.

L'état technique de LangGraph, les échanges LLM, les données métier et les preuves ont des responsabilités différentes. Un checkpoint ne constitue pas un historique probant et un résumé ne remplace pas une preuve. La couverture doit être décrite avec son périmètre, sa provenance et ses limites ; une absence de constat n'établit pas l'absence de faiblesse.

[Evidence et observabilité](OBSERVABILITY_LIFECYCLE.md) : privilégier des preuves originales privées, des références vérifiables, des journaux distincts des rapports et une politique de rétention. Les décisions de stockage et de restauration doivent tenir compte des liens entre fichiers et données SQL. Les empreintes ne garantissent pas seules l'authenticité des données.

## 6. Outils, connaissances et mémoire

### Outils

L'[inventaire ARTEX](TOOLS.md) distingue les programmes externes, les primitives du SDK, les fonctions métier, MCP et les ressources documentaires. L'inventaire n'est pas une liste de dépendances Argos. Une étude séparée devra examiner les formats d'import, la qualité des résultats fournis, la maintenance, les licences et la reproductibilité, sans assimiler installation et autorisation. Ne pas recréer les fonctionnalités des bibliothèques ni ajouter des adaptateurs sans besoin concret.

### Knowledge et Skills

L'[étude des référentiels](KNOWLEDGE_AND_SKILLS.md) confirme l'intérêt d'un pack versionné : MITRE ATT&CK, OWASP WSTG et MITRE CWE. Le principe d'une consultation en lecture seule de définitions et références, comparable à `knowledge_lookup`, est à retenir pour les besoins documentaires. Une recherche exacte ou lexicale ne nécessite pas de RAG. Les Top 10 sont des synthèses non exhaustives, pas des limites de couverture. Les sources dynamiques (CVE/NVD, CISA KEV) et les référentiels spécialisés restent des extensions possibles selon les besoins. Respecter les licences propres aux corpus, distinctes de celle d'ARTEX.

Conserver le format `SKILL.md` avec métadonnées YAML pour les instructions documentaires approuvées. Le contenu, sa provenance et sa version importent davantage que la création d'un Skill Engine propriétaire. Les documents tiers ne confèrent aucune permission.

### Memory et Lessons

L'[étude Memory & Lessons](MEMORY_AND_LESSONS.md) distingue la mémoire générique du SDK des enseignements expérimentaux d'ARTEX. Préserver la séparation entre mémoire, historique et connaissances. Les notes persistantes doivent pouvoir être corrigées ou retirées et protégées contre le memory poisoning. Reporter RSI et l'auto-modification du harness : aucun gain de qualité n'a été démontré dans le corpus étudié.

## 7. Sécurité et simplicité

Les [contrôles d'ARTEX](EXECUTION_AND_TRUST.md) montrent que les frontières applicatives et système ont des responsabilités distinctes. Les hooks et middlewares sont utiles à l'observabilité et à la validation, mais ne constituent pas une isolation du système. Conserver les garanties d'autorisation, d'isolation, de révocation, d'intégrité et de confidentialité indépendamment des modèles. Les données externes, résultats d'outils et mémoires restent non fiables. Éviter les contrôles redondants sans réduire les garanties.

Les mesures de sécurité doivent être vérifiées sur les chemins concernés, notamment contre les injections de prompt, les fuites de secrets et les contaminations intersessions. Un contrôle documenté n'est pas nécessairement actif dans tous les déploiements.

## 8. Qualification et performances

L'[étude Benchmarks](BENCHMARKS.md) montre l'intérêt de distinguer couverture du code, couverture fonctionnelle et couverture métier. Intégrer les tests au développement plutôt que créer une phase de qualification pour chaque détail.

Pour les fonctions documentaires et défensives, mesurer la fidélité des citations, les erreurs de classification, l'abstention en cas de preuve insuffisante, la fidélité des résumés, la séparation des sessions et la protection des données. Consigner également la latence et le coût des modèles lorsque pertinent. Utiliser des corpus synthétiques versionnés et des références indépendantes, distinguer résultats non mesurés et échecs, conserver les dénominateurs. Un juge LLM ne constitue pas une preuve indépendante à lui seul.

Aucun seuil universel de couverture ou de performance n'est fixé à ce stade. Ne pas transposer les chiffres ni les résultats annoncés par d'autres projets sans conditions comparables.

## 9. Décisions avant la mise à jour des documents principaux

| Sujet | État proposé |
| --- | --- |
| Python, LangChain, LangGraph, PostgreSQL, monolithe modulaire | Choix antérieurs maintenus |
| Deux représentations métier et consultation documentaire structurée | À intégrer à la conception après validation |
| Nombre de rôles LLM, répartition des responsabilités | À décider sur les besoins démontrés |
| Catalogue des outils et formats | Étude comparative séparée nécessaire |
| Deep Agents, RAG vectoriel, pgvector | Conditionnels |
| Learning Engine, RSI, base graphe dédiée | Reportés ; réexamen si besoin démontré |
| Versions, confidentialité, reprise, performances | À qualifier |

Actualiser `ARCHITECTURE.md` et `ROADMAP.md` après validation de cette synthèse ; conserver les critères de sécurité et de développement dans leurs documents respectifs. Éviter de créer un jalon pour chaque composant : privilégier des incréments cohérents et vérifiables. Mettre à jour l'index `README.md` du dossier ARTEX et la synthèse `COMPONENTS.md` sans perdre les références historiques.

## 10. Corpus de référence et limites

- [Architecture générale](ARCHITECTURE_V0.md) et [composants](COMPONENTS.md).
- [Norma SDK](NORMA_SDK.md), [architecture des agents](AGENT_ARCHITECTURE.md), [double graphe](DOUBLE_GRAPH.md).
- [Outils](TOOLS.md), [Knowledge & Skills](KNOWLEDGE_AND_SKILLS.md), [Memory & Lessons](MEMORY_AND_LESSONS.md).
- [Observabilité et cycle de vie](OBSERVABILITY_LIFECYCLE.md), [sécurité](EXECUTION_AND_TRUST.md), [benchmarks](BENCHMARKS.md).
- [Étude LangChain, LangGraph et Deep Agents](../../frameworks/LANGCHAIN_LANGGRAPH_DEEP_AGENTS.md).

Les limites observées sont des risques ou des questions de qualification, sauf lorsqu'une absence de fonctionnalité est explicitement documentée. Il n'existe dans cette étude aucune mesure comparative permettant d'attribuer une supériorité à ARTEX. La conclusion ne vaut ni audit de sécurité complet, ni validation d'un catalogue d'outils, ni engagement d'implémentation. Les choix propres à Argos restent soumis à validation ; aucun fichier du dépôt n'a été modifié.
