# ARTEX et Norma — Contrats d’exécution et frontières de confiance

Étude historique conservée depuis le tag `archive/argos-v1-architecture-review-v2`.
Les passages sur Argos, dont les propositions de transfert et la revue
d’architecture citée, concernent V1.
[Source dans l’archive Argos V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/artex/EXECUTION_AND_TRUST.md).

Complément à la [carte d’architecture](ARCHITECTURE.md), à
[l’inventaire](COMPONENTS.md) et à l’[étude de cycle de vie](OBSERVABILITY_LIFECYCLE.md).
La revue V2 examine le code au SHA
[`becc47a58fa8859274a9fcd5cd9e599173f5445b`](https://github.com/JN13012/ARTEX/commit/becc47a58fa8859274a9fcd5cd9e599173f5445b)
dans le corpus Git local. Le connecteur GitHub a résolu le même fichier
`go.mod` au même SHA dans JN13012 et BaaRai. ARTEX est sous AGPL-3.0.
Le module déclaré `Autumn-27/norma v0.4.11` est remplacé par le fork
`BaaRai/Norma v0.4.12`, dont le tag résout
[`6f8b270a424f028cd4657b6a91dd92277b13163b`](https://github.com/BaaRai/Norma/commit/6f8b270a424f028cd4657b6a91dd92277b13163b),
sous Apache-2.0. Les deux sommes de module figurent dans `go.sum`.
Les garanties ci-dessous proviennent de chemins lus statiquement.
La qualification hôte et les résultats de CI de ces deux SHA restent
hors de cette revue. [Licence ARTEX](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/LICENSE) ·
[Verrou Go](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/go.sum) ·
[Licence Norma](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/LICENSE)

## Ce que le SDK mutualise

| Contrat | Norma | Responsabilité conservée par ARTEX |
| --- | --- | --- |
| Appel d’outil | `CoreTool` expose identité, description, schéma, caractéristiques de lecture et concurrence, décision de permission et appel contextualisé. `Result` contient des blocs destinés à la session et un état d’erreur. | Le catalogue lie les outils aux rôles et décore descriptions et schémas. Le serveur fournit les handlers et raccorde les contrôles selon la voie. Le schéma décrit les paramètres. Leur autorisation dépend du contexte d’appel et des contrôles effectifs. |
| Cycle de session | `Session` assemble fournisseur, registre, blocs de contexte, hooks, compaction et transcript JSONL. Les hooks peuvent refuser ou modifier une entrée, puis recevoir le résultat. | ARTEX possède identité de tâche, persistance métier, filtrage, profils, cycle des connecteurs et ressources. Le guard raccorde les décisions de périmètre et les traces au cycle d’appel. Une adaptation du schéma ou une mutation par hook exige de vérifier les paramètres effectifs au point d’effet. |
| Reprise | `Resume` recharge les messages et remet en cohérence leurs paires d’appels et de résultats. | L’état métier et les preuves ont leur propre cycle. Un appel orphelin retiré de l’historique conversationnel peut encore correspondre à un effet dont l’état reste indéterminé. |
| Backends | L’interface commune accueille des appels implémentés par l’hôte et des outils MCP. | ARTEX assemble plusieurs familles d’exécution et conserve la gestion des privilèges, des destinations et des données par famille. Les vérifications d’isolation au démarrage ont une portée déclarée par plateforme et configuration. |

[CoreTool](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/tool.go) ·
[Session](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go) ·
[Hooks](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/hook/hook.go) ·
[Catalogue](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolcatalog.go) ·
[Guard](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/guard/guard.go) ·
[Backends](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/customtool.go) ·
[Politique hôte](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation.go)

## Skills, contexte et effets de session

Norma charge une définition Markdown avec métadonnées YAML et expose
l’invocation à la session. ARTEX confine le chargement à la racine des skills,
filtre la liste selon les liaisons persistées du rôle et mesure les invocations.
Dans `wireAgentAugment`, les connecteurs activés concernés sont ouverts pour
la session avant invocation. Les schémas des outils associés sont différés,
puis `OnInvoke` rend leurs noms et leur appel disponibles dans la session.
Le raccordement prévoit aussi de retrouver la disponibilité déclarée en
reprise. Le cycle de vie du connecteur couvre par conséquent l’ouverture,
la découverte, l’appel et la fermeture. Chaque moment peut traverser une
frontière de données. Le rôle d’orchestration `auto` est exclu de ce montage
de skills et MCP. Une métrique d’usage mesure une invocation, avec une
valeur pédagogique ou métier qui reste à établir par comparaison.
[Registre Norma](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/skill/skill.go) ·
[Assemblage ARTEX](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/assembly.go) ·
[Racine confinée](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/pathconfine.go) ·
[Usage](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/skill_usage.go)

Trois propriétés doivent être évaluées séparément dans Argos.
La visibilité détermine ce qui entre dans un contexte borné. L’habilitation
détermine les données qu’un consommateur a le droit de consulter. Le mandat
détermine l’effet permis à l’instant où il peut se produire. La sélection
progressive de documents est testable à permissions constantes. Les
ressources exécutables, la découverte externe et les mécanismes de
disponibilité dynamique ajouteraient leurs cycles de confiance.
L’encadrement des résultats de Norma, activé par défaut dans ARTEX et
configurable, rend la provenance du texte perceptible au modèle. Ce
signal reste dépendant de l’interprétation du modèle. La politique de
données et les contrôles déterministes restent nécessaires.
[Encadrement ARTEX](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/untrusted_boundary.go) ·
[Contexte consultatif Argos](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0007-consultative-context.md)

## Des observations aux preuves

- **Acquisition et conservation.** Le store ARTEX matérialise des pièces
  choisies du trafic, vérifie longueur et empreinte, puis enregistre les
  liaisons sous transaction PostgreSQL. Un échec SQL peut laisser un blob
  sans référence. Le retrait a son propre cycle de collecte.
  [Store](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/evidence/store.go)
- **Intégrité et portée.** Les liaisons portent le rôle de la pièce et
  les versions de preuve et de rapport. Le lecteur de corps revérifie les
  octets. La lecture de métadonnées a une portée plus étroite. Le contrôle
  d’une pièce liée et celui de sa pertinence pour le constat sont deux
  assertions. Un digest dépend de la référence et des droits d’écriture
  qui la protègent. La version liée au rapport aide à détecter une
  restitution devenue obsolète.
  [Liaisons et vérification](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_traffic.go) ·
  [Contrat de preuve](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/vulnerability-traffic-evidence.md)
- **Application à Argos.** Conserver la transaction et le lecteur qui
  font autorité pour chaque fait. Mutualiser la consultation de la
  filiation et exposer si la vérification porte sur une référence, des
  octets, ou une assertion métier. Conserver les états de remise et
  d’effet indéterminés après interruption. La fonction de hash et le
  transcript couvrent chacun une portée plus étroite que le reçu
  propriétaire. [Architecture Review V2](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/synthesis/ARCHITECTURE_REVIEW_V2.md) ·
  [ADR 0008](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/architecture/adr/0008-observability-lifecycle.md)
