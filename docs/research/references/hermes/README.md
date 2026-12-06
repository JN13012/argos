# Hermes Agent — Référence d’architecture

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les observations gardent le périmètre et le niveau de preuve de la revue
initiale. Les comparaisons et recommandations visant Argos concernent V1.
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/hermes/README.md).

R&D.3 reprend les [17 domaines ARTEX](https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/COMPONENTS_V0.md) dans le même ordre
que [Strix](../strix/COMPONENTS.md). Le corpus est `NousResearch/hermes-agent`
au commit
[`3408c521e7f27cf40785dcf46a26e35142b26c02`](https://github.com/NousResearch/hermes-agent/commit/3408c521e7f27cf40785dcf46a26e35142b26c02),
résolu depuis `main` le 30 novembre 2026. Argos est étudié sur
`feat/m4-recon-coverage` à `c8287bf`. ARTEX et Strix gardent leurs SHA
respectifs.

| Document | Contenu |
| --- | --- |
| [Architecture](ARCHITECTURE.md) | Arborescence, dépendances, autorités et frontières de confiance |
| [Composants](COMPONENTS.md) | Responsabilités, formats, garanties et maturité par domaine |
| [Observabilité et cycle de vie](OBSERVABILITY_LIFECYCLE.md) | Preuves, journaux, protections, archivage, reprise et qualification |
| [Recommandations](RECOMMENDATIONS.md) | Comparaison avec ARTEX, Strix et Argos, priorités et conditions de décision |

## Provenance et portée

La revue compare les annonces aux chemins de code et à leurs supports.
Les assertions lues et les résultats d’évaluation rapportés ont des statuts
distincts. Les résultats amont sont attribués aux versions et à la méthode
documentées. Aucun résultat de CI ou déploiement n’est attribué au SHA étudié.
Les backends distants, le service Hermes Cloud et les catalogues externes
ne font pas partie du corpus. Hermes et ses outils n’ont pas été exécutés.
[Présentation amont](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/README.md) · [Évaluations](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/evals)

Le dépôt principal est sous **MIT**, avec conservation de la notice de
copyright et de licence pour les copies et parties substantielles.
Certaines briques ont une notice propre. Le plugin Security Guidance
documente des règles reprises sous Apache-2.0 et son intégration sous
MIT. La skill Humanizer possède une notice MIT distincte. Les plugins
tiers, fournisseurs, images et dépendances doivent être évalués à leur
propre version. Aucun code, contenu de skill ou composant externe n’est
repris dans Argos par cette étude. [Licence racine](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/LICENSE) ·
[Notice Security Guidance](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/plugins/security-guidance/NOTICE) ·
[Licence Humanizer](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/skills/creative/humanizer/LICENSE) ·
[Dépendances](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/pyproject.toml)

[Retour aux recherches](../../README.md) · [Roadmap Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/ROADMAP.md)
