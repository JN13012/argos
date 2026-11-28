# ADR 0008 — Audit fédéré et cycle de vie local

**Statut accepté.** Validation architecturale le 28 novembre 2026.
C.1 commence par la lecture fédérée Pentest et Web sur archives autorisées.

## Contexte

Pentest, Web et revue possèdent déjà des transactions de fin liant état,
historique et preuve. Recon conserve principalement son instantané
courant. Les chemins historiques restent utilisés par les revues, la
mémoire et des lecteurs de résultats. Les risques et sources sont
inventoriés dans [l’audit](../OBSERVABILITY_LIFECYCLE_AUDIT.md).

## Décision

Projeter les faits depuis leurs stores propriétaires dans un contrat
versionné Core. Ajouter des écritures dans les transactions existantes
uniquement pour les faits manquants, à partir de C.2. Garder des adaptateurs métier
distincts pour les états, preuves et vérifications. Unifier la lecture
et les références avant toute consolidation physique.

En E, comparer le stockage actuel à une base canonique par mission
complétée par un catalogue global reconstructible. Préserver
[`ARGOS_DATA_HOME` et les chemins explicites](0005-local-data-home.md).
Les épingles et règles de conservation constituent des métadonnées
d’autorité qu’un catalogue ne peut pas réinventer.

## Alternatives et conséquences

| Alternative étudiée | Conséquence |
| --- | --- |
| Journal central répliquant états, décisions et preuves | Deux sources à réconcilier et nouvelle frontière de commit. Option écartée pour le pilote. |
| Uniquement des vues sur les tables actuelles | Suffisant pour la première lecture. Les refus évincés et transitions Recon remplacées resteraient irrécupérables. |
| Une base par famille de données et par mission | Plus de coordination à la restauration. À réexaminer seulement si un besoin mesuré impose une séparation supplémentaire. |
| Stockage actuel sans séparation physique | Préserve la compatibilité et sert de témoin. Le pilote mesurera la contention, la restauration sélective et le coût d’un catalogue. |

Le coût de vérification et la croissance des écritures doivent être
mesurés avant bascule. Le contrat, la politique, les seuils et le plan
réversible sont détaillés dans [la conception](../OBSERVABILITY_LIFECYCLE.md).
