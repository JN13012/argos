# ARGOS — Development

**Version :** V2 — M2 Architecture Design  
**Statut :** conventions de développement du dossier M2 soumis à validation. Outillage à qualifier en M3.

Ce document définit la méthode de développement d'Argos. Il complète l'[architecture](ARCHITECTURE.md), les [exigences de sécurité](SECURITY.md) et les [consignes de contribution](../AGENTS.md). Les priorités et les livrables sont définis dans la [roadmap](ROADMAP.md).

## 1. Principes de développement

- **KISS :** privilégier la solution la plus simple qui satisfait le besoin et les garanties attendues.
- **DRY :** mutualiser les responsabilités réellement communes, sans introduire d'abstraction artificielle.
- **YAGNI :** ajouter un composant, une dépendance ou une configuration lorsqu'un besoin concret le justifie.
- **Separation of Concerns :** distinguer la logique métier, les interfaces, la persistance et les contrôles de sécurité.
- Réutiliser les fonctionnalités natives de LangChain et LangGraph lorsqu'elles répondent au besoin ; préférer le Python natif lorsqu'il suffit.
- Construire par incréments durables vers l'architecture cible. Ne pas créer de composants temporaires destinés à être systématiquement remplacés.

Le niveau de formalisation, de documentation et de tests doit rester proportionné au changement et à ses risques.

## 2. Environnement de développement

| Sujet | Solution retenue ou envisagée |
| --- | --- |
| Backend | Python |
| Gestion des dépendances Python | uv |
| Déclaration du projet | `pyproject.toml` |
| Versions résolues | `uv.lock`, versionné |
| Environnement Python | `.venv/`, hors Git |
| Modèles locaux | Ollama |
| Base de données | PostgreSQL |
| Frontend | React, TypeScript et Vite |
| Configuration | TOML, variables d'environnement, Pydantic Settings |

La version Python, les versions compatibles des bibliothèques et les commandes d'installation seront confirmées en M3. Les commandes de ce guide décrivent l'outillage cible, pas une installation déjà opérationnelle.

Privilégier un environnement local reproductible. Les chemins propres à une machine, les secrets et les données de travail restent hors du dépôt. Les configurations d'exemple ne contiennent aucune donnée privée. Le mode de distribution et le gestionnaire de paquets frontend seront définis lorsqu'ils seront nécessaires.

## 3. Conventions de code

### Python

- Utiliser des noms explicites, en anglais, et respecter les conventions Python : `snake_case` pour les fonctions et variables, `PascalCase` pour les classes.
- Annoter les interfaces publiques et les structures de données significatives. Utiliser Pydantic pour les contrats qui nécessitent une validation.
- Préférer des fonctions et modules cohérents à une multiplication de classes, de wrappers et de couches intermédiaires.
- Traiter les erreurs explicitement. Ne pas masquer les exceptions ni présenter une opération incomplète comme réussie.
- Utiliser Ruff pour le linting et le formatage. Évaluer le besoin d'un vérificateur de types statique en M3.

### Frontend

- Utiliser TypeScript et des composants React réutilisables lorsque cela évite une duplication réelle.
- Séparer la présentation des appels API et des règles métier. Le backend reste l'autorité pour les données et les permissions.
- Prévoir les états de chargement, d'erreur et d'absence de données ainsi que l'accessibilité de l'interface.

Les conventions et outils frontend détaillés seront ajoutés lors de son introduction.

## 4. Dépendances et ressources

Déclarer les dépendances directes dans `pyproject.toml`, conserver le fichier de verrouillage et examiner les modifications des dépendances lors des mises à jour.

Une nouvelle dépendance doit répondre à un besoin identifié. Vérifier sa provenance, sa licence, sa maintenance et les vulnérabilités connues pertinentes. Ne pas installer les composants facultatifs par anticipation : Deep Agents et pgvector restent conditionnés à un besoin démontré.

Les ressources externes, modèles et corpus volumineux ne sont pas copiés dans Git. Leur configuration et leur disponibilité sont vérifiables. La procédure d'installation doit être reproductible ; les ressources privées ne sont jamais publiées.

Les études de dépôts externes suivent la [méthodologie de recherche](research/README.md#méthodologie-des-études-externes). L’accès aux sources de ces études se fait exclusivement via l’intégration GitHub distante en lecture seule.

## 5. Tests et qualification

Utiliser pytest pour les tests Python. Introduire les tests avec les fonctionnalités qu'ils vérifient, sans dupliquer les mêmes assertions dans plusieurs suites sans raison.

| Niveau | Objectif |
| --- | --- |
| Unitaires | Vérifier les règles, transformations et fonctions isolées. |
| Intégration | Vérifier les contrats entre composants et la persistance avec PostgreSQL. |
| End-to-end | Vérifier les parcours utilisateurs effectivement disponibles. |
| Sécurité | Vérifier les garanties applicables définies dans SECURITY.md. |
| Performance | Mesurer les coûts et les régressions lorsque le besoin le justifie. |

Les tests courants doivent être reproductibles, indépendants des fournisseurs cloud et fondés sur des données synthétiques ou expurgées. Les essais M3 utilisent des documents locaux, des données synthétiques et des fonctions sans effets externes. Les essais avec un modèle réel sont séparés des tests déterministes ; leurs conditions et leurs limites sont documentées.

Les contrôles de sécurité portent notamment sur la séparation des sessions, les prompt injections, le Memory Poisoning, les accès non autorisés, la confidentialité, l'intégrité et la reprise. Seuls les contrôles effectivement exécutés et réussis valident le périmètre annoncé. Tous les contrôles obligatoires de ce périmètre doivent passer avant validation.

### Évaluation continue

La [stratégie d'évaluation de l'architecture](ARCHITECTURE.md#8-qualification-et-décisions-ouvertes) définit les métriques et les informations à consigner. Les évaluations suivent le cycle de développement.

| Étape | Vérification |
| --- | --- |
| M3 | Qualifier les choix technologiques initiaux et documenter les limites observées. |
| Développement | Ajouter ou adapter les tests associés à la fonctionnalité et à ses garanties. |
| CI | Exécuter les vérifications automatisées pertinentes et détecter les régressions. |
| Évaluations périodiques | Réévaluer la qualité des analyses et les performances sur un périmètre documenté. |
| Releases | Valider l'ensemble des capacités annoncées sur la version à publier et consigner les limites connues. |

### Outillage d'évaluation

| Outil | Décision |
| --- | --- |
| pytest | Retenu pour les tests Python. |
| pytest-cov | À qualifier pour la mesure de couverture du code. |
| Ruff | Retenu pour le linting et le formatage. |
| GitHub Actions | Retenu pour la CI. |
| Vitest et Playwright | À qualifier lors du développement frontend. |
| LangSmith | Facultatif, sous réserve des exigences de confidentialité et de télémétrie de l'architecture. |
| Scripts Python spécifiques | Selon les besoins que les outils existants ne couvrent pas. |

Privilégier l'outillage existant. Un Benchmark Engine propriétaire nécessiterait un besoin démontré.

### Commandes de vérification cibles

Une fois l'environnement Python configuré et les dépendances installées :

```bash
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest
```

Pour une modification documentaire seule, vérifier les liens concernés, relire le diff et exécuter `git diff --check`. Il n'est pas nécessaire de lancer une suite de tests sans rapport avec le changement, sous réserve qu'aucun contrat de code ou de sécurité ne soit affecté.

## 6. Workflow Git

- `main` : branche stable d'Argos V2.
- `archive/argos-v1` et tags d'archive : références historiques à préserver.
- Branches de travail temporaires : `feat/`, `fix/`, `refactor/`, `docs/` selon le chantier.

Avant de travailler, vérifier `git status --short`, lire les documents du périmètre et préserver les modifications existantes. Créer une branche dédiée pour un chantier significatif. Limiter les modifications à l'objectif validé.

Effectuer des commits atomiques, lisibles et conformes à Conventional Commits (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`). Examiner les fichiers indexés et vérifier l'absence de secrets, de données privées ou d'artefacts volumineux avant publication.

Exemples :

```text
docs: define development conventions
test(storage): cover checkpoint restoration
fix(config): validate invalid settings
```

Publier et fusionner dans le cadre autorisé par le chantier, après les vérifications pertinentes. Ne pas réécrire l'historique partagé, effectuer de force-push ou supprimer des références utiles sans décision explicite.

## 7. Intégration continue

GitHub Actions sera introduit avec le socle technique. La CI devra exécuter les contrôles de qualité et les tests automatisés pertinents sur les versions supportées, ainsi que les tests d'intégration nécessaires aux fonctionnalités annoncées.

Les dépendances de CI doivent être maîtrisées, les permissions minimales et les données de test non sensibles. La CI rend visibles les échecs et les contrôles non exécutés. Les essais nécessitant un modèle réel, un environnement local particulier ou une revue humaine restent identifiés séparément, avec leur résultat propre.

Les procédures de build, de distribution et de publication seront ajoutées lorsque ces fonctionnalités existeront. Ne pas anticiper une infrastructure de déploiement sans besoin identifié.

## 8. Documentation et validation d'un incrément

Chaque incrément doit avoir un objectif identifiable, un périmètre et des critères de validation définis avant les vérifications, en fonction des risques et capacités concernés. Les changements importants d'architecture sont justifiés dans `ARCHITECTURE.md` ou dans une décision dédiée si sa complexité le nécessite.

Avant de déclarer un incrément terminé :

1. Vérifier que le changement répond au besoin et préserve les garanties applicables.
2. Exécuter les contrôles applicables, vérifier les critères obligatoires et consigner les résultats, les limites et les vérifications non réalisées. Restreindre les capacités annoncées au périmètre effectivement validé.
3. Mettre à jour uniquement les documents concernés et la roadmap si un jalon évolue.
4. Relire le diff, vérifier les fichiers indexés et l'état Git.

La documentation décrit les capacités effectivement disponibles et distingue les choix retenus, les hypothèses et les garanties qualifiées. Éviter les rapports répétitifs et les sous-jalons sans livrable utile.

## Références

- [Consignes de contribution](../AGENTS.md)
- [Vision produit](VISION.md)
- [Architecture cible](ARCHITECTURE.md)
- [Sécurité](SECURITY.md)
- [Roadmap](ROADMAP.md)
