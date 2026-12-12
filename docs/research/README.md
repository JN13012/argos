# Recherche

L’index rassemble les références de recherche. Les décisions validées pour Argos V2 figurent dans les documents principaux, notamment l’[architecture](../ARCHITECTURE.md) et la [roadmap](../ROADMAP.md).

## Méthodologie des études externes

Depuis le 11 décembre 2026, toute étude d’ARTEX, de Norma ou d’un autre dépôt
externe passe exclusivement par l’intégration GitHub distante, en lecture
seule. Les autorisations antérieures de récupération et d’analyse locale
d’ARTEX et de Norma sont définitivement révoquées.

- Consulter les arbres, fichiers et métadonnées via l’intégration. Consigner
  les liens GitHub épinglés au commit, les chemins, les éléments probants et
  les limites de lecture. Si l’intégration ne donne pas accès à une source,
  signaler la lacune dans l’étude.
- Le clonage et le téléchargement local des corpus sont interdits, y compris
  les dépôts nus, archives et extractions de sources. L’installation
  d’outillage ou de dépendances pour les corpus, la compilation, l’exécution
  de scripts, de programmes ou de tests, ainsi que le téléchargement et le
  lancement d’images Docker associées sont interdits.
- Conserver les documents d’analyse et les données de preuve inertes utiles
  à la traçabilité. Les méthodes locales consignées dans les études
  historiques décrivent uniquement les travaux passés.

Les agents ne peuvent accorder aucune exception. La maintenance d’Argos et
la consultation des documents historiques assainis restent autorisées.

1. Cadrer les objectifs, les révisions, les périmètres et les preuves attendues.
2. Mener deux investigations indépendantes.
3. Réaliser deux audits croisés.
4. Consolider les résultats, conditions, exceptions, invariants, limites et preuves.
5. Soumettre les points déterminants à une validation indépendante ciblée.
6. Publier les résultats validés.

Les étapes documentaires intermédiaires se justifient par un besoin démontré.
Une insuffisance significative peut donner lieu à des corrections
supplémentaires. La concision éditoriale préserve la profondeur technique
et les connaissances significatives. Le [registre de couverture](synthesis/AUDIT_COVERAGE.md)
sert à retrouver les preuves et les limites sans restreindre les investigations.

## Études historiques V1

Les dossiers ci-dessous conservent les études détaillées de V1 avec leurs
tableaux, observations, sources et révisions externes. Chaque dossier donne
accès aux analyses d’architecture, de composants et de cycle de vie, ainsi
qu’aux recommandations de l’époque.

- [Revue historique ARTEX](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/artex/README.md) · frontières, preuves et reprise, avec le complément sur Norma
- [Strix](references/strix/README.md) · artefacts par exécution et flux de données
- [Hermes Agent](references/hermes/README.md) · sessions, profils et extensions

Les comparaisons et recommandations propres à Argos V1 sont signalées dans
les études restaurées. Les liens vers le code, la documentation technique
et les synthèses de V1 renvoient à la révision archivée `e28b135aeecbfc5b948efdd1457e7e5f4816ee68`.
[Recherche V1 archivée](https://github.com/JN13012/argos/tree/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research) ·
[Synthèses historiques](https://github.com/JN13012/argos/tree/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/synthesis)

## Études complémentaires V2

- [ARTEX et Norma](references/artex/README.md) · 4 études techniques sur 12 clôturées (33,3 %). La prochaine dans l’ordre de recherche est [05 — DOUBLE_GRAPH](references/artex/DOUBLE_GRAPH.md). L’étude 06 suit un pilotage parallèle distinct.
- Étude 03 · [SDK natif F](references/artex/NORMA_SDK.md), [intégration dans ARTEX](references/artex/NORMA_SDK_INTEGRATION.md) et [filiation et écarts C/F/O/P](references/artex/NORMA_SDK_DIFF.md).
- [ARTEX_DIFF](references/artex/README.md#artex_diff) · comparaison prévue entre les études 11 — BENCHMARKS et 12 — RECOMMENDATIONS, en amont de la consolidation finale des index.
- [Recommandations issues de l’étude ARTEX](references/artex/RECOMMENDATIONS.md) · synthèse existante à consolider lors de l’étude 12.

## Études des frameworks

- [LangChain, LangGraph et Deep Agents](frameworks/LANGCHAIN_LANGGRAPH_DEEP_AGENTS.md) · lecture des documentations et du code à des versions explicites

## Questions de conception

- [Questions de conception](synthesis/QUESTIONS_DE_CONCEPTION.md) · enseignements et questions ouvertes
