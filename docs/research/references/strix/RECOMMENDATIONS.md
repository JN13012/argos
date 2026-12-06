# Recommandations pour Argos

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les recommandations, priorités et portes de validation de ce document ont
été formulées pour Argos V1. Pour les choix validés de V2, voir
[l’architecture V2](../../../ARCHITECTURE.md).
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/strix/RECOMMENDATIONS.md).

[Architecture de Strix](ARCHITECTURE.md) · [Grille des composants](COMPONENTS.md) ·
[Observabilité et cycle de vie](OBSERVABILITY_LIFECYCLE.md) ·
[Recommandations ARTEX](../artex/RECOMMENDATIONS.md)

La priorité R&D.2 est de préserver l’autorité des données de mission en D
et E. Strix illustre l’intérêt d’une restitution locale accessible et d’une
télémétrie par tentative. ARTEX fournit un autre point de comparaison pour
l’intégrité des pièces et la réconciliation des archives.

## Différences et risques architecturaux

| Sujet | Strix | ARTEX | Argos et pratique transposable |
| --- | --- | --- | --- |
| Harness et surfaces | CLI Python, SDK pour la session et une partie du cycle, TUI et viewer locaux. | Serveur Go, SDK Norma, API et console autour de tâches persistées. | CLI et fonctions déterministes livrées, revue supervisée et harness autonome général au stade de conception. Isoler état de run, projection UI et contrats d’export. Un SDK élargit la surface de mise à jour. [Architecture Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/ARCHITECTURE.md) · [Cible](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/AGENTIC_CORE.md) |
| Autorisation et isolation | Périmètre présenté, hooks de budget, approbation LLM facultative et conteneur aux permissions configurables. | Contrôles applicatifs distribués, décisions opérateur et protections hôte/réseau distinctes. | Adapter la qualification à chaque transport. Les décisions d’autorité restent dans le runtime Argos. Exposer les droits effectifs, le profil et le niveau de capture ou d’isolation. [Politique HTTP](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/WEB_HTTP_POLICY.md) · [Isolation](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/WORKER_ISOLATION.md) |
| État, preuve, rapport | Graphe et sessions locales séparés. Références Caido conditionnellement vérifiées. Exports enrichis avec SARIF et contre-preuves. | SQL, matérialisation de blobs et version de preuve liée au rapport. | Les reçus et lecteurs propriétaires vérifient les références. Garder les états vérifié, indisponible et obsolète explicites. Les identifiants de corrélation servent à comparer les constats. [Rapports W6](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/WEB_CLIENT_REPORT.md) |
| Contexte, connaissance et mémoire | Compaction de session, skills et recherche déléguée, sans corpus documentaire ni mémoire gouvernée inter-runs attestés. | Contexte intégré, référentiels embarqués et leçons rétractables à certaines transitions. | Les parcours M3.4 et M3.5 fournissent des contrats de contexte, de mémoire et de connaissance distincts. Exiger une provenance pour un résumé et conserver l’accès aux observations originales. [Mémoire](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M34_MEMORY_ENGINE.md) · [Connaissance](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/KNOWLEDGE_ENGINE_SPEC.md) |
| Skills et apprentissage | Registre de fichiers, suivi d’usage et évaluations de produit. | Catalogue de skills et extraction déterministe de leçons, avec mode d’observation. | Les deux références illustrent la différence entre catalogue, usage et preuve de gain. Conditionner toute promotion de méthode à un contrôle humain réversible et à une évaluation indépendante. [Dépendances W8/W9](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/ROADMAP.md#dépendances-m3-et-w0w9) |
| Fournisseurs et télémétrie | Plusieurs voies via clients natifs et LiteLLM, événements par tentative et coûts projetés. | Pool de profils, capture séparée des corps et métriques de contexte. | Préserver la politique de données par fournisseur. Mesurer latence, résultat et provenance avec une liste positive avant toute extension de collecte. [Analyste M3.2](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M32_LOCAL_LLM_ANALYST.md) |
| Cycle de vie | Reprise du run et nettoyage au mieux. Le ZIP cloud vise les sources à transférer. | Archive de tâche, staging, journaux de reprise et sauvegarde d’installation distincte. | L’ADR 0008 prévoit transactions propriétaires, lecture fédérée et inventaire D. La reprise d’une session, la restauration d’un paquet et la persistance d’un effet exigent des critères distincts. [ADR 0008](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md) |
| Distribution et qualification | Verrous d’application, image partiellement rolling, CI multi-langages, score XBEN historique. | Binaires et CI avec PostgreSQL, banc L3 et fixtures de restauration. | Pour comparer des résultats, enregistrer le digest de l’image, les versions des dépendances, le corpus et le protocole. Publier les limites de couverture et distinguer fixtures, CTF et vérification hôte. [Qualification intégrée](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M359_WORKFLOW_QUALIFICATION.md) |

[Grille correspondante ARTEX](https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/COMPONENTS_V0.md) ·
[État des capacités et lots Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/ROADMAP.md)

## Classement pour validation

> Priorisation historique pour Argos V1.

| Classe | Priorité, coût et lot | Proposition et critère de décision |
| --- | --- | --- |
| **Conserver** | Haute · faible · C.2 et D–F | Garder les transactions propriétaires, les reçus vérifiés et la lecture fédérée. Un échec de projection ou une preuve référencée mais indisponible doit rester visible dans l’état du lecteur. |
| **Conserver** | Haute · faible · W2/P1.5 | Garder le mandat hors du modèle et le contrôle par adaptateur. Un juge ou un avis opérateur constitue une couche distincte et ne doit pas élargir l’autorisation du runtime. |
| **Améliorer** | Haute · moyen · D/E | Déclarer autorité, version du writer, dépendances de reprise et génération de preuve. Simuler le retour pré-C.2 et la perte d’une source sur copies. Ne pas attester une preuve que le lecteur ne peut plus résoudre. |
| **Améliorer** | Haute · moyen · W6/E | Séparer résultat du run, état de chaque export et état de chaque preuve. Qualifier les sorties partielles et obsolètes. Évaluer l’utilité d’une représentation de contre-preuve sans changer le niveau de preuve porté par le reçu. |
| **Refactoriser** | Conditionnelle · moyen à élevé · E/F | Comparer base par mission et stockage actuel selon la parité et la restauration mesurée. Garder les formats de présentation comme projections versionnées et reconstruisibles. Une refonte de writer dépend d’un défaut mesuré. |
| **Ajouter** | Haute · moyen · E/F | Tester sur copies synthétiques un crash entre écritures, un nettoyage inachevé et une reprise répétée. Vérifier la génération restaurée et les références conservées. Déclarer les effets encore indéterminés sans les rejouer. |
| **Ajouter** | Moyenne · moyen · F, M3.2–M3.5 | Évaluer une projection privée par tentative LLM, bornée et sans contenu. Séparer erreur, annulation, indisponibilité, latence et estimation de coût. Contrôler la croissance, les canaris et la cohérence des compteurs sur fixtures. |
| **Reporter** | Conditionnelle · moyen · W6/W8 | Évaluer SARIF sur besoin d’intégration explicite. Vérifier la stabilité des identifiants et la sémantique de fermeture en présence d’un run incomplet. |
| **Reporter** | Après les portes de la roadmap · élevé · P3/P4 et W8/W9 | Reporter intégration de harness, registre de skills opérationnel, externalisation cloud et changement de topologie. Les comparer séparément selon provenance, coût d’exploitation et qualification indépendante. |

## Point d’arrêt R&D.2

Soumettre la comparaison et les recommandations à validation. La revue
ne change ni la décision de l’ADR 0008 ni le périmètre de M4.3d.0-D.
**R&D.3 — Hermes** reste une étude distincte.
