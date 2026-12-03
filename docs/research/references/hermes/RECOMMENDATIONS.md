# Recommandations pour Argos

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les recommandations, priorités et portes de validation de ce document ont
été formulées pour Argos V1. Pour les choix validés de V2, voir
[l’architecture V2](../../../ARCHITECTURE.md).
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/hermes/RECOMMENDATIONS.md).

[Architecture Hermes](ARCHITECTURE.md) · [Grille des composants](COMPONENTS.md) ·
[Observabilité et cycle de vie](OBSERVABILITY_LIFECYCLE.md) ·
[Recommandations ARTEX](../artex/RECOMMENDATIONS.md) ·
[Recommandations Strix](../strix/RECOMMENDATIONS.md)

La revue identifie des contrats réutilisables pour Argos. Les acquis
de Hermes qui changent le comportement futur exigent une évaluation et
une politique de promotion propres. L’adoption d’un harness reste une
décision distincte de la reprise d’un concept.

## Différences et risques architecturaux

| Sujet | Hermes | ARTEX / Strix | Argos et concept transposable |
| --- | --- | --- | --- |
| Harness et modularité | Noyau Python généraliste avec surfaces, délégation et extensions multiples. Bon découpage d’interfaces. Compatibilité coûteuse entre modèles, plugins et profils. | ARTEX assemble des rôles métier avec Norma. Strix possède une coordination plus centrée sur le dossier de run et délègue au SDK une partie de ses sessions et outils. | Garder le CLI et les services déterministes. Un contrat de session, de capacité et de résultat permet de comparer ultérieurement des harness avec le même évaluateur. [Cible Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/AGENTIC_CORE.md) · [Alternatives](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/REFERENCES.md#hermes-ou-un-moteur-propre) |
| Autorisation et isolation | Autorités applicatives distinctes, registre et permissions par surface, profil et backend. Le backend local conserve les droits OS du compte. | ARTEX sépare hooks, protections hôte et réseau. Strix assemble Docker et un garde facultatif limité à certains appels. | Conserver politique d’effets et budgets par transport sous autorité Argos. Exposer séparément identité de profil, racine des données et droits d’exécution. Le registre ne doit pas élargir ces droits. [Politique](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/WEB_HTTP_POLICY.md) · [Isolation](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/WORKER_ISOLATION.md) |
| État, reçus et rapport | Dépôts SQLite par profil, filiation, générations de worker et reçus internes. Exports de session et rapports de maintenance. | ARTEX matérialise les preuves et versionne leur lien au rapport. Strix persiste des références et projections distinctes. | L’autorité des reçus, des révisions et des constats reste propriétaire. Rendre une preuve indisponible et un reçu incomplet explicites dans la projection. [C.2](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/OBSERVABILITY_C2_QUALIFICATION.md) · [Rapport W6](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/WEB_CLIENT_REPORT.md) |
| Contexte et mémoire | Interfaces de sélection, compaction, notes de profil, recherche et fournisseurs externes. Fort degré de personnalisation, avec risque d’altération, de rappel incomplet et de transferts non souhaités. | ARTEX combine contexte intégré et leçons. Strix privilégie la compaction de session et les auxiliaires du run. | Préserver le contexte consultatif borné et les identifiants vérifiés. Mesurer le rappel et l’effet de la compaction sur les observations utiles avant toute synthèse nouvelle. [Mémoire M3.4](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M34_MEMORY_ENGINE.md) · [Qualification intégrée](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M359_WORKFLOW_QUALIFICATION.md) |
| Knowledge, skills et apprentissage | Les références distillées complètent les skills. La revue peut écrire des acquis. Le curateur conserve provenance, snapshots et blobs selon les réglages. | ARTEX fournit un pack statique et des leçons rétractables. Strix fournit un registre documentaire de skills et un suivi d’usage. | Garder données sources, mémoire consultative et méthodes promues comme supports d’autorité distincts. Pour une méthode acquise, demander version source, résultat indépendant, auteur, diff et retour arrière. [Connaissance M3.5](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/KNOWLEDGE_ENGINE_SPEC.md) · [Roadmap P3/P4](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/ROADMAP.md#dépendances-m3-et-w0w9) |
| Fournisseurs et plugin | Registres et transports séparés, providers auxiliaires et extensions Python. L’option hôte de plugin sépare certains processus et augmente les contrats du protocole. | ARTEX a un pool et une couche d’enregistrement. Strix instrumente ses voies natives et LiteLLM par tentative. | Séparer modèle logique, voie de transport et fournisseur effectif si le besoin est démontré. Éprouver la compatibilité et la révocation avant d’ouvrir une extension. [Analyste Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/product/M32_LOCAL_LLM_ANALYST.md) |
| Cycle de vie et profils | Sauvegardes, import, réparation de profils et conservation différenciée. Les protections ciblées ne suppriment pas le coût d’un parc de stores et d’extensions. | ARTEX a des paquets froids avec reprise, Strix dissocie relance et archive de transfert. | Déclarer autorité, writer, état des sauvegardes et dépendances dans D. Évaluer la base par mission et la reprise sur copies dans E/F. [ADR 0008](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md) |
| Tests et coût | Contrats, lanes hôte et mesures ciblées de comportement ou de rappel. Les résultats dépendent du modèle et de la version. | ARTEX distingue fixtures et L3. Strix annonce un résultat XBEN historique et fournit des suites ciblées. | Versionner corpus, sources, modèles, transports, limites et états d’échec. Comparer coûts et résultats sous le même protocole. Un canari fournisseur ne prouve pas une garantie de mission. [Corpus Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/benchmarks/web/README.md) |

## Classement pour validation

> Priorisation historique pour Argos V1.

| Classe | Priorité, coût et lot | Proposition et critère de décision |
| --- | --- | --- |
| **Conserver** | Haute · faible · D–F et W2/P1.5 | Garder l’ADR 0008, les transactions propriétaires, la lecture fédérée et les contrôles Argos. Les paramètres du harness, ses profils et ses plugins n’accordent aucun droit de mission. |
| **Conserver** | Haute · faible · M3.4/M3.5 et W6 | Garder les sources, mémoires, projections et preuves dans leurs domaines. Toute restitution conserve les références vérifiables et indique ce qui est incomplet. |
| **Améliorer** | Haute · moyen · D/E | Déclarer l’identité du store, le profil de données, le writer, la génération et le périmètre réellement restaurable. Tester incompatibilité de writer et confusion de racine sur copies. |
| **Améliorer** | Moyenne · moyen · M3.5/F | Définir la provenance des transformations de contexte et leurs limites. Comparer rappel de faits attendus, taux de références conservées, tokens et durée sur fixtures. |
| **Refactoriser** | Conditionnelle · moyen à élevé · E/F | Si les tests montrent un défaut mesuré, séparer ports de lecture, d’écriture et d’administration là où l’autorité du store le justifie. Évaluer compatibilité des vieux lecteurs et parité après reprise avant de déplacer un writer. |
| **Ajouter** | Haute · moyen · E/F | Distinguer dans les essais restauration complète, restauration structurelle et état indéterminé. Couvrir preuve absente, opération partiellement publiée, reprise répétée et snapshot trop grand pour le contrôle complet. |
| **Ajouter** | Moyenne · moyen · P3/P4 après validation des prérequis | Spécifier la provenance et le versionnement d’une proposition de méthode. Son acceptation exige diff avant/après, lien à la source vérifiée, évaluation indépendante, approbation et retour réversible. Commencer sur cas consultatifs privés, sans promotion automatique. |
| **Reporter** | Après W8/W9 · élevé · architecture agentique | Reporter l’intégration de Hermes, l’exposition de plugins généralistes et les mémoires externes. Une décision d’adoption demande un contrat borné, des preuves portables, une analyse des dépendances et des résultats comparatifs sous la même politique. |
| **Reporter** | Conditionnelle · élevé · après besoin établi | Reporter entraînement et constitution de corpus de trajectoires. La génération de skills et la mémoire persistante ne nécessitent pas de modifier les poids du modèle. |

## Point d’arrêt R&D.3

Soumettre la cartographie et les recommandations Hermes à validation.
L’étude n’engage ni adoption de dépendance ni décision de roadmap.
**R&D.4 — Comparaison globale** reste une étude distincte.
