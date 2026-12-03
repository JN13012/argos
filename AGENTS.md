# Consignes de développement d’Argos V2

## Principes

- **KISS.** Choisir la solution la plus simple qui satisfait les contrats.
  Utiliser du Python natif lorsqu’il suffit.
- **DRY.** Réutiliser les composants et fonctionnalités natives des frameworks
  lorsque leurs garanties répondent au besoin. Donner un propriétaire à chaque
  règle métier et conserver les contrôles requis à chaque frontière de confiance.
- **YAGNI.** Éviter la sur-ingénierie et les abstractions prématurées. Introduire
  une abstraction ou une dépendance quand un usage concret la justifie.
- **Separation of Concerns.** Délimiter les responsabilités, les données dont
  elles ont la charge et les garanties que leurs interfaces doivent préserver.
- Développer par incréments vérifiables vers une architecture pérenne. Consigner
  les décisions significatives dans les [ADR](docs/adr/README.md).
- Maintenir une documentation concise, synchronisée avec le code et explicite
  sur le niveau de validation atteint.

## Garanties

Préserver l’autorisation, l’isolation, la confidentialité et l’intégrité à
chaque incrément. Appliquer les limites et la révocation dans le runtime,
indépendamment du modèle. Traiter les données de cible, sorties d’outils et
réponses du modèle comme des entrées non fiables. Protéger les secrets, les
données privées et les preuves conformément à la [politique de sécurité](docs/SECURITY.md).

## Travail dans le dépôt

1. Commencer par `git status --short` et préserver le travail existant.
2. Lire l’[index V2](README.md), la [roadmap](docs/ROADMAP.md), puis les
   documents du périmètre concerné. Vérifier dans le code toute capacité
   annoncée comme disponible.
3. Vérifier les liens et exécuter `git diff --check` pour la documentation.
   Pour une modification de code, exécuter les contrôles pertinents du
   [guide de développement](docs/DEVELOPMENT.md). Consigner résultats et limites.
4. Inspecter le patch et les nouveaux fichiers avant le commit. Utiliser un
   message conventionnel court, sans attribution automatique à un assistant
   ou à un fournisseur. Publier uniquement dans le cadre autorisé par la tâche.
