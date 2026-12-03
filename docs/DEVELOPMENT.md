# Développement

Le jalon M0 porte sur la documentation et les références Git. Partir de
`git status --short`, puis lire [AGENTS.md](../AGENTS.md) et la [roadmap](ROADMAP.md).

## Validation documentaire

1. Vérifier les liens locaux, les états de la roadmap et la cohérence des
   choix avec la vision, l’architecture et la sécurité.
2. Examiner `git diff --check`, le patch et les fichiers ajoutés. Vérifier
   que le commit contient uniquement les fichiers attendus.
3. Lors d’une publication, comparer les SHA et références locales avec
   `git ls-remote`. Garder les données privées dans leurs emplacements locaux.

Le code et les tests V1 restent disponibles pour consultation. Les commandes
de contrôle V1 sont consultables dans son
[AGENTS.md archivé](https://github.com/JN13012/argos/blob/archive/argos-v1/AGENTS.md#vérifier-à-la-bonne-échelle).
Les commandes de développement V2 seront documentées avec le premier socle
exécutable.
