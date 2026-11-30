# R&D.6 — Recommandations et traçabilité

## Proposition pour validation

Conserver l’ADR 0008 et les transactions propriétaires. La topologie
SQLite actuelle reste la référence. D établit la compatibilité, les
dépendances et les protections en lecture seule. E compare des
restaurations sur copies et éprouve la barrière de retour. F arbitre la
charge et la topologie à partir de preuves comparables. La première offre
Pentest Web/API garde la priorité. Les décisions ci-dessous sont
proposées et les lots cités servent de points de rattachement.
[Architecture proposée](TARGET_ARCHITECTURE.md) · [ADR 0008](../../architecture/adr/0008-observability-lifecycle.md) ·
[Écarts](GAP_ANALYSIS.md)

## Matrice de traçabilité

Les identifiants REC-06 désignent les recommandations de cette revue.
Chaque GAP de R&D.5 et chacun des sept arbitrages possède au moins un
rattachement. Les portes sont à décliner dans les lots responsables
après validation.

| Recommandation | Orientation, lot et effort relatif | Écarts couverts | Décisions proposées | Preuve ou condition de passage |
| --- | --- | --- | --- | --- |
| REC-06-01 · Autorité des données | **Conserver** les transactions métier et la lecture fédérée. **Améliorer** l’inventaire d’autorité et de génération. D · moyen. | [004](GAP_ANALYSIS.md#gap-004), [012](GAP_ANALYSIS.md#gap-012), [016](GAP_ANALYSIS.md#gap-016) | [D06-01](TARGET_ARCHITECTURE.md#d06-01--autorité-et-retour) | Zéro mutation. Résolution des racines explicites et par défaut. Verdicts lecture et écriture distincts, inconnues protégées. |
| REC-06-02 · Retour et panne d’écriture | **Ajouter** une qualification de la barrière de retour et des états après panne. E/F · moyen à élevé. | [004](GAP_ANALYSIS.md#gap-004), [012](GAP_ANALYSIS.md#gap-012), [019](GAP_ANALYSIS.md#gap-019) | [D06-01](TARGET_ARCHITECTURE.md#d06-01--autorité-et-retour), [D06-03](TARGET_ARCHITECTURE.md#d06-03--topologie-charge-et-erreurs-de-persistance) | Quatre régressions pré-C.2 et deux reprises sur copies. Zéro ouverture incompatible en écriture, succès terminal non attesté ou rejeu implicite. |
| REC-06-03 · Protection et restauration | **Ajouter** inventaire de conservation et essais de paquet sur copies. D/E · élevé. | [007](GAP_ANALYSIS.md#gap-007), [008](GAP_ANALYSIS.md#gap-008), [013](GAP_ANALYSIS.md#gap-013), [019](GAP_ANALYSIS.md#gap-019) | [D06-02](TARGET_ARCHITECTURE.md#d06-02--conservation-et-paquet) | Fermeture des dépendances déclarée et testée. Actifs, inconnues, épingles et versions citées protégés. Garde et oubli vérifiés dans le périmètre restauré. |
| REC-06-04 · Preuves et rapports | **Améliorer** la traçabilité de la génération et des références. D/E et W6 · moyen. | [005](GAP_ANALYSIS.md#gap-005), [014](GAP_ANALYSIS.md#gap-014), [015](GAP_ANALYSIS.md#gap-015) | [D06-04](TARGET_ARCHITECTURE.md#d06-04--portée-des-preuves) | Références revendiquées vérifiables et parité W6. Les cas obsolètes, indisponibles et altérés produisent des verdicts explicites. |
| REC-06-05 · Topologie et enveloppe | **Refactoriser** sous condition. Mesurer SQLite actuel et pilote réversible par mission avant arbitrage. E/F · élevé. | [004](GAP_ANALYSIS.md#gap-004), [012](GAP_ANALYSIS.md#gap-012), [018](GAP_ANALYSIS.md#gap-018), [019](GAP_ANALYSIS.md#gap-019) | [D06-03](TARGET_ARCHITECTURE.md#d06-03--topologie-charge-et-erreurs-de-persistance) | Même couverture de faits et mêmes sorties. Gain mesuré en contention ou restauration, enveloppe et incertitude compatibles avec les portes convenues. |
| REC-06-06 · Mandat et interfaces | **Conserver** contrôles indépendants du modèle et adaptateurs typés. **Améliorer** la matrice d’aptitude. W0/P1.5 et W8 · moyen à élevé. | [001](GAP_ANALYSIS.md#gap-001), [002](GAP_ANALYSIS.md#gap-002), [003](GAP_ANALYSIS.md#gap-003), [016](GAP_ANALYSIS.md#gap-016) | [D06-05](TARGET_ARCHITECTURE.md#d06-05--interfaces-et-dépendances), [D06-07](TARGET_ARCHITECTURE.md#d06-07--qualification-et-responsabilité-dacceptation) | Politique et révocation testées par chemin, zéro repli hors politique, reprise et états attribuables. |
| REC-06-07 · LLM et observabilité | **Améliorer** les mesures bornées et les diagnostics sans contenu sensible. F et M3.x · moyen. | [011](GAP_ANALYSIS.md#gap-011), [012](GAP_ANALYSIS.md#gap-012), [018](GAP_ANALYSIS.md#gap-018) | [D06-03](TARGET_ARCHITECTURE.md#d06-03--topologie-charge-et-erreurs-de-persistance), [D06-05](TARGET_ARCHITECTURE.md#d06-05--interfaces-et-dépendances) | Compteurs sourcés et indisponibilité explicite. Zéro canari dans les sorties ordinaires et aucune destination non autorisée. |
| REC-06-08 · Surfaces | **Conserver** CLI prioritaire et API de consultation. **Améliorer** la parité des états publics. W6/W9 · moyen. | [014](GAP_ANALYSIS.md#gap-014), [015](GAP_ANALYSIS.md#gap-015) | [D06-04](TARGET_ARCHITECTURE.md#d06-04--portée-des-preuves), [D06-05](TARGET_ARCHITECTURE.md#d06-05--interfaces-et-dépendances) | Champs partagés équivalents sur corpus commun. Zéro attribution d’autorité à la vue et zéro écriture de mission par le lecteur. |
| REC-06-09 · Revue et données consultatives | **Conserver** les frontières actuelles. **Améliorer** les mesures de rappel par étape et la relecture. M3.4/M3.5 · moyen. | [006](GAP_ANALYSIS.md#gap-006), [007](GAP_ANALYSIS.md#gap-007), [008](GAP_ANALYSIS.md#gap-008) | [D06-02](TARGET_ARCHITECTURE.md#d06-02--conservation-et-paquet), [D06-06](TARGET_ARCHITECTURE.md#d06-06--contexte-mémoire-et-acquis) | Corpus annoté indépendant, ablations, provenance revalidée, zéro citation hors contrat ou fuite de portée. |
| REC-06-10 · Skills, Learning et extensions | **Reporter** P3/P4, adoption de harness généraliste et extensions défensives. Après portes de l’offre · moyen à élevé selon le besoin. | [001](GAP_ANALYSIS.md#gap-001), [009](GAP_ANALYSIS.md#gap-009), [010](GAP_ANALYSIS.md#gap-010), [011](GAP_ANALYSIS.md#gap-011) | [D06-05](TARGET_ARCHITECTURE.md#d06-05--interfaces-et-dépendances), [D06-06](TARGET_ARCHITECTURE.md#d06-06--contexte-mémoire-et-acquis) | Réouverture conditionnée à un manque établi et à un essai comparé. Pour un acquis, preuve indépendante, décision humaine et retrait vérifié. |
| REC-06-11 · Qualification et acceptation | **Ajouter** les dossiers de preuve D/E/F et **améliorer** les portes par chemin W8. D–F, W1.2/W8 · élevé. | [002](GAP_ANALYSIS.md#gap-002), [003](GAP_ANALYSIS.md#gap-003), [016](GAP_ANALYSIS.md#gap-016), [017](GAP_ANALYSIS.md#gap-017), [018](GAP_ANALYSIS.md#gap-018) | [D06-03](TARGET_ARCHITECTURE.md#d06-03--topologie-charge-et-erreurs-de-persistance), [D06-07](TARGET_ARCHITECTURE.md#d06-07--qualification-et-responsabilité-dacceptation) | Corpus et seuils gelés avant essais, témoins historiques conservés, résultat d’hôte et d’intégrité traçable, réviseur indépendant pour W8. |

## Décisions et mesures attendues

| Arbitrage | Proposition à valider sur dossier | Preuve attendue avant bascule ou extension |
| --- | --- | --- |
| D06-01 · Autorité et retour | Contrat minimal d’inventaire, inconnues protégées, ancien accès sur copie vérifiée en lecture seule. | Matrice binaires/générations et barrière de non-écriture en E/F. |
| D06-02 · Conservation et paquet | Trois classes de livrable, épingles d’autorité, approbation opérateur et absence de suppression automatique des données utiles. | Fermeture, parité, garde, chiffrement selon le périmètre, clés et traitement des oublis sur copies. |
| D06-03 · Topologie, coût et panne | Stockage actuel comme témoin, candidat limité et réversible, garanties d’écriture avant effet et de relecture après panne. | Hôte, budgets absolus, gain minimal, précision statistique, contention et reprise documentés avant décision topologique. |
| D06-04 · Preuves | Trois axes pièce, effet et export. Lecteurs propriétaires et W6 en projection. | Cas négatifs, parité et décision conditionnelle sur l’ancrage hors base et sa garde. |
| D06-05 · Interfaces | Mandat et contrats d’autorité Argos, dépendances facultatives derrière les frontières utiles, CLI en priorité. | Aptitude par hôte. Pour tout candidat, équivalence, confidentialité, licence, disponibilité et retour. |
| D06-06 · Contexte et acquis | Stores séparés et provenance. Skills et Learning hors du chemin critique. | Ablations, corpus réservé, seuils d’utilité et signal de réouverture établis avant extension. |
| D06-07 · Qualification | Mainteneur de lot, opérateur, responsable produit et réviseur indépendant avec rôles distincts. | Affecter les personnes, geler préconditions et corpus, contrôler les témoins et enregistrer les blocages. |

## Documents officiels à actualiser

Reporter chaque décision acceptée dans le document responsable, avec
un renvoi depuis ce dossier d’étude. Les bilans C.1/C.1.1/C.2 et
M3.5.9/M3.5.10 restent des témoins historiques datés. Les nouvelles
mesures iront dans les bilans des lots qui les produisent.

| Document responsable | Entrée à actualiser après validation | Décisions |
| --- | --- | --- |
| [Architecture générale](../../architecture/ARCHITECTURE.md#architecture-actuelle) | Cartographie des frontières et responsabilités. Dans « Contrats et stockage », préciser propriétaires, projections, CLI et état d’implémentation. | D06-01, D06-04, D06-05 |
| [ADR 0008](../../architecture/adr/0008-observability-lifecycle.md) | Conserver la décision acceptée. Au besoin, lier vers le détail D/E/F dans la conception. Une décision ultérieure de bascule qui change l’autorité ou la topologie de référence devra être motivée par ses résultats. | D06-01 à D06-04 |
| [Conception Observability & Data Lifecycle](../../architecture/OBSERVABILITY_LIFECYCLE.md) | « Contrats d’inventaire et d’opération » pour provenance de writer, unités de restauration et épingles. « Compatibilité, migration et retour arrière » pour la barrière. « Mesures et protection des écritures » et « Portes de qualification proposées » pour les échecs, mesures et critères. | D06-01 à D06-04, D06-07 |
| [Recon V2](../../product/RECON_V2.md#diagnostic-ciblé-et-m43d) | Suivi M4.3d.0-D/E/F, rattachement des livraisons, témoins, mesures natives et limites de C.2. | D06-01 à D06-03, D06-07 |
| [Données locales M3.5-C.1](../../product/M351_DATA_ARCHITECTURE.md#migration-et-restauration) | Renvoi à la procédure de sauvegarde et de restauration qualifiée une fois disponible. Garder la description des chemins effectivement pris en charge. | D06-02, D06-03 |
| [Rapports W6](../../product/WEB_CLIENT_REPORT.md#critères-de-livraison) | Contrat de génération et de vérification sur copie, après qualification. Préserver la portée des états métier et des formats livrés. | D06-04 |
| [Architecture agentique](../../architecture/AGENTIC_CORE.md#memory-context-and-learning) | Clarifier les sous-systèmes existants et cibles, les frontières des acquis et le report de la délégation et de Learning. | D06-05, D06-06 |
| [Mémoire M3.4](../../product/M34_MEMORY_ENGINE.md#contrats-et-utilisation) et [spécification Knowledge](../../product/KNOWLEDGE_ENGINE_SPEC.md#dépendances-et-choix-à-valider) | Mémoire, portée de l’oubli sur copies selon décision. Knowledge, préservation et revalidation des versions citées. Renvoyer à l’ADR 0007 pour le contrat consultatif. | D06-02, D06-06 |
| [Plan Web](../../product/WEB_PENTEST_PLAN.md#évaluation-et-portes-de-sortie) et [P1.5](../../product/PENTEST_P135_HARDENING.md) | W1.2/W8, dossier indépendant et portes par chemin. P1.5, matrice de préconditions, révocation et limites hôte des variantes retenues. | D06-05, D06-07 |
| [Roadmap](../../product/ROADMAP.md#objectif-et-prochaine-tâche) | Lors de R&D.7, inscrire les statuts, dépendances et ordre retenus. La roadmap porte l’arbitrage des lots et le report des extensions. | D06-01 à D06-07 |

[ADR 0007](../../architecture/adr/0007-consultative-context.md) ·
[Portes R&D.5](GAP_ANALYSIS.md#critères-de-qualification)

## Point d’arrêt

Valider les sept arbitrages et les responsabilités avant transfert
dans les documents officiels. Les portes empiriques ouvertes seront
instruites par les lots concernés. Le séquencement consolidé relève
de R&D.7.
