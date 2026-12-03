# Architecture

Python est retenu pour le socle, LangChain et LangGraph pour les usages liés
aux modèles et à l’orchestration, et React pour le frontend. Deep Agents
reste conditionné à un besoin concret documenté. M0 fixe ces choix, prépare la
documentation et conserve les sources de référence.

## Pistes de réutilisation de V1

| Composants existants | À évaluer pour V2 |
| --- | --- |
| [Périmètre](../argos/backend/core/scope.py) et [politique](../argos/backend/core/policy.py) | Contrats de décision et refus, selon le futur modèle d’autorisation |
| [Supervision hors ligne](../argos/backend/core/isolated_worker.py) et [politique réseau](../argos/backend/core/network_policy.py) | Invariants d’isolation et d’arrêt, selon le futur environnement d’exécution |
| [Reçus Web](../argos/backend/attack/web/receipts.py), [index de preuves](../argos/backend/attack/web/evidence_index.py) et [tests de rapport](../tests/test_web_client_report.py) | Formats, vérification d’intégrité et traçabilité, avec leurs fixtures expurgées |
| [Inventaire](../argos/backend/core/lifecycle/inventory.py), [archives](../argos/backend/core/lifecycle/archive.py) et [tests de restauration](../tests/test_lifecycle_archive.py) | Inventaire en lecture seule, manifestes, vérification et restauration isolée |

La compatibilité de ces composants avec V2 reste à démontrer. La
[revue d’architecture V1](research/synthesis/ARCHITECTURE_REVIEW_V2.md)
et les [études existantes](research/README.md) documentent leurs compromis
et leurs limites de qualification.

## Décisions ouvertes

- Délimitation des modules, contrats entre CLI, runtime et frontend,
  et responsabilités respectives de Python, LangChain et LangGraph.
- Modèles et fournisseurs, accès aux données par ces fournisseurs et critères
  d’une éventuelle adoption de Deep Agents.
- Représentation du mandat, contrôles d’isolation et modèle de déploiement.
- Stockage des états et des preuves, versions des formats, compatibilité
  éventuelle et import des archives V1.
- Première tranche de produit, versions des dépendances et critères de
  vérification. Formaliser les arbitrages significatifs dans les [ADR](adr/README.md).
