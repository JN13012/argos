# Sécurité

- **Autorisation.** Le runtime applique le périmètre, les effets permis, les
  budgets, l’arrêt et la révocation. Les données de cible, les résultats
  d’outils et le modèle ne peuvent élargir les permissions.
- **Isolation.** Appliquer les contrôles au point d’effet. Si une garantie
  d’isolation nécessaire est indisponible, refuser l’opération et consigner
  le motif.
- **Confidentialité.** Garder secrets, données client, bases, rapports et
  preuves privées hors Git. Restreindre l’accès aux données et expurger les
  observations selon la politique applicable, notamment avant tout transfert
  vers un fournisseur de modèles.
- **Intégrité.** Conserver la provenance des observations et des preuves,
  vérifier leurs liaisons et rendre explicites les résultats incomplets ou
  impossibles à vérifier. Distinguer une hypothèse, un constat vérifié et un
  effet inconnu après interruption.
- **Évaluation.** Garder les références de correction indépendantes des
  entrées du système évalué.

## Données locales V1

L’archivage Git couvre les fichiers versionnés. Préserver séparément et avec
des accès restreints les catégories suivantes, recensées par emplacement
sans lecture de leur contenu à M0.

| Emplacement | Données à préserver |
| --- | --- |
| `data/` et racines privées externes éventuelles | Bases de mission, archives de qualification, sauvegardes, connaissances et mémoires. Préserver les modèles locaux nécessaires à la reproductibilité. |
| `.argos/`, `argos/.argos/` et `outputs/` | États et sorties historiques, rapports et preuves à examiner avant toute migration. |
| `.env` et configurations privées locales | Paramètres et identifiants à conserver dans un support privé adapté. |

Le [guide de stockage V1](product/M351_DATA_ARCHITECTURE.md) décrit les chemins
personnalisés et historiques. Préserver les originaux tant qu’une éventuelle
copie et sa restauration n’ont pas été vérifiées. M0 recense ces données.
