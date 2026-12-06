# ARTEX — Référence d’architecture

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les observations gardent le périmètre et le niveau de preuve de la revue
initiale. Les comparaisons et recommandations visant Argos concernent V1.
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/artex/README.md).

La note de portée ci-dessous décrit la revue ARTEX initiale. Le
[complément ARTEX et Norma](EXECUTION_AND_TRUST.md) a ensuite étendu le
corpus à une révision épinglée de Norma.

R&D.1.1 complète la première étude consacrée à l’observabilité et au cycle de
vie, validée dans ce périmètre. Le corpus est le dépôt `BaaRai/ARTEX` au commit
[`becc47a58fa8859274a9fcd5cd9e599173f5445b`](https://github.com/BaaRai/ARTEX/commit/becc47a58fa8859274a9fcd5cd9e599173f5445b).
La comparaison prend Argos sur `feat/m4-recon-coverage` à `bcd43b8`.

| Document | Contenu |
| --- | --- |
| [Architecture](ARCHITECTURE.md) | Arborescence, dépendances, autorités et frontières de confiance |
| [Composants](https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/COMPONENTS_V0.md) | Responsabilités, stockage, preuves et maturité de chaque composant |
| [Observabilité et cycle de vie](OBSERVABILITY_LIFECYCLE.md) | Étude initiale déplacée, avec son contexte historique, ses mesures C.2 et l’analyse du retour aux anciens writers |
| [Recommandations](RECOMMENDATIONS.md) | Comparaison avec Argos, priorités et décisions à valider |
| [Contrats d’exécution et frontières de confiance](EXECUTION_AND_TRUST.md) | Complément V2 au même SHA, avec Norma épinglé, skills, contrôles et preuves |

## Provenance et portée

Les références externes visent les fichiers du SHA épinglé. L’inspection
porte sur les sources, schémas, tests et documents publiés. Les mécanismes
présents dans le code, les annonces et les qualifications rapportées sont
identifiés séparément. Le branchement au SDK Norma est visible dans ARTEX
et son implémentation interne reste hors du corpus étudié. La revue ne
démontre aucune garantie de production, d’isolation hôte ou de restauration
complète. ARTEX et ses outils n’ont pas été lancés.

Le dépôt est sous **AGPL-3.0**, avec l’obligation réseau applicable aux
versions modifiées dans les conditions de la section 13. Les jeux de
données intégrés conservent leurs termes propres, notamment CC BY-SA 4.0
pour WSTG et les termes MITRE pour ATT&CK et CWE. Chaque dépendance
éventuellement évaluée aurait son propre contrôle de provenance et licence.
Cette étude décrit des concepts sans reprendre de code ni intégrer de
dépendance. [Licence ARTEX](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/LICENSE) ·
[Notices des données](https://github.com/BaaRai/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/NOTICE)

[Retour aux recherches](../../README.md) · [Roadmap Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/ROADMAP.md)
