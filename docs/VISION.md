# Vision produit

Argos est un projet personnel de recherche et développement mené dans le
cadre d’un MSc en informatique spécialisé en cybersécurité à Epitech.
L’objectif est d’étudier les architectures agentiques et leur apport aux
opérations de cybersécurité. Argos s’adresse aux professionnels et aux
étudiants, pour l’apprentissage, la recherche et la validation technique.

## Proposition de valeur

La plateforme IA multi-agents vise à aider un opérateur à traiter des
observations, comprendre leur provenance et restituer les résultats dans
un format exploitable. L’assistance doit rendre visibles le périmètre de
travail, les éléments qui étayent un résultat et les limites de ce qui a
été vérifié. Le premier domaine est l’assistance au pentest autorisé.

À terme, les autres domaines envisagés sont le SOC, la réponse aux
incidents, l’investigation numérique, l’audit de code et le renseignement
sur les menaces. Leur ordre au-delà du premier domaine reste ouvert.

## Usage et principes

- **Local-first.** Privilégier les modèles locaux et la maîtrise des données
  de travail. Le cloud est facultatif. Les fournisseurs, les modalités
  d’activation et les flux de données restent à définir.
- **Interfaces.** Concevoir d’abord l’usage en ligne de commande. Le frontend
  vient ensuite.
- **Autorisation et traçabilité.** Les expérimentations se déroulent dans des
  environnements locaux, des laboratoires CTF, des applications volontairement
  vulnérables ou des systèmes explicitement autorisés. Les garanties restent
  indépendantes du modèle. [Sécurité](SECURITY.md)
- **Simplicité et modularité.** Avancer par incréments durables, garder des
  responsabilités claires et justifier les dépendances par les besoins.
  [Consignes de contribution](../AGENTS.md)

## Décisions ouvertes

La distribution, le stockage, le contenu de la première tranche utilisable
et ses critères d’acceptation restent à définir. Les [choix validés](ARCHITECTURE.md)
et les [questions issues de la recherche](research/synthesis/QUESTIONS_DE_CONCEPTION.md)
servent de point de départ aux jalons suivants.
