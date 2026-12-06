# Strix — Référence d’architecture

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les observations gardent le périmètre et le niveau de preuve de la revue
initiale. Les comparaisons et recommandations visant Argos concernent V1.
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/strix/README.md).

R&D.2 reprend les [17 domaines de la revue ARTEX](https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/COMPONENTS_V0.md).
Le corpus est `usestrix/strix` au commit
[`aa66dc203809235d11a3d117a9f8d524a1d741ee`](https://github.com/usestrix/strix/commit/aa66dc203809235d11a3d117a9f8d524a1d741ee),
résolu via la référence `main` le 30 novembre 2026. Le projet déclare
la version `1.7.1` dans ses métadonnées. La comparaison prend Argos sur
`feat/m4-recon-coverage` à `1ccad49` et ARTEX sur son SHA déjà épinglé.
[Version déclarée](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/pyproject.toml)

| Document | Contenu |
| --- | --- |
| [Architecture](ARCHITECTURE.md) | Arborescence, dépendances, autorités et frontières de confiance |
| [Composants](COMPONENTS.md) | Responsabilités, formats, preuves et maturité par domaine |
| [Observabilité et cycle de vie](OBSERVABILITY_LIFECYCLE.md) | Analyse comparée des preuves, des traces, de la persistance et de la reprise |
| [Recommandations](RECOMMENDATIONS.md) | Comparaison avec ARTEX et Argos, priorités et conditions de décision |

## Provenance et portée

Les références visent le SHA épinglé. L’annonce provient de la documentation
amont. Une implémentation exige un chemin visible entre appelant, code et
support de données. Une qualification rapportée exige un résultat attribué
à un protocole et à un périmètre. Les tests présents décrivent des assertions
et ne valent pas résultat de CI. Le résultat XBEN publié concerne `v0.4.0`.
La logique interne des services distants et des bibliothèques déléguées
reste hors du corpus. [Benchmark amont](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/benchmarks/README.md)

Le dépôt est sous **Apache-2.0**. Les bibliothèques Python et Go, les
composants de l’image et les services tiers forment des ensembles distincts.
Toute évaluation d’adoption devrait établir leur provenance et leurs termes
à la version considérée. Cette revue décrit des concepts sans reprendre
de code ni intégrer de dépendance. Strix, son image et ses outils n’ont
pas été exécutés. [Licence](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/LICENSE) · [Verrou Python](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/uv.lock) ·
[Recette d’image](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/containers/Dockerfile)

[Retour aux recherches](../../README.md) · [Roadmap Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/ROADMAP.md)
