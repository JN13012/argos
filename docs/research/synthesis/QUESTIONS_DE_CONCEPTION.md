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

## Questions ouvertes issues de Norma

Les réponses statiques de l’étude 03 portent sur les révisions épinglées et
les compositions examinées. Les questions suivantes restent ouvertes pour
la conception et la qualification d’Argos V2.

| Provenance | Question ouverte pour Argos V2 |
| --- | --- |
| [Q-13 — SDK et intégrations hôtes](../references/artex/COMPONENTS.md#q-13) · [Compositions et continuité NX](../references/artex/NORMA_SDK_INTEGRATION.md#continuité-des-39-responsabilités-nx) | Comment vérifier, par composition et par chemin, la disponibilité, le raccordement, la visibilité, l’activation et l’autorisation des primitives ? Quelle autorité impose le confinement et la révocation, y compris pour les tâches enfants ? Comment observer la différence entre budget atteint, annulation et arrêt effectif ? |
| [Q-14 — Contexte, mémoire et reprise](../references/artex/COMPONENTS.md#q-14) · [Transcripts et reconstruction](../references/artex/NORMA_SDK.md#transcripts-archives-et-reconstruction) | Quelle autorité et quelle provenance pour le transcript, la vue compactée et les archives ? Comment vérifier l’accès, la rétention, la fidélité par format et la cohérence après échec d’écriture ou reprise avant et après un effet ? |
| [Q-15 — LLM, traces et compatibilité](../references/artex/COMPONENTS.md#q-15) · [Routage et reprises](../references/artex/NORMA_SDK_INTEGRATION.md#fournisseurs-routage-et-frontières-dusage) | Quels paramètres priment selon le profil et le protocole ? Quels champs et événements terminaux sont préservés ? Où borner le rejeu, comment distinguer appels logiques et tentatives physiques dans l’usage et les coûts, et quelles données les captures peuvent-elles conserver ? |

Les [transferts 04–12](../references/artex/NORMA_SDK_INTEGRATION.md#réserves-et-transferts-0412)
précisent les observations et oracles à examiner, y compris pour la
comparaison avec les frameworks Python à leurs versions épinglées.

## Questions ouvertes issues de l’étude 04

| Provenance | Question ouverte pour Argos V2 |
| --- | --- |
| [Q-01](../references/artex/COMPONENTS.md#q-01) · [Admission et règlement](../references/artex/AGENT_ARCHITECTURE.md#admission) | Quelle autorité valide le passage de chaque unité de travail ? Comment vérifier l’équité, l’arrêt effectif et la cohérence d’une compensation après interruption ? |
| [Q-02](../references/artex/COMPONENTS.md#q-02) · [Échéances](../references/artex/AGENT_ARCHITECTURE.md#echeance) | Comment qualifier la convergence de l’échéance durable et des projections après pause ou reprise ? Comment distinguer estimation, dépense durable et coût physique ? |
| [Q-16](../references/artex/COMPONENTS.md#q-16) · [Supervision](../references/artex/AGENT_ARCHITECTURE.md#supervision) | Comment démontrer l’accès autorisé et la révocation par identité et par chemin, y compris pour les données référencées et les réponses tardives ? |

Sources de travail. [Études historiques](../README.md) ·
[Étude des frameworks](../frameworks/LANGCHAIN_LANGGRAPH_DEEP_AGENTS.md)
