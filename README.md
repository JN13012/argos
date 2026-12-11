# Argos V2

Argos V2 est un projet de plateforme IA multi-agents local-first pour les professionnels et les étudiants en cybersécurité. Il vise à réduire les tâches répétitives, contextualiser les analyses et rendre les observations, les preuves et les limites consultables et vérifiables. La priorité est l’assistance aux audits web et API autorisés, d’abord depuis le CLI.

| Domaine | Périmètre envisagé |
| --- | --- |
| INTEL | Renseignement sur les menaces et analyse des sources ouvertes. |
| ATTACK | Assistance aux audits et aux tests d’intrusion autorisés. |
| DEFEND | Assistance aux opérations de défense et aux investigations. |
| GOVERN | Risques, conformité, recommandations et restitution. |

## Architecture cible

La stack retenue repose sur un monolithe modulaire Python avec LangChain et LangGraph, Ollama pour l’inférence locale, PostgreSQL et un stockage privé des fichiers. Les interfaces prévues utilisent Typer et Rich pour le CLI, FastAPI avec REST et SSE pour l’API, puis React, TypeScript et Vite pour le frontend. Les fournisseurs de modèles cloud restent facultatifs.

## État du projet

Le dépôt V2 contient la documentation et les études. L’archivage de V1 et la vision produit sont clôturés. M1.1 est en cours avec [3 études techniques clôturées sur 12](docs/research/references/artex/README.md#index-des-études), soit 25 %. La prochaine étude porte sur l’architecture agentique d’ARTEX. La conception architecturale (M2) reste soumise à validation. M3 est le prochain jalon de qualification technologique, après satisfaction de ses prérequis. Les fonctionnalités de la cible V2 restent à développer.

## Documentation

- [Vision produit](docs/VISION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Garanties de sécurité](docs/SECURITY.md)
- [Développement](docs/DEVELOPMENT.md) et [consignes de contribution](AGENTS.md)
- [Index des recherches](docs/research/README.md)

[V1 est consultable dans l’archive historique.](https://github.com/JN13012/argos/tree/archive/argos-v1)
