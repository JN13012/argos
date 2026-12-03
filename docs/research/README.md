# Études d’architecture externes

Ces études documentent des mécanismes observés dans des projets tiers, leurs
compromis et leur applicabilité à Argos. Chaque étude épingle les sources et
distingue l’annonce, l’implémentation visible et le niveau de preuve. Les
décisions techniques relèvent de l’architecture officielle et des ADR.
Les statuts relèvent de la roadmap.

| Étude | Référence externe | Point de décision |
| --- | --- | --- |
| [ARTEX — Architecture, composants et cycle de vie](references/artex/README.md) | [`becc47a58fa8859274a9fcd5cd9e599173f5445b`](https://github.com/BaaRai/ARTEX/commit/becc47a58fa8859274a9fcd5cd9e599173f5445b), AGPL-3.0 | Étude R&D.1 et consolidation R&D.1.1 validées. |
| [Strix — Architecture, composants et cycle de vie](references/strix/README.md) | [`aa66dc203809235d11a3d117a9f8d524a1d741ee`](https://github.com/usestrix/strix/commit/aa66dc203809235d11a3d117a9f8d524a1d741ee), Apache-2.0 | Étude R&D.2 validée sur le plan documentaire. |
| [Hermes Agent — Architecture, composants et cycle de vie](references/hermes/README.md) | [`3408c521e7f27cf40785dcf46a26e35142b26c02`](https://github.com/NousResearch/hermes-agent/commit/3408c521e7f27cf40785dcf46a26e35142b26c02), MIT | Étude R&D.3 validée sur le plan documentaire. |

## Synthèse

- [R&D.4 — Comparaison globale](synthesis/COMPARISON.md), validée sur le plan
  documentaire. Matrice des quatre projets et compromis pour Argos.
- [R&D.5 — Analyse des écarts](synthesis/GAP_ANALYSIS.md), validée sur le plan
  documentaire. Écarts, risques et portes de qualification.
- R&D.6 — [Architecture cible](synthesis/TARGET_ARCHITECTURE.md) et
  [recommandations](synthesis/RECOMMENDATIONS.md), validées sur le plan
  documentaire. Frontières, arbitrages et traçabilité.
- [R&D.7 — Conclusion](synthesis/CONCLUSION.md), soumise à validation finale.
  Décisions transférées, hypothèses ouvertes et prochaine tâche M4.3d.0-D.
- [Architecture Review V2](synthesis/ARCHITECTURE_REVIEW_V2.md), cible
  pérenne proposée avec incréments de livraison et critères mesurables.
  Elle réutilise le [complément ARTEX/Norma](references/artex/EXECUTION_AND_TRUST.md).

[Index documentaire](../README.md) · [Roadmap](../product/ROADMAP.md) ·
[ADR 0008](../architecture/adr/0008-observability-lifecycle.md)
