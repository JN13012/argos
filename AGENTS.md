# Contribuer à Argos V2

- **KISS.** Choisir la solution la plus simple qui satisfait le besoin.
- **DRY.** Éviter les duplications et réutiliser les composants existants
  lorsqu’ils répondent au besoin.
- **YAGNI.** Développer uniquement ce qui répond à un besoin identifié.
- **Separation of Concerns.** Délimiter les responsabilités et leurs interfaces.
- Privilégier les fonctionnalités natives des frameworks lorsqu’elles
  répondent au besoin. Employer le Python natif lorsqu’il est plus simple.
  Éviter la sur-ingénierie, les abstractions prématurées et les wrappers inutiles.
- Justifier toute nouvelle dépendance et toute décision d’architecture
  significative.
- Construire par incréments durables vers l’architecture cible, sans
  implémentations temporaires de type MVP.

Préserver les garanties indépendantes d’autorisation, d’isolation, de
révocation, de confidentialité et d’intégrité décrites dans
[Sécurité](docs/SECURITY.md).

Garder la documentation concise et synchronisée avec le code. Consulter la
[roadmap](docs/ROADMAP.md) avant de travailler sur un jalon. Examiner le diff
et vérifier les modifications avant chaque commit. Faire des commits atomiques
au format Conventional Commits. Suivre le [guide de développement](docs/DEVELOPMENT.md).
