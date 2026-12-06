# ARTEX — Benchmarks & Performance

Étude documentaire complémentaire pour Argos V2 — 3 décembre 2026.

**Révision étudiée :** `becc47a58fa8859274a9fcd5cd9e599173f5445b` du fork [JN13012/ARTEX](https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b). Les fichiers source sont examinés statiquement ; aucun benchmark, test ou scanner n'a été exécuté dans cette étude.

## 1. Responsabilités et périmètre

ARTEX sépare la qualification de son logiciel de l'évaluation de ses résultats métier. Un test de code réussi ne démontre ni l'exactitude d'un constat ni la couverture réelle d'une application. Inversement, un résultat métier correct ne démontre pas la sûreté de l'infrastructure.

| Niveau | Objet évalué | Limite |
| --- | --- | --- |
| Tests unitaires | Comportement des composants | Ne couvrent pas tous les parcours réels |
| Tests d'intégration | Interactions entre services et persistance | Dépendent de l'environnement |
| Détection de courses | Accès concurrents | Limitée aux chemins effectivement exercés |
| Tests frontend | Comportements de l'interface | Ne prouvent pas la qualité de l'analyse |
| Tests adversariaux | Garanties de sécurité spécifiques | Ne prouvent pas une résistance universelle |
| Benchmark L3 | Qualité des résultats métier | Dépend du corpus et de la méthode d'évaluation |

## 2. Organisation des sources

| Fichier | Responsabilité observée |
| --- | --- |
| [`scripts/benchmark/README.md`](https://github.com/JN13012/ARTEX/blob/becc47a5/scripts/benchmark/README.md) | Protocole d'évaluation L3, règles, limites |
| [`scripts/benchmark/run_bench.py`](https://github.com/JN13012/ARTEX/blob/becc47a5/scripts/benchmark/run_bench.py) | Programme d'évaluation décrit par le README ; non audité intégralement ici |
| [`scripts/benchmark/drost.py`](https://github.com/JN13012/ARTEX/blob/becc47a5/scripts/benchmark/drost.py) | Intégration DrostBench ; présence vérifiée |
| [`scripts/benchmark/ground_truth/juice-shop.json`](https://github.com/JN13012/ARTEX/blob/becc47a5/scripts/benchmark/ground_truth/juice-shop.json) | Vérité terrain versionnée de huit constats |
| `scripts/benchmark/test_run_bench.py`, `test_drost.py` | Tests du banc ; présence vérifiée |
| [`agent/p43_adversarial_bench_test.go`](https://github.com/JN13012/ARTEX/blob/becc47a5/agent/p43_adversarial_bench_test.go) | Tests adversariaux de garanties applicatives |
| [`.github/workflows/ci.yml`](https://github.com/JN13012/ARTEX/blob/becc47a5/.github/workflows/ci.yml) | Vérifications automatisées |
| [`scripts/verify.sh`](https://github.com/JN13012/ARTEX/blob/becc47a5/scripts/verify.sh) | Vérifications locales du projet |

## 3. Corpus et vérité terrain

Le protocole L3 documente deux corpus principaux : OWASP Juice Shop et DrostBench v1. Ils sont distincts des tests unitaires et d'intégration du logiciel.

| Corpus | Contenu attesté | Portée |
| --- | --- | --- |
| Juice Shop | Huit entrées dans le JSON de référence | Sous-ensemble de constats connus, non inventaire exhaustif |
| DrostBench v1 | Cent applications de laboratoire, selon le README | Diversité de scénarios web ; pas une mesure de tous les domaines cyber |

La vérité terrain est une référence d'évaluation, pas une preuve qu'un produit connaît ou couvre toute la surface applicative. Le fichier Juice Shop porte une version descriptive v1 ; elle ne permet pas, seule, de certifier la version exacte du conteneur effectivement exécuté. La présence d'un corpus ne constitue pas un résultat de benchmark.

## 4. Qualité de l'évaluation

Le protocole L3 sépare plusieurs dimensions du jugement : composant, classe de faiblesse, compréhension du mécanisme et justification. Une mesure agrégée peut masquer des écarts entre ces dimensions.

La documentation prévoit notamment :

- Un évaluateur LLM distinct du modèle évalué par défaut ; une dérogation explicite existe.
- Des cas de contrôle destinés à vérifier que l'évaluateur distingue une réponse correcte d'une réponse erronée ou vague.
- Une distinction entre constat hors vérité terrain et faux positif établi.
- Des dénominateurs explicites et un intervalle de confiance de Wilson à 95 % pour l'agrégat documenté.
- La conservation du rapport et des résultats JSON pour permettre une revue humaine.

Ces mécanismes améliorent la lisibilité de l'évaluation mais ne suppriment pas les erreurs de jugement. Un évaluateur distinct n'est pas nécessairement indépendant au sens statistique : des modèles peuvent partager des biais ou des données d'entraînement.

## 5. Tests logiciels et intégration continue

Le workflow CI examiné prévoit un service PostgreSQL 16 Alpine, des suites Go, une vérification de concurrence sur un ensemble de packages et un contrôle de vulnérabilités des dépendances Go (`govulncheck`). La vérification locale inclut également des tests frontend, des vérifications Python du banc et, selon les options et outils disponibles, la construction du frontend et ShellCheck.

Les tests PostgreSQL peuvent être ignorés lorsque la configuration nécessaire est absente. La présence d'une suite de tests ou d'un workflow ne permet donc pas d'affirmer que toutes les vérifications passent ni de publier un taux de couverture du code.

Les tests adversariaux identifiés portent notamment sur la validité des liens entre constats, actifs et preuves ainsi que sur la gestion des erreurs de périmètre. Ils documentent des garanties ciblées, sans prouver une sécurité générale.

## 6. Couverture : trois notions à distinguer

| Notion | Signification |
| --- | --- |
| Couverture du code | Part du code exercée par une suite de tests ; aucune valeur mesurée dans cette étude |
| Couverture fonctionnelle | Fonctions et cas de comportement dont la validation est documentée |
| Couverture métier | Étendue des travaux et constats enregistrés dans le contexte évalué |

Le Coverage Ledger d'ARTEX relève de la troisième notion ; il ne remplace ni la couverture du code ni une mesure indépendante de la qualité des conclusions. Voir [DOUBLE_GRAPH.md](DOUBLE_GRAPH.md).

## 7. Performances, reproductibilité et limites

Le README indique que les résultats d'une exécution isolée sont bruités. Il rapporte un écart de l'ordre de 14 fois dans des travaux relatifs à un fork de VulnHunter ; ce chiffre n'est pas un résultat mesuré d'ARTEX et ne doit pas lui être attribué.

Le banc conserve les versions de méthode et de vérité terrain, l'identité des modèles sujet et juge ainsi que le statut terminal du travail. Ces métadonnées contribuent à interpréter les résultats, mais ne garantissent pas une reproduction exacte.

Aucune mesure de latence, consommation mémoire, coût LLM, débit ou taux de couverture logicielle n'a été établie ici. Les sources inspectées ne suffisent pas à démontrer une supériorité d'ARTEX sur Strix ou un autre produit. Les sorties de benchmark sont annoncées comme exclues de Git ; l'absence de résultats dans l'arborescence ne prouve pas qu'aucune mesure n'a été effectuée ailleurs.

## 8. Points forts et limites

| Point fort constaté | Limite ou réserve |
| --- | --- |
| Séparation entre tests logiciels et évaluation métier | Les résultats des suites n'ont pas été vérifiés |
| Vérité terrain et méthode versionnées | Le corpus ne couvre pas tous les usages |
| Plusieurs dimensions de qualité | L'évaluateur LLM reste faillible |
| Traçabilité des résultats | Les rapports peuvent contenir des données sensibles |
| Dénominateurs et incertitude explicités | Un échantillon de huit entrées reste limité |
| Détection de courses et tests adversariaux | Garanties limitées aux cas exercés |

## 9. Questions de recherche pour Argos V2

Sans définir de moteur de benchmark propriétaire ni de seuil arbitraire, retenir la distinction entre tests logiciels, exactitude des analyses documentaires et vérification des preuves. Pour les traitements documentaires et défensifs, examiner les erreurs de classification, les citations non étayées, la fidélité des résumés, la séparation des sessions et la protection des données. Mesurer aussi la latence et les coûts dans des conditions documentées lorsque ces fonctionnalités existent.

La définition du protocole d'Argos, le choix des outils de couverture et les seuils d'acceptation restent à décider. Les conclusions d'ensemble seront consolidées dans [RECOMMENDATIONS.md](RECOMMENDATIONS.md).

## 10. Niveau de preuve

- **Vérifié statiquement :** existence des sources du banc, huit entrées de référence Juice Shop, présence de tests adversariaux, configuration CI et vérifications locales.
- **Documenté par ARTEX :** périmètre DrostBench, règles d'évaluation L3 et limites statistiques.
- **Non démontré dans cette étude :** exécution des suites, précision effective, couverture réelle, performance, résistance générale aux injections, comparaison avec d'autres produits.

Sources complémentaires : [Architecture ARTEX](https://github.com/JN13012/ARTEX/blob/becc47a5/docs/ARCHITECTURE.md), [Roadmap publique #440](https://github.com/BaaRai/ARTEX/issues/440), [étude historique des composants](https://github.com/JN13012/argos/blob/3d319dc927344e80d7686993f8661f7cdc95c8bd/docs/research/references/artex/COMPONENTS_V0.md), [observabilité](OBSERVABILITY_LIFECYCLE.md).
