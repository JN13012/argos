# ARTEX — Knowledge & Skills

## 1. Périmètre de l’étude

Revue documentaire et lecture statique d’ARTEX au commit `becc47a58fa8859274a9fcd5cd9e599173f5445b` et de son SDK Norma v0.4.12 au commit `6f8b270a424f028cd4657b6a91dd92277b13163b`.

Cette étude distingue les fonctionnalités documentées, les structures observées dans les sources et les garanties qui restent à qualifier. Elle ne constitue pas un guide d'exécution de tests offensifs.

## 2. Séparation des responsabilités

| Composant | Responsabilité | Propriétaire |
| --- | --- | --- |
| Knowledge pack | Taxonomies et références stables | ARTEX |
| Knowledge lookup | Consultation locale des référentiels | ARTEX |
| Skill registry | Chargement et représentation des skills | Norma |
| Contenu des skills | Instructions et ressources documentaires | ARTEX |
| Skill usage | Suivi des utilisations | ARTEX |
| Autorisation et isolation | Contrôles distincts des connaissances | ARTEX et environnement d’exécution |

Un référentiel décrit des concepts. Une skill contient des instructions. Ni l'un ni l'autre ne constitue une preuve, une permission ou une garantie de couverture.

## 3. Knowledge pack

Le pack embarqué dans le binaire contient les référentiels suivants. Le manifeste `sources.json` indique une récupération et une génération le 24 novembre 2026.

| Source | Identifiant | Entrées | Licence ou conditions |
| --- | --- | ---: | --- |
| MITRE ATT&CK Enterprise | `attack` | 706 | MITRE ATT&CK Terms of Use |
| OWASP Web Security Testing Guide | `wstg` | 133 | CC-BY-SA-4.0 |
| MITRE Common Weakness Enumeration | `cwe` | 956 | MITRE CWE Terms of Use |
| Total | | 1 795 | |

Ces chiffres décrivent le corpus étudié, pas les versions les plus récentes des référentiels publics.

### Structure des fichiers

```text
knowledge/
├── README.md
├── NOTICE
├── knowledge.go
├── knowledge_test.go
├── data/
│   ├── attack.json
│   ├── wstg.json
│   ├── cwe.json
│   └── sources.json
└── licenses/
```

Le générateur est situé dans `scripts/knowledge/build.py`. Les données sont produites à partir des sources officielles et enregistrées dans Git. Le manifeste conserve les URL, licences, dates de récupération, empreintes SHA-256 des sources et nombres d’entrées.

Le modèle `Entry` comprend les champs `id`, `name`, `category`, `status`, `description`, `truncated` et `url`. Certains champs sont facultatifs. Les descriptions sont abrégées ; le marqueur `truncated` signale les coupes et l’URL renvoie à la source complète.

Les données conservent leurs licences propres, distinctes de la licence AGPL-3.0 d’ARTEX. Le respect des conditions de redistribution doit être vérifié avant toute réutilisation.

## 4. Consultation des connaissances

Le package `knowledge` embarque les trois fichiers de données avec `embed.FS`. Il expose des fonctions de chargement, de consultation par identifiant et de recherche textuelle. Le README identifie `knowledge_lookup` comme l’interface de consultation en lecture seule.

La recherche privilégie les identifiants exacts ; elle normalise la casse et les espaces et utilise une recherche par mots-clés assortie d’un classement. Elle borne le nombre de résultats et peut restituer le nombre total de correspondances. Aucun calcul d’embeddings ni accès réseau n’est nécessaire à cette consultation.

Les tests versionnés portent sur le chargement des sources, les identifiants exacts, la normalisation, la recherche textuelle, les limites, les erreurs, le classement et la présence de noms et d’URL.

**Limites :** la recherche lexicale ne garantit pas la pertinence sémantique ; un extrait abrégé ne remplace pas le document officiel. L’absence de résultat ne prouve pas l’absence d’une faiblesse ou d’un risque. Une référence trouvée ne valide pas un constat.

## 5. Périmètre des référentiels

| Référentiel | Nature | Situation dans le pack étudié |
| --- | --- | --- |
| ATT&CK | Taxonomie des techniques adverses | Embarqué |
| WSTG | Guide de sécurité web | Embarqué sous forme d’entrées abrégées |
| CWE | Classification de faiblesses | Embarqué |
| OWASP Top 10 et API Top 10 | Sensibilisation et classification des risques | Pas de source dédiée dans le pack |
| OWASP ASVS | Exigences de vérification | Pas de source dédiée dans le pack |
| NVD, CISA KEV, OSV | Sources évolutives de vulnérabilités | Explicitement exclues du pack statique |
| Nuclei Templates | Ressources propres à un logiciel tiers | Distinctes du knowledge pack |

L'absence de source dédiée ne signifie pas que les concepts correspondants sont absents des autres documents. La documentation ne démontre pas qu’ARTEX impose une liste exhaustive de vérifications ni un ordre universel.

## 6. Skills

Le dépôt contient 11 répertoires avec un fichier `SKILL.md` : `api-recon`, `api-security`, `bbot-recon`, `codeaudit`, `edr-bypass-re`, `patch-diff`, `php2shell`, `playwright-cli`, `rea`, `scopesentry` et `third-party-code-review`.

Cet inventaire décrit les ressources présentes au SHA étudié, sans établir leur disponibilité effective, leur qualité, leur innocuité ou leur exhaustivité. Les procédures opérationnelles ne sont pas reproduites dans cette étude.

### Format et gestion

Norma définit le type `Skill`, un registre indexé par nom et la fonction `LoadDir`. Le format est Markdown avec métadonnées YAML. Le parseur reconnaît notamment `name`, `description`, `license`, `compatibility`, `when_to_use` et des déclarations MCP ; la présence d’un champ reconnu ne signifie pas qu’il est obligatoire dans chaque skill.

Les répertoires peuvent contenir des références et des ressources logicielles complémentaires. Les déclarations de visibilité ou de dépendances MCP ne constituent pas une autorisation indépendante d’exécution.

ARTEX ajoute des fonctions de gestion et de suivi, notamment dans `db/skill_usage.go`, `server/skill_usage.go`, `db/skill_gaps.go` et `server/skill_gaps.go`. La fréquence d’utilisation ne prouve pas la qualité d’une skill. Les tests de visibilité, de front matter, d’erreurs et d’import existent dans le dépôt ; ils n’ont pas été exécutés pour cette revue.

## 7. Points forts et limites

| Point fort observé | Limite ou risque associé |
| --- | --- |
| Corpus embarqué et versionné | Obsolescence entre deux mises à jour |
| Provenance et licences documentées | Vérification juridique et intégrité des données à maintenir |
| Consultation sans réseau ni embeddings | Rappel lexical et descriptions limitées |
| Séparation des taxonomies et des skills | Cohérence documentaire à maintenir |
| Réutilisation du registre Norma | Dépendance au format et au SDK |
| Suivi de l’utilisation | Pas de mesure directe de l’efficacité |
| Documentation extensible | Risque de prompt injection ou de contenu tiers non fiable |

Les skills, les documents importés et leurs ressources doivent être traités selon leur provenance. Les contrôles d’accès, de confidentialité et d’isolation restent indépendants de leur contenu. Une instruction documentaire ne peut pas conférer de permission.

## 8. Questions de recherche pour Argos V2

Sans arrêter de nouvelle architecture, cette étude conduit à distinguer les besoins suivants :

- Consultation documentaire locale et citée de taxonomies versionnées.
- Recherche exacte et lexicale pour les identifiants ; évaluation d’un RAG uniquement si la recherche dans un corpus documentaire le justifie.
- Séparation entre connaissances approuvées, instructions documentaires, données de session et preuves.
- Vérification des licences et de la provenance des corpus.
- Tests de pertinence, de fidélité des citations et de résistance aux instructions non fiables sur des documents contrôlés.

Les choix définitifs seront consolidés dans `RECOMMENDATIONS.md`. L’ajout de nouveaux référentiels doit répondre à un besoin documentaire identifié ; un Top 10 ne doit pas être présenté comme une classification exhaustive.

## 9. Maturité et limites de l’étude

Le pack, les interfaces de recherche et le registre de skills sont présents dans les sources. Leur présence ne démontre pas les performances des analyses, la qualité des contenus ou l’efficacité des protections en exploitation.

Aucun benchmark ni test n’a été exécuté. Les contenus complets des onze skills, les dépendances transitives et la conformité juridique d’une redistribution n’ont pas fait l’objet d’un audit exhaustif. Les fonctionnalités dynamiques de consultation des CVE ne sont pas établies par cette étude du pack.

## 10. Sources vérifiables

- [ARTEX — Knowledge README](https://github.com/JN13012/ARTEX/blob/becc47a5/knowledge/README.md)
- [Manifeste des sources](https://github.com/JN13012/ARTEX/blob/becc47a5/knowledge/data/sources.json)
- [Implémentation de la recherche](https://github.com/JN13012/ARTEX/blob/becc47a5/knowledge/knowledge.go)
- [Tests du knowledge pack](https://github.com/JN13012/ARTEX/blob/becc47a5/knowledge/knowledge_test.go)
- [Répertoire des skills ARTEX](https://github.com/JN13012/ARTEX/tree/becc47a5/skills)
- [Norma — registre et format des skills](https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/skill/skill.go)
- [ARTEX — architecture](https://github.com/JN13012/ARTEX/blob/becc47a5/docs/ARCHITECTURE.md)
