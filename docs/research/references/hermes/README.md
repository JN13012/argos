# Hermes Agent

Relecture sélective de l’étude statique Argos V1, sur Hermes Agent au commit
`3408c521e7f27cf40785dcf46a26e35142b26c02` (MIT pour le dépôt principal).
Les extensions et certains contenus ont leurs propres notices. L’étude
historique a distingué les mécanismes visibles, les assertions des tests et
les évaluations amont. Les backends distants et la durabilité de l’ensemble
restent hors du périmètre établi. [Étude archivée](https://github.com/JN13012/argos/tree/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/hermes) ·
[Licence](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/LICENSE) ·
[Évaluations amont](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/evals)

- La persistance des sessions et des messages passe par des dépôts de
  conversation assemblés par profil, avec un support SQLite. Les
  caches, fichiers et services externes gardent des frontières de
  cohérence distinctes. [Assemblage](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence_assembly.py) ·
  [Contrats de conversation](https://github.com/NousResearch/hermes-agent/tree/3408c521e7f27cf40785dcf46a26e35142b26c02/persistence/conversation)
- Les CLI, gateway et dashboard offrent des surfaces de consultation
  distinctes. Le contrôle d’accès dépend de la surface utilisée. Une
  séparation des processus offre une frontière de panne, tandis que
  l’isolation système dépend des droits et du déploiement.
  [Documentation de sécurité](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/security.md) ·
  [Isolation des plugins](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/website/docs/user-guide/features/plugins.md)
- L’évaluation amont du rappel après compaction illustre comment mesurer
  les pertes du résumé sur un corpus donné. La lecture de cette étude
  ne qualifie ni la fidélité des résumés pour Argos ni les fournisseurs.
  [Évaluation de la compaction](https://github.com/NousResearch/hermes-agent/blob/3408c521e7f27cf40785dcf46a26e35142b26c02/evals/compaction/README.md)

**Comparaison historique Argos V1.** Les comparaisons entre exports de
session, preuves de mission et politique d’accès visaient les contrats V1.
[Architecture agentique V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/AGENTIC_CORE.md)
