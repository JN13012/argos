# R&D.7 — Conclusion du chantier d’architecture

La [revue V2](ARCHITECTURE_REVIEW_V2.md) propose un nouvel arbitrage sur
D06-05 à D06-07. Le tableau ci-dessous conserve le relevé historique.

R&D.1 à R&D.6 ont été validés sur le plan documentaire. Les études
épinglées d’[ARTEX](../references/artex/README.md),
[Strix](../references/strix/README.md) et
[Hermes](../references/hermes/README.md), la [comparaison](COMPARISON.md),
les [19 écarts](GAP_ANALYSIS.md) et la [traçabilité R&D.6](RECOMMENDATIONS.md)
constituent le dossier historique. Les principes D06-01 à D06-07 sont
repris dans les documents officiels. Cette page consigne leur transfert
et les questions expérimentales ouvertes.

| Décision | Principe retenu | Hypothèse ou qualification ouverte | Document responsable |
| --- | --- | --- | --- |
| D06-01 | ADR 0008, transactions propriétaires et lecture fédérée. Autorité et verdicts de lecture/écriture distincts. | Barrière effective contre les writers incompatibles, notamment HTTP et Recon pré-C.2, sur copies. | [ADR 0008](../../architecture/adr/0008-observability-lifecycle.md) · [Retour arrière](../../architecture/OBSERVABILITY_LIFECYCLE.md#compatibilité-migration-et-retour-arrière) |
| D06-02 | Inventaire en lecture seule, protection des données utiles, export distinct du paquet et de la sauvegarde. | Fermeture, garde et chiffrement selon le profil, traitement des oublis et restauration sur copies. | [Contrats de cycle de vie](../../architecture/OBSERVABILITY_LIFECYCLE.md#contrats-dinventaire-et-dopération) |
| D06-03 | SQLite actuel comme référence local-first, conduite sur panne de persistance et reprise sans rejeu implicite. | Pilote réversible par mission. Mesurer contention, espace, restauration et budgets. Tenir compte de l’incertitude du p95 avant arbitrage. | [Stockage](../../architecture/OBSERVABILITY_LIFECYCLE.md#stockage-et-cycle-de-vie) · [Écritures](../../architecture/OBSERVABILITY_LIFECYCLE.md#mesures-et-protection-des-écritures) · [Mesures](../../architecture/OBSERVABILITY_LIFECYCLE.md#portes-de-qualification-proposées) |
| D06-04 | Vérification propriétaire. La pièce, l’effet et l’export ont des états distincts. | Parité après restauration, états dégradés, menace et garde d’un éventuel ancrage hors base. | [Contrats de données](../../architecture/OBSERVABILITY_LIFECYCLE.md#contrats-de-données) · [W6](../../product/WEB_CLIENT_REPORT.md#critères-de-livraison) |
| D06-05 | Architecture Argos indépendante, mandat sous contrôle du code, CLI prioritaire, Ollama local et adaptateurs typés. | Qualification par voie et par hôte. Une dépendance spécialisée exige un besoin et un gain mesurés. | [Architecture](../../architecture/ARCHITECTURE.md#contrats-et-stockage) · [Socle P1.5](../../product/PENTEST_P135_HARDENING.md#portes-de-qualification-par-chemin) |
| D06-06 | Knowledge, Memory, Context et Skills gardent leurs frontières. Skill Engine complet hors chemin critique. Learning reporté. | Utilité d’un catalogue documentaire versionné et consultatif, facultatif avant la première offre. Rappel, omissions et coût du contexte à évaluer indépendamment. | [Noyau agentique](../../architecture/AGENTIC_CORE.md#memory-context-and-learning) |
| D06-07 | Portes D/E/F, qualification par outil et évaluation produit indépendante. Les témoins historiques gardent leur périmètre. | Affecter les rôles, geler les corpus, qualifier outils et hôtes et obtenir les résultats W8. | [Recon V2](../../product/RECON_V2.md#m43d0--observabilité-et-cycle-de-vie) · [Plan Web](../../product/WEB_PENTEST_PLAN.md#évaluation-et-portes-de-sortie) |

C.2 est validé fonctionnellement sur son périmètre testé. Son
[bilan](../../architecture/OBSERVABILITY_C2_QUALIFICATION.md) conserve
les limites de performance et de mesure native. Les statuts courants,
l’ordre des lots, leurs dépendances et les rattachements GAP relèvent
de la [roadmap](../../product/ROADMAP.md#séquence-de-consolidation-pentest).

Les suites du chantier et la validation du cycle de vie sont suivies
dans la [roadmap](../../product/ROADMAP.md#objectif-et-prochaine-tâche).
La première offre Pentest Web/API précède les extensions défensives.
La clôture R&D.7 est soumise à validation finale.
