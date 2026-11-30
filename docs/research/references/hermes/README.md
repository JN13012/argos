# Hermes Agent — Référence d’architecture

R&D.3 reprend les [17 domaines ARTEX](../artex/COMPONENTS.md) dans le même ordre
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

[Retour aux recherches](../../README.md) · [Roadmap Argos](../../../product/ROADMAP.md)
