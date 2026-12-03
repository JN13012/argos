# ARTEX — Memory & Lessons

Étude complémentaire pour Argos V2 — 3 décembre 2026.

## 1. Périmètre et méthode

Lecture statique ciblée d'ARTEX au commit `becc47a58fa8859274a9fcd5cd9e599173f5445b` et de son SDK Norma v0.4.12 au commit `6f8b270a424f028cd4657b6a91dd92277b13163b`.

L'étude distingue les mécanismes génériques du SDK, les données métier d'ARTEX et les fonctions expérimentales. Les conclusions portent sur ces révisions, et non sur la dernière version disponible. Aucun test ni benchmark n'a été exécuté.

## 2. Responsabilités et catégories de données

| Composant | Responsabilité | Support |
| --- | --- | --- |
| Context | Informations effectivement présentées au modèle | Mémoire d'exécution et messages |
| Session | Continuité d'une conversation | Session Norma et métadonnées métier |
| Transcript | Historique des échanges | Fichiers JSONL |
| Memory | Mémoire persistante générique du SDK | Fichiers Markdown et métadonnées YAML |
| Exploration Graph | Historique structuré des travaux | PostgreSQL |
| Lessons | Enseignements et provenance des constats | PostgreSQL |
| Knowledge | Référentiels documentaires versionnés | JSON embarqué |
| Evidence | Éléments probants associés aux constats | Métadonnées SQL et données privées |

Ces supports ne sont pas interchangeables. Un résumé ne remplace pas un transcript, un transcript ne constitue pas à lui seul une preuve, et une leçon ne devient pas un fait universel.

## 3. Mémoire générique de Norma

Le SDK expose une abstraction `Session` dans `agentcore/agentcore.go` et des options pour la mémoire persistante. Le package `memory/` propose un stockage de faits sous forme de fichiers Markdown, des métadonnées et un index `MEMORY.md`. Il fournit des opérations de lecture, d'enregistrement et de consultation du catalogue.

Le package `transcript/` fournit une persistance JSONL et des opérations de lecture et d'ajout. La reprise d'une session est une fonctionnalité du SDK. La gestion du contexte relève également de Norma, notamment au travers de son package `compaction/`.

**Limite :** l'existence de ces fonctions dans Norma ne démontre ni leur activation dans tous les rôles ARTEX, ni l'exactitude des résumés, ni une reprise exacte des effets externes.

Sources : [session Norma](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go), [mémoire](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/memory.go), [transcript](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/transcript/transcript.go).

## 4. Sessions et persistance propres à ARTEX

ARTEX conserve des métadonnées de conversation et des activités dans PostgreSQL, indépendamment des transcriptions du SDK. Le schéma contient notamment `main_sessions`, `conversations` et `conversation_activities`.

Le fichier `agent/session.go` contient un mécanisme de reprise qui propage les erreurs de lecture du transcript. Il vise à éviter de poursuivre une conversation sur un fichier illisible ou corrompu. Norma considère toutefois un fichier absent comme une session sans historique : ce cas doit être distingué d'une corruption avérée.

La continuité de la conversation et la persistance métier ont donc des responsabilités complémentaires. Leur cohérence en cas de panne ou de restauration reste à qualifier expérimentalement.

Sources : [session ARTEX](https://github.com/JN13012/ARTEX/blob/becc47a5/agent/session.go), [conversations](https://github.com/JN13012/ARTEX/blob/becc47a5/db/conversation.go), [schéma SQL](https://github.com/JN13012/ARTEX/blob/becc47a5/db/schema.sql).

## 5. Lessons et RSI

ARTEX documente trois niveaux de Recursive Self-Improvement (RSI) :

| Niveau | Objet | État indiqué par le projet |
| --- | --- | --- |
| A | Adaptation au sein d'un travail | Existant |
| B | Enseignements conservés entre travaux | Mémoire expérimentale |
| C | Évolution du harness | Non construit ; contrat prospectif |

Le composant Lessons est distinct de la mémoire Markdown générique de Norma. Le code `db/lessons.go` décrit une extraction déterministe, qui n'appelle pas elle-même un modèle et ne modifie pas un prompt. La documentation précise que la fonctionnalité est désactivée par défaut. Elle prévoit également une observation sans modification des instructions et un mode expérimental d'utilisation des enseignements.

Les tables `rsi_lessons`, `rsi_lesson_evidence` et `rsi_lesson_usage` matérialisent la séparation entre contenu, provenance et suivi d'utilisation. La documentation et le code prévoient le retrait d'enseignements dont les preuves ont été invalidées. Les leçons et leur provenance doivent rester interprétables dans leur contexte d'origine.

Le document `RSI.md` indique explicitement l'absence de recherche automatisée de harness, d'adoption automatique et de code auto-modifiant. Les exigences relatives à une éventuelle évolution future ne prouvent pas qu'une telle fonctionnalité existe.

Sources : [RSI](https://github.com/JN13012/ARTEX/blob/becc47a5/RSI.md), [documentation Lessons](https://github.com/JN13012/ARTEX/blob/becc47a5/docs/rsi-lessons.md), [stockage Lessons](https://github.com/JN13012/ARTEX/blob/becc47a5/db/lessons.go), [intégration serveur](https://github.com/JN13012/ARTEX/blob/becc47a5/server/lessons.go).

## 6. Points forts

- Séparation de l'historique conversationnel, de l'état métier et des référentiels.
- Conservation de la provenance des enseignements et possibilité de les réévaluer.
- Persistance structurée des données métier, indépendante de la représentation interne des messages du SDK.
- Distinction entre fonctionnalité expérimentale et évolution future du harness.
- Existence de tests ciblés sur les sessions et les leçons.

Ces propriétés sont observées dans les sources ; elles ne démontrent pas à elles seules la robustesse ou l'utilité du système en exploitation.

## 7. Limites et risques

| Risque | Enjeu |
| --- | --- |
| Memory poisoning | Une information erronée ou malveillante peut persister au-delà de sa conversation d'origine. |
| Confidentialité | Les transcripts, souvenirs et preuves peuvent contenir des données sensibles. |
| Cloisonnement | Une donnée d'un contexte ne doit pas devenir accessible dans un contexte non autorisé. |
| Obsolescence | Les informations conservées peuvent devenir inexactes ou incompatibles avec une nouvelle version. |
| Résumés incomplets | La compaction peut perdre des nuances ou des références importantes. |
| Cohérence SQL / fichiers | Une panne ou une restauration peut désynchroniser les métadonnées et les contenus. |
| Évaluation | Le nombre de leçons et leur fréquence d'utilisation ne prouvent pas un gain de qualité. |

Les risques ci-dessus sont des points de vigilance, pas des vulnérabilités démontrées. Les entrées mémorisées ne doivent jamais conférer de nouveaux droits ni se substituer à la politique d'autorisation.

## 8. Correspondances avec le socle Argos V2

| Besoin général | Composant envisagé | État |
| --- | --- | --- |
| Contexte conversationnel | Messages et middleware LangChain | À qualifier |
| Persistance de session | Checkpointer LangGraph | À qualifier |
| Informations entre sessions | Store LangGraph si nécessaire | À qualifier |
| Historique métier | PostgreSQL | Orientation retenue |
| Preuves et archivage | Stockage applicatif distinct | Orientation retenue |
| Enseignements documentaires | Notes révisées par l'utilisateur, avec provenance | Piste de recherche |

Une mémoire LangGraph ne constitue pas un registre métier complet. Il faut éviter les copies concurrentes d'une même donnée. L'intérêt d'un composant Lessons séparé n'est pas établi pour Argos V2 ; aucune adoption automatique ni modification autonome du harness n'est proposée.

L'évaluation peut porter sur des cas documentaires et défensifs : exactitude de restitution, isolation entre sessions, correction ou retrait d'une note erronée, restauration et respect de la confidentialité. Les mécanismes de contrôle restent indépendants des modèles.

Voir [l'étude des frameworks](../../frameworks/LANGCHAIN_LANGGRAPH_DEEP_AGENTS.md) et [la sécurité d'Argos](../../../SECURITY.md).

## 9. Maturité et qualification

Des tests de session et de leçons existent dans le dépôt. Leur présence ne constitue pas un résultat de CI ni une mesure de performance au commit étudié.

| Élément | Niveau de preuve dans cette étude |
| --- | --- |
| Session et transcript Norma | Interfaces vérifiées dans les sources |
| Tables de conversation ARTEX | Schéma vérifié |
| Lessons | Code et documentation vérifiés |
| Modes expérimentaux | Documentés ; non exécutés ici |
| Amélioration autonome du harness | Explicitement non implémentée |
| Gain de qualité entre travaux | Non mesuré |
| Résistance au memory poisoning | Non qualifiée |

Tests de référence : [sessions](https://github.com/JN13012/ARTEX/blob/becc47a5/agent/session_test.go), [persistance des leçons](https://github.com/JN13012/ARTEX/blob/becc47a5/db/lessons_test.go), [intégration des leçons](https://github.com/JN13012/ARTEX/blob/becc47a5/server/lessons_test.go).

## 10. Conclusion

L'intérêt principal d'ARTEX réside ici dans la distinction des types de mémoire, la traçabilité et la possibilité de réviser les informations conservées. Il ne faut pas assimiler RSI à un apprentissage des paramètres du modèle ou à une auto-amélioration démontrée.

Les décisions finales pour Argos seront consolidées dans `RECOMMENDATIONS.md`. Cette étude ne modifie ni l'architecture cible ni la roadmap. Les garanties de reprise, d'isolation, de confidentialité et l'utilité des mémoires persistantes restent à vérifier.
