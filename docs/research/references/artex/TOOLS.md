# ARTEX — Tools & MCP

Étude documentaire complémentaire pour Argos V2.

**Révision de référence :** `becc47a58fa8859274a9fcd5cd9e599173f5445b` du fork [JN13012/ARTEX](https://github.com/JN13012/ARTEX/tree/becc47a58fa8859274a9fcd5cd9e599173f5445b).

**Statut :** lecture statique des sources ; aucune construction d'image, exécution de scanner, mesure de performance ou qualification opérationnelle réalisée. Les versions ci-dessous décrivent cette révision, pas nécessairement la dernière version publique d'ARTEX.

## 1. Objet et distinction des responsabilités

Le terme « outil » recouvre plusieurs catégories dans ARTEX :

- Les programmes externes installés dans l'image Docker.
- Les interfaces génériques fournies par le SDK Norma.
- Les fonctions métier internes d'ARTEX.
- Les services externes accessibles par MCP ou par une intégration spécifique.
- Les ressources documentaires et jeux de données utilisés par ces composants.

La présence d'un programme dans l'image ne démontre ni sa disponibilité dans chaque session, ni son autorisation, ni son utilisation effective pendant une analyse. Une définition de skill ne constitue pas non plus une preuve d'intégration fonctionnelle.

## 2. Inventaire des logiciels embarqués

Le [Dockerfile](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/Dockerfile) constitue la source principale de cet inventaire.

| Logiciel | Version déclarée | Domaine général |
| --- | --- | --- |
| Nmap | Paquet Debian, version exacte non fixée dans la déclaration examinée | Inventaire réseau |
| Nuclei | 3.11.1 | Analyse de sécurité par templates |
| HTTPX (ProjectDiscovery) | 1.12.0 | Identification de services HTTP |
| Subfinder | 2.17.0 | Inventaire de sous-domaines |
| Katana | 1.8.0 | Navigation et crawling web |
| ffuf | 2.3.0 | Fuzzing web |
| Dalfox | 3.2.4 | Analyse de sécurité XSS |
| SQLmap | 1.9.9 | Analyse des injections SQL |
| BBOT | 3.0.2 | Framework de reconnaissance et OSINT |
| Playwright | 1.64.1 | Automatisation du navigateur |
| Playwright CLI | 0.1.22 | Interface en ligne de commande |
| Playwright MCP | 0.0.83 | Interface MCP du navigateur |
| Chromium | Révisions associées aux composants navigateur | Navigateur |

Nuclei Templates `v10.5.1` est un ensemble de ressources distinct du binaire Nuclei. Le Dockerfile fixe également le commit correspondant. HTTPX désigne ici le programme Go de ProjectDiscovery, et non la bibliothèque cliente HTTP Python du même nom.

BBOT possède des dépendances de base verrouillées dans `requirements-bbot.lock`. Les dépendances supplémentaires de ses modules ne sont pas toutes décrites individuellement dans le présent inventaire. Il serait donc incorrect de déduire le nombre total de programmes disponibles à partir de cette seule liste.

### Utilitaires et environnement

Le Dockerfile déclare notamment `netcat-openbsd`, `inetutils-telnet`, `dnsutils`, `iputils-ping`, `whois`, `curl`, `wget`, `ripgrep`, `jq`, `git`, `vim`, `unzip` et `xz-utils`. Python et Node.js font partie de l'environnement d'exécution ou des dépendances des composants.

### Outils non confirmés comme explicitement embarqués

Metasploit, Promptfoo, Evil-WinRM, Hydra, BloodHound, NetExec, Responder, Garak, Hashcat, John the Ripper, Mimikatz, Gobuster et OWASP ZAP ne figurent pas dans les déclarations explicites d'installation examinées. Cette observation ne permet pas de conclure à leur absence dans toutes les installations personnalisées, dépendances transitives ou extensions MCP.

## 3. Catalogue interne et SDK

Le catalogue d'ARTEX n'est pas simplement une liste de binaires. Le fichier [`agent/toolcatalog.go`](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolcatalog.go) décrit des entrées disposant d'un identifiant, d'une description, d'un schéma de paramètres et de rattachements aux rôles. Certaines propriétés du catalogue peuvent être gérées depuis la base.

Norma fournit les contrats génériques des outils, leurs schémas, les sessions et les points d'extension. ARTEX fournit les fonctions de son domaine métier. Voir [NORMA_SDK.md](NORMA_SDK.md) et [AGENT_ARCHITECTURE.md](AGENT_ARCHITECTURE.md).

Une interface visible dans le catalogue ne constitue pas une autorisation d'exécution. Les contrôles applicatifs et les frontières d'isolation restent des responsabilités séparées, décrites dans [EXECUTION_AND_TRUST.md](EXECUTION_AND_TRUST.md).

## 4. Données et ingestion

Le [CHANGELOG](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/CHANGELOG.md) annonce la lecture structurée de plusieurs formats : Nmap XML, Nuclei JSONL, HTTPX JSONL, ffuf JSON et BBOT JSONL. La présence de cette fonctionnalité documentée ne démontre pas une couverture exhaustive de toutes les variantes de sortie ou versions de ces logiciels.

Les données importées, les observations interprétées, les constats et les preuves ont des responsabilités distinctes. Les résultats d'outils ne deviennent pas automatiquement des vulnérabilités confirmées. La provenance et la distinction entre résultat négatif, résultat inconclusif et donnée absente restent importantes.

Voir [DOUBLE_GRAPH.md](DOUBLE_GRAPH.md) et [OBSERVABILITY_LIFECYCLE.md](OBSERVABILITY_LIFECYCLE.md).

## 5. MCP et intégrations externes

L'[architecture amont](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/ARCHITECTURE.md) identifie `mcphttp/` comme un client MCP HTTP/SSE. Norma possède aussi son propre support MCP. L'image intègre Playwright MCP ; le changelog documente la suppression du téléchargement npm au démarrage pour la configuration navigateur fournie.

ScopeSentry est présenté dans le README comme une intégration externe d'import de données d'actifs. Sa présence dans la documentation ne signifie pas que son serveur est embarqué dans l'image.

La configuration, la visibilité, les permissions et la confidentialité des données transmises à un service externe doivent être distinguées. Aucun test de conformité ou d'interopérabilité MCP n'a été exécuté dans cette étude.

## 6. Dépendances et chaîne d'approvisionnement

Les sources examinées montrent plusieurs mécanismes de maîtrise des versions :

- Versions et empreintes de téléchargement déclarées pour les principaux binaires externes.
- Commits vérifiés pour SQLmap et Nuclei Templates.
- Dépendances Python de base de BBOT verrouillées avec empreintes.
- Versions explicites des paquets Playwright.
- Vérifications de démarrage ou de version pendant la construction de l'image.

Ces mécanismes favorisent la reproductibilité, mais ne démontrent pas à eux seuls l'intégrité de toute la chaîne de construction. Les paquets Debian et les dépendances transitives nécessitent une analyse distincte. Un test de version n'est pas un test de qualité fonctionnelle.

Les licences individuelles, la compatibilité des redistributions et les éventuelles restrictions des dépendances transitives restent à vérifier à partir des sources amont de chaque logiciel. L'étude ne leur attribue donc pas de licence non vérifiée.

## 7. Recouvrements et périmètre de l'inventaire

Les outils web, les interfaces navigateur, les utilitaires réseau et les référentiels ne constituent pas des catégories exclusives. Certains programmes disposent de fonctionnalités qui recouvrent celles d'autres programmes ; les résultats réellement obtenus, la maintenance, les licences et la provenance des données sont des critères distincts du nombre d'outils.

Il n'est pas possible de déterminer, à partir du Dockerfile, la contribution individuelle de chaque logiciel aux performances d'ARTEX. Le catalogue ne constitue pas non plus une mesure de couverture des vulnérabilités. Les performances comparatives nécessiteraient des résultats expérimentaux dont la présente étude ne dispose pas.

## 8. Bilan critique

| Observation vérifiée ou documentée | Apport | Limite |
| --- | --- | --- |
| Versions fixées pour plusieurs logiciels | Reproductibilité | Dépendances transitives non intégralement auditées |
| Catalogue distinct des binaires | Distinction entre disponibilité et interface | Gestion des droits et cohérence à vérifier séparément |
| Ingestion structurée documentée | Restitution plus lisible des résultats | Formats et cas limites non qualifiés ici |
| MCP et navigateur | Interopérabilité | Dépendances, frontières de confiance et confidentialité |
| Référentiels et templates distincts | Identification des ressources | Leur présence ne démontre pas une couverture exhaustive |
| Vérifications de construction | Détection de certaines erreurs d'installation | Pas de preuve d'efficacité d'analyse |

## 9. Questions de recherche pour Argos V2

Pour les fonctions de consultation, d'import de rapports et d'analyse supervisée, l'étude comparative devra distinguer les formats supportés, la stabilité des interfaces, la provenance des résultats, les conditions de licence, la maintenance et les coûts d'exploitation. La disponibilité locale d'un logiciel n'est pas une permission donnée à un agent.

Il est prématuré de figer un catalogue de dépendances d'Argos sur la seule base de l'inventaire d'ARTEX. Les recommandations de conception seront consolidées séparément dans `RECOMMENDATIONS.md`.

## 10. Sources et limites

Sources primaires de la révision étudiée :

- [Dockerfile](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/Dockerfile)
- [README](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/README.md)
- [CHANGELOG](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/CHANGELOG.md)
- [Catalogue interne](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolcatalog.go)
- [Architecture détaillée](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/docs/ARCHITECTURE.md)
- [Référentiels de connaissances](https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/knowledge/README.md)

Cette étude ne constitue ni un SBOM complet, ni un audit de sécurité des logiciels tiers, ni une validation des capacités opérationnelles. Les affirmations relatives à l'ingestion proviennent du changelog et ne sont pas des résultats de tests reproduits. Aucun changement dans le dépôt ARTEX ou Argos n'a été effectué.
