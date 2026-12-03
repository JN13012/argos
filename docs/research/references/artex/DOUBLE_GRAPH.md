# ARTEX — Double Graph & Coverage

Étude complémentaire Argos V2 — 3 décembre 2026.
Révision ARTEX : `becc47a58fa8859274a9fcd5cd9e599173f5445b`.
Niveau de preuve : lecture documentaire et statique ciblée, sans exécution.

## 1. Objet

Comprendre la représentation des actifs, la conservation de l'historique des travaux et les relations entre couverture, constats, preuves et sessions. Ce document décrit ARTEX et ne constitue pas un schéma d'implémentation pour Argos.

## 2. Architecture générale

| Composant | Responsabilité | Portée |
| --- | --- | --- |
| Asset Graph | Inventaire des actifs connus et de leurs relations | Organisation |
| Exploration Graph | Historique structuré des travaux et résultats | Exploration |
| Coverage Ledger | Registre des analyses déclarées et limites | Tâche |
| Evidence | Éléments justificatifs des constats | Preuve et constat |
| Session | Échanges avec le modèle | Conversation |

ARTEX conserve les deux graphes métier dans PostgreSQL. Il ne nécessite pas de base graphe dédiée. Leur visualisation est une projection des données métier, et non une base indépendante. Ces graphes ne sont pas un graphe d'exécution de framework agentique.

## 3. Asset Graph

Le README décrit un inventaire partagé entre tâches d'une même organisation, avec déduplication et relations de contenance entre domaines, sous-domaines, services et endpoints. Des données peuvent également provenir de ScopeSentry.

L'inventaire général et le périmètre d'une tâche sont distincts. La présence d'un actif dans l'inventaire ne constitue pas une autorisation d'agir sur cet actif.

**Intérêt :** consultation de l'environnement connu, rattachement des constats aux actifs, partage des informations entre travaux liés.

**Limites :** informations potentiellement incomplètes ou obsolètes, doublons sémantiques, provenance et fraîcheur à qualifier. Un actif enregistré n'est pas nécessairement accessible.

Sources : [README][readme], [AssetStore][assets], [schéma SQL][schema].

## 4. Exploration Graph

La documentation décrit ce graphe comme l'historique de ce qui a été fait, de ses résultats et des raisons associées. Le schéma contient des structures dédiées aux explorations, aux nœuds, aux relations et aux activités. Le store métier est distinct de la persistance des conversations Norma.

Les constats sont rattachés aux actifs concernés et peuvent référencer les preuves correspondantes. Une activité, une observation, une hypothèse et un constat ne sont pas des notions équivalentes.

**Intérêt :** relire les travaux sans parcourir intégralement les conversations.

**Limites :** la représentation structurée ne garantit pas la véracité des conclusions ni la réussite de chaque activité. Les données dérivées doivent rester distinctes des justificatifs originaux.

Sources : [architecture][arch], [ExplorationStore][exploration], [vue des constats par actif][finding-assets].

## 5. Coverage Ledger

Le registre de couverture est distinct de l'inventaire. Le code `db/coverage_ledger.go` décrit des entrées déclarées par les agents et une représentation de la complétude. Le schéma conserve un registre et son historique. Le README présente une vue des actifs examinés et non examinés.

| Notion | Signification |
| --- | --- |
| Couverture du code | Parties du logiciel exercées par les tests automatisés |
| Couverture fonctionnelle | Fonctionnalités validées sur un périmètre annoncé |
| Couverture des travaux | État des analyses documentées |
| Qualité des constats | Exactitude des conclusions et solidité des preuves |

Une couverture de 100 % d'un périmètre déclaré n'établit pas une couverture universelle. Une entrée du registre ne remplace pas une preuve indépendante. Un résultat négatif ne démontre pas à lui seul l'absence de faiblesse.

Sources : [registre][coverage], [tests][coverage-tests], [README][readme].

## 6. Preuves, sessions et persistance

L'architecture amont indique que les snapshots de trafic sont archivés séparément et référencés depuis les constats. Le registre d'activité n'est pas une copie de ces snapshots.

| Donnée | Rôle |
| --- | --- |
| Inventaire | Description des actifs connus |
| Historique des travaux | Trace métier consultable |
| Constat | Conclusion formulée à propos d'un actif |
| Preuve | Élément justificatif conservé |
| Transcript | Historique des échanges avec le modèle |
| Checkpoint | État technique permettant une reprise |

Le code de reprise de session ARTEX délègue à Norma la lecture de la conversation persistée et propage les erreurs de lecture. La reprise d'une conversation n'établit pas la reprise exacte d'une opération externe ni l'intégrité de tous les résultats métier.

Sources : [architecture][arch], [session][session].

## 7. Stockage et exploitation

ARTEX utilise PostgreSQL pour ses données métier. La documentation indique des migrations numérotées avec enregistrement de leur nom et empreinte SHA-256. Les conversations et certaines données volumineuses ont des supports distincts.

Cette séparation évite de confondre historique conversationnel, données métier et preuves. Elle pose toutefois des questions de cohérence entre supports, de sauvegarde, de suppression, de confidentialité et de restauration. La présence d'un fichier ou d'une référence ne prouve pas sa restaurabilité.

Voir [OBSERVABILITY_LIFECYCLE.md](OBSERVABILITY_LIFECYCLE.md) et [EXECUTION_AND_TRUST.md](EXECUTION_AND_TRUST.md).

## 8. Points forts et limites

| Point fort observé | Limite ou risque à qualifier |
| --- | --- |
| Inventaire partagé | Fraîcheur et qualité des données |
| Historique structuré | Cohérence des relations et des états |
| Registre de couverture | Déclarations incomplètes ou erronées |
| Liens vers les preuves | Intégrité et disponibilité des références |
| PostgreSQL commun | Coût des migrations et de l'exploitation |
| Séparation des sessions | Divergence entre état technique et métier |

Ces risques ne constituent pas des défauts reproduits expérimentalement.

## 9. Maturité et implications pour Argos V2

Le schéma, les stores et les suites de tests existent au commit examiné. Les tests du registre portent notamment sur sa représentation, son historique et sa complétude déclarée. Les suites n'ont pas été exécutées dans cette étude.

Pour Argos, les besoins de consultation d'un inventaire fourni par l'opérateur, d'historique des analyses documentaires, de traçabilité et de vérification des preuves sont pertinents. Leur séparation conceptuelle peut être conservée sans introduire une base spécialisée ou plusieurs moteurs propriétaires. Le modèle de données définitif et sa qualification restent ouverts. LangGraph apporte un état technique ; il ne remplace pas automatiquement un inventaire ou un registre métier.

Les contrôles d'accès, de confidentialité et d'intégrité restent indépendants des informations fournies par le LLM. Cette étude ne prescrit pas de mécanisme de planification de tests offensifs ni de sélection automatique de cibles.

Les décisions transversales seront consolidées dans [RECOMMENDATIONS.md](RECOMMENDATIONS.md).

## 10. Sources vérifiables

Toutes les références ARTEX sont épinglées au même commit.

[arch]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/ARCHITECTURE.md
[readme]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/README.md
[schema]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/schema.sql
[assets]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/assets.go
[exploration]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/exploration.go
[coverage]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_ledger.go
[coverage-tests]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_ledger_test.go
[finding-assets]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_assets.go
[session]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/session.go
