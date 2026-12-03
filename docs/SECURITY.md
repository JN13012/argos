# ARGOS — Security

**Version :** V2 — M2 Architecture Design  
**Statut :** exigences de conception, à implémenter et à qualifier.

La sécurité d'Argos vise à protéger les agents, les données, les ressources et les opérations. Elle repose sur des contrôles proportionnés aux risques, indépendants du modèle, et sur les principes KISS, DRY, YAGNI et Separation of Concerns.

Ce document définit les garanties attendues, sans imposer de mécanismes techniques prématurés. Les choix d'implémentation relèvent de l'[architecture](ARCHITECTURE.md).

## 1. Cadre d'utilisation et supervision

Argos est destiné à un usage pédagogique, expérimental et professionnel en cybersécurité, sur des ressources détenues par l'opérateur ou faisant l'objet d'une autorisation explicite.

L'opérateur définit le cadre des opérations et conserve leur maîtrise. L'interface doit rendre les permissions, les limites et les motifs d'un éventuel blocage compréhensibles.

## 2. Sécurité des agents

La protection contre les prompt injections directes et indirectes constitue une priorité.

- Séparer les instructions de confiance des données consultées.
- Traiter les documents, pages externes, résultats d'outils, contenus de skills et réponses des modèles comme des données potentiellement non fiables.
- Empêcher ces contenus de modifier les permissions, de détourner les opérations ou de provoquer une divulgation non autorisée.
- Préserver la séparation des sessions, du contexte et de la mémoire, y compris après compaction ou reprise.
- Vérifier les résultats significatifs : une affirmation du modèle ne constitue pas une preuve.

Les protections ne doivent pas dépendre exclusivement d'un system prompt, d'un middleware ou de la capacité du LLM à reconnaître une injection.

## 3. Sécurité des outils et des connecteurs

- Distinguer les ressources installées sur le poste des capacités autorisées aux agents.
- Vérifier la provenance des outils, des extensions et des serveurs MCP.
- Maîtriser les permissions, les accès aux données et les communications externes des intégrations.
- Considérer les descriptions et les résultats des outils comme des entrées potentiellement non fiables.

LangChain et LangGraph fournissent des interfaces techniques. Leur utilisation ne remplace pas les contrôles de sécurité indépendants.

## 4. Confidentialité et protection des secrets

Argos privilégie les traitements et le stockage locaux. Le recours à un fournisseur cloud est facultatif et soumis à un choix explicite. Les transferts de données doivent respecter les permissions et la confidentialité ; la télémétrie externe est désactivée par défaut comme objectif de conception.

Les secrets, clés, configurations privées, bases de données, rapports et preuves sensibles restent hors Git. Les accès, sauvegardes, exports et journaux doivent protéger les informations privées. Les secrets ne sont pas transmis aux modèles ou inscrits dans les traces sans nécessité et autorisation explicites.

## 5. Journalisation, preuves et intégrité

La traçabilité et la vérifiabilité des résultats sont des fonctionnalités fondamentales d'Argos.

- Journaliser les événements significatifs, décisions d'autorisation, erreurs, interruptions et limites, sans exposer de secrets.
- Conserver les preuves originales, leur provenance, leur horodatage et leurs références.
- Vérifier leur intégrité au moyen d'empreintes SHA-256 associées à des références fiables.
- Distinguer les observations, les hypothèses, les constats vérifiés et les limites de l'évaluation.
- Préserver la cohérence entre les références PostgreSQL et les artefacts privés après interruption ou restauration.

Les résumés, checkpoints et traces des agents ne remplacent pas les preuves originales. Une empreinte seule ne démontre pas l'authenticité d'une source.

## 6. Développement sécurisé

- Privilégier les dépendances maintenues et vérifier leur provenance, leur licence et les vulnérabilités connues pertinentes.
- Verrouiller les versions et examiner les mises à jour significatives.
- Appliquer le moindre privilège aux accès de développement et à la CI.
- Utiliser des données de test non sensibles et vérifier les modifications avant publication.
- Documenter les vulnérabilités, les limites identifiées et les décisions de sécurité significatives.

Les conventions et procédures de réalisation sont définies dans [DEVELOPMENT.md](DEVELOPMENT.md).

## 7. Autorisation, isolation et arrêt

Les opérations ayant des effets nécessitent une autorisation explicite, un périmètre et des limites identifiables. Une autorisation absente, expirée, révoquée ou incompatible ne permet pas l'opération. Les modifications de droits relèvent d'une autorité indépendante du modèle.

Les contrôles applicatifs et l'isolation effective des accès aux fichiers, secrets et communications réseau préservent les frontières de confiance. L'arrêt et la révocation restent effectifs indépendamment du LLM. Après interruption, un effet incertain reste signalé comme tel.

La simplicité concerne l'organisation des composants et l'expérience utilisateur, non la suppression des garanties. Éviter les duplications sans affaiblir les contrôles aux frontières de confiance. Les mécanismes précis seront définis et qualifiés selon les besoins et le déploiement.

## 8. Qualification

Avant de déclarer une garantie opérationnelle, vérifier son efficacité sur un périmètre identifié. M3 utilise des données synthétiques, des documents de test et des fonctions locales sans effets externes.

Les contrôles couvrent notamment les prompt injections, les accès non autorisés, l'isolation, la révocation, la confidentialité, la séparation des sessions, l'intégrité des preuves, la cohérence de la reprise et la journalisation. Tous les contrôles obligatoires du périmètre annoncé doivent réussir. Une vérification absente ou non concluante reste explicitement non validée.

Les modalités d'isolation, de gestion des droits, de chiffrement, de rétention et de sauvegarde restent à définir. Aucun mécanisme n'est considéré comme opérationnel avant qualification.

## Références

- [Vision produit](VISION.md)
- [Architecture Argos V2](ARCHITECTURE.md)
- [ARTEX et Norma — contrats et frontières de confiance](research/references/artex/EXECUTION_AND_TRUST.md) (étude historique)
- [LangChain, LangGraph et Deep Agents](research/frameworks/LANGCHAIN_LANGGRAPH_DEEP_AGENTS.md)
- [Consignes de contribution](../AGENTS.md)
