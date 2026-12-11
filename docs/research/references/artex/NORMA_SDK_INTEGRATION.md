# Norma SDK — Intégration dans ARTEX épinglé

ARTEX est pris au commit `becc47a58fa8859274a9fcd5cd9e599173f5445b`, arbre `64ded7a251142b5148d996f1cb2015f9665065ca`. Ce document décrit les contrats d'intégration, les contrôles défensifs et les propriétaires d'état ou de ressources. Les preuves sont statiques. **L5 reste NE**, y compris pour l'activation en environnement réel.

<a id="assemblage"></a>
## Dépendance et compositions

Le manifeste AX déclare le module `github.com/Autumn-27/artex`, Go 1.26.11 et une dépendance `github.com/Autumn-27/norma v0.4.11` remplacée par `github.com/BaaRai/Norma v0.4.12`. Le code natif de référence est donc F au pin `6f8b270a424f028cd4657b6a91dd92277b13163b`. `go.sum` porte des valeurs déclarées pour ce remplacement. Le graphe construit resterait à vérifier. Les dépendances directes d'AX peuvent déclarer une version différente d'un module utilisé par F, par exemple `golang.org/x/net`. La licence racine déclarée d'AX est AGPL v3. Les bibliothèques et leurs obligations gardent une provenance distincte. Voir [F natif](NORMA_SDK.md) et [filiation et variantes](NORMA_SDK_DIFF.md). [go.mod AX][ax-module] · [Licence racine AX][ax-license]

Le SDK fournit la Session et le harness, des types de fournisseur et d'événements, le dispatch local, les hooks, le JSONL et des primitives de réduction de contexte. L'hôte porte la sélection de rôle, les sources de configuration, les politiques et ressources métier, les tâches et la durabilité applicative. Le bundle par tâche et les providers par profil ont leurs propres caches. Une invalidation de cache affecte les constructions futures. Les sessions et appels en cours ont des états propres.

Les cinq compositions passent explicitement `PermissionMode: ModeBypass` à F. Les contrôles hôtes restent applicables aux points où leurs callbacks sont raccordés. Le tableau décrit les options que l'appelant construit. L'existence d'une option, d'un outil de base ou d'une ligne de catalogue ne garantit ni la présence après résolution ni l'autorité effective.

| Rôle | Catalogue et environnement | Tours, durée, Todo et settlement |
|---|---|---|
| Worker | `WorkerTools` avec filtre de couverture, extras hôtes et defaults adaptés sans `MultiEdit`, `Glob` ni `Grep`. Appelle `AugmentTools` puis ajoute le WebFetch hôte. `BashEnv` vient du proxy de capture et de sa CA. | `MaxTurns = turnCap(ctx)`. Le plafond propre est réduit par les tours restants de l'intent s'ils sont finis, avec un plancher d'un tour pour ce reste. `MaxDuration` part de `runTimeout`, réduit par un éventuel plafond seed positif, puis par la deadline de tâche. Todo neuf. Settlement `worker` avec `Bash` dans `DisabledTools`. |
| Planner | `PlannerTools` avec filtre de couverture et defaults adaptés, puis `AugmentTools` et WebFetch hôte. Même source du `BashEnv` que Worker. | `MaxTurns = p.maxTurns`. `MaxDuration` part de zéro et prend le temps restant si une deadline de tâche est fournie. `todoFor(ts.ID())` rend le store partagé entre réveils de cette exploration. Settlement `planner`, sans exclusion nominale. |
| MainAgent | `MainAgentTools` avec filtre de couverture puis `AugmentTools`. Cette voie n'ajoute explicitement ni DefaultTools, ni WebFetch, ni `BashEnv`. | `MaxTurns = m.maxTurns`, `MaxDuration` non renseignée par ce montage. Todo neuf. Settlement `mainagent` sans exclusion nominale. |
| ChatAgent Auto | Pour `agentKey == "auto"`, base nil, puis augmentation et résolution hôtes. Le trajet d'assemblage skills/MCP est exclu. Aucun ajout explicite de WebFetch ou de `BashEnv` sur cette branche. | `MaxTurns` et `MaxDuration` de l'appel, pour le run courant. Todo neuf. Settlement par `agentKey`, sans exclusion nominale. |
| ChatAgent, autres clés | Même moteur, avec defaults adaptés au répertoire de session avant augmentation/résolution, puis WebFetch hôte et `BashEnv` de proxy. Skills/MCP selon la visibilité et le catalogue effectif. Retester et Reporter relèvent de bindings hôtes. | Mêmes champs de budget, Todo et settlement qu'Auto. Le booléen `webSearch` de Chat peut couper la recherche pour le run, même si les options globales l'activent. |
| Goal Decomposer | Liste explicite des outils de définition des objectifs et contraintes, avec outil de portée si `as != nil && taskID > 0`. Pas d'`AugmentTools` sur cette voie. | `DisableBackgroundTasks: true`, `MaxTurns: 8` par Prompt. Aucun TodoStore, hook, transcript, settlement, compactor ou marquage des sorties fourni explicitement. `NonStreaming` et `MaxTokens` viennent des arguments résolus pour cet appel. |

Worker, Planner, MainAgent et ChatAgent transmettent aussi `DeferredTools`, `UnlockSet` et `DynamicBoundary`, les options de recherche (activation, backend, clés, paramètres DeepSeek, titre Keenable et proxy dédié), `Compaction`, `NonStreaming`, `MaxTokens`, `ToolOutputDir`, `SpillHooks` et le réglage de l'enveloppe des sorties. Un `MaxTokens` nul laisse le cap de sortie non imposé par ce champ. Le proxy WebSearch est indépendant du proxy de capture. Pour les trois rôles de tâche, la configuration de fenêtre et les résolveurs de fournisseur sont décrits dans [Fournisseurs, routage et frontières d'usage](#fournisseurs-hotes). Les quatre constructions peuvent monter [NOA](#persistance-ax) avant la Session.

| Rôle | Répertoires, identité et continuité |
|---|---|
| Worker | Répertoire du run par intent et `TaskToolOutputDir`. `WorkerSessionID(ts.ID(), intent.ID)` donne `exp%d-worker-i%d`, indépendant du slot Worker. Identité aussi placée dans le contexte. Nouveau constructeur et `Close` différé. Si le store existe, `Resume` précède la continuation ou la nouvelle entrée. Une erreur de reprise arrête le run avant le modèle. Le marqueur requestID peut éviter de réinjecter l'instruction. Sa présence ne démontre aucun achèvement d'effet. |
| Planner | Répertoire principal de la tâche et `TaskToolOutputDir`. `exp%d-planner` dans Options et dans le contexte. Nouveau run via `captureRun` à chaque réveil, avec fermeture et sans Resume sur cette voie. Le journal peut s'accumuler si le store existe, tandis que le TodoStore d'exploration vit à sa propre frontière. |
| MainAgent | Répertoire principal et `TaskToolOutputDir`. `exp%d-main` si segment zéro, `exp%d-main-s%d` si segment positif. Identité commune au contexte, au transcript et aux archives NOA. Reprise du seul segment si le store existe, puis réamorçage du gate de skills et `Close` différé. |
| ChatAgent | `sessionID` de 1 à 64 octets ASCII parmi lettres, chiffres, `_` et `-`. Vérification lexicale du répertoire sous `sessions/<sessionID>`, distincte du contrôle d'accès fichier. `SessionToolOutputDir` pour les sorties, `sessionID` pour le contexte et le transcript, `chat-` + sessionID pour NOA. Nouveau constructeur, `Resume` si store, réamorçage des skills et `Close` différé. Ce contexte ne reçoit pas automatiquement l'identité d'une tâche. |
| Goal Decomposer | `exp%d-goals` dans le contexte côté provider, sans SessionID ni store explicites dans les Options. `Close` différé. Après un premier run sans erreur et sans nouveau but persisté, un seul essai correctif est possible sur le même objet. Les écritures antérieures et l'historique déjà présents peuvent subsister. |

Dans Worker et Planner, une deadline positive sélectionne la variante task du settlement. Le temps restant est posé à au moins une seconde avant comparaison au budget propre. Si la deadline est le facteur limitant et qu'une consigne task existe, `PromptByReason` sélectionne la consigne task pour timeout, la consigne du run pour limite de tours. Le plafond de settlement devient celui de la variante task même pour cette seconde raison. Le plafond de tours de settlement est distinct du plafond courant, avec défaut de dix tours pour la voie par run. `DisabledTools` filtre les schémas de clôture. Il ne retire pas les objets du registre et ne garantit pas un refus au dispatch.

Le compactor classique des quatre constructions passe un `ContextWindow` positif à F et utilise 200 000 lorsque la résolution de fenêtre ne donne aucune valeur positive. F monte alors son résumeur sur le provider de session. [Configuration du compactor][ax-compaction-config]

Les Options laissent les capacités natives `Memory`, `Plan`, `Subagent`, `Coordinator`, `TokenBudget` et `AskUser` sans montage explicite dans les cinq chemins. Les objets métier hôtes ont des propriétaires distincts. Si `Tools` reste nil jusqu'à `NewSession`, F fournit sa base native. Une liste non nil vide omet cette base tout en permettant les ajouts conditionnels. Pour Auto, la valeur de base nil ne suffit donc pas à établir la liste reçue au constructeur. [Worker][ax-worker] · [Identité Worker][ax-worker-id] · [Plafond Worker][ax-worker-turns] · [Planner][ax-planner] · [MainAgent][ax-main] · [Chat][ax-chat] · [Goal Decomposer][ax-goals] · [Deadline][ax-clamp] · [Settlement][ax-wrapup] · [Capture et reprise][ax-resume] · [Montage NOA][ax-noa]

<a id="autorites"></a>
## Catalogue, contrôles et effets hôtes

Le catalogue passe par construction de base, augmentation, résolution de bindings et projection du schéma. Les callbacks Augment/Resolve ont des snapshots séparés, lus sous verrou puis appelés hors verrou. La résolution peut conserver le catalogue après échec de lecture et les objets non associés à une ligne de métadonnées suivent leur propre branche. Des ajouts du SDK ou de l'adaptateur peuvent arriver après ce filtrage. La projection de pertinence intervient après Resolve, avec repli si les entrées sont insuffisantes ou le calcul échoue. Elle n'ajoute pas une autorité. Une copie de schéma peut retirer des paramètres et modifier le texte de guidance sans changer le handler.

La projection BM25 a un défaut de douze résultats lorsqu'elle est activée, avec retour au catalogue en dessous de vingt outils, si la requête est vide ou si le scorer échoue. Les ajouts après projection suivent des critères indépendants. `DecorateTool` peut enrichir des valeurs scalaires par défaut au moment du Call sans écraser celles déjà fournies. Le test de catalogue et de schéma n'atteste pas l'argument effectivement livré au handler. Un wrapper de mesure enregistre une tentative avant la délégation et continue si son insert échoue. Le compteur de ligne ne décrit donc pas à lui seul l'effet métier ou la permission réellement exercée. [Projection de pertinence et repli][ax-tool-rag] · [Mesure avant appel][ax-tool-meter]

Le wrapper de récupération de panique couvre son `Call`, avec résultat d'erreur et log. Sa portée n'inclut ni les autres méthodes de l'objet ni tous les ajouts tardifs. Les wrappers qui reconnaissent `AcceptsRawInput` propagent cette interface. La fixture de bout en bout avec entrée invalide et entrée valide vérifie la conservation sur les couches exercées, indépendamment de la normalisation des fragments au niveau du fournisseur.

L'enregistrement administratif d'une définition d'outil vérifie ses champs déclarés et persiste l'objet. L'édition vérifie existence et classe de l'objet, et les chemins de test reçoivent parfois une définition non persistée et un contexte minimal. Le catalogue `AllDomainTools` conserve le premier nom dans l'ordre MainAgent, Planner, Worker. L'enregistrement, le dédoublonnage, le test administratif et l'autorité effective du dispatch portent sur des populations différentes. [Définitions administrées][ax-custom] · [AllDomainTools][ax-domain-tools]

| Contrôle | Responsabilité et limite |
|---|---|
| `New()` | Monte `PreToolUse` et `PostToolUse` sans intercepteur ni gate. L'audit local de la garde n'est pas une autorisation explicite. |
| `NewWithInterceptor(ic)` | Monte `PreToolUse` et `PostToolUse`. Garde complète de la tâche pour Worker via les hooks Engine, garde complète de Chat via `chatGuard` lorsqu'elle est raccordée. Le contrôle d'interception dépend de l'outil activé et de l'intercepteur présent. |
| `NewTargetOnly(ic)` | Monte uniquement `PreToolUse` dans les compositions Planner/MainAgent. Avec intercepteur, les refus intrinsèques s'appliquent avant la décision de cible. Les règles utilisateur et le Judge de secours sont propres à la garde complète. |
| Audit de décision | La garde conserve un ring mémoire des 2 000 dernières entrées. Le chemin ciblé enregistre les refus et ne journalise pas tous les passages autorisés. Une trace peut précéder le handler. Les écritures et la survivance du résultat ont des autorités séparées. |
| Fichiers et identité | Les sept remplacements de primitives locales conservent le contrat d'interface et substituent leur implémentation d'accès fichier. Ils sélectionnent une racine d'opération et, lorsque raccordée, une identité OS, puis vérifient les objets ouverts. Les phases de vérification, d'ouverture, de mutation et de capture ne constituent pas une transaction commune. Une fixture de symlinks vérifie les cas qu'elle crée. Les branches non-Linux possèdent des garanties distinctes. |
| Sonde d'isolation | La sonde refuse un mode sans baisse de privilèges. `EnforceIsolation` reconnaît d'abord le succès. En cas d'échec le blocage est conditionné par Linux, baisse de privilèges demandée et absence de dérogation autorisée. Sinon l'hôte expose un état dégradé. Les observations ciblées d'identité et d'accès ne garantissent pas la couverture générale de l'egress, de tous les programmes ni des états concurrents. Un échec d'ouverture DB n'établit pas à lui seul la cause d'authentification. |
| Sorties et partage | L'hôte sélectionne un répertoire de spill. En cas d'échec du maker configuré, le chemin peut rester vide et la sortie être tronquée. Si le partageur et le répertoire existent, SpillHooks reconnaît une notice textuelle et partage avant le callback postérieur enveloppé, sans attester l'origine du fichier. Il transmet Pre/Post/Stop, avec une surface plus étroite que le registre complet. Une erreur de partage est loguée et n'annule pas automatiquement le résultat. L'enveloppe textuelle de F est activée par défaut dans les quatre constructions concernées, y compris si `ARTEX_UNTRUSTED_BOUNDARY` est absente ou vide. Après trim et passage en minuscules, seules les valeurs `0`, `false`, `off` et `no` désactivent ce réglage. Le marquage guide le traitement du contenu et n'établit ni confinement, ni confidentialité, ni autorité de destination. Les notices et extras restent des canaux séparés. |
| Appels programmatiques | Un hôte peut appeler le provider ou un CoreTool directement, et certains consommateurs appellent un client MCP directement. La provenance du caller, le contexte de politique et les contrôles situés dans le handler doivent être appréciés à cette frontière. |

Le contrôle de cible exige exactement `ok && g.gate != nil && scope.Enabled != nil && scope.Enabled()`, avec `ok` issu de la lecture du scope dans le contexte. Le contrôle intrinsèque des opérations de persistance (définitions d'outils, serveurs MCP et skills) est indépendant de l'activation par outil des règles utilisateur. Avec intercepteur, il est évalué aussi en branche ciblée. Dans la garde complète, l'absence de règle correspondante peut consulter le Judge si celui-ci est actif. Un refus intervient avant la demande de cible. Un allow d'interception ne dispense pas de la garde de cible, et un ask peut partager une demande avec une cible à approuver. Le passage préalable rafraîchit le heartbeat stateful. Le callback postérieur de la garde complète rafraîchit le heartbeat et peut enregistrer une lecture stateful si le résultat n'est pas en erreur. La classification de Bash dans l'audit postérieur reste heuristique. Un journal de décision peut donc exister avant tout effet. [Assemblage agent][ax-assembly-agent] · [Assemblage serveur][ax-assembly] · [Guard][ax-guard] · [Guard de tâche][ax-guard-task] · [Guard Chat][ax-guard-chat] · [Enveloppe][ax-boundary] · [Accès fichier][ax-files] · [Politique de démarrage][ax-isolation] · [SpillHooks][ax-spill]

Dans un témoin WebFetch hôte, deux appels locaux réussissent et les compteurs du callback de redirection et des deux serveurs valent deux chacun. L'oracle de non-cache établit le parcours de cette paire de requêtes et de sa garde simulée. La confidentialité, l'autorisation des destinations et l'activation réelle du contrôle ne découlent pas de ce seul témoin. [TestWebFetchProfileDoesNotCache][ax-web-oracle]

Le montage WebFetch contrôlé fournit au client les callbacks hôtes de connexion et redirection. Lorsque le contrôle de destination est actif, la composition interdit le repli qui sortirait de ce trajet contrôlé. La décision hôte d'accepter l'appel et les contrôles du transport pendant son exécution gardent des responsabilités séparées. [WebFetch et politique d'egress][ax-web-guard]

### Objets métier et supervision

Les outils métier délèguent la validation et la persistance à leurs autorités respectives. Une vue compacte bâtie par plusieurs lectures peut observer des états différents. Les preuves textuelles, les projections et les enregistrements persistés ont des périmètres distincts.

| Contrat | Admissibilité, écriture et résultat |
|---|---|
| `record_fact` | Le schéma publie `facts`. Le handler accepte aussi la forme historique à un élément. Une erreur de décodage arrête le traitement avant écriture. Chaque élément exige un résumé non blanc, une source valide et, si un intent positif est résolu (élément, champ historique, puis intent courant), un intent local. La provenance est rapprochée des activités disponibles. Une provenance non corroborée peut être enregistrée comme inférence et perdre la qualification `observed`, même avec un ID de fait réussi. |
| Résultat de `record_fact` | Le lot écrit par élément. `ids` suit l'ordre d'entrée, avec zéro aux indices en échec. `errors` est indexé à partir de zéro par clés décimales et `retry_instruction` invite à traiter ces seuls indices. `IsError` est vrai si des éléments échouent. Un ID réussi confirme la création du nœud, tandis que l'erreur éventuelle du lien intent → fait est ignorée. La forme historique garde un retour texte avec l'ID ou une erreur. Aucune compensation de lot ni idempotence globale ne découle de ce contrat. Les témoins RawInput invalide/valide sur des entrées séparées ne vérifient pas un lot mixte. |
| `upsert_hypothesis` | Écrit un fait typé. Après trim et passage en minuscules, le statut vide devient `open` et les seules valeurs admises sont `open` et `closed`. Une création exige un texte non vide. Une mise à jour par ID positif exige un nœud d'hypothèse résolu localement. Toute clôture demande `close_reason`, avec contrôle de couverture supplémentaire si le motif est qualifié de déclaration d'épuisement. `closed → open` exige `new_evidence` et `reopen_reason` non blancs. Retour `id`, `status`, `hypothesis`, `close_reason` après succès. La vérification apparentée `checkClosedHypothesis` consulte jusqu'à 500 faits, par ID ou direction normalisée. Elle laisse passer en cas d'échec de lecture et ignore l'erreur d'écriture de la réouverture. Elle possède donc une garantie plus faible que l'outil d'édition explicite. |
| `record_coverage` | Exige une couverture active, le store d'actifs et un ID de tâche positif. Décode surface, classe de risque, outcome, preuve, raison et artefact conditionnel. Les classes de résultat sont `reported`, `no_issue_found`, `ruled_out`, `not_applicable` et `needs_follow_up`. La preuve pour `no_issue_found` et la raison pour `ruled_out` ou `not_applicable` participent au classement en lacunes. Quand un artefact est exigé ou fourni, il est contrôlé et son fait est écrit avant l'entrée de couverture. Un échec du second store peut laisser ce fait. Le store normalise et valide les champs avant transaction. Après normalisation, surface, classe, preuve et raison sont bornées à 200, 64, 500 et 500 runes, avec refus au-delà. Il verrouille la tâche et place la ligne d'historique et l'upsert courant (tâche, surface, classe) dans la même transaction. Au plafond de 2 000 clés courantes par tâche, une mise à jour de clé existante reste admissible. Succès textuel `recorded` ou `recorded, but counted as a gap` avec le type de lacune. Pour Planner, compteurs et trois lacunes au plus en run ordinaire, jusqu'à 25 lacunes lors du wrap-up, selon le contenu et la réussite des lectures. |
| `report_finding` | Exige décodage et contexte d'exploration. Transmet classe, sévérité, résumé, preuve et rattachements d'intent/actifs au propriétaire d'écriture. La voie de déduplication peut rendre `duplicate_not_registered` avec les IDs du constat existant. Après enregistrement, première ligne avec l'ID du nœud d'exploration, puis données structurées dont l'ID du constat et `evidence_status` `bound` ou `not_bound`. Un constat sans liaison reste enregistré et visible. Des références valides à écrire, sans recorder de preuve disponible, déclenchent un refus avant création. |
| `prove_goal` | Le but et l'appui doivent être des nœuds locaux. Les faits ordinaires exigent une confiance `observed`, un couple source/provenance reconnu pour activité de résultat outil ou message opérateur, et une activité correspondante de la tâche. Pour l'opérateur, le résumé normalisé doit aussi figurer dans la citation vérifiée. Une capacité non vérifiée est refusée. Un constat est refusé avec les statuts `false_positive`, `duplicate` ou `ignored`, ou sans preuve de trafic liée et vérifiée côté serveur pour l'actif. Après admission, le handler tente le lien `proves`, passe le but à `met` et vérifie l'éventuel achèvement collectif. Il ignore les erreurs du lien et de changement d'état avant le retour texte. Le retour ne constitue donc pas à lui seul un reçu de cohérence. |
| `task_brief` | Vue read-only. Expose les baux si la garde stateful est active, résolue et rattachée à une tâche. Sans store de graphe, renvoie la structure initialisée et les baux éventuellement lus. Sélectionne les buts non `met` à texte non vide parmi 50, les intents `open`, `running` ou `paused` parmi 100, les hypothèses ouvertes et les capacités, puis cinq faits et cinq constats au plus parmi respectivement 100 et 25 candidats. Les faits typés hypothèse/capacité sont écartés de la liste des faits récents. Les résumés gardent jusqu'à 160 runes de contenu, suivies d'un marqueur si le texte a été tronqué. Des échecs de lecture peuvent laisser certaines collections vides sans invalider la réponse entière. |

Les champs textuels hérités de `relatedTaskOverviews`, dans la projection de graphe, ont leur propre budget. Pour les sources directes retenues, l'allocation par source est `min(8 000, 48 000 / nombre_de_sources)` runes en division entière, après plafonnement du nombre de sources. Des limites par champ et population s'appliquent ensuite. La sélection est locale à chaque source, sans parcours récursif. Lectures, pagination, troncature et échecs partiels peuvent réduire ce qui est présenté. Ces chiffres bornent le texte sélectionné et ne décrivent ni les tokens ni un snapshot de toutes les preuves. [Fait unitaire et lot][ax-facts-write] · [Hypothèses][ax-hypothesis] · [Handler de couverture][ax-coverage] · [Écriture du ledger][ax-coverage-db] · [Constats et rattachement][ax-finding-write] · [Adoption des preuves][ax-prove-goal] · [Brief de coordination][ax-task-brief] · [Sources liées et allocation][ax-related-overviews]

La projection de trafic s'appuie sur un stockage hôte SQLite, des blobs et un index dérivé. Les aperçus bornés, l'origine des données, leur rétention et la fidélité des octets sont des obligations différentes. Une sélection par binding et la lecture du corps ne sont pas automatiquement protégées par un seul verrou. Sur le stockage d'identifiants de tâche, une opération exige store et rattachement à la tâche. L'accusé d'écriture n'expose pas le mot de passe. Une autre vue peut restituer le secret ou des instructions, ce qui impose une politique propre à chaque projection et à ses traces. Cette propriété conditionnelle de donnée sensible ne constitue pas un constat de fuite. [Écriture de faits par lot][ax-facts] · [Contrats de projection trafic][ax-traffic] · [Vues d'identifiants][ax-creds]

`ask_operator` est le CoreTool hôte de demande opérateur. Après décodage, le handler exige une question non vide après trim, `RunInfo.TaskID != 0` et `RunInfo.IntentID != 0`, une tâche résoluble et, si fournie, une pièce jointe préparée avec succès. Les erreurs à cette étape renvoient un résultat d'outil en erreur avant l'émission de la demande.

La pièce jointe facultative est une image de type autorisé par extension (PNG, JPG/JPEG, WebP ou GIF), résolue dans le répertoire du run. Le staging contrôle la provenance du chemin après résolution des liens, exige un fichier ouvert régulier et vérifie son identité à l'ouverture. La taille contrôlée avant copie est de 10 Mio au plus. L'hôte crée une copie exclusive dans les uploads de la tâche avec métadonnées de pièce jointe. Contrôle du chemin, ouverture et écriture sont des étapes distinctes. Une erreur de copie peut laisser un fichier incomplet, et un échec ultérieur de pause ne retire pas la copie.

Après staging, l'hôte émet l'activité de demande rattachée à l'intent, puis appelle `applyIntentControl(..., "pause_handoff", ...)` avec `context.Background()`. Le contexte détaché laisse à Engine le temps de régler la pause alors que la pause peut annuler le run. Le contrôle exige un intent local en état `running`, un work actif et une réservation compatible. Engine demande l'annulation avec la cause `AbortOperatorHandoff` puis attend la confirmation de règlement, avec limite de 30 secondes. Une erreur est renvoyée explicitement comme « question délivrée, pause échouée ». Un timeout peut libérer la réservation d'attente alors que le contexte du work est déjà annulé. La demande peut donc être visible sans reçu de pause et la transition peut encore se régler. La réponse de l'opérateur appartient à une reprise hôte ultérieure, indépendante du callback synchrone `AskUserQuestion`. [AskOperator][ax-operator] · [Staging de pièce jointe][ax-operator-image] · [Contrôle de l'intent][ax-operator-control] · [Règlement Engine][ax-operator-engine]

Dans la revue d'interception, le témoin utilise une enveloppe version 4 à cinq clés et contrôle l'appel courant, l'absence d'historique et un verdict ask simulé. La fixture ne prouve ni décision de production ni autorisation d'un effet externe. [TestReviewCompletionSendsCurrentCallWithoutHistory][ax-review-test]

Le test `TestCaptureApprovalLifecycle` est sauté avant son initialisation et ses assertions. Le motif commenté ne démontre ni l'absence d'approbation active ni la couverture du cycle d'approbation sur cette voie. [Témoin de cycle d'approbation][ax-approval]

### Skills, MCP et ressources associées

Le serveur sélectionne les répertoires visibles, charge un registre puis assemble le méta-outil Skill manuellement. Visibilité des fichiers, identité logique de la skill et callable actif sont des états distincts. Le chargeur confiné conserve le répertoire d'origine dans le témoin des liens internes. Les fichiers externes, liens cassés et cycles des fixtures n'établissent pas une immutabilité de l'arbre après la vérification.

`verifySkillFile` compare le nom et, si la liste attendue est non vide, la cardinalité des déclarations MCP. L'égalité des identités de cette liste n'est pas vérifiée par ce critère. La création nettoie après un round-trip invalide. La mise à jour n'effectue pas le même round-trip explicite. L'import qui retire une ancienne version avant le rename et la suppression de visibilité avant suppression du dossier ont des effets partiels distincts. Le chargement de la prochaine composition et l'état de ressources d'une session vivante ne sont pas une transaction avec ce CRUD.

Le compteur de skill mesure une demande arrivée au wrapper, avec résolution de nom et marque `Found` dans le registre du run. Il est tenté avant le Call et borne les métadonnées journalisées. Un `Found` ne prouve ni le succès de l'invocation, ni l'activation d'un transport. [Mesure d'invocation][ax-skill-meter]

Le serveur assemble manuellement `reg.Tool()` et son wrapper de mesure. Le rôle Auto est exclu de ce montage. Pour les autres, la visibilité de skill est sélectionnée par basename du répertoire d'origine, puis le registre résout le nom logique. Un serveur MCP doit être activé et satisfaire au moins un critère, la visibilité directe par ID ou une référence par nom dans les déclarations MCP d'une skill visible.

| Cas après connexion et listing | État dans la composition |
|---|---|
| Serveur visible directement, sans référence par skill visible | Noms globaux, présents dans l'`UnlockSet` à la construction. |
| Serveur référencé par une skill visible, avec ou sans visibilité directe | Les noms sont différés et ne rejoignent pas l'ensemble global pour ce serveur. `OnInvoke` appelle `UnlockSkill` et rend le bloc des noms à révéler. La disponibilité suppose que le client et ses outils aient été assemblés. |
| Serveur désactivé, absent des deux sélections ou en échec de connexion/listing | Aucun outil projeté pour cette entrée. Le reste de l'assemblage peut continuer. Connexion et listing rapportent leur erreur séparément à la santé MCP, en best effort. |

Le résultat d'assemblage transporte `Deferred`, `GlobalNames`, `Unlock`, `UnlockSkill` et `SkillIndex`. D'autres outils globaux peuvent être ajoutés à l'ensemble pendant la composition. Révéler un nom, recevoir l'argument et être autorisé à employer le handler sont des événements distincts. Worker, MainAgent et ChatAgent peuvent réamorcer les déverrouillages depuis les blocs d'appel à Skill de l'historique relu. Le callback consulte le registre **courant**. L'historique ne certifie ni le succès de l'ancien appel, ni une autorité actuelle. Le cleanup ferme les clients détenus, y compris ceux dont le listing a échoué, puis révoque les concessions de navigateur assemblées et signale la fin pour le navigateur partagé le cas échéant. La résiliation distante dépend du transport et du serveur. [Assemblage des disponibilités MCP][ax-assembly] · [Réamorçage][ax-skill-replay]

MCP stdio vient du [SDK](NORMA_SDK.md#mcp). AX sélectionne le client selon le transport. Le lancement stdio utilise l'identité d'exécution configurée et sa politique d'environnement. Pour un serveur distant, la configuration fournit URL, en-têtes et choix TLS aux clients HTTP ou SSE. HTTP/SSE vient d'AX avec des états d'initialisation, corrélation, délai et fermeture distincts. La voie SSE sélectionne certaines réponses par ID. La branche JSON lue n'applique pas la même vérification explicite. La fermeture demande la fin de session HTTP ou l'arrêt local du flux selon le transport. Le contrôle de destination porte sur l'adresse effectivement composée pour la connexion. Le contrôle d'origine des redirections et de l'endpoint legacy constitue une garde indépendante. Un relâchement du contrôle d'adresse ne relâche pas le contrôle d'origine. L'identité du serveur et la provenance du contenu restent à établir. L'outil projeté transforme le résultat en texte et ne fournit pas un reçu d'intégrité du transport. Les voies programmatiques ne reprennent pas le dispatch normal par le seul choix du client. [Assemblage skills/MCP][ax-assembly] · [Vérification et mutations des skills][ax-skill-verify] · [Client HTTP/SSE][ax-mcp] · [Contrôle de destination][ax-mcp-dest]

L'initialisation HTTP propose 2025-11-25 puis 2025-06-18 si un refus reconnu admet le repli. Legacy SSE propose 2024-11-05 sur son propre parcours. Le client et la version retournée par le pair sont des paramètres distincts. La fixture ProtocolVersions simule trois versions de réponse et contrôle une seule demande initiale avec la première offre. Elle ne constitue pas un oracle de trois offres HTTP distinctes. Le délai par requête vaut 120 secondes par défaut. Le délai est substitué par `timeoutSeconds` s'il est positif en HTTP Streamable. Le flux legacy a un contexte de durée propre, dérivé de `context.Background()`, et un client sans timeout global. L'initialisation et les appels contrôlés par leur contexte ont leur propre durée. [Versions et négociation HTTP/SSE][ax-mcp]

| Contrôle du transport AX | Paramètres et portée |
|---|---|
| Connexion directe | Clone le transport HTTP par défaut quand il est du type attendu et impose `Proxy = nil`. Le dialer a un timeout de 10 s et contrôle en `Dialer.Control` l'adresse effectivement composée pour la connexion. |
| Filtre d'adresse | Par défaut, refuse une adresse incohérente ou non analysable, loopback, link-local, multicast, non spécifiée et le point de métadonnées Alibaba explicite. Normalise l'IPv4 mappée et vérifie l'IPv4 incorporée dans le préfixe NAT64 standard. La politique de refus n'exclut pas les LAN RFC1918 en général. La dérogation administrateur `ARTEX_MCP_ALLOW_LOCAL` ne concerne que le filtre d'adresse et reconnaît, après trim, `1` ou `true` sans distinction de casse. |
| Origine | URL absolue HTTP(S) avec hôte. Comparaison par schéma, hôte normalisé et port effectif (80/443 à défaut). Toute redirection hors origine configurée est refusée, et la garde s'arrête pour `len(via) >= 10`. L'endpoint POST annoncé par legacy SSE doit aussi rester dans cette origine, après résolution de l'URL relative, et ne peut porter de userinfo. |
| Identité TLS et provenance | La vérification TLS du transport s'applique selon le paramètre `insecure`. Cette option peut retirer la vérification du certificat sans modifier la règle d'origine. Le contrôle d'adresse et d'origine ne certifie ni l'identité distante, ni les résultats MCP, ni le confinement général des autres transports. |

[Construction et politique d'origine][ax-mcp] · [Transport direct et filtre d'adresse][ax-mcp-dest] · [Sélection et paramètres du transport][ax-mcp-connect]

### Retester et validité du verdict

Retester est un binding hôte de la composition conversationnelle, avec admission conditionnée par un constat existant, un agent activé, un provider Chat résoluble et les outils de contexte et de verdict activés et liés à l'agent. Le serveur refuse une admission pendant son arrêt. Les notes d'admission sont limitées à 4 000 runes après trim. La création verrouille le constat et déduplique ses retests `pending` ou `running`. Une instance active est rendue sans nouveau dispatch. Pour une nouvelle instance, snapshot du constat et de son rattachement, conversation et activité initiale sont persistés avec le retest dans la même transaction. La conversation reçoit l'opt-in de garde de cible de la tâche quand il existe. Les approbations de destination restent propres au scope de conversation et ne sont pas copiées avec la configuration. Le runner ouvre par transition conditionnelle `pending → running`. S'il ne peut lire le retest, il tente de sceller les états non terminaux via l'identité de conversation.

| Opération | Conditions et effets |
|---|---|
| Écriture du verdict | L'autorité d'écriture est le `conversation_id` du run et l'état `running`. Verdict dans `reproduced`, `fixed`, `inconclusive`. Résumé et preuve non vides après trim, au plus 16 000 et 128 000 octets respectivement. Une répétition du triplet verdict/résumé/preuve à l'identique reste admise pendant `running`. Une divergence ou l'absence de ligne admissible rend `ErrRetestNotRunning` sans écraser un verdict existant. |
| Scellement | Verrouille le constat avant le retest. Seuls `pending` et `running` peuvent être scellés. Un constat retiré ou une ligne déjà terminale rend ici un succès sans réapplication. `completed` sans verdict devient `failed`. `failed` ou `stopped` prime sur le verdict préparé pour le statut final. Un redémarrage scelle les états restés actifs en `stopped`. |
| Niveau de vérification | `completed` avec `reproduced` **ou** `fixed` passe `verification_status` à `verified` seulement depuis `unverified`, `not_assessed` ou `blocked`, et écrit la note. Un niveau déjà `verified` conserve sa note. Une conclusion inconclusive ou un échec/arrêt ne dégrade pas le constat. |
| Statut de triage | Seulement `completed` avec `fixed` appelle `SetFindingStatusTx(..., FindingFixed)`, indépendamment du filtre sur l'ancien niveau de vérification. La voie de changement tente l'enregistrement de notification dans la transaction si le statut a effectivement changé. La livraison relève d'une étape distincte. Le scellement `completed` synchronise aussi les leçons associées. |

Le terminal SDK ne certifie ni la vérité du verdict ni l'exécution exactement une fois des actions. Les suites conversationnelles ne rouvrent pas les états scellés. [Admission Retester][ax-retest-admit] · [Verdict, transitions et idempotence][ax-retest] · [Triage et notification][ax-retest-status] · [Runner de conversation][ax-conversations]

[ax-worker-id]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/worker.go#L107-L113
[ax-worker-turns]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/budget.go#L272-L287
[ax-clamp]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/taskclock.go#L100-L120
[ax-compaction-config]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/provider.go#L215-L223
[ax-guard-task]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L1030-L1041
[ax-guard-chat]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/intercept.go#L26-L30
[ax-boundary]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/untrusted_boundary.go#L13-L24
[ax-facts-write]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/tools.go#L2002-L2144
[ax-hypothesis]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/hypothesis.go#L41-L190
[ax-coverage]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/coverage_ledger.go#L17-L145
[ax-coverage-db]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/coverage_ledger.go#L41-L187
[ax-finding-write]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/tools.go#L1723-L1909
[ax-prove-goal]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/tools.go#L1548-L1689
[ax-task-brief]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/task_brief.go#L21-L186
[ax-related-overviews]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/tools.go#L797-L1021
[ax-operator-image]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/ask_operator.go#L174-L300
[ax-operator-control]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_control.go#L166-L208
[ax-operator-engine]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L493-L555
[ax-skill-replay]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/deferred.go#L75-L97
[ax-mcp-connect]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/mcpdiscover.go#L23-L52
[ax-retest-admit]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/finding_retests.go#L61-L139
[ax-retest-status]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/notification.go#L640-L690
[ax-module]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/go.mod#L1-L83
[ax-license]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/LICENSE#L1-L8
[ax-worker]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/worker.go#L570-L790
[ax-planner]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/planner.go#L590-L737
[ax-main]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/mainagent.go#L120-L217
[ax-chat]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/chat.go#L1-L279
[ax-goals]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/goals.go#L100-L267
[ax-resume]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/session.go#L14-L19
[ax-noa]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/noa.go#L35-L65
[ax-assembly-agent]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/assembly.go#L62-L94
[ax-assembly]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/assembly.go#L31-L375
[ax-guard]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/guard/guard.go#L35-L380
[ax-files]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/filetools.go
[ax-isolation]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/isolation.go#L66-L112
[ax-spill]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/spill.go#L13-L116
[ax-facts]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/tools.go#L2070-L2145
[ax-traffic]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/finding_traffic.go
[ax-creds]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/tools_creds.go
[ax-operator]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/ask_operator.go#L32-L96
[ax-review-test]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/intercept_review_test.go
[ax-skill-verify]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/server_mgmt.go#L1280-L1772
[ax-mcp]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/mcphttp/client.go
[ax-mcp-dest]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/mcphttp/ssrf.go
[ax-retest]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/finding_retests.go#L87-L299
[ax-conversations]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/conversations.go#L506-L615
[ax-custom]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/platform_tools.go#L209-L264
[ax-domain-tools]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/tools_insert.go#L785-L796
[ax-web-oracle]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/webfetch_egress_test.go#L23-L46
[ax-approval]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/capture_approval_test.go
[ax-tool-rag]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/toolrag.go
[ax-tool-meter]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/tool_usage.go
[ax-skill-meter]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/skill_usage.go
[ax-web-guard]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/webfetch.go#L17-L38

<a id="fournisseurs-hotes"></a>
## Fournisseurs, routage et frontières d'usage

AX présente les trois formes natives (Anthropic, Chat Completions, Responses) et deux adaptations de l'hôte (Ollama par Chat Completions, Bedrock Gateway par Anthropic et transport de traduction). Les options du provider et celles de la Session sont résolues séparément. `FromEnv` normalise le format par trim et minuscules. Sans format explicite, il infère Anthropic avant OpenAI si les clés correspondantes sont présentes et signale l'absence de configuration si aucune ne convient. Les défauts du code épinglé sont `claude-opus-4-8`, `gpt-4o`, `gpt-5` et `llama3.2` pour Anthropic, Chat Completions, Responses et Ollama. Ollama peut remplir une clé de remplacement pour ne pas hériter d'une clé OpenAI. Bedrock requiert une base et un modèle et garde ses conditions de clé. `ConfigFrom` effectue un trim sans la même normalisation de casse, retire certains suffixes d'endpoint et configure Stream par défaut. MaxTokens du run, choix de streaming et champ de plafond converti sur le wire dépendent de la composition. Une valeur zéro déclarée n'exclut pas le défaut positif du harness.

`CompactionWindow` a 200 000 par défaut, un plancher à 32 000 et un plafond à un million. La capacité de profil déclarée passe par d'autres résolveurs selon le chemin. La tâche peut retenir le minimum des fenêtres résolubles de sa chaîne, avec priorité aux données de binding. Les estimations de pool et de budget ne sont pas un tokenizer de la requête utile. Une rotation après montage de la Session peut changer le profil sans reconstruire ses options de run. Un refus par le wrapper de budget NOA peut précéder le Recorder et le routeur.

Le transport propriétaire du profil assemble client, proxy, headers et options de reprise. Un proxy vide donne une connexion directe dans la voie lue. `ValidateUserAgent` accepte une valeur vide après trim comme absence d'override. Il refuse une longueur supérieure à 256 **octets**, ou une rune `< 0x20` ou égale à `0x7f`. Le transport étudié applique son propre trim lors de la construction, sans appeler systématiquement ce validateur administratif. Le classement hôte des erreurs 429 distingue certaines limites de débit et diagnostics de quota par heuristiques de corps. Une erreur de lecture peut conserver le statut initial et un préfixe. Cette classification n'établit pas à elle seule une cause financière. [Configuration et transport de provider][ax-provider] · [Validation UserAgent][ax-user-agent] · [Résolveurs de tâche][ax-route]

Le test de connexion construit un provider direct avec `Config.NewProvider`, l'enveloppe dans `connTestProvider` pour relever la forme de sa réponse et appelle `agentcore.Run` sous un contexte de 30 secondes. Il pose une identité de contexte `conntest-` unique et une Capture de diagnostic du transport, distincte du Recorder de production.

| Option de test | Valeur |
|---|---|
| Outils et permissions | `Tools: []actool.CoreTool{}` non nil, `DisableBackgroundTasks: true`, `PermissionMode: ModeBypass`. La base d'outils de F et les ajouts du gestionnaire de tâches sont ainsi absents sur cette voie. |
| Limites | `MaxTurns: 1`, `MaxTokens: 8192`, `NonStreaming: !c.Stream`. Aucun réglage d'escalade de tokens, store, compactor ou hooks de run passé ici. |
| Entrée et résultat | Entrée `ping`, consigne demandant `OK`. Le wrapper relève les appels outil et motifs de fin. Un appel outil ou un motif `tool_use`/`tool_calls` normalisé est refusé, ainsi qu'un texte vide après trim. Un autre texte non vide peut réussir. |

La sonde exerce le mode de transport configuré. Elle ne démontre ni le routage de tâche ni le chemin de comptabilisation par Recorder. [Session de test et diagnostics][ax-provider-test]

### Traduction Bedrock Gateway

Le contrat visible par Norma reste Anthropic. Le transport hôte vérifie les paramètres, désactive les redirections, projette le modèle dans le chemin Invoke et adapte corps et headers. Avant une préférence Chat persistante par instance, une réponse HTTP 400 peut conduire à une seconde invocation si la requête est convertible. Le succès active cette préférence. Ni le code HTTP ni la préférence ne prouvent une incompatibilité générale.

| Étape | Fidélité établie et frontière |
|---|---|
| Requête Anthropic → Chat | Conserve notamment plafond, température, stop et schémas. Le système est aplati. Texte et reasoning sont projetés suivant leur catégorie, et résultats d'outils déplacés dans leur représentation de protocole. Les signatures, l'opaque, les métadonnées de cache et certains contenus riches ne sont pas reconstruits. Un ID de recours n'est pas une preuve d'origine. |
| Réponse Chat → Anthropic | Prend le premier choix et le premier alias de reasoning non vide, convertit texte, appels, usage et stop. Les sous-compteurs de cache et signatures ne sont pas restitués par cette traduction. |
| Flux | Les frames du transport sont décodées puis converties en SSE Anthropic. Le convertisseur suit certains indices d'appel, mais le delta d'arguments synthétique ne transmet pas cet indice. Une fin par EOF dans un flux commencé peut recevoir une fin synthétique. Un usage reçu après le delta terminal ne le corrige pas. Certains buffers n'ont pas de plafond local. |

Le Recorder enveloppe le provider extérieur. Une seconde invocation interne provoquée par l'adaptateur peut appartenir à la même occurrence enregistrée. Les tests de forme, retour d'erreur, redirection et préférence sticky n'exercent pas une passerelle réelle. L'authenticité d'une signature, une fin du service distant et la fidélité des usages terminaux nécessitent leurs propres preuves. [Traduction Bedrock et convertisseurs][ax-bedrock]

La limite de 64 Kio du diagnostic quota vise la branche 429 interne au gateway. Elle reformule le corps et transmet Retry-After. Le traitement extérieur d'un corps 429 lit à sa frontière sans cette limite et peut normaliser en 402. Si sa lecture échoue, il restitue les octets lus en conservant le statut. Les deux limites et représentations ne sont pas cumulables en une borne commune du stockage de réponse. [Transport de provider][ax-provider] · [Traitement quota interne][ax-bedrock]

### TaskLLMRuntime, Pool et reprises

`TaskLLMRuntime.currentFor` relit PostgreSQL et synchronise la représentation hôte de la tâche à chaque sélection. Un binding de rôle résoluble prime. S'il est absent ou invalide, une chaîne de tâche non vide fournit son profil actif. Sans actif elle rend un épuisement, et un profil sélectionné mais non constructible rend une erreur. Un pin d'intent peut remplacer la tête si la chaîne a un actif et le pin figure dans ses profils ready. Le global intervient si la chaîne est vide. Dans les branches binding et global, `profileID = 0` empêche la mutation de chaîne de tâche. `healthProfileID` est une identité séparée, nulle pour la sélection sans profil ou pour un Pool qui rend compte de ses propres membres.

`activeCfg` est une résolution de configuration best effort sans pin, avec repli global possible même quand `currentFor` signalerait une chaîne épuisée. Les options de la Session ne sont pas recalculées à chaque invocation. Le cache Chat a sa propre priorité entre binding, pin de conversation et global. La requête déjà assemblée peut être rejouée au changement de profil. Ses messages, signatures et hypothèses de fenêtre ne sont ni migrés ni recomposés dans une nouvelle projection de contexte à cette frontière. [Sélection et clés de santé][ax-route] · [Binding et global][ax-route-binding]

Le Pool hôte exige son interrupteur global et deux membres utilisables au minimum. Un binding ne reçoit un Pool que si son interrupteur de repli est aussi actif. La tête est fournie au constructeur de chaîne. Les candidats viennent des profils avec clé ou Ollama, avec défaut global ou absence d'exclusion. La requête les ordonne par défaut global, priorité descendante puis ID croissant. Si le profil global diffère de la tête du binding, il prend la première place des replis. La rotation atomique agit sur les groupes contigus de même rang. Le Pool peut exclure un profil pour cooldown ouvert ou estimation supérieure à sa fenêtre déclarée positive. L'estimation compte environ un token pour 3,5 octets, avec un forfait de schéma par clé de premier niveau et la réserve de sortie positive. Si tout est filtré, le Pool essaie quand même sa tête. [Admission du Pool][ax-pool-build] · [Sélection SQL][ax-pool-profiles] · [Occupation et priorité du Pool][ax-pool]

| Frontière | Runtime de tâche | Pool |
|---|---|---|
| Éligibilité | Suit chaîne, binding, état et révision. La sélection directe ne consulte pas nécessairement le breaker du pool. | Peut filtrer par santé et taille estimée. Si tout a été filtré, la tête est tout de même essayée par cette voie. |
| Engagement d'un flux | `SEToolUseStart`, `SEMessageDelta` et `SEMessageStop` engagent toujours. `SETextDelta`, `SEThinkingDelta`, `SEToolInputJSON`, `SEThinkingSignature`, `SERedactedThinking` et `SEToolUseSignature` engagent si `Text != ""`. `SEMessageStart` seul reste en attente. Au premier engageant, le tampon est publié dans l'ordre avant l'événement. | Le premier événement livré ferme la fenêtre de failover, y compris un start portant seulement l'usage. |
| Avant engagement | Une fin naturelle sans erreur publie les événements encore en attente et réinitialise le compteur d'échecs, même sans stop explicite. En cas d'erreur, les événements sont écartés. La somme non nulle des usages de leurs `SEMessageStart` peut partir sous la forme d'un start d'usage isolé avant toute nouvelle tentative. Le tampon n'a pas de plafond explicite sur cette voie. Un consommateur qui interrompt le flux peut arrêter le chemin avant compte rendu de santé. | Repli seulement sur erreur éligible avant le premier événement. L'épuisement des membres rend `ErrExhausted`, avec diagnostic de la dernière erreur. |
| Après engagement | Un quota peut mettre à jour l'état de chaîne sans rejouer la sortie de l'appel courant. Les autres erreurs post-engagement suivent leur branche d'erreur. | Un échec engagé ne provoque ni rejeu ni le même rapport de santé qu'un échec admissible avant émission. |
| Complete | Additionne l'usage des tentatives visibles. La restitution atomique du texte ne borne pas les coûts des tentatives. | Rend l'usage de succès seulement sur la voie lue, avec retours zéro possibles en cas d'échec. |

| Couche | Résolution et valeurs par défaut | Condition de reprise |
|---|---|---|
| Établissement F, `Connect` | `MaxRetries` et `RetryInterval`. Trois relances, donc jusqu'à quatre tentatives d'établissement par invocation SDK. Attente exponentielle depuis 500 ms, plafond 8 s, avec traitement du `Retry-After` éligible. | HTTP 408, 429, 500, 502, 503, 504 ou erreur réseau avec contexte vivant. Un HTTP 200 termine l'établissement avant lecture du corps. |
| Réponse vide F, `Empty` | `EmptyResponseRetries` et `EmptyResponseInterval`. Deux relances Chat Completions, exponentielle 500 ms à 8 s. | Réponse terminée mais vide au sens du chemin Chat Stream ou Complete, avec motif vide ou `end_turn`. Les critères et la borne conditionnelle 4 × 3 figurent dans [la référence native](NORMA_SDK.md#limitation-établissement-http-et-usage). |
| Fenêtre de rejeu AX, `Stream` | Deux relances du même provider, exponentielle depuis 500 ms plafonnée à 4 s. Intervalle fixe s'il est positif. | Échec avant engagement en Stream, ou échec de Complete où aucune sortie partielle n'a été livrée. Contexte vivant et erreur admissible. L'attente peut être interrompue. |
| Nudge Engine | Global `Empty.Attempts`, défaut deux continuations et négatif pour désactiver. Compteur propre au work. | Le hook de fin peut ajouter une consigne lorsque le dernier message assistant n'a ni texte après trim ni appel outil. La présence de reasoning n'est pas exigée par le prédicat. Un refus fournisseur ou une décision de contrôle déjà prise par le hook intérieur prime. Ce réglage est indépendant de l'override de profil et de la relance de requête vide F. |
| Reprise de l'intent | Global `Intent`, deux nouveaux runs après l'initial, délai fixe de 3 s. Un nombre négatif supprime les relances, un intervalle positif remplace le délai. | `ReasonModelError` éligible, contextes du work et de tâche vivants, tâche ni en pause ni en settlement lors de l'admission. Sont exclus les erreurs déjà traitées par le routeur et `ErrNoaBudget`. L'attente suit le contexte du work. Un nouveau run peut reconstruire la Session sans garantir l'idempotence des effets déjà produits. |

Pour Connect, Empty et Stream, l'override de profil hérite du global **champ par champ** sur zéro. Un nombre positif configure les relances après l'essai initial, un nombre négatif les désactive, et un zéro résiduel choisit le défaut de la couche. Un intervalle positif remplace le délai, les valeurs non positives résiduelles laissent le délai de la couche. Les limites de configuration que l'administration applique sont distinctes de la composition de ces compteurs.

La fenêtre hôte exclut le quota reconnu, les diagnostics contenant `too long`, `context length`, `context_length`, `maximum context` ou `status 413`, et les diagnostics contenant `status 400`, `status 401`, `status 403`, `status 404` ou `status 422`. Les autres erreurs non nulles sont admises par ce classifieur textuel, sous réserve des vérifications de contexte et d'engagement de l'appelant. Ce classement diffère du Pool. Celui-ci extrait `status (ddd)` du texte, admet absence de statut, 401/402/403/404/408/429 et codes à partir de 500, et exclut 400, les autres statuts et l'annulation (contexte terminé ou erreur `Canceled`/`DeadlineExceeded`). La détection séparée du quota utilise `IsQuotaExhaustedMessage`. Les marqueurs textuels explicites de crédits, paiement ou quota sont examinés après exclusion des diagnostics d'authentification 401/403, des 5xx reconnus et des messages de débit transitoire reconnus. Un 429 sans qualification ne suffit pas à emprunter la transition quota. [Classifieur quota][ax-quota]

Après épuisement ou absence du retry local, l'escalade non-quota de chaîne compte un échec logique par paire `(taskID, profileID)` si le profil de chaîne est non nul, le contexte vivant et, en Stream, l'appel encore non engagé. Le troisième échec déclenche le même chemin PostgreSQL qu'un épuisement, avec le motif réel. Le compteur mémoire est remis à zéro au succès ou au déclenchement. Il ne comprend ni révision ni rôle dans sa clé. Même une erreur 400 qui ne déclenche pas la fenêtre de rejeu peut relever de ce compteur. La voie quota peut faire avancer la chaîne après engagement mais ne rejoue alors jamais l'appel. Un échec de persistance sur cette voie engagée est typé comme erreur du routeur afin d'exclure la réexécution d'intent.

Le fake C2-B R17 garde le profil rapporté au même ID et une assertion triviale sur une erreur ne vérifie pas l'identité de cause. Le témoin porte sur transitions ou appels simulés. [Runtime de tâche][ax-route] · [Retry local et exclusions][ax-route-retry] · [Pool][ax-pool] · [Configuration des relances][ax-retry] · [Héritage des champs][ax-retry-db] · [Reprise d'intent][ax-intent-retry] · [Continuation de tour vide][ax-nudge] · [Oracle d'escalade][ax-routing-test]

Le pool expose sa tranche de membres alors que le chemin la traite comme stable. Un hôte qui réutilise cet objet doit préserver cette hypothèse. La présence d'un tampon non plafonné avant l'engagement du runtime et la visibilité externe de la tranche sont des observations statiques. Elles n'établissent ni croissance mémoire effective ni interférence concurrente observée.

Le breaker process-wide de `Registry` tient l'état par profil. Le seuil soft vaut trois échecs par défaut. Un seuil négatif désactive le soft-trip, et les statuts hard 401/402/403/404 ouvrent dès le premier échec éligible. Une ouverture incrémente `Trips` et remet `Fails` à zéro. Le cooldown par ouverture est de 1, 5 puis 30 minutes, avec maintien au dernier palier. Un intervalle positif fixe le délai à chaque ouverture.

| Observation de santé | Disposition |
|---|---|
| Profil zéro | Pas de mise à jour. Pour un Pool, chaque membre possède sa propre observation de santé. |
| Succès | `Pass` efface l'état de défaillance et demande l'effacement du miroir si nécessaire. |
| Erreur Complete inéligible au failover | `Pass`, même si l'appelant reçoit l'erreur. |
| Erreur Stream inéligible ou déjà engagée | Pas de transition de santé. |
| Erreur éligible Complete ou Stream pré-engagement | `Trip` compte l'erreur. Ouverture si hard ou seuil soft atteint. |

Le Pool consulte le cooldown en sélection sans réservation d'une sonde half-open unique. Une sélection directe de chaîne peut rapporter la santé sans consulter `IsOpen`. Le miroir persistant combine une séquence locale au processus, une coalescence par profil et des écritures différées. Une écriture antérieure déjà commencée peut atteindre temporairement le store. La restauration retient les cooldowns encore ouverts et ne reconstitue pas les streaks non trippés. Le flush est borné, sans preuve de durabilité commune avec les appels en vol.

Pour l'usage Stream, le runtime repart de zéro à chaque tentative. Il applique `Add` au start et `MergeEcho` au delta sous le seul total de cette tentative. L'incrément du delta est envoyé comme start synthétique, puis l'usage du delta original est effacé avant transmission. Sur une tentative abandonnée avant engagement, seuls les compteurs d'usage des starts en attente sont repris. Complete additionne les usages retournés par chaque tentative visible du runtime. Le Pool, lorsqu'il est imbriqué, ne remonte pas tous les usages rejetés dans son Complete. Les limites de mesure varient donc selon la frontière.

Le Recorder mesure les invocations du provider qu'il enveloppe, y compris les tentatives de profil qui passent par lui. Une invocation peut contenir plusieurs échanges HTTP internes. L'usage logique agrégé sert au caller et ne doit pas être ajouté une seconde fois au ledger des tentatives. Aucun produit des plafonds de relance n'établit une borne universelle des échanges ou effets d'un run. [Contrats de report de santé][ax-health] · [Stream et Complete routeur][ax-route] · [Recorder][ax-recorder]

La mutation de chaîne PostgreSQL verrouille la tâche, compare la révision, puis tient état du profil, curseur et révision dans une transaction. Une révision obsolète ou un profil absent n'admet pas la mutation. Un curseur nul dans une chaîne non vide représente l'épuisement et ne réactive pas une chaîne par cette transition. Si le profil actif a changé, le retour peut désigner cet autre actif plutôt que rouvrir une rotation. L'écriture transactionnelle du curseur ne synchronise ni la réception réseau ni les callbacks externes. [Registry de santé][ax-health] · [Pont de persistance][ax-health-sync] · [Transactions de chaîne et révision][ax-profile-db]

### Stop, capture et coût

| Surface | Périmètre |
|---|---|
| Recorder | Identités de profil, modèle et run relues selon le caller et le contexte. Usage et stop ont des sinks distincts des corps de debug. Stream finalise une fois par itérateur. Un EOF naturel sans stop explicite peut encore prendre la voie de succès. |
| StopTracker | Observe le dernier stop rapporté via le sink, notamment refusal et content_filter. Des appels auxiliaires partageant ce contexte et des conversions de protocole peuvent déplacer ou transformer le signal. Il n'est pas la condition de complétude propre au service Side Questions. |
| `recordUsage` | Écarte le seul cas conjoint **modèle vide et quatre compteurs nuls**. Sinon, le sink est appelé s'il est présent, avant même le retour `pg == nil`. L'insert dans `llm_usage`, lorsque PG existe, est best effort et son erreur est journalisée. Un ledger peut compter un tour à usage nul si son callback est effectivement invoqué. Les insertions usage, contexte et corps ont des voies et erreurs distinctes. |
| Capture transport | Première requête non vide accessible via GetBody. Jusqu'à huit réponses et un miroir d'un Mio des octets lus par réponse. Des erreurs sans réponse et des octets non lus restent hors capture. Le rendu multi-réponses et son entête de statut ne constituent pas une requête ou réponse rejouable. La traduction et la décompression peuvent se trouver à l'intérieur de cette frontière. |
| Télémétrie de contexte | Mesure les octets du système et sa frontière, des schémas et des messages avant adaptation, indépendamment du choix de journaliser les corps. Les résultats d'outil sont un sous-ensemble des messages. Octets, tokens et facturation ont des bornes différentes. |
| Restauration de dépense | `TaskLLMSpend` agrège les lignes actives de la tâche pour planner, worker, judge et compactor. Il somme entrée + sortie et compte les lignes sans prédicat de statut. Le cache est inclus dans entrée. Aucun agrégat archivé, appel physique ou coût d'une tentative sans ligne ne s'ajoute à cette mesure. |
| `UsageByProfile` | Agrège les lignes actives sans filtre de rôle ou de statut, groupe par `profile_name` (nom nul rendu vide), compte les lignes et les tâches distinctes, somme les quatre compteurs. Fusionne les agrégats d'archives par nom en ajoutant leurs compteurs, y compris leur compteur de tâches. |
| `UsageDaily` | Groupe par nom de profil et date UTC de la ligne. Par défaut 365 jours. Sélection active à partir de `now() - days × interval '1 day'`, archives à partir de la date UTC de coupure inclusive. Additionne entrée, sortie et lecture du cache. La série n'expose pas l'écriture du cache. |
| `JudgeUsageStats` | Lignes actives `worker = 'judge'`, sans filtre de statut. Total actif toutes dates avec les quatre compteurs. Série quotidienne UTC bornée par timestamp (30 jours par défaut) avec appels, entrée et sortie. Aucun ajout des archives sur cette voie. |
| Statistique de conversation | Somme les quatre compteurs des activités `kind = 'result'` par ID de conversation. Reprend le profil sélectionné et la date de création de la **conversation**, sans attribuer chaque résultat à sa date ou à son profil effectif. Cette mesure est distincte du journal des tentatives. [Agrégat de conversation][ax-conv-usage] |

`applyCostEur` associe chaque bucket de `UsageByProfile` aux prix **courants** de `llm_profiles` par nom exact, sans jointure par ID. Au premier homonyme renvoyé, il retient les quatre prix de cette ligne. La requête ne fixe pas d'ordre pour départager les doublons, même si le premier homonyme n'a aucun tarif. Les NULL tarifaires valent zéro. Si le nom est absent ou si les quatre tarifs valent zéro, `CostEur` reste absent.

`entrée_fraîche = max(0, entrée - cache_lu - cache_écrit)`

`coût_EUR = (entrée_fraîche × prix_entrée + sortie × prix_sortie + cache_lu × prix_lecture_cache + cache_écrit × prix_écriture_cache) / 1 000 000`

Les tarifs sont en EUR par million de tokens. Le coût porte sur les compteurs agrégés du bucket. Renommages, doublons, prix modifiés et usages non persistés affectent cette estimation. Ni la ligne Recorder ni le montant recalculé ne représente une facture fournisseur.

[Recorder et recordUsage][ax-recorder] · [Tarifs et calcul][ax-cost] · [Capture][ax-capture] · [Télémétrie de contexte][ax-telemetry] · [StopTracker][ax-stop] · [Agrégats SQL][ax-usage-db]

<a id="side-questions"></a>
## Side Questions et compatibilité terminale (ED-002)

Le service possède une mémoire et une exécution distinctes de la Session parent. La capture s'attache à certaines voies QueryDeps ou provider de la boucle parent. Le binding autour d'un provider concret peut conserver requête d'entrée et modèle effectif par tentative, puis versionner les snapshots. Une demande échouée peut devenir le dernier snapshot de requête. La vue finale dérivée de `Terminal.Messages` par `MessagesForAPI` peut différer de la dernière projection NOA et du wire réellement reçu.

En mode streaming, `Answer` marque sa réponse complète à réception d'un **`SEMessageStop` explicite**. La capture de réponse intermédiaire requiert aussi ce signal, sans échec, avec contexte vivant et flux consommé. Le provider Responses F ne l'émet pas lorsque completed/incomplete produit un `SEMessageDelta`. Sur un **flux Responses non transformé**, la réponse peut donc être classée interrompue et le contenu intermédiaire ne pas être sauvegardé malgré une terminaison normale côté fournisseur. La capture initiale de requête et la publication finale d'une projection ont des conditions séparées. La voie `Complete` suit un autre contrat. Cette incompatibilité conditionnelle relève du service et de sa capture, avec des critères distincts du StopTracker et de la fin de la boucle Norma. Le témoin Side Questions qui injecte déjà `SEMessageStop` ne discrimine pas cette incompatibilité.

La réponse latérale utilise un provider direct. L'identité de modèle est dérivée d'une sélection de paramètres, dont le format, la base, le modèle et quelques propriétés de projection. Elle ne constitue pas un hash de la configuration complète ou du contenu. Un schéma d'outil peut rester dans la demande dérivée et un outil peut être annoncé dans la réponse, mais le service de réponse n'exécute pas son handler. La projection des résumés retire les schémas. Un résultat textuel peut être accepté même en présence d'un appel non exécuté.

La fixture de séparation demande un outil au fournisseur simulé. Elle contrôle `ToolUse=true`, un appel fournisseur, un texte expliquant l'absence d'exécution de l'outil et l'absence d'erreur. Le transcript principal relu est égal octet pour octet, le nombre d'activités reste égal et le snapshot non vide garde sa version. Ce témoin caractérise cette demande et le scénario simulé, avec une portée distincte des garanties en concurrence. [Témoin de séparation][ax-side-separation]

La préparation estime la fenêtre, réserve une marge, garde une queue et résume une tête par morceaux. Les paramètres de sortie sont bornés, avec défaut de 8 192 et maximum de 32 768. Les captures comparent hash de snapshot et découpe de queue pour leurs conditions de réutilisation. La réduction forcée peut retirer un groupe même si la vue tenait selon la première estimation. La préparation est bornée à douze résumés et deux réponses logiques sur le trajet étudié. Le second Answer suppose un overflow admissible, sans sortie déjà engagée ni contexte annulé, et une vue estimée plus petite. Un état préparé peut être conservé malgré une réponse échouée.

La persistance vérifie identité, séquence et génération. Le parent est pris en compte avant la mutation side. Le snapshot avance par tuple run/version. Le démarrage déduplique la même question pour la même identité client dans une génération, et rejette certaines demandes concurrentes ou divergentes. Clear incrémente la génération et efface les demandes/mémoire, avec le snapshot conservé. `ReplayPage` parcourt par pages de vingt les résultats complétés éligibles de la génération courante. L'ancien `SideReplay` reste borné à vingt. Le démarrage du serveur interrompt les demandes running. Aucun de ces états ne prouve l'exécution exactement une fois d'un appel fournisseur. [Answer][ax-side-answer] · [Attach, Bind et Capture][ax-side-capture] · [Préparation du contexte][ax-side-context] · [Persistance et replay][ax-side-db] · [Frames Responses F][ax-side-norma]

La publication de snapshot et le flush PostgreSQL ont des durées distinctes. Les maps mémoire pending/latest et la séquence de run permettent une coalescence par tick de 250 ms. Un échec de flush peut remettre un snapshot en attente et l'arrêt tente un dernier flush. La visibilité locale ou la réussite de la capture ne vaut donc pas durabilité immédiate. [Collecte et flush des snapshots latéraux][ax-side-server]

[ax-provider]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/provider.go
[ax-bedrock]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/bedrock_gateway.go
[ax-user-agent]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/provider.go#L588-L610
[ax-provider-test]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/provider.go#L660-L819
[ax-route-binding]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_llm.go#L712-L754
[ax-pool-build]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/llmpool.go#L248-L345
[ax-pool-profiles]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/config.go#L169-L186
[ax-route-retry]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_llm.go#L593-L675
[ax-retry-db]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/llmretry.go#L16-L78
[ax-quota]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/provider.go#L444-L481
[ax-conv-usage]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/conversation.go#L8-L48
[ax-nudge]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L622-L701
[ax-intent-retry]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L1296-L1315
[ax-cost]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/llm_usage.go#L348-L396
[ax-noa-window]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/provider.go#L131-L138
[ax-noa-budget]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/noa_budget.go#L13-L50
[ax-route]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_llm.go#L208-L636
[ax-pool]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmpool/pool.go
[ax-retry]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/llmretry.go
[ax-routing-test]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_llm_escalation_test.go#L23-L77
[ax-health]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmpool/health.go
[ax-health-sync]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/llmpool.go#L54-L246
[ax-profile-db]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_context.go#L394-L595
[ax-recorder]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/llmrec.go
[ax-capture]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/capture.go
[ax-telemetry]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/llmrec/context_telemetry.go
[ax-stop]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/providerstop.go
[ax-usage-db]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/llm_usage.go
[ax-side-answer]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/service.go#L22-L58
[ax-side-capture]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/capture.go#L147-L197
[ax-side-context]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/sidequestion/context.go
[ax-side-db]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/side_questions.go
[ax-side-norma]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai_responses.go#L140-L247
[ax-side-separation]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/side_questions_test.go#L106-L126
[ax-side-server]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/side_questions.go

<a id="cycle-hote"></a>
## Pilotage hôte, budgets et continuité

### Manager, Engine et Scheduler

Le Manager hôte maintient cycle runtime, admission et ressources par tâche, avec un contexte d'exécution annulable séparé du contexte qui surveille l'état métier. La pause peut annuler le premier tout en gardant le runtime vivant. Resume reconstruit un contexte exécutable sans réutiliser le contexte annulé et respecte les barrières de suppression. L'Engine porte l'admission du travail, les claims persistés et leur heartbeat, le retour de la Session et le settlement métier. Le Scheduler et les caches de conversation ont des files et des durées distinctes des claims PostgreSQL. Une Session SDK ne restaure aucune de ces autorités par simple reprise du transcript.

Un run admis peut maintenir son token par heartbeat et annuler son contexte si le token est refusé. Un sweep peut remettre des claims expirés à disposition. Le contrôleur de pause ou d'annulation peut attendre une tentative de finalisation et remonter l'erreur. Un signal de kill ne comporte pas la même attente. L'expiration d'une attente ne réactive pas le contexte. `detachWork` et le callback de fin interviennent à une autre frontière que l'écriture d'état métier.

| État de fin | Portée du règlement du claim |
|---|---|
| Pause individuelle ou annulation individuelle en préparation de nettoyage | Peut rendre paused après validation du token. L'arrêt ne purge pas à lui seul les traces déjà écrites. |
| Perte de claim | Le retour de travail n'est pas adopté comme règlement avec ce token. `ErrIntentClaimLost` empêche la notification de fin sur ce chemin. Les effets antérieurs ne sont pas tous couverts par ce contrôle. |
| Pause de tâche ou fermeture d'admission traitée comme pause | Rétablit un état open dans le chemin observé. La création d'un nouveau run relève de l'hôte. |
| Délai de settlement ou tâche terminale | Le délai peut ranger l'intent exhausted. Un kill ou état terminal peut ranger stopped. Le shutdown peut conserver running pour la reprise ultérieure. |
| Retour ordinaire | Priorité à l'erreur, puis aux raisons de plafond ou timeout, puis à la fin normale. La voie de quota a ses propres effets. |

Une erreur de règlement ordinaire autre que la perte de claim peut être loguée avant que `NotifyDone` soit tout de même appelé. Une notification terminale ne certifie donc pas le commit du claim. Le chemin nominal écrit l'activité avant SSE. Une erreur répétée de stockage peut mener à une tentative d'outbox et à la publication d'une copie d'erreur qui n'a pas été persistée comme l'activité normale. Les oracles de replay bornent seulement les transitions qu'ils exercent. 

Le settlement hôte après deadline ou budget marque la transition une fois, attend les travaux en vol avec limite de 90 secondes, puis annule l'exécution et attend encore jusqu'à trois secondes si requis. Le round final Planner utilise un contexte distinct de l'annulation d'exécution. Le terminal de tâche est gardé par l'hôte. Ces délais mesurent l'attente de cet orchestrateur. Le settlement natif, la fermeture de Session et les terminaisons OS restent des événements distincts. [Règlement de claim et Engine][ax-engine] · [Coordinator de délai][ax-engine-time] · [Budget et clôture][ax-engine-budget]

Le hook de fin hôte peut demander un tour de restitution supplémentaire sur une sortie sans texte ni appel. Il tient compte du hook enveloppé et du motif de refus rapporté par le provider. Ce compteur de nudges et sa portée par rerun sont distincts du retry vide du protocole et de la bascule de profil. [Boucle de tâche et wrappers de fin][ax-engine]

### Budget et comptabilité de ressources

Le ledger hôte combine limite par tâche, limite par intent, réserve de restitution et compteurs observés. Une dimension non positive ou absente peut être illimitée. `Spend` compte entrée + sortie avec cache inclus dans entrée et un tour par callback metered. Il peut donc compter un tour même si le delta d'usage est nul, lorsque le callback est invoqué. Les unités exactes dépendent du wrapper qui attribue la dépense.

La réserve habituelle vaut le maximum de 5 % et d'un plancher de 20 000 tokens ou deux tours sur la dimension limitée. Le reste est saturé à zéro. L'admission étudie le restant au-dessus de la marge et la possibilité de couvrir l'estimation, avec des prédicats distincts. Elle ne réserve pas atomiquement le coût estimé de plusieurs appels concurrents. Le défaut d'estimation par run est de 50 000 tokens et dix tours avant adaptation aux runs terminés. Le compteur par intent compare sa limite au restant de la tâche disponible au-delà de la réserve. Les mesures arrivent après l'appel et peuvent dépasser une prévision. Le coût physique reste d'autorité fournisseur.

La tâche peut restaurer une base de consommation depuis SQL sans reconstruire la moyenne ni l'état wrap-up. Les limites de tours du SDK ont des unités différentes des tours metered. La deadline absolue s'amorce au premier run réel sous contrôle hôte et continue pendant une pause. `MaxDuration` règle une invocation du SDK. Les hooks peuvent décider de la suite d'un run selon les compteurs sans annuler les effets en vol. [Ledger de budget][ax-budget] · [Gestion du deadline][ax-engine-time] · [Résolveurs de clôture][ax-wrapup]

<a id="persistance-ax"></a>
## NOA, transcript, archives et magasins métier

| Représentation | Autorité |
|---|---|
| Session et transcript | Le SDK tient les messages en mémoire et les records JSONL. L'hôte choisit identité, store et moment de reprise. Le terminal et le journal ont des frontières d'écriture différentes. |
| Vue NOA et ledger | Le wrapper hôte choisit racine et identité conditionnellement au run. Le ledger persiste séparément des messages. Un Planner à SID stable peut reprendre un ledger avec une Session sans historisation de départ. Le mécanisme ne monte pas automatiquement les opérations explicites Materialize, RebuildFromHistory ni une chaîne d'ancêtres dans les compositions examinées. |
| Digests métier | La compaction de graphe utilise une synthèse applicative avec son provider et son store. Une revérification postérieure du statut des éléments peut retirer des membres sans recalculer le corps déjà synthétisé. Digest, contenu source et double graphe n'ont pas la même autorité. |
| Side snapshots et capture | Vue, requête et réponse latérales ont leurs chemins, version et génération propres. Le transcript ne certifie pas la conservation de la réponse réellement envoyée au service. |
| Traces, activités, usage et preuve | Lignes PG, trafic SQLite, blobs, FTS et fichiers ont des périmètres et modèles d'échec distincts. Les références d'un message d'agent ne justifient pas l'intégrité de toutes ces sources. |

Le montage `enableNoa` est résolu par run chez Worker, Planner, MainAgent et ChatAgent, avant le constructeur et l'éventuel Resume.

1. Un callback d'activation nil ou faux fait retourner immédiatement. Si `opts.OnWarn` est nil, le helper lui affecte `onWarn` avant tout appel à l'adaptateur.
2. La fenêtre vaut `defaultWindowK * 1000` (200 000), remplacée par `opts.Compaction.ContextWindow` si la configuration existe et que ce champ est positif. L'adaptateur F reçoit `ArchiveBaseDir = filepath.Join(archiveRoot, "noa")`, `SessionID`, le callback `onWarn` et `ModelContextLimit = window`. Ce callback explicite peut différer d'un `opts.OnWarn` préexistant.
3. En cas d'erreur, `onWarn` est appelé s'il existe, puis retour avec `Compaction` conservée et sans envelopper le provider par cette voie. L'affectation préalable de `OnWarn` peut déjà avoir eu lieu. Au succès uniquement, AX efface `Compaction` et enveloppe le provider avec `noaBudgetProvider`. L'installation du compactor, du tool et des segments de guidance relève de l'adaptateur F.
4. Le wrapper AX effectue son propre contrôle sur Stream et Complete avant délégation. Il compare l'estimation d'entrée plus `max(MaxTokens, 0)` et un forfait de 512 à la fenêtre. Un dépassement renvoie `ErrNoaBudget` avant le transport. Cette approximation a une autre portée que la mesure wire et que l'adoption d'une vue Reactive.

[Activation hôte][ax-noa] · [Fenêtre par défaut][ax-noa-window] · [Wrapper de budget][ax-noa-budget]

La désactivation de NOA restaure le choix de compactor classique dans la composition concernée. Elle ne matérialise ni ne reconstruit le registre et n'établit pas sa purge. Le paquet de tâche sélectionne workspace, spill et transcripts par les chemins retenus. La racine globale NOA n'apparaît pas dans la sélection explicite lue. Une restauration au même endroit peut donc dépendre de sidecars restés présents. Le paquet seul ne prouve ni transportabilité du ledger NOA ni réconciliation des archives à chemin absolu. La suppression de conversation et celle d'une tâche suivent des voies distinctes. Les listes locales examinées ne décrivent pas toute suppression ou rétention possible. [Montage NOA][ax-noa] · [Digests de graphe][ax-digest] · [Sélection et paquet d'archives][ax-archive-package]

Lors d'une suppression ordinaire de tâche, la sélection de fichiers dépend de l'option dédiée. Certains échecs de cleanup sont signalés après la cascade et le commit PostgreSQL. L'erreur de nettoyage doit être interprétée séparément de la réussite de la suppression métier. La console d'historique peut projeter le transcript d'une source liée dans certains cas. Cette lecture ne réinstancie ni les outils ni les autorisations du run source. [Suppression, staging et purge][ax-delete]

Pour le digest, l'appel direct à `Complete` demande au plus 1 500 tokens. Un second appel n'est admis que pour le diagnostic qui contient à la fois `thinking` et `between_tools`. Il change alors la forme de thinking. Le résultat vide est rejeté. Ce retry de synthèse a sa propre identité d'usage et ne participe pas à la boucle de compaction intégrée ou Reactive. [Contrat de synthèse du digest][ax-digest-call]

Le chemin d'archive ferme ou attend certaines admissions, prépare des mouvements de fichiers et prend un snapshot SQL read-only Repeatable Read d'une liste explicite de tables. Le snapshot SQL, le trafic, les preuves et les fichiers ont leurs propres moments. Le paquet compressé tar.zst porte contrôles d'intégrité et empreinte sur les octets compressés. Les contrôles de chemin, de type et de capacité lors de l'extraction délimitent la restauration. Le journal de staging est synchronisé avant certains renames et permet des reprises conditionnelles après crash. Les mouvements peuvent refuser une cible ou en sauter une dans une condition de reprise, sans comparer tous les contenus. Les rollback sont compensatoires et peuvent échouer. La transaction de publication retire certaines lignes chaudes et rend disponibles les agrégats froids avec ses propres identités et révisions.

La restauration rétablit trafic, fichiers et PostgreSQL dans des étapes distinctes. Les références externes absentes peuvent être signalées et non recréées. Les profils survivants et leurs positions ne rétablissent pas une configuration complète, les autorités métier ni des secrets. Les occurrences d'usage, captures et requêtes side incluses au paquet ont des chemins de retour indépendants des états volatils de la boucle, du breaker et du ledger NOA.

**Contre-exemple statique après commit.** La compensation des fichiers peut dépendre de `databaseRestored`. Le wrapper de restauration appelle la voie qui peut terminer son commit PG, ferme ensuite le flux associé, joint cette erreur et ne positionne le flag qu'après cette frontière. Un commit réussi suivi d'une erreur de fermeture peut donc déclencher un rollback fichiers malgré un état SQL déjà rétabli. L'import de trafic précède cette étape et conserve sa propre frontière. Cela établit une condition de désalignement, sans incident observé. Garder les qualifications partielles sur les voies longues d'archive et de restauration et les oracles séparés pour échec de flux, de fsync et de rollback. [Coordination archive AX][ax-archive] · [Snapshot et transaction de retrait chaud][ax-snapshot] · [Restauration SQL][ax-restore-db]

<a id="responsabilites-nx"></a>
## Continuité des 39 responsabilités NX

Les NX sont des responsabilités de l'étude 02. La colonne AX rapporte le montage dans les voies lues et la preuve à rechercher au-delà. Q-13 interroge disponibilité, raccordement, exposition, activation et autorisation. Q-14 interroge continuité, confidentialité et fidélité de la reconstruction. Q-15 interroge précédence effective, rejouabilité, fidélité des mesures et compatibilité. Ces questions ont des réponses statiques bornées dans les sections référencées. [Étude 02, AB-09/10/11 et questions ouvertes][ax-ar-components]

| NX | Primitive ou responsabilité native | Montage hôte et contrainte à conserver |
|---|---|---|
| NX-SESSION | Options, Prompt, Resume et Close | Cinq compositions. Les appels programmatiques de fournisseur et questions latérales sont hors de ce parcours de Session. |
| NX-TRANSCRIPT | Writer et Load JSONL | Writer conditionnel et reprise selon rôle. Planner frais avec SID stable. Identité, état métier et usage restauré restent des contrats séparés. |
| NX-LOOP | Boucle, drain et settlement natif | Capture hôte du run, fin de claim et clôture métier déterminées séparément. |
| NX-EVENTS | Événements et terminal | Activité et métriques sont des projections. L'ordre, les pertes et la rétention se vérifient par consommateur. |
| NX-HOOK | Registry et HookRunner | Contrôles complets/ciblés selon composition. Appel direct et sortie précoce peuvent suivre une autre voie. |
| NX-PERM | Evaluateur natif et callback d'autorité | Mode et décision locale sont distincts du contrôle hôte, de l'identité OS et de l'autorisation de destination. |
| NX-BOUND | Cadre de sortie F | Quatre compositions avec défaut hôte d'enveloppe, canaux d'extras et notifications distincts. |
| NX-OUTPUT | Capture, spill et Extra | Répertoires et partage conditionnels. Chemin de spill et trace de provenance ne prouvent pas intégrité ni rétention. |
| NX-TOOLS | CoreTool et registre | Catalogue et ajouts par rôle. Présence, projection, autorité et invocation sont des vérifications séparées. |
| NX-SCHEMA | Validation et RawInput | Conservation par certains wrappers. Pas de revalidation universelle après mutation. |
| NX-FILES | Primitives de fichiers | Sept handlers remplacés dans les voies concernées. Le confinement et l'identité dépendent du chemin effectif. |
| NX-JOBS | Gestionnaire natif de tâches | Manager du constructeur conditionnel. Son contexte et ses délais restent distincts du Manager métier. |
| NX-PTY | Sessions, curseurs et rétention | Primitives natives conditionnelles. Portée par plateforme, état du Manager et activation à qualifier. |
| NX-OPTIONAL | Options et erreurs de montage | Un composant peut être omis sans échec général. Distinguer une liste nil et une liste vide. |
| NX-GATE | Visibilité, wrappers et UnlockSet | Les liaisons par catalogue, historique et méthode d'appel restent des frontières indépendantes. |
| NX-TODO | Store mémoire et rappels | Persisté en mémoire par exploration pour Planner dans la voie lue, recréé dans plusieurs autres compositions. |
| NX-WEB | Recherche et fetch génériques | Options par rôle et profil, et probe direct. Test de connexion ou schéma exposé n'établit pas l'effectivité du contrôle réseau. |
| NX-MCP | Stdio et adaptation d'outil | Stdio natif et HTTP/SSE hôte distinct. Les chemins d'invocation directe ont leurs propres garanties. |
| NX-MEM | Notes Markdown, classement lexical | Option native non montée dans les cinq compositions examinées. Le savoir applicatif garde son propre store. |
| NX-PLAN | Contrôleur et approbation | Option native non montée dans les cinq compositions examinées. Planner hôte et tâches persistées ont d'autres états. |
| NX-SKILL | Registry, chargement, invocation | Méta-outil construit dans l'hôte. La visibilité administrative et le callback d'une session sont distincts. |
| NX-DELEG | Conversation enfant et partage | Présence dans le SDK. Activation native dans les compositions examinées non démontrée. |
| NX-COORD | Collecte indexée et concurrence locale | Présence dans le SDK. La coordination d'Engine, Manager et Scheduler a une autre portée. |
| NX-LLM | Provider et modèle de requête | Providers de Session, routes et appels directs. Déclaration de profil et usage effectif sont deux observations. |
| NX-WIRE | Trois formats natifs | Adaptations Ollama et Bedrock hôtes. Le wire diffère de la requête normalisée et de la capture. |
| NX-RETRY | Reprise d'établissement et limiteur | L'engagement du stream et les retries hôtes ont des bornes propres. |
| NX-FRAMES | SSE, accumulation et échos d'usage | Événements normalisés et signal terminal varient par protocole. ED-002 borne Side Questions. |
| NX-COMPACT | Compaction intégrée | Activée conditionnellement comme compactor classique. Les digests hôtes et résumés Side Questions sont distincts. |
| NX-NOA | Pipeline et refs | Montage conditionnel via l'adaptateur. Les garanties des références et des estimations sont locales. |
| NX-NOA-ARC | Archives de bloc | Racine globale par identité, différente du paquet hôte et du brut du transcript. |
| NX-NOA-COMMAND | Arguments, plages et diagnostics | Disponibilité après montage conditionnel. Succès partiel, sauvegarde et rejeu ont des conditions différentes. |
| NX-NOA-HOST | Enable et Compactor | Choix par run, repli classique si montage en erreur. |
| NX-NOA-VIEW | Projection et Materialize | View dans la boucle activée. Matérialisation automatique au changement de mode non établie. |
| NX-NOA-STATE | Save, Load, héritage et reconstruction | Ledger indépendant, état frais possible après échec de lecture. Pas de restauration explicite observée par composition. |
| NX-NOA-FIDELITY | Groupes de tours et formes signées | La vue F peut préserver certains blocs et en réduire d'autres. La projection ne valide ni fidélité globale ni contenu archivé intégral. |
| NX-NOA-BUDGET | Fenêtre, estimation et Reactive | Résolution du profil/run, garde de coût hôte et seuils du compactor sont distincts. |
| NX-CLI | Binaire natif de démonstration | ARTEX fournit son propre binaire. Les oracles de CLI native ne qualifient pas l'hôte. |
| NX-EXAMPLES | Cinq compositions illustratives | Les exemples ne déterminent pas les cinq compositions AX. |
| NX-PACK | Module et licence | Remplacement vers F déclaré. P et O demeurent des comparateurs. Le graphe construit et la distribution restent ouverts. |

### Réserves et transferts 04–12

| Étude | Question à reprendre |
|---|---|
| 04 — AGENT_ARCHITECTURE | Raccordement effectif des composants et propriétaire de l'état. Admission, durée de vie, annulation et effets tardifs. |
| 05 — DOUBLE_GRAPH | Autorités des graphes et de la couverture, brief/digests, éligibilité et relecture après synthèse. |
| 06 — TOOLS | Schémas, décision, voies directes, MCP et contrats des handlers. Séparer lecture de preuve et restitution de texte. |
| 07 — KNOWLEDGE_AND_SKILLS | Provenance, chargement, visibilité et activation. Effets de callback et historicité de l'invocation. |
| 08 — MEMORY_AND_LESSONS | Portée du store mémoire, reprise et provenance NOA, matérialisation, fidélité et accès aux archives. |
| 09 — EXECUTION_AND_TRUST | Autorisation, scope, isolation OS/FS/egress, transport, révocation, délais et arrêt effectif. |
| 10 — OBSERVABILITY_LIFECYCLE | Compteurs, traces, coût, attribution, terminal, reprise et cohérence multi-store. |
| 11 — BENCHMARKS | Oracles dynamiques distincts des assertions lues. Traiter les branches de format, fenêtre, usage, panne, délai et concurrence avec leurs préconditions. |
| 12 — RECOMMENDATIONS | Comparer les contrats nécessaires dans les frameworks Python aux versions épinglées de leur étude, et préciser les compromis et risques sur preuves. |

Pour la comparaison des frameworks et les recommandations, garder les neuf critères transférés. Examiner la reprise avant et après effet, la différence entre budget et véritable terminaison, la portée de l'approbation par chemin, le confinement par backend, la provenance et la rétention, la fidélité de la compaction, les formats et leurs événements terminaux, les fenêtres de retry et leurs coûts, puis la délégation et l'annulation des enfants. Une réponse exige à chaque fois un contrat observable, le point de contrôle effectif et un oracle qui discrimine la propriété. Les évaluations de LangChain, LangGraph et Deep Agents restent bornées aux versions de [l'étude des frameworks][ax-ar-frameworks].

[ax-engine]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine.go#L1231-L1547
[ax-engine-time]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_timeout.go
[ax-engine-budget]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/engine_budget.go
[ax-budget]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/budget.go
[ax-wrapup]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/wrapup.go
[ax-digest]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/compaction.go
[ax-archive-package]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archive_package.go
[ax-archive]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/task_archives.go#L362-L438
[ax-snapshot]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_archives.go#L589-L694
[ax-restore-db]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/db/task_archives_restore.go#L143-L308
[ax-ar-components]: https://github.com/JN13012/argos/blob/e0b1b54a2a7181180320c496a9ea9fea838ef38e/docs/research/references/artex/COMPONENTS.md#L2211-L2236
[ax-delete]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/server/manager.go#L1708-L1955
[ax-ar-frameworks]: https://github.com/JN13012/argos/blob/e0b1b54a2a7181180320c496a9ea9fea838ef38e/docs/research/frameworks/LANGCHAIN_LANGGRAPH_DEEP_AGENTS.md
[ax-digest-call]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/agent/compaction.go#L541-L585
