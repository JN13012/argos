# Questions issues de la recherche

Ces questions préparent les discussions de conception. Les études de
référence fournissent des observations et des exemples de limites.

| Connaissance réutilisable | Question ouverte pour Argos V2 |
| --- | --- |
| ARTEX sépare les transcriptions, l’état métier et les preuves. Strix illustre les limites d’artefacts publiés séparément. | Quel support fait autorité pour chaque type de donnée, et quels éléments permettent de vérifier une restauration cohérente ? |
| Hermes distingue les profils, les dépôts de session et leurs surfaces de lecture. LangGraph distingue checkpoint et store. | Comment définir l’identité d’une session, les droits de lecture, la portée de la mémoire et le cycle de conservation ? |
| La compaction peut modifier le rappel. Les liens de provenance et les résultats attribués à un protocole facilitent la vérification. | Quels éléments doivent rester consultables après synthèse, et comment mesurer la fidélité sur des données de travail autorisées ? |
| Modèles, traces, extensions et exports ont des flux distincts. | Quelles données restent locales, lesquelles peuvent être transmises sur choix explicite, et comment vérifier ces flux ? |
| Deep Agents compose des primitives déjà proposées par LangChain et LangGraph. | Quel besoin concret et quel gain justifieraient cette couche supplémentaire ? |

Sources de travail. [Études historiques](../README.md) ·
[Étude des frameworks](../frameworks/LANGCHAIN_LANGGRAPH_DEEP_AGENTS.md)
