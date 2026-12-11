# Norma SDK — Référence native de F v0.4.12

Cette référence décrit BaaRai/Norma au commit `6f8b270a424f028cd4657b6a91dd92277b13163b`, arbre `7e6a10a1f7ba52c1fcc8952601fdde0c7674e9a1`. Les garanties sont bornées aux chemins statiquement établis et aux oracles explicitement lus. **L5 reste NE.** Voir [l'intégration ARTEX](NORMA_SDK_INTEGRATION.md) pour les choix de l'hôte et [les différences C/F/O/P](NORMA_SDK_DIFF.md) pour les autres révisions.

## Architecture et autorités

| Ensemble | Rôle et interface |
|---|---|
| `agentcore` | `Options`, `NewSession`, `Prompt`, `Resume`, `Reset`, `Close` et helper `Run`. La session assemble les composants et porte l'historique en mémoire. |
| `harness` | `Query` et `QueryInput` portent la boucle et le dispatch. `QueryDeps` peut introduire des points d'injection. L'itérateur produit des `Event` et un `Terminal` suivant les transitions décrites ci-dessous. |
| `llm` | Modèle des messages, événements et usage, interface `Provider`, adaptateurs par protocole avec transport et relances. |
| `tool`, `permission`, `hook` | Registre ordonné, schémas et appels `CoreTool`, évaluation locale des décisions et callbacks de cycle de vie. Le dispatch et un appel direct n'ont pas la même chaîne de contrôles. |
| `plan`, `memory`, `skill` | État de plan et approbation, mémoire documentaire, registre des skills et injection conditionnelle. |
| `subagent`, `coordinator` | Conversation enfant et coordination générique, avec ressources de l'hôte explicitement transmises. |
| `mcp` | Client et adaptation de schémas/outils, notamment sur stdio. Le transport et l'autorité de l'outil sont distincts. |
| `compaction`, `noa`, `noaadapter` | Compaction intégrée par résumé, moteur NOA et adaptation de NOA à la boucle. Un compactor est sélectionné à la construction. |
| `transcript` | Journal JSONL et writer. L'historique, les archives et les états métier restent des objets distincts. |

Il y a 16 familles de packages SDK. Le README les regroupe différemment et omet comme entrées autonomes `transcript`, `noa` et `noaadapter`. La CLI et les cinq compositions d'exemple n'appartiennent pas au compte des packages du SDK. [README et exemples annoncés][sdk-readme] · [Options et NewSession][sdk-session-options]

## Session, boucle et terminaison

### Construction, reprise et fermeture

| Entrée | Comportement établi |
|---|---|
| `NewSession` | Rend `*Session`. Une liste `Tools` nil installe les neuf outils de base. Une liste explicite vide omet cette base et laisse les ajouts conditionnels. Rajoute selon configuration Plan, mémoire, skills, Web, Ask, Todo et wrappers différés, et construit le registre. Dans les branches examinées de construction de recherche et du manager, une erreur laisse le composant absent sans avertissement émis par ce constructeur sur cette branche. |
| Mode de permission | Si `Options.PermissionMode == ""`, `NewSession` enregistre `permission.ModeDefault`. Le dispatch applique ensuite ses propres contrôles. Cette normalisation appartient au constructeur de Session. |
| Compactor et différés | Une instance `Compactor` fournie prime sur `Compaction` avec avertissement en cas de double choix. Le constructeur réutilise ou crée l'`UnlockSet` pour les outils différés. Il ne valide pas toutes les autorités du futur appel. |
| Identité et état | L'identité de session est fournie ou générée. Le journal est créé conditionnellement à un store. `Messages()` expose la tranche interne, sans copie profonde. Les champs de Session n'ont pas de verrou global qui coordonne Prompt/Resume/Reset/Close. |
| `Reset` | Vide messages et usage. Identité, writer, compacteur, tâches, état de plan, TodoStore et déverrouillages sont conservés. |
| `Resume(id)` | Exige le store, charge le journal, applique le nettoyage F, adopte messages et usage, et remplace le writer. Un fichier absent peut donner une reprise vide. Un échec de lecture est remonté avant adoption. Le manager et son répertoire ne changent pas d'identité avec le journal. |
| `Close` et `Run` | `Close` appelle le cleanup du manager présent, remet son pointeur à nil et rend nil. Il ne marque pas la Session inutilisable. Un itérateur déjà créé peut garder un recorder et une référence au manager. Provider, outils hôte, client MCP et spill appartiennent à leurs propres propriétaires. `Run` ferme la session via defer et restitue texte/erreur, sans collecter `Writer.Err`. |

[NewSession, Close et Reset][sdk-session-core] · [Resume][sdk-resume-core] · [Prompt et Run][sdk-prompt]

### Préparation et projection

`Prompt` compose une copie de la tranche système avec les instructions supplémentaires et, sur choix explicite, l'index mémoire. Le défaut d'injection est de trois entrées si le maximum n'est pas positif. Il draine les notifications disponibles en messages user, déclenche les hooks de prompt et ajoute le message courant au dialogue et au writer. Ces effets précèdent la consommation de l'itérateur. `SessionStart` dépend d'un historique vide et peut être invoqué après Reset ou reprise vide. `DynamicBoundary` est propagée, sans recalcul global pour chaque ajout système.

`Query` lance la boucle à la consommation de l'itérateur. Elle copie superficiellement la tranche de messages et complète les callbacks Stream/Complete manquants à partir du provider. Le flux est la voie par défaut. Le callback synchrone reçoit la réponse complète avant la publication des blocs, alors que le chemin streaming assemble événements et usage pendant la réception. Les compteurs d'usage commencent à zéro pour chaque Query. Au terminal, la Session adopte messages et usage avant d'appeler le consommateur. Cet usage peut remplacer le total agrégé par Resume, et reflète la boucle qui vient de se terminer. En l'absence de terminal reçu, l'état de la boucle n'est pas adopté par la Session. Le journal et les effets des handlers peuvent avoir progressé.

Les schémas initiaux masquent les outils différés. Avant chaque requête modèle, `Pre` peut réduire le working set. Le hook `ContextView` reçoit le tableau courant et en rend une vue utilisée pour la requête, sans réaffectation automatique des messages de la boucle. À défaut, `MessagesForAPI` fait la projection. Une vue peut néanmoins modifier un état d'adaptation. Le rappel daté est préfixé à la projection de requête. Le rappel Todo ajoute un message dans la boucle et le journal lorsque le magasin est disponible et que sa cadence est atteinte.

Le recorder inscrit l'assistant avec son delta d'usage, puis la boucle rend éventuellement `KindUsage`. Le nombre fourni à la prochaine `Pre` compte entrée et sortie du delta. Les résultats, extras et notifications sont des messages distincts. `recordNewBoundary` réenregistre le working set avec usage nul seulement si le **nombre** de boundaries augmente, depuis le dernier marqueur. Une substitution à cardinalité constante ou une micro-compaction sans marqueur peuvent ne pas être réenregistrées. [Query et état de boucle][sdk-query] · [Pre et continuité de la boucle][sdk-loop] · [Prompt][sdk-prompt]

### Événements, ordonnancement et drainage

L'interface distingue text, thinking, tool use, tool result, progress, usage et result. `Terminal` transporte cause, erreur, texte, usage, tours et messages. La déclaration d'une valeur comme `ReasonBlockingLimit`, `ReasonImageError` ou `ReasonHookStopped` ne prouve pas sa publication dans les chemins de F étudiés. Les raisons de continuation et les valeurs terminales sont distinctes.

| Transition | Ordre et portée |
|---|---|
| Fin du bloc d'appel | Une frontière hors des deltas d'arguments/signature finalise l'appel. La boucle le présente au consommateur puis l'inscrit si accepté. Le mode synchrone rejoue des blocs déjà assemblés. Le drapeau safe est évalué sur l'entrée initiale. |
| Admission d'un outil | `stExecuting` couvre aussi les goroutines qui attendent le sémaphore. Valeur positive de `MaxConcurrency`, sinon 10. L'acquisition ne teste pas l'annulation. Un exclusif en attente crée une barrière locale tant qu'un outil désigné est en cours. Les autres boucles et leurs effets ne sont pas inclus. |
| Progression et signal | Le callback empile le texte sous mutex. Les drains le retirent selon les places atteintes, y compris pour un outil déjà livré. Le signal de taille 1 est coalescé et ne contient pas la progression. Il peut réveiller `finish` mais n'interrompt pas une réception modèle bloquée. |
| Résultat normal | Le worker publie bloc, extras et état complété. Le drain marque livré avant d'appeler le consommateur hors verrou. Il peut sauter des outils sûrs encore en cours. Les événements peuvent sortir hors ordre. Après succès de la phase de fin, l'historique adopte les blocs en ordre d'enregistrement et les extras dans un second instantané. |
| Échéance ou annulation en fin | Le drain normal précède les résultats synthétiques. Les résultats réels complétés déjà prêts sont conservés, les autres deviennent des erreurs synthétiques. Un worker encore vivant peut ensuite réécrire données et statut. La sortie SSE, le résultat adopté, les extras et l'effet externe peuvent diverger. Aucun deuxième drain ni join général des workers n'établit la convergence. |
| Erreur de réception | Le bloc commencé peut être finalisé avant retour de l'erreur. `finish` est contourné. Des résultats ou effets déjà déclenchés peuvent subsister, sans ajout du tour assistant sur cette voie. L'usage du terminal peut inclure une réception partielle. |
| Arrêt de consommation | Un refus d'événement peut arriver après publication du message user ou assistant et avant les résultats. Les mutations d'état de lot du drain peuvent déjà avoir eu lieu. Le retour ne cancelle pas le contexte parent. |

La sortie synthétique d'interruption peut faire disparaître un état d'exécution de la file alors que l'effet de l'ancien worker est encore en cours. Les hooks et la décision d'autorité utilisent le parent. Le handler prend le contexte d'outil au moment du call, affecté par la branche de clôture. Les tests de concurrence safe/non-safe contrôlent des pics dans leur fixture. Le test de streaming place une barrière pour montrer un lancement pendant le flux, puis vérifie l'appariement d'IDs. Aucun de ces témoins n'observe à lui seul les effets tardifs entre les deux instantanés. [Event et Terminal][sdk-events] · [processQueue, drain, finish, résultats et extras][sdk-drain] · [Stream/Complete de la boucle][sdk-exec] · [Témoin de chevauchement][sdk-stream-test]

### Limites et settlement

| Paramètre | Traitement |
|---|---|
| Tours | Le compteur commence à 1 et avance sur les tours d'outil. Un plafond positif compare le prochain tour. Le garde d'itérations à 10 000 est distinct. |
| Sortie modèle | `MaxTokens` non positif donne 32 768. Une fin max_tokens sans appel peut relever le plafond à 64 000 et injecter jusqu'à trois continuations. La réponse tronquée a déjà rejoint le dialogue. |
| Incitation `TokenBudget` | Évalue les arrêts sans outil de l'agent principal et vise 90 % de l'objectif de sortie. Au moins trois continuations et deux deltas successifs <500 bornent la branche de rendement décroissant. Il s'agit d'une règle de continuation, avec d'autres chemins de sortie. |
| Contexte | Premier overflow reconnu peut déclencher `Reactive`. Une absence de récupération donne PromptTooLong et un deuxième overflow sans réussite intermédiaire peut suivre ModelError. Une réponse modèle réussie réinitialise cette tentative. |
| Durée et annulation | `MaxDuration` établit une deadline du contexte d'outil. Modèle et hooks utilisent le parent. Une réponse textuelle finale après échéance peut donc se terminer normalement. L'annulation parent à l'entrée relève d'AbortedStreaming et après traitements outils d'AbortedTools. |
| Settlement | Exige des options et un prompt effectif. Conserve la cause initiale, compte ses tours séparément (deux par défaut) et projette un catalogue filtré. La voie d'échéance outil en vol remet le contexte outil au parent vivant. La voie de délai à la frontière de tour ne le fait pas. Si tours et durée sont atteints ensemble à cette frontière, la cause par tours prime. |

L'arrêt naturel du settlement conserve sa cause de départ et saute les continuations ordinaires. En régime normal, `Stop` peut empêcher une continuation ou fournir des erreurs ajoutées comme message user. Les notices puis l'incitation de budget peuvent élargir le nombre de requêtes. Le masque `DisabledTools` filtre les schémas. La politique de dispatch doit établir les interdictions effectives sur les voies réellement utilisées. Le correctif P synchronise la référence du contexte, avec une portée séparée de la différence logique des deux délais. [Boucle, seuils et branches terminales][sdk-loop] · [beginSettlement et continuations][sdk-settlement] · [Test de délai et annulation parent][sdk-settle-test]

[sdk-readme]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/README.md
[sdk-session-options]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L85-L368
[sdk-session-core]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L268-L399
[sdk-resume-core]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L401-L450
[sdk-prompt]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L493-L612
[sdk-query]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L208-L313
[sdk-loop]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L378-L589
[sdk-events]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/event.go#L12-L73
[sdk-drain]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/streaming.go#L41-L244
[sdk-exec]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L791-L929
[sdk-stream-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/streaming_test.go#L24-L107
[sdk-settlement]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L595-L689
[sdk-settle-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/timeout_settle_test.go#L38-L105

<a id="autorites-outils"></a>
## Registre, dispatch, schémas et autorités

`CoreTool` expose identité, description, prompt, schéma, classification de lecture et de concurrence, décision locale et appel. `Build(Spec)` prend les callbacks de la spécification. Sans classification explicite, lecture seule et concurrence sont fausses. La décision locale par défaut demande une approbation. `Call` délègue à `Run`. La validation, la politique, les hooks et le traitement de sortie relèvent du dispatch. `ToolContext` porte une position de travail, les identités de l'agent et de l'appel, des ressources hôte (manager, environnement, progression, sortie) et leurs paramètres. `Result` sépare blocs, indicateur `IsError` et `Extra`. Une erreur Go suit un autre canal. `Flatten` concatène le texte sans séparateur.

`Registry` fait une résolution exacte par nom. Ajouter un nom déjà connu remplace l'objet sans déplacer sa première position. La projection des schémas suit l'ordre d'insertion et peut enrichir la description avec le prompt. Le registre n'a pas d'opération de retrait générique ni de mutex d'usage. La base de neuf outils est Read, Write, Edit, MultiEdit, LS, Glob, Grep, Bash et Sleep. Les ajouts ou collisions de l'hôte déterminent le catalogue réel. [CoreTool et Build][tools-core] · [Registry][tools-registry]

### Chemin de décision

1. Le harness résout l'outil et valide les arguments avant d'appliquer les éventuelles réécritures. Un schéma nil est accepté. Le validateur générique couvre principalement JSON, objets, champs requis et types, avec récursion par propriété ou item. Il lit `required` dans sa forme Go `[]any`. Les champs inconnus sont permis. Enum, plages, cardinalités, patterns et règles composées ne sont pas un contrôle exhaustif. Un outil RawInput écarte cette étape générique, tout en restant soumis au traitement et à la politique du chemin.
2. Les callbacks de classification et de décision peuvent déjà avoir été évalués quand `permission.Evaluate` considère les refus. La règle nominale Disallowed et le Deny de l'outil ont priorité. Viennent Bypass et Plan (outils déclarés en lecture seule), Allowed par nom, certains outils d'édition en acceptEdits, lecture seule ou Allow de l'outil. Les raccourcis peuvent perdre métadonnées ou mise à jour d'entrée. `dontAsk` et auto refusent si aucun cas précédent ne s'applique. Les autres modes demandent une décision lorsque le callback existe. Une réponse vide ou un callback indisponible laisse un refus dans cette branche. Le suffixe parenthésé d'une règle ne constitue pas un contrôle d'arguments. `Suggestions` n'écrit pas une règle automatiquement.
3. Le hook PreToolUse peut refuser ou proposer d'autres arguments. La chaîne étudiée n'effectue pas une seconde validation générique après cette réécriture. La décision de concurrence porte sur une entrée antérieure à ces modifications. Le handler conserve la responsabilité de ses propres invariants.
4. Le résultat ou l'erreur est converti et traité avant les hooks postérieurs. Les retours précoces n'atteignent pas tous PostToolUseFailure. Le hook postérieur observe un rendu aplati, et `Extra` suit une voie d'adoption ultérieure en message user. Les hooks et les contrôles de politique du harness ne s'appliquent pas par simple appel à `CoreTool.Call`.

Le registre de hooks déclare PreToolUse, PostToolUse, PostToolUseFailure, UserPromptSubmit, SessionStart, SessionEnd, Stop et SubagentStart. Les callbacks d'une liste sont exécutés synchroniquement sur le même événement. L'agrégation retient le premier block, sinon la dernière entrée réécrite non vide. Le second callback ne reçoit pas les arguments réécrits du premier. UserPromptSubmit joint les contextes additionnels et Stop privilégie PreventContinuation, sinon collecte les erreurs bloquantes. Les résultats des hooks de début/fin/subagent ne servent pas à une décision agrégée. La déclaration SessionEnd n'établit pas son émission par `Close`. Le caller doit contrôler l'enregistrement concurrent, la sûreté et les effets des callbacks. [ValidateInput][tools-schema] · [Evaluate][tools-permission] · [Registry.run][tools-hooks] · [loop.execOne et capOutput][tools-dispatch]

### Visibilité, outils différés et restitution

Le masquage des schémas initiaux laisse les cibles différées dans le registre. `UnlockSet` protège sa liste par `RWMutex`, avec ajout monotone, recherche exacte et liste triée. Il ne dispose pas de révocation. Sans ensemble fourni, la Session en crée un contenant les noms configurés. Le rendu de guidance trie les noms sans muter la liste fournie et son insertion relève du caller. `SearchExtraTools` rapproche des noms existants et configurés et expose descriptions/schémas sans consulter ce gate. `ExecuteExtraTool` a sa propre voie de résolution, vérifie le gate s'il est fourni, valide le sous-schéma même pour une cible RawInput et appelle cette cible sans répéter les hooks et la décision du dispatch normal. Un lookup direct par le harness suit les contrôles du nom effectivement appelé. La projection de schéma, le gate du wrapper et la décision d'autorité restent indépendants. [Outils différés et ExecuteExtraTool][tools-deferred]

La limite de sortie positive vient de `ToolContext`, sinon elle vaut 30 000 octets. Capture peut écrire un spill complet puis rendre une tête et une notice indiquant chemin, taille et lignes. Sans répertoire ou après erreur d'écriture, la représentation utilise tête et queue. Les limites s'appliquent au rendu, avec notice et traitements par bloc. Elles ne bornent pas toutes les lectures/amassages en amont ni le total d'un lot. `CaptureOnce` prend en compte longueur et marqueur. Les permissions 0700/0600 de création des objets de spill ne couvrent pas les états préexistants, ACL, rétention ou intégrité.

L'option F `UntrustedOutputBoundary` ajoute une instruction système et un cadre par bloc texte avec nonce d'appel, après capture. Elle réserve 256 octets, plus une réserve liée au chemin de sortie, et conserve au moins la moitié du budget brut. Le texte de spill est écrit avant l'encadrement. `Result.Extra`, les blocs non texte, les notices de tâches et certaines sorties synthétiques gardent d'autres chemins. Le traitement ne prouve ni l'origine du contenu ni la protection après compaction. Les témoins vérifient le rendu, la densité de marqueurs, la notice et le comportement de la fixture. La confidentialité de l'accès au fichier reste un contrat de l'hôte. [Capture et spill][tools-capture] · [Encadrement F][tools-untrusted]

## Primitives locales et cycle de vie des ressources

| Primitive | Contrat du SDK et limite significative |
|---|---|
| Read | Lit le fichier entier avant pagination. Offset à partir de 1, 2 000 lignes par défaut, coupe interne de 2 000 octets par ligne et marge de rendu. Le contrôle de binaire est heuristique. La limite de la réponse n'est pas une borne mémoire ou E/S. |
| Write, Edit et MultiEdit | Écriture directe, création de parents pour Write. Edit remplace un texte exact et refuse l'absence, l'identité ou l'ambiguïté hors mode autorisant tous les remplacements. MultiEdit prépare en mémoire puis écrit une fois. Le témoin d'une erreur avant écriture ne démontre ni CAS ni atomicité disque. |
| LS et Glob | LS est non récursif, trie dossiers puis fichiers. Glob parcourt, filtre des répertoires techniques et trie par date décroissante. Les erreurs ignorées pendant le parcours bornent la valeur d'un résultat vide. |
| Grep | Valide une regexp et peut utiliser ripgrep ou le moteur Go avec filtres, contexte et pagination. La découverte peut être mise en cache par processus. La branche de résolution peut tenter une installation globale non épinglée. Le fallback peut lire les fichiers entiers. Le test textuel de correspondances peut passer avec les deux moteurs. La fixture de branche saute si rg est absent et il n'y a pas de preuve de la branche externe sur le seul résultat textuel. |
| Sleep | Accepte une durée bornée de 1 à 3 600 secondes. Un contexte annulé produit un résultat textuel d'interruption. |

Le résolveur natif joint les chemins relatifs à la position de travail et conserve les chemins absolus. La racine de confinement, les droits et la limitation d'effets appartiennent à la composition hôte. [Read, Write, Edit][tools-files] · [MultiEdit][tools-multi] · [Grep et recherche locale][tools-search] · [Résolution ripgrep][tools-rg]

### Processus et tâches

Bash a une voie synchrone et une voie gérée. Le SDK appelle le shell de plateforme et transmet l'environnement choisi. Par défaut, le délai de commande est 120 s et son plafond usuel 600 s. La voie synchrone accumule les flux en mémoire avant la capture. La voie gérée écrit stdout/stderr dans un fichier et peut changer le statut d'une attente foreground en tâche de fond après délai sous certaines conditions de commande. Cette attente ne borne alors plus la vie du processus. Une annulation explicite demande l'arrêt et attend `done` dans `RunForeground`. Une voie de délai sans passage au fond demande l'arrêt et oublie le résultat sans cette attente.

Le Manager est rattaché à un contexte racine distinct du tour. Il possède map, IDs, ordre des tâches et dossier de sortie. Lorsqu'il est créé, le constructeur ajoute TaskOutput, TaskStop, TaskList et Monitor. Monitor exige le Manager et rend immédiatement l'identité et le chemin de sortie d'une tâche de fond. Il ne transmet pas les mêmes réglages d'environnement que Bash et la notification du Manager est liée à la sortie de tâche. Le mode monitor d'une session PTY suit, lui, les motifs de sortie. `terminate` écrit un état terminal avant la demande OS. Le watcher appelle Wait, ferme sa sortie, date la fin et ferme `done`. Le contrôle de volume observe la taille périodiquement, toutes les deux secondes, avec un seuil de 50 Mio. La taille peut croître entre deux inspections. `TaskOutput` peut attendre et rendre une queue, sans transformer automatiquement tout statut d'échec en `IsError`. `DrainNotifications` consomme la file en mémoire et le harness peut convertir une notice en message utilisateur, dans un autre canal que le résultat normal. [Monitor][tools-monitor]

`Cleanup` prend les instantanés des tâches, demande leur arrêt, ferme les PTY, tente la suppression du dossier et annule le contexte racine. Il ne joint pas toutes les goroutines de watcher. Le sweep à la création du Manager examine des dossiers anciens à partir de leur mtime et d'un TTL de 24 h. Le test de cleanup vérifie la disparition du chemin et un statut non-running sans attendre `done`. Les chemins de groupe et d'arrêt individuel diffèrent selon la plateforme et des erreurs sont ignorées. L'état terminal, la fin de Wait, la notification, les pointeurs de fichiers et la destruction physique nécessitent des témoins distincts. [Bash et chemins géré/synchrone][tools-bash] · [Manager.watch et terminate][tools-manager-watch] · [RunForeground][tools-manager-run] · [Cleanup][tools-manager-close] · [TestCleanupRemovesDir][tools-manager-test]

### PTY et rétention

Le Manager tient une map de sessions PTY indépendante de ses tâches. L'activation globale et un manager présent conditionnent ces outils. Les modes immédiat, interactif, dispatch et monitor règlent l'attente ou les notifications. Un silence, un motif ou un timeout peut terminer l'attente pendant que le processus reste vivant. Quand le waiter dispatch rend la main, la notification porte `TaskCompleted` même si le processus reste vivant. Monitor déduplique les correspondances par motif et peut se terminer avec la fermeture du contexte racine sans notice terminale. Le texte de notification peut entrer dans le contexte user hors du cadre des résultats d'outil.

`ShellRead` offre un flux par curseur absolu en octets ou un écran émulé. Le ring de 256 Kio peut avoir perdu le préfixe. La vue incrémentale indique ce saut et avance en fonction des octets livrés. Par défaut, la lecture du flux rend au plus 200 lignes et 8 192 octets. Zéro choisit le défaut, une valeur négative désactive la limite correspondante. Une valeur positive est utilisée telle quelle par ce handler, y compris au-delà du défaut. La quantité réellement disponible reste bornée par les octets retenus et par l'autre limite éventuelle. Drain ignore ces limites tout en restant soumis aux octets retenus. L'émulateur créé à la demande ne rejoue que le ring encore disponible. Send écrit avant son attente facultative et le motif d'attente invalide conserve le motif de session, alors que l'ouverture refuse son motif invalide. Dans `ShellSend` avant l'écriture et dans le calcul de la queue du waiter dispatch, la lecture directe de `s.total` se fait hors du verrou d'append. Le waiter monitor lit aussi ce compteur hors verrou après réception de `s.done`, qui est fermé à la fin de la boucle de lecture. `readSince` verrouille ensuite son propre accès. Cette distinction de synchronisation reste un constat statique avec ses réserves L3/L4.

Le reap est déclenché sur Open/List. Sous le verrou de la map puis celui du PTY, il sélectionne les entrées suivantes.

| État de l'entrée | Prédicat de retrait |
|---|---|
| `state == "exited"` | `exitedAt` non nul et âge de sortie **strictement supérieur à 5 minutes**. |
| `state != "exited"` | Âge de `lastOut` **strictement supérieur à 30 minutes**. `lastOut` est initialisé à l'ouverture, puis actualisé à chaque append. |

Le reap retire l'entrée de la map, puis demande la fermeture hors du verrou de la map. La classification de List en lecture seule coexiste avec ce nettoyage. Ces durées gouvernent la rétention lors d'un balayage. Le silence, le motif et les timeouts des waiters gouvernent uniquement leurs propres attentes. La manifestation d'une course requiert un oracle dynamique distinct. La voie PTY Windows renvoie une indisponibilité explicite. [ShellTools][tools-pty] · [Session PTY, rétention et waiters][tools-pty-state]

### Outils réseau génériques

WebFetch sépare le client principal, son éventuel repli et les callbacks hôtes. Le transport retenu détermine l'effet des contrôles de redirection et de connexion. Les clients partagent l'échéance de demande mais le repli reconstruit sa configuration de transport au lieu de reprendre toutes les options du client principal. Certaines erreurs de lecture ou d'adoption du certificat ne passent pas par un retour d'erreur du constructeur. La voie traite HTTP(S), demande localement l'approbation et emploie une requête avec délai de 30 secondes. La lecture borne le corps à deux Mio et le rendu est tronqué autour de 50 000 avant le traitement de capture du harness. La projection HTML ou texte ne lance pas JavaScript. L'option extract ajoute des métadonnées et peut inclure des valeurs de champs HTML masqués qui ne figurent pas dans le texte ordinaire. Le périmètre de confidentialité de cette représentation doit être vérifié séparément. Un statut non-2xx peut être restitué comme texte sans bit erreur, et l'erreur de lecture bornée peut laisser un préfixe sans diagnostic. L'URL rendue peut être celle qui a été demandée. Ni elle ni le texte rendu n'attestent les octets livrés. Les tests emploient des serveurs et un proxy locaux, avec assertions de passage par les callbacks et de comptage. Leurs conditions ne qualifient pas l'ensemble des sorties réseau d'un hôte.

WebSearch impose une requête non vide, choisit un backend et restitue une structure JSON textuelle. Le défaut de limite est cinq et le maximum vingt. Le délai normal de 30 s est distinct des 120 s du backend DeepSeek. Le probe appelle directement le backend avec son défaut propre, sans l'horloge ni la normalisation complètes du wrapper. Une erreur de factory peut faire omettre l'outil sans faire échouer la session. DDGS traite une représentation HTML. Brave, Tavily et Keenable traitent des représentations fournisseur distinctes. DeepSeek passe par une invocation avec recherche côté fournisseur, distincte du provider de la boucle, et peut restituer un sous-ensemble issu du flux avec limites de déduplication et de texte. Les coûts, la confidentialité et la disponibilité de ces services exigent des preuves propres. [WebFetch, options et runner][tools-fetch] · [WebSearch, probe et runner][tools-websearch]

<a id="mcp"></a>
## MCP natif

`InProcessServer` adapte un handler Go et ses outils sans démarrer de processus. `NewStdioClient` construit ses pipes, lance un processus par `exec.Command`, démarre le lecteur et attend `initialize`. Il demande la version 2024-11-05, des capacités vides et une identification `norma 0.2`, puis envoie la notification initialized sans ID si la réponse RPC n'a pas d'erreur. Il ne valide pas toute la négociation. Lors d'un échec de handshake, il appelle Close et rend l'erreur initiale. Les erreurs antérieures à la construction du client suivent des retours directs, sans nettoyage explicite de toute étape précédente par Norma.

| Étape | Propriété de la connexion |
|---|---|
| Émission | ID entier croissant et canal tamponné de taille 1 inscrit dans `pending` avant marshal et écriture. Un mutex commun tient l'écriture et la corrélation. Le contexte d'attente et la fermeture ne sont consultés qu'après l'écriture. Une erreur précoce d'émission peut donc laisser une entrée. |
| Réception | JSON-RPC par lignes, scanner borné à 8 Mio. Ligne invalide, vide ou ID nul ignorés. Sur réponse identifiée, le lecteur ôte l'entrée et envoie dans son canal hors verrou. Une réponse en double après retrait est ignorée. |
| Annulation et EOF | Une annulation locale peut laisser `pending` renseigné. Une réponse tardive supprime l'entrée et rentre dans le tampon même sans consommateur. Aucun message d'annulation distant n'est établi. Un EOF ou une erreur du scanner ferme le signal de connexion sans rendre la cause et sans purger la map. Une nouvelle invocation peut encore tenter l'écriture. |
| Fermeture | Le closer stdio ferme stdin, demande Kill au processus direct puis Wait, en ignorant leurs erreurs. La fermeture du signal dépend du lecteur. Un client sans closer ne ferme pas la ressource externe. |

`Tools` demande une liste et transforme chaque définition, avec schéma objet de repli. La pagination n'est pas établie sur cette voie. Les wrappers normalisent le nom sous la forme `mcp__<server>__<tool>` et demandent une approbation propre. Le résultat agrège les textes et transporte le bit `isError`. Une erreur RPC devient un résultat d'outil en erreur. Le contexte de l'appel borne l'attente observée, avec des limites pendant l'écriture, et ne constitue pas un contrôle du processus distant. Les fixtures in-process et sur pipes observent une liste et une réponse textuelle, avec un closer absent sur le témoin pipes. Elles ne qualifient pas les fermetures simultanées, l'annulation distante ni l'isolement. [Connexion, initialize, Tools et call][tools-mcp] · [Stdio et closer][tools-mcp-stdio] · [Témoins in-process et pipes][tools-mcp-test]

[tools-core]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/tool.go
[tools-registry]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/registry.go#L5-L55
[tools-schema]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/schema.go#L13-L83
[tools-permission]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/permission/permission.go#L86-L136
[tools-hooks]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/hook/hook.go#L76-L129
[tools-dispatch]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/tools.go#L28-L151
[tools-deferred]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/deferred.go
[tools-capture]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/helpers.go#L48-L122
[tools-untrusted]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/untrusted.go
[tools-files]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/files.go#L14-L250
[tools-multi]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/multiedit.go#L43-L87
[tools-search]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/search.go#L139-L339
[tools-rg]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/ripgrep.go#L37-L89
[tools-bash]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/bash.go#L74-L190
[tools-manager-watch]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/task.go#L364-L426
[tools-manager-run]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/task.go#L480-L505
[tools-manager-close]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/task.go#L611-L639
[tools-manager-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/task_test.go#L245-L264
[tools-monitor]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/monitor.go#L13-L59
[tools-pty]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/shell_tools.go
[tools-pty-state]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/shell_session.go
[tools-fetch]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/webfetch.go#L208-L284
[tools-websearch]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/websearch.go#L76-L224
[tools-mcp]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/mcp/mcp.go#L80-L257
[tools-mcp-stdio]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/mcp/stdio.go#L10-L71
[tools-mcp-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/mcp/mcp_test.go#L12-L86

<a id="memoire-skills-plan"></a>
## Mémoire documentaire, skills, Plan et Todo

### Mémoire documentaire

L'hôte choisit le répertoire du `Store`. Les notes Markdown portent quelques champs de frontmatter traités par lignes, avec repli de nom sur le fichier. `Scan` ignore `MEMORY.md` et les erreurs unitaires, puis trie par mtime décroissant. `Read` résout un slug. Le parseur n'effectue pas un aller-retour sur toute la grammaire YAML. Le slug minuscule remplace les suites hors alphanumérique ASCII par un tiret puis retire les tirets périphériques. Deux noms peuvent désigner le même fichier, et un nom non vide peut produire un slug vide.

| Action | Effet partiel et lecture |
|---|---|
| `Save` | Crée le répertoire, écrit la note, rescane et écrit l'index. La création du dossier peut précéder le rejet d'un nom vide. Une erreur de note arrête avant reconstruction d'index, sans garantir que la note précédente n'a pas déjà été tronquée. |
| Note sauvée, index en échec | Erreur retournée avec note modifiée. `Index` peut encore rendre le fichier d'index précédent s'il se lit. En cas d'absence ou d'erreur de lecture, il reconstruit un rendu à la volée sans réécrire le disque. |
| Lecture pendant indexation | `buildIndex` peut masquer une erreur de scan. L'index écrit peut être incomplet alors que `Save` réussit. Les liens reposent sur le nom parsé, donc un renommage manuel peut produire un lien qui ne résout pas la note. Les écritures et lectures n'ont ni verrou de store, ni version, ni transaction commune. |

`Relevant` tokenise en ASCII minuscule, ignore certains mots usuels anglais et utilise des termes d'au moins deux caractères. Il attribue les poids 3/2/1 aux correspondances dans nom ou type, description et corps, avec la date pour départager. Une erreur de scan est masquée sur cette voie. L'index dans le système, l'AutoInject de notes dans l'entrée user et la restitution par `RecallMemory` sont trois voies. Recall fixe sa limite à cinq et le rendu d'injection peut signaler une mtime de plus de 48 heures. `RecordMemory` exige un nom et un corps non blancs et rend une erreur outil si `Save` échoue. Les témoins valident des lectures et un ordre sur des fichiers temporaires, sans couvrir les collisions ni l'intervalle entre les deux écritures. L'injection d'une note ne crée aucune autorisation. [Scan, Save, Index et parseur][ctx-memory] · [Relevant et rendus][ctx-relevant] · [RecordTool et RecallTool][ctx-memory-tools] · [Oracles mémoire][ctx-memory-test]

### Skills et provenance des instructions

`Registry` conserve le nom et l'ordre de première insertion, avec remplacement à nom égal. `LoadDir` charge les fichiers Markdown directs et les `SKILL.md` d'un niveau de sous-dossier. Une racine indisponible rend une erreur, une entrée individuelle illisible est omise. Les métadonnées YAML comprennent identité, description, licence, compatibilité, alias de contexte et références MCP. Le nom peut être déduit du fichier ou du dossier. Les métadonnées de compatibilité et de transport n'exécutent pas leur propre contrôle. Le listing tronque certaines descriptions à 500 et peut adopter un affichage noms seuls autour de 8 000. Le prompt du CoreTool est capturé à sa création, alors que le lookup consulte le registre effectif après d'éventuelles mutations.

L'outil Skill résout le nom, remplace `${SKILL_DIR}` si un dossier est disponible et incorpore le contexte éventuel. Le résultat principal accuse l'invocation. Le corps est rendu via `SkillInvocationMessage` en texte user distinct dans `Result.Extra`. Le callback `OnInvoke` peut agir avant l'adoption de ce texte par le consommateur. L'indication read-only porte sur le dispatch et n'interdit pas les effets du callback. La réinjection d'une invocation historique après compaction ne rappelle pas le callback et ne rétablit pas l'état d'autorisation associé. [Registry.Tool et LoadDir][ctx-skill]

Les helpers de message de skill et de rappel Todo produisent des textes user reconnaissables par leur forme. `SkillInvocationName` repose sur un bloc texte unique et sur la reconnaissance textuelle du nom. `IsTodoReminder` vérifie le préfixe et une phrase sentinelle. Ces reconnaissances ne valident ni la fraîcheur ni la provenance. `TruncateSkillMessage` coupe le texte en octets, puis ajoute une note et le footer. Le résultat peut excéder la limite de la coupe et la tête coupée ne garantit pas une enveloppe complète. Cette représentation ne définit pas un document de permission. [Messages de skill][ctx-skill-messages] · [Messages de rappel Todo][ctx-todo-messages]

### Planification et interactions

`plan.Controller` garde mode actuel, mode antérieur et cible post-approbation. Il commence par défaut en mode `default`, avec `acceptEdits` pour cible. Enter mémorise le mode et commute en plan. Exit vérifie l'état, transmet le texte au callback hors du verrou et écrit le mode cible si approuvé. Un refus rend une erreur avec feedback et maintient plan. Un appel hors plan donne un résultat informatif. L'absence de callback autorise cette sortie locale. La cible peut différer du mode antérieur. Les deux outils sont déclarés read-only malgré mutation du contrôleur. `PermissionModeFunc` peut relire le mode dynamique, avec une portée distincte de la révocation d'effets déjà admis.

`TodoStore` est une liste mémoire sous mutex. TodoWrite la remplace en entier, avec vérification limitée des transitions et du nombre d'éléments actifs. La vue de cadence provient de `MessagesForAPI`, après la dernière frontière classique même si une autre `ContextView` est utilisée ensuite. Le compteur se réinitialise sur présence d'un appel, sans tester le succès de son résultat. Via Session, les deux seuils prennent les valeurs par défaut de 10. Resume n'interprète pas les messages pour reconstruire le TodoStore. AskUserQuestion appelle en séquence un callback hôte pour les questions reçues, avec repli en erreur s'il manque ou si l'entrée n'a pas de question. La restitution textuelle n'authentifie pas une approbation durable et le wrapper ne vérifie pas entièrement l'appartenance de la réponse aux options. [Controller et outils][ctx-plan] · [TodoStore][ctx-todo] · [Cadence de rappel][ctx-todo-loop] · [AskUserQuestion][ctx-ask]

<a id="compaction-integree"></a>
## Compaction intégrée

Le compactor intégré s'installe sur le même point d'extension que NOA. Les valeurs zéro à la création donnent une fenêtre de 200 000, une réserve de sortie de 8 000 et huit messages récents. Une fenêtre non positive après résolution désactive `Pre`. Un summarizer absent désactive les voies de résumé et Reactive, avec micro-compaction encore possible. Le breaker d'erreurs appartient à l'instance de compactor, que Reset de session conserve.

| Décision | Calcul et précédence |
|---|---|
| Dimensionnement | Réserve R égale au minimum de la sortie et 20 000. Fenêtre effective E = fenêtre − R. Buffer auto de 13 000 si E <400k, 30 000 si E <800k, sinon 50 000. Micro à 60 % de E. Auto à E moins buffer. Prévision lorsque tokens + R +15 000 > E. |
| Estimation | `Pre` prend le hint positif du tour précédent sans contrôler sa fraîcheur, sinon calcule une estimation sur `MessagesForAPI` multipliée par 4/3. Le système, les schémas et certains champs hors texte sont absents de cette estimation. Le hint du harness contient entrée et sortie. |
| Précédence | Au seuil micro ou en dessous, `Pre` revient immédiatement. Au-dessus, il tente micro et réestime si elle modifie la vue. L'auto passe ensuite si seuil auto ou prévision. Une petite fenêtre peut avoir un seuil auto déjà dépassé mais rester dans le retour anticipé de micro. |

La micro-compaction regarde les appels de certains noms (Read, Bash, Grep, Glob, WebFetch, WebSearch, Edit, Write) sur le tableau complet, conserve les cinq derniers appels éligibles et remplace les résultats anciens par un marqueur. `WebSearch` ne correspond pas au nom natif `web_search`. L'état de travail suivant adopte la réduction sans archive supplémentaire. L'historique déjà écrit peut conserver le brut. Les collisions d'ID peuvent affecter l'appariement.

L'auto-compaction sélectionne le head après la dernière frontière et avant les KeepRecent derniers messages hors marqueurs. Le tail ne suit pas nécessairement les tours complets. Un head vide ou un summarizer absent rend la vue précédente. Trois échecs consécutifs du résumeur ouvrent le breaker pour la durée de l'instance. Sur succès, le compactor ajoute une frontière et sa métadonnée, un message utilisateur de reprise, puis les skills et le tail. Le test de succès ne requiert pas un résumé plus court ou non vide. La projection API utilise la frontière la plus récente tandis que l'état garde le head, sous réserve d'une micro-compaction préalable. Le rappel de skills sélectionne la dernière invocation de chaque nom dans l'historique, retire celles déjà dans le tail, limite approximativement à 5 000 par skill et 25 000 au total, puis réordonne chronologiquement. Les textes viennent des occurrences historiques, indépendamment du registre courant.

`ProviderSummarizer` demande un résumé après appariement global d'IDs, sans schémas et avec thinking désactivé. Il borne le plafond demandé à 20 000 ou au plafond positif inférieur. En flux il accumule le texte. La voie Complete utilise le message rendu. L'usage et le stop du résumé ne remontent pas via le contrat Summarizer. Le wrapper tente jusqu'à deux appels de résumé pour une erreur non classée overflow. Sur overflow, il peut retirer des groupes anciens de messages et refaire jusqu'à trois reprises externes. Le découpage conserve au moins un groupe et peut ajouter un préambule user. Il ne refait pas nécessairement un appariement à chaque coupe. Les titres, blocs analysis, summary et blancs sont normalisés pour la restitution, sans validation de la fidélité sémantique.

Le classificateur d'overflow reconnaît des fragments de message d'erreur. `Reactive` force le résumé et rend un booléen de réduction estimée. Un nouveau marqueur peut exister dans `out` malgré un résultat faux. Le harness ne l'adopte que si vrai, à la différence de `Pre`. L'écriture du marker et du working set et la sauvegarde des effets restent distinctes. Les témoins de seuils, breaker, rejeu skills et reprise ne mesurent pas la pression réelle du fournisseur. [Compactor, Pre, micro et auto][ctx-compact] · [ProviderSummarizer et coupes][ctx-summary] · [Adoption dans Query][ctx-loop]

## CLI, exemples et distribution

Le CLI construit une Session, possède un mode REPL avec commandes de reset et sortie, et un mode one-shot. Anthropic est présenté par défaut, le modèle est requis et les callbacks d'approbation utilisent l'entrée terminal. La configuration du fournisseur relève de la factory, dont la surface de formats est plus large que le court libellé de la CLI. Les callbacks stdin synchrones n'inspectent pas tous le contexte et peuvent partager l'entrée avec le scanner. `runTurn` affiche certains événements. Pour `KindResult`, il ne convertit pas `Terminal.Err` en statut de sortie et reste distinct de la seconde valeur de l'itérateur. Le chemin de CLI ne ferme pas la Session sur ses sorties de la même façon que `agentcore.Run`. [CLI main et runTurn][ctx-cli]

Les exemples couvrent la composition conversationnelle avec outils de base et compaction, un registre et un provider personnalisés, la coordination générique, le plan avec mémoire Markdown et la revue statique encadrée. Ce sont des points d'entrée et des dépendances de démonstration. Leurs options de persistance, permissions, cycle de fermeture et frontières de ressources dépendent de la composition. Les prompts d'exemple n'ont pas valeur de contrôle de sécurité.

Le module déclare `github.com/Autumn-27/norma` et Go 1.26.3. Le README annonce Go 1.23+. Les quatre dépendances directes déclarées concernent le PTY, l'émulation de terminal, `x/net` et YAML. `go.sum` porte des sommes déclarées, dont le couple associé à `gopkg.in/check.v1`. Le statut transitif exact demanderait le graphe résolu. F porte la licence racine Apache-2.0. Les mentions d'adaptation d'acp-kernel dans NOA ne suffisent pas à établir la révision source ou une parité de contenu. La disponibilité des distributions, leur graphe de dépendances, les modes installés et les sorties des CLI restent à qualifier. [Module][ctx-mod] · [Sommes déclarées][ctx-sum] · [Licence racine][ctx-license]

[ctx-memory]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/memory.go#L48-L191
[ctx-relevant]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/relevant.go#L31-L129
[ctx-memory-tools]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/tools.go#L19-L91
[ctx-memory-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/memory/memory_test.go#L13-L64
[ctx-skill]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/skill/skill.go#L57-L289
[ctx-plan]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/plan/plan.go#L23-L144
[ctx-todo]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/todo.go#L28-L94
[ctx-todo-loop]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L697-L789
[ctx-ask]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/ask.go#L41-L107
[ctx-compact]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/compaction/compaction.go
[ctx-summary]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/compaction/summarizer.go#L30-L199
[ctx-loop]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L416-L453
[ctx-cli]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/cmd/agentcore/main.go#L29-L140
[ctx-mod]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/go.mod#L1-L11
[ctx-sum]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/go.sum
[ctx-license]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/LICENSE
[ctx-skill-messages]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/skillmsg.go#L25-L87
[ctx-todo-messages]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/todomsg.go#L18-L36

<a id="delegation"></a>
## Délégation native et frontières des ressources

Le package `subagent` construit une conversation enfant pour une définition nommée. Deux entrées rejoignent le même exécuteur. `NewTool` fixe par défaut la profondeur à 3 pour une valeur non positive et refuse l'entrée si la profondeur courante atteint le plafond. Il prend le répertoire du `ToolContext`. `Run` vérifie le nom, prend le répertoire passé par l'appelant et entre dans l'exécuteur commun sans la garde de cette entrée outil. Le contexte enfant dérive du contexte reçu avec un compteur de profondeur incrémenté. Le callback optionnel `FireSubagentStart` précède la boucle et peut être invoqué alors que le contexte est déjà annulé. Une politique de profondeur ou d'admission globale requiert donc des contrôles propres à l'appelant. [NewTool, Run et run][del-subagent]

| Ressource | Propriété, partage et durée |
|---|---|
| Conversation et boucle | L'enfant démarre sur un seul message utilisateur construit à partir du prompt. Historique, compteurs du harness et sémaphore de cette boucle sont propres à l'enfant. Le système et le plafond de tours viennent de la définition. L'historique et la configuration active de session parent ne sont pas importés implicitement. |
| Registre | Un registre parent nil donne un registre vide. Une liste de noms vide réutilise le même pointeur de registre. Une sélection non vide crée un registre dans l'ordre des objets parents connus. Les objets `CoreTool` retenus restent les mêmes, avec leurs dépendances et états capturés. |
| Fournisseur et autorité | Provider, hook runner et callback d'approbation viennent de la configuration de délégation et peuvent être communs avec le parent. Le harness reçoit directement `Definition.PermissionMode`, même vide. Cette construction ne consulte pas le mode du parent et passe directement par `harness.Query`, sans la normalisation de `NewSession`. Le runtime de l'enfant ne reprend pas les listes `Allowed/Disallowed` ni les outils différés par cette construction. Le répertoire est un point de résolution transmis à la boucle. Il ne constitue pas un confinement. |
| Sorties F | La configuration transmet `ToolOutputDir`, `MaxToolOutputChars` et `UntrustedOutputBoundary`. L'hôte doit garantir le périmètre et la vie des ressources partagées. Le passage d'une option F à l'enfant n'établit pas l'indépendance du stockage. |
| Journal facultatif | Si un store est donné, la branche possède un agent ID distinct sous l'identité de session du contexte parent ou, si celle-ci est vide, sous une identité neuve. Le writer enregistre le message d'amorçage et les records de la boucle enfant. Ces écritures et métriques ont une portée séparée du transcript principal. |
| État de fin | La boucle rend le texte et l'erreur du dernier événement terminal rencontré. Une erreur portée par la seconde valeur de l'itérateur rend immédiatement une erreur. La voie outil mappe l'erreur en résultat d'outil. L'assemblage ne construit pas une `agentcore.Session` avec son cycle `Close`. Le compactor, les gestionnaires `Tasks` et `Todos`, les budgets de temps/tokens et le settlement ne sont pas copiés depuis la session parent par cette voie. |

[Config de sous-agent, run et filterTools][del-subagent] · [Statuts de profondeur et d'annulation dans le harness][del-cancel]

### Coordinateur

`coordinator.Config` assemble une définition worker. Une liste système vide sélectionne le prompt par défaut et un mode vide devient `acceptEdits`. Le fournisseur, les outils, les hooks, l'approbation, la profondeur et, dans F, les options de traitement de sortie sont repris. Ce constructeur ne fournit pas de transcript à l'enfant. La description système annonce les outils et le rôle. La description ne restreint pas le registre réellement assemblé par l'appelant.

| Interface ou état | Contrat observé |
|---|---|
| `AgentTool` | Délègue à `subagent.NewTool`. Applique donc la garde d'entrée outil et le répertoire reçu dans le contexte d'outil. |
| `RunParallel` | Prend la voie Go et le `WorkingDir` du coordinateur. Alloue une case de résultat par tâche. Pour une entrée vide, rend une tranche vide. Le sémaphore borne les travailleurs admis à `MaxParallel`, avec défaut 4 lorsqu'il est non positif. Les sémaphores des outils de chaque enfant ont une autre portée. |
| Admission | La réservation d'un slot est bloquante et ne sélectionne pas le contexte. Un contexte annulé pendant l'attente n'écarte pas automatiquement les éléments suivants. L'exécuteur et son hook peuvent encore être appelés. La boucle enfant dispose d'un contrôle d'annulation avant le premier appel modèle. |
| Résultat et convergence | Les résultats occupent l'indice de la tâche d'entrée même si les fins sont dans un autre ordre. Chaque erreur est locale à sa case et n'annule pas les autres. Le retour attend les goroutines de travailleurs. Ce rendez-vous porte sur le retour de la boucle, sans joindre nécessairement les goroutines d'outil encore vivantes. Une dépendance non coopérative peut retarder la libération d'un slot. |

Les témoins de coordinateur vérifient trois invocations d'un fournisseur simulé, l'association des sorties aux indices et la transmission des options de sortie avec ou sans valeurs. Ils n'imposent ni ordre de fin inversé ni admission saturée. L'isolation établie porte sur la conversation et certains états de boucle. Les autorités de système, données, processus, réseau, budgets agrégés et révocation dépendent des contrats du runtime hôte. Les qualifications L3 partielles sur les quatre occurrences F/O des deux fichiers restent valides à la portée des chaînes et effets transitifs. Les interfaces et les chemins ciblés décrits ici ont leurs propres preuves. [Config et RunParallel][del-coordinator] · [TestRunParallelFansOut et TestSubagentConfigForwardsToolOutputOptions][del-test]

[del-subagent]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/subagent/subagent.go#L29-L188
[del-coordinator]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/coordinator/coordinator.go#L32-L140
[del-cancel]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L378-L405
[del-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/coordinator/coordinator_test.go#L49-L113

<a id="llm"></a>
## Fournisseurs LLM, projections et transport

`llm.Provider` expose `Stream`, qui rend des événements normalisés, et `Complete`, qui rend un message, un motif d'arrêt et l'usage. La requête commune porte le système segmenté, l'historique, les schémas, les limites de sortie, la température, le stop et le thinking. Un `ContentBlock` distingue texte, reasoning signé, reasoning opaque, appel et résultat. La signature de thinking et `ThoughtSignature` d'appel sont deux champs différents. Les conversions de protocole peuvent agréger, supprimer ou ajouter des éléments. Le modèle commun ne certifie pas la compatibilité des combinaisons admises en Go. [Types, Usage et interface][llm-types] · [Config et NewProvider][llm-provider]

| Champ | Anthropic Messages | OpenAI Chat Completions | OpenAI Responses |
|---|---|---|---|
| Système et sortie | Segments avec cache éphémère au boundary. `max_tokens` vaut 8192 si zéro. | Message system concaténé. `max_tokens` ou `max_completion_tokens` selon l'option, ignoré si zéro. | Instructions top-level et `max_output_tokens` omis si zéro. |
| Raisonnement et rejeu | Un override non vide prime. F ne conserve les blocs de thinking dans la projection que pour `enabled`, en mode ordonné suivant son filtre. Une valeur comme `adaptive` peut être envoyée malgré cette exclusion locale. Effort et mode sont distincts. | Thinking ou effort configuré non vide sélectionne le sanitizer de raisonnement, y compris si le type vaut `disabled`. Un placeholder peut être injecté. Les alias de réception sont `reasoning_content`, `reasoning`, `reasoning_text`, premier non vide par frame. | Le rejeu omet thinking, signatures et données opaques. L'effort est transmis si configuré et si le `Thinking` de la requête est différent de `disabled`. |
| Appels et résultats | `tool_use` et `tool_result`, fusion de rôles adjacents. La signature Gemini d'appel est retirée. | `tool_calls` et messages de rôle tool. Les textes de résultat sont aplatis et les résultats d'un message user précèdent son texte agrégé. `IsError` perd sa représentation séparée. Extension `extra_content.google.thought_signature` sans condition d'identité du fournisseur. | Items `function_call` et `function_call_output`, avec `call_id` et arguments vides remplacés par `{}`. `IsError` et signatures ne sont pas projetés séparément. |
| Appariement | La fusion et le filtre ne valident pas globalement l'histoire. | Deux passes écartent appels sans résultat correspondant puis résultats d'ID non vide sans appel retenu. La présence d'un ID ne prouve ni ordre, ni cardinalité, ni causalité. | Aucun sanitizer propre supplémentaire. |
| Erreurs et fin en flux | Frame error explicite. EOF accepté sans message_stop. | EOF ou `[DONE]`, avec couple delta/stop synthétique en fin normale. Le décodeur de flux HTTP 200 ne comporte pas de branche error explicite. | failed/error remontent une erreur. completed/incomplete projettent un delta de message avec motif, sans `SEMessageStop` explicite. EOF peut terminer sans fin applicative. |

### Accumulation, signatures et différences Stream/Complete

L'accumulateur construit des blocs depuis les catégories d'événements. Un début d'appel ouvre un buffer et les fragments JSON suivants sont ajoutés au dernier buffer d'appel. Les signatures d'appel peuvent en revanche être routées à l'index connu, avec repli sur le dernier appel. Chat Completions conserve l'index pour le démarrage et la signature, mais ne transmet pas un index d'arguments au modèle neutre. Un entrelacement de fragments de deux appels n'a donc pas de builder par indice. `Accumulator.Message` remplace les arguments vides ou JSON invalides par `{}`. Le contrôle du harness avant dispatch ressemble à un contrôle de crochets, accolades et état de chaîne. Les deux filtres n'ont pas la même portée. Le drapeau `RawInput` de `Compress` intervient après le traitement amont. Une fixture de récupération directe du parseur ne démontre pas la préservation des arguments malformés sur le chemin streaming.

F conserve le thinking dont seule la signature est reçue. Le type et les adaptateurs de F traitent aussi `redacted_thinking` et sa charge opaque. La présence d'un champ de signature au retour ne prouve pas sa validité cryptographique. Chat Completions ne lit que le premier choix et les alias de reasoning ne sont pas dédupliqués entre frames. `refusal` devient en flux un texte en plus du contenu courant et en synchrone un repli. La route synchrone Chat rejette une réponse sans choix avant le contrôle « vide ». Elle rejette aussi l'objet error et le JSON invalide. Les arguments non vides rendus par son parseur ne sont pas validés comme schéma.

Anthropic utilise un corps commun aux deux voies. Sans boundary positif le système n'est pas marqué. Un boundary interne découpe préfixe éphémère et suffixe. Un boundary à la taille du système ou au-delà marque le bloc unique. Les frames inconnues et certaines frames JSON invalides sont ignorées, et la voie synchrone lit le corps entier sans plafond local dans la méthode. La présence d'un marqueur de cache ne démontre pas un hit.

Responses reconstruit `input` à chaque appel et demande `store:false`, sans `previous_response_id`. C'est une propriété de la requête émise. Les garanties de rétention appartiennent au service. Le parseur de flux préfère le nom d'événement SSE au champ type JSON. Il n'adopte pas directement les arguments présents dans `item.added` et ignore `item.done`. Le delta terminal vaut normalement `end_turn`, avec `max_tokens` pour la cause `max_output_tokens`. La réponse synchrone recompose texte, reasoning et appels, et peut fournir `tool_use` à partir des appels formés. Le champ `status` décodé ne gouverne pas ce choix. Le harness inspecte aussi les appels. Un consommateur qui exige un `SEMessageStop` explicite a un contrat différent de la terminaison de la boucle, notamment les [Side Questions et leur capture](NORMA_SDK_INTEGRATION.md#side-questions).

[Accumulator.Add et Message][llm-acc] · [Chat Completions, projection et parsing][llm-chat] · [Anthropic buildBody][llm-anthropic-body] · [Anthropic Stream][llm-anthropic-stream] · [Responses Stream et parseResponsesFrame][llm-responses-stream] · [parseResponsesResponse][llm-responses-complete] · [streamAndExecute][llm-stream-harness]

### Limitation, établissement HTTP et usage

`NewProvider` choisit l'adaptateur à partir de la configuration et de ses valeurs de secours. Un `HTTPClient` injecté prime sur la construction du transport avec proxy. `doStream` quantifie l'attente de débit une fois avant sa boucle de tentatives de POST. Le bucket par seconde utilise `Burst` positif ou le débit configuré, le bucket par minute a pour capacité `PerMinute` et se recharge au débit `PerMinute/60` par seconde. L'attente prend le maximum des délais des buckets actifs. L'annulation rend l'attente interruptible, sans restitution des réservations déjà prises. `RateLimited` permet d'envelopper un provider custom sur les deux voies. Avec les deux limites non positives, il rend le provider tel quel. Si le limiteur est actif, `OnWait`, lorsqu'il existe, est appelé après acquisition et avant la délégation à Stream ou Complete. Il reçoit zéro si la réservation permet de passer immédiatement et la durée calculée si le timer arrive à échéance. Un abandon sur la branche d'annulation pendant l'attente retourne l'erreur du contexte sans callback ni appel au provider enveloppé.

L'établissement relance les erreurs réseau sous contexte vivant et les réponses HTTP 408, 429, 500, 502, 503 ou 504. Zéro configure trois relances et une valeur négative les désactive. L'attente est fixe si un intervalle positif est fourni, sinon exponentielle depuis 500 ms avec plafond à 8 s, sous réserve du traitement du `Retry-After` éligible. Un HTTP 200 sort de cette boucle avant la consommation du corps. Une erreur de réception ultérieure ne revient pas à cette boucle. Après l'échec final HTTP, le diagnostic est lu sans plafond local et une défaillance de cette lecture ne remplace pas l'erreur principale.

Le reader SSE de 64 Kio agrège les lignes `data` et lit les événements jusqu'au séparateur vide. Le buffer n'est pas une taille maximale de trame. La lecture peut rendre un fragment final sans saut de ligne et EOF en même temps. Le scanner traite le retour d'erreur avant ce fragment, ce qui peut restituer le buffer précédent et laisser de côté les derniers octets. Une erreur I/O différente de EOF est propagée. La réception de EOF, le motif d'arrêt, l'événement terminal d'application et la clôture du harness restent des observations distinctes.

Seul Chat Completions relance ici une réponse sémantiquement vide. Stream exige l'absence d'événement de contenu, Complete l'absence de bloc, et le motif doit être vide ou `end_turn`. Les valeurs par défaut donnent deux relances, une valeur négative les désactive. Chaque invocation refait sa réservation et peut cumuler ses propres tentatives HTTP. Aux valeurs par défaut, une réponse vide éligible sur chacune des deux premières invocations permet jusqu'à trois invocations de Chat Completions. Chacune peut effectuer quatre tentatives SDK d'établissement du POST. La borne conditionnelle est donc **4 × 3 = 12 tentatives d'établissement du SDK**. Le nombre d'échanges du transport ou des intermédiaires et le cumul pour un run entier ont un autre périmètre. La dernière réponse peut rester vide malgré l'épuisement des reprises.

`Usage.Add` additionne les quatre compteurs. `MergeEcho` prend le maximum des compteurs d'entrée et de cache et additionne les sorties, en supposant des échos d'une même invocation. Anthropic normalise son entrée en additionnant tokens bruts, lecture et création cache. Le cache est déjà inclus dans l'entrée, comme la lecture cache dans Chat et Responses. Chat expose l'usage du résultat retenu après ses relances à vide. Les usages des tentatives abandonnées, l'usage final, un total de journal et la facture n'ont pas le même périmètre. [doStream][llm-retry] · [rateLimiter.Wait][llm-limit] · [sseScanner.next][llm-sse] · [Anthropic usage][llm-anthropic-usage]

### Portée des assertions fournisseur

| Témoin | Assertion et limite |
|---|---|
| Anthropic, replay du thinking | Les fixtures contrôlent la forme de projection signée ou opaque et les conditions d'inclusion. La fixture opaque est propre à F et P et couvre aussi l'exclusion quand thinking est désactivé. `TestAnthropicThinkingDisabledConfigStripsThinkingBlocks` ne fournit pas lui-même un bloc redacted, bien qu'il vérifie le filtrage de thinking. Aucune fixture n'authentifie une signature fournisseur. |
| Anthropic, échos d'usage | Les assertions contrôlent la fusion lorsque des échos partiels coexistent. Elles n'établissent pas l'exactitude d'un compteur cumulatif d'un service réel. |
| Chat Completions | Les fixtures portent sur l'usage direct, la réponse vide, les clés de limite, les alias de raisonnement et la signature d'appel. Le témoin à appel unique ne discrimine pas le mélange de fragments simultanés. |
| Responses | Le test flux asserte texte, appel et usage, et fournit un résumé de reasoning sans l'asserter dans son contrôle principal. Le test synchrone contrôle explicitement le bloc. La projection de requête et `store:false` ont leurs propres assertions. |
| Relance HTTP 503 | Dans F, le témoin invoque directement `doStream` sans client HTTP injecté alors que ce chemin accède au champ. Les deux requêtes attendues ne sont donc pas un oracle valide en l'état. O corrige ce montage de fixture. Il s'agit d'une réserve L4 à la portée de l'oracle, avec lecture statique disponible. |

[Anthropic, replay opaque][llm-opaque-test] · [Anthropic, échos][llm-echo-test] · [Chat, signatures][llm-signature-test] · [Responses, Stream et Complete][llm-responses-test] · [TestDoStreamHonorsConfiguredRetries][llm-retry-test]

[llm-types]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/types.go#L18-L186
[llm-provider]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/provider.go#L134-L254
[llm-acc]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/accumulate.go#L59-L136
[llm-chat]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai.go
[llm-anthropic-body]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/anthropic.go#L50-L83
[llm-anthropic-stream]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/anthropic.go#L108-L152
[llm-anthropic-usage]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/anthropic.go#L324-L342
[llm-responses-stream]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai_responses.go#L133-L245
[llm-responses-complete]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai_responses.go#L291-L372
[llm-stream-harness]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/query.go#L808-L883
[llm-retry]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/retry.go#L21-L62
[llm-limit]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/ratelimit.go#L55-L160
[llm-sse]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/sse.go#L17-L52
[llm-opaque-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/anthropic_redacted_thinking_test.go#L28-L64
[llm-echo-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/anthropic_usage_echo_test.go#L75-L98
[llm-signature-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai_thought_signature_test.go#L102-L109
[llm-responses-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai_responses_test.go#L39-L107
[llm-retry-test]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/retry_config_test.go#L65-L82

<a id="noa"></a>
## NOA, projection et pression de contexte

`noa` manipule une projection plate de la conversation et applique des propositions de compression sémantique produites par le modèle. Le noyau reçoit des `CoreMessage` (identité, rôle, type, texte et, selon le bloc, identité d'appel). Il délègue les effets d'écriture à `Archiver`. L'adaptateur `noaadapter` relie le noyau aux `llm.Message`, au compactor du harness, à l'outil `Compress` et à la persistance. Le transcript, la vue soumise au fournisseur, l'état NOA, les résumés et les archives ont des durées et des autorités distinctes. Les résumés peuvent perdre de l'information dès la première compression.

### Montage et état partagé

`Enable` prépare sa copie locale des options NOA, utilise une fenêtre de 200 000 si `ModelContextLimit == 0` et `Config == nil`, et hérite du callback d'avertissement de la session lorsque le sien est absent. Le chemin de construction requiert un répertoire d'archives. Quand il échoue, les options agentcore restent intactes. En cas de succès, il affecte le compactor, ajoute l'outil et les sections résidentes à `AppendSystemPrompt`, puis calcule `DynamicBoundary` à partir des longueurs du système et de l'ajout. `EnableWithSession` rend l'instance partagée entre l'outil et le compactor. Un second montage peut dupliquer les entrées et remplacer le compactor. Une liste d'outils passée de nil à non nil change l'application du catalogue natif au constructeur. Le compactor explicite prime sur la configuration de compaction intégrée. [Enable et EnableWithSession][noa-enable] · [newSession][noa-session-new]

L'état porte les blocs, leur couverture directe et effective, le graphe d'absorption, les chemins d'archives, la table de références dans les deux sens, leurs instantanés de taille, le prochain ID de bloc et les statistiques de cadence. Chaque bloc conserve notamment son tier, son intervalle de références, son résumé, son ID d'appel de compression et son état actif. Initialiser les maps et le prochain ID ne valide pas un registre existant. Les copies d'état dupliquent les structures de stockage pertinentes. Le compteur produit des IDs croissants dans un état cohérent. Un état construit ou chargé incohérent peut invalider cette hypothèse.

### De l'historique à la vue

| Étape | Contrat et limite |
|---|---|
| Projection | `Project` retient le suffixe après la dernière frontière de compaction native et aplatit ses blocs. Le nom d'un résultat vient de la table des appels du suffixe, où le nom le plus récent l'emporte pour un ID répété. Les fragments textuels non vides sont joints avec un saut de ligne. Le sidecar conserve positions relatives, signatures et indicateurs de résultat nécessaires au réassemblage. Les types non reconnus sont omis. |
| Identité | `DeriveMessageID` hache le rôle, le type, l'ID/nom de l'outil et le texte séparés par des pipes. Il conserve 64 bits, préfixe `h_` et suffixe les occurrences répétées. La signature et les flags sont absents de l'identité. Le tag suffixe est retiré du texte utilisateur et des résultats avant le hash. Une autre frontière, un autre nom résolu ou la suppression d'une occurrence égale peut déplacer les identifiants. |
| Références | `AssignRefs` affecte `m00001` à `m99999` et respecte les références déjà attribuées. Les IDs vides et les synthétiques reconnus sont ignorés. Une protection peut inscrire `BLOCKED` sans consommer de numéro ni produire d'entrée inverse. L'épuisement bloque l'allocation de nouvelles refs. Un changement de protection ne reclasse pas les références déjà attribuées. |
| Synchronisation | `syncBlocks` rend inactifs les blocs absorbés. Un bloc non absorbé peut redevenir actif quand un ID effectif ou son résumé revient. Le raccourci de nettoyage de `TokenSnapshot` compare des cardinalités. Une substitution de référence à taille égale peut conserver un instantané périmé. |
| Prune et stubs | Le prune masque la couverture selon la structure des tours et les résumés actifs. Le total d'IDs couverts du registre et le retrait effectif de la vue mesurent des choses différentes. Les échanges `Compress` des blocs actifs et les deux derniers appels orphelins reconnus sont conservés sans synthèse de moitié manquante. Leur résumé peut être réduit à un stub de 200 runes. Un argument JSON non reconnu reste intact. |
| Réassemblage | Les blocs survivants sont regroupés par origine contiguë. Résumés et nudge synthétiques deviennent des messages utilisateur. Un résultat est reconstruit en un bloc texte avec `IsError` restauré. La segmentation et les sous-blocs non textuels peuvent disparaître. Une réécriture valide des arguments retire `ThoughtSignature` si les arguments changent. La signature est conservée à arguments identiques. |
| Reasoning | F préserve le texte original d'un thinking signé et reconstruit le payload du bloc opaque depuis son origine. `PairToolBlocks` et `dropEmpty` peuvent toutefois retirer des blocs ou messages. Un assistant exclusivement opaque peut être écarté par le contrôle qui reconnaît le thinking ordinaire. Le témoin combinant opaque, signé et texte ne couvre pas ce cas. |

[Project et Reassemble][noa-project] · [DeriveMessageID et ClusterCounter][noa-id] · [AssignRefs][noa-refs] · [syncBlocks][noa-sync] · [Préfixe de mesure et ProcessTurn][noa-pipeline] · [hideCompressCalls][noa-hide]

### Pression, cadence et vues réduites

Le calcul de pression exécute sur copie le préfixe `assignRefs → syncBlocks → prune → hideCompressCalls`. `ProjectedTokenCount` inclut les résumés et stubs à ce stade. Le compteur par défaut combine les runes CJK et une estimation d'environ une unité pour quatre autres runes. `ResolveTokenCount` peut relever cette mesure au dernier usage positif transmis par le harness, sauf s'il est marqué antérieur à la dernière compression. Le hint du harness est le total entrée + sortie du tour antérieur. `Pre` peut l'étiqueter avec le compteur de compression déjà incrémenté entre-temps. Ce cas ne déclenche pas le filtre de péremption, qui compare strictement les compteurs.

| Paramètre par défaut | Conséquence |
|---|---|
| Trois tiers, cinq blocs pour T2, dix pour T3 | Les seuils de nombre gouvernent les suggestions. Une plage adressant un bloc suit les règles d'application décrites ci-dessous. |
| 45 % pour le premier nudge, 75 % pour la pression, 95 % pour l'urgence | En pression, le minimum de bénéfice est `max(5000, round(1 % × fenêtre))`, sauf réglage explicite du pointeur, y compris zéro. Le choix de tier privilégie le backlog maximal et T1 à égalité. |
| Croissance relative .05 avec plancher et plafond à 50 000 | La valeur par défaut est constante. La cadence est `max(20 000, int(.45 × croissance))`, soit 22 500 par défaut. Les seuils T2/T3 peuvent utiliser un multiplicateur 1,5. |
| 5 000 caractères minimaux par proposition de lot et résumé de 50 à 20 000 runes | Le gate global mesure les plages initiales avant ajustement. Le résumé a sa validation par bloc et un plafond remplaçable par valeur positive. |
| Cinq blocs et 5 000 tokens récents, trois tentatives avant suppression du nudge | La récence porte sur des unités de projection. Le défaut d'affichage du nudge ne désactive pas l'outil. |

`ValidateConfig` avertit pour certaines bornes. Ces avertissements ne normalisent pas tous les ratios ou seuils. Le premier aperçu suppose l'absence de baseline/stamp et un backlog suffisant. La pression ignore la cadence. La croissance exige la cadence, puis examine le backlog et les paliers. La décision et les stamps du noyau sont calculés avant le contrôle de l'adaptateur qui décide si le nudge est inséré. L'adaptateur compte les arguments invalides, les lots morts, les compressions sans bloc et certains tours qui ignorent une suggestion antérieure. Il réautorise le nudge après une croissance suffisante, un message utilisateur non vide sans résultat d'outil ou une compression réussie. La condition sur le message ne prouve pas une origine humaine. Le contrôle adaptateur ne prévoit pas d'exception pour une urgence.

Le noyau réduit à 95 % par défaut les résultats non vides, hors des cinq derniers blocs, sans marqueur déjà présent et d'au moins 1 000 tokens estimés. La cible vaut 90 % du seuil. La coupe conserve jusqu'à 2 000 runes de tête et autant de queue, avec marqueur. L'ajout du marqueur peut agrandir un corps à peine supérieur à 4 000 runes. F applique en plus, après réassemblage, une réduction aux copies longues des résultats autres que `Compress` si l'estimation dépasse 70 % de la limite. Elle coupe les candidats de plus de 512 runes par ordre de taille et conserve 128 runes à chaque extrémité. Ces chemins ont des critères de sélection différents de la protection des plages. L'historique fourni à `View` reste intact. `lastView` et `lastSentTokens` reflètent la projection et la mesure d'émission après ces opérations. Au moment d'archiver, certains textes de cette projection peuvent déjà être raccourcis. [ProcessTurn][noa-pipeline] · [Session.View et état des tentatives][noa-view] · [boundToolCopies][noa-bound]

### Plages, protections et création de bloc

Les bornes désignent une référence message ou un ID de bloc. Un entier nu désigne un bloc. La résolution indexe les IDs de la vue et ancre les blocs actifs sur leur résumé ou le plus ancien élément couvert présent. Une borne consommée peut être redirigée vers le propriétaire actif. Les échecs distinguent inconnu, invalide et consommé. Les plages sont inclusives, les bornes inversées sont remises en ordre, et une seule borne bloc suffit à donner le type bloc. Les synthétiques et IDs vides sont exclus.

La protection dure couvre `Compress`, des motifs configurés et un éventuel callback hôte. Le contrôle de plage étend la protection aux deux moitiés d'un échange outil. L'attribution de refs ne fait pas cette extension. La protection de récence combine nombre de blocs admissibles et budget estimé de queue. Read, Grep, Glob, Bash et LS sont exclus du calcul des positions récentes. Le dernier utilisateur est protégé par cette étape quand la borne de nombre est positive. Le premier utilisateur possède une protection distincte au prune. L'ajustement des paires d'outil examine les appels initiaux jusqu'à vingt positions de chaque côté et s'arrête sur un gap. L'ajustement des raisonnements recherche les groupes contigus. La combinaison s'arrête au plus après deux passes et la protection du groupe se limite aux tours repérables dans cette forme.

1. `ApplyCompression` reçoit les plages, la vue, l'état, la configuration, l'archiver et l'identité d'appel. Un lot vide est neutre et un lot non vide exige `Archiver`. La résolution et le tri privilégient le début le plus ancien, puis l'ordre d'entrée à égalité. L'élimination des chevauchements initiaux précède le widening. Le gate additionne les longueurs de texte initiales. Une plage bloc dispense le lot du seuil même si sa propre construction échoue ensuite.
2. Construire les blocs sur clone, appliquer les protections et écarter les propositions sans couverture admissible. Les IDs directs excluent ceux couverts activement avant le lot, les IDs effectifs y joignent les enfants absorbés. La validation contrôle la présence et la taille du résumé, sans évaluer sa fidélité. Une plage message produit T1. Une plage bloc absorbe le tier minimal présent, garde les tiers supérieurs et produit au plus `MaxTier`. Le helper utilise 3 si `MaxTier < 2`. La réécriture d'un tier terminal exige un nouvel ID direct. L'option de désactivation des tiers dans les recommandations n'interdit pas à elle seule une demande directe.
3. Le résultat peut accepter certains blocs et fournir des diagnostics sur les autres. Le widening peut introduire des intersections après le tri initial. La couverture active préexiste au lot et les nouveaux blocs n'y participent pas pendant leur construction. Le volume `TokensCompressed` est une mesure brute du contenu couvert. Il ne soustrait pas le nouveau résumé ni les ajouts de projection.
4. Les archives sont écrites avant l'adoption des blocs. En cas d'échec d'écriture, la tentative de retrait des écritures précédentes ignore ses propres erreurs. L'écriture défaillante peut elle-même avoir laissé des effets. Après succès des écritures, l'adaptateur adopte l'état et tente un `Save` distinct. Une erreur de sauvegarde produit un avertissement, sans annuler les blocs adoptés ni les archives.

Les recommandations regroupent les plages de la vue, en ignorant certaines refs absentes ou bloquées, et coupent les groupes aux zones exclues. Les pourcentages outil/texte comptent des blocs. L'agrégation par seuil de taille peut traverser des zones qui seront refiltrées par l'application. Une plage viable pour l'affichage a au moins 200 tokens, indépendamment du minimum de caractères du lot. Le rendu peut fusionner par adjacency ou chevauchement. Lorsqu'une plage incluse est présentée, la valeur numérique de fin peut rester au maximum alors que la fin textuelle adopte celle de la plage suivante. Il s'agit d'une incohérence conditionnelle du rendu. Le contrôle ne démontre pas que tous les producteurs peuvent lui passer une telle entrée. [Résolution des bornes][noa-boundary] · [Compression et tailles][noa-apply] · [Fusion de plages][noa-merge]

La consigne résidente décrit références, résumés historiques et chemins d'archives. Le rendu de nudge distingue la voix ordinaire de la voix d'urgence, qui peut s'appliquer dès le mode pression. Le T1 suggère la préservation des décisions, contraintes, erreurs et ancres de lecture. Les tiers supérieurs distillent ou indexent les résumés précédents et peuvent en perdre des détails. Pour une section paramétrable, nil choisit le défaut, une chaîne non vide le remplace et une chaîne vide le supprime. Le texte circonstanciel n'a pas de validation globale de taille ou de cohérence. L'autorité des instructions et la fidélité des résumés exigent des contrôles distincts des plages et de la longueur. [Rendu de nudge][noa-prompt-render]

### Compress et provenance de lastView

Le `CoreTool` Compress se déclare non read-only et non concurrent. Son callback de permission propre renvoie `permission.Allow`. Le reste du dispatch conserve ses contrôles, et ces métadonnées ne sérialisent pas un appel direct ni tous les accès à la session. Le schéma de `Compress` est annoncé. Le drapeau `RawInput` confie la validation des arguments au parseur spécialisé. Il reconnaît formes encapsulées, fences, réparations limitées et récupération d'entrées complètes lorsque le document global est tronqué. Une récupération peut perdre les champs de tête. Les alias de bornes sont résolus dans un ordre défini, les valeurs locales prévalent, et le champ numérique de plafond est converti en entier. Une valeur négative peut survivre au parseur puis être ignorée au moment de valider le bloc. Cette tolérance ne modifie pas les décisions d'autorité du reste du dispatch.

Un échec de parsing qui ne laisse aucune plage ou un lot refusé par `checkDeadRange` produit un résultat outil en erreur, avec incrément de la cadence d'échec. Un ensemble vide valide est neutre. Un lot bien formé sans bloc affiche un panneau et compte comme échec de progression. Le panneau calcule un après estimé par soustraction du volume brut. La signature de plage morte trie et normalise les bornes et ignore le résumé, le topic, le plafond et la cause de l'échec. Après deux échecs enregistrés, une soumission de mêmes bornes peut être refusée malgré un résumé corrigé. Une compression réussie réinitialise ce suivi. Un nouveau message utilisateur peut rétablir les nudges sans remettre à zéro le suivi des plages mortes.

**Provenance de vue.** Dans une même `noaadapter.Session`, `runCompress` appelle séquentiellement `checkDeadRange` (état et refus), `tokensBefore` (estimation de projection `lastTokenCount`) et `applyCompression` (état courant et `lastView` pour résoudre les refs). Chaque méthode prend et relâche séparément `s.mu`. Si l'hôte permet un `View` concurrent sur la même instance, cet appel peut remplacer la vue, le compte ou l'état entre ces étapes. Les refs des arguments et le compte du panneau peuvent alors provenir d'une projection différente de celle utilisée pour appliquer la compression. Aucun identifiant de vue n'accompagne l'appel. Le résultat dépend de la différence entre les vues et de la capacité du chemin à résoudre les refs. Les tests à historique identique vérifient d'autres invariants, notamment l'unicité locale des IDs et la réciprocité des maps. Ils ne discriminent pas nécessairement cette substitution de provenance. Le constat est statique et local à ces frontières de verrou. Sa manifestation dans ARTEX et l'existence d'une course mémoire dynamique restent non établies. [runCompress][noa-tool-compress] · [View][noa-view] · [applyCompression et checkDeadRange][noa-session-apply] · [tokensBefore et sentTokens][noa-session-tokens]

### Reactive sur rejet de fenêtre

`IsOverflow` emprunte la classification à la compaction intégrée. F raccorde au classificateur l'apprentissage de la fenêtre via extraction textuelle du premier entier positif reconnu. Un rejet classé sans nombre reconnu conserve l'apprentissage antérieur. `Reactive` arme un plafond entier à 95 % de la fenêtre apprise ou configurée. Il compare l'estimation d'émission précédente à celle obtenue en rappelant `View`, sans lancer de modèle de synthèse. Le succès requiert les deux prédicats suivants.

| Contrôle | Condition |
|---|---|
| Progression | `before == 0 \|\| after < before` |
| Respect du plafond | `floor == 0 \|\| after <= floor` |

Une taille précédente nulle dispense uniquement du contrôle de progression. Un plafond nul dispense uniquement du contrôle de plafond. Le retour fournit l'historique brut et le booléen. La relance projette à nouveau. En cas de refus, le plafond d'urgence est effacé et désarmé. L'apprentissage et les mutations déjà faites par `View` subsistent. La taille estimée utilise des longueurs en octets divisées par quatre par champ, en comptant texte, thinking, arguments et texte du premier niveau imbriqué. Elle omet notamment les schémas, le système, les signatures, les données opaques et le reste de l'encodage. La limite réellement acceptée par le fournisseur doit être qualifiée séparément. [IsOverflow et Reactive][noa-reactive] · [overflowState et ParseOverflowWindow][noa-overflow]

### Assertions de pression, de guidance et de forme

| Témoin | Portée lue et réserve |
|---|---|
| Croissance et petite fenêtre | Avec plancher et plafond par défaut égaux à 50 000, `TestAdaptiveGrowthTracksTheWindow` attend une différence que les valeurs de défaut ne produisent pas. Une cadence de 22 500 vaut 56,25 % à 40k et 35,16 % à 64k, au-delà de 25 %. Les assertions sur les grandes fenêtres ne résolvent pas le cas des petites. |
| Suppression des nudges | Le témoin nommé sur l'urgence « même si supprimée » utilise la décision du noyau en état frais. Il ne couvre pas `Session.nudgeAllowed` engagé après échecs. Les défenses de plage morte vérifient premier et deuxième essais permis, refus au troisième, normalisation d'ordre et Reset. Elles n'essaient pas un résumé réparé à bornes égales. |
| Parsing et réduction | Le fuzzer qui exige une valeur de plafond non négative examine la sortie du parseur. L'ignorance ultérieure d'un plafond négatif à l'application ne rétablit pas sa propriété. Le fuzzer de troncature qui attend une valeur strictement plus courte peut rencontrer la croissance introduite par le marqueur. |
| Simulations longues | Le témoin de 60 tours à fenêtre 40k utilise des données scriptées et la taille estimée. Le cas à 80 tours avec résumés exige un coût de résumé d'au plus 25 %. Le ratio ≥2 rapporte des volumes bruts potentiellement recouvrants. Le cas sans coopération exige zéro compression et au plus 25 nudges, sans plafond d'occupation asserté. |
| Forme de requête | Les témoins comparent des ensembles d'IDs appels/résultats et vérifient certaines signatures non vides et blocs non vides. Ils laissent ouvertes l'unicité, la causalité, l'authenticité des signatures et la forme acceptée par l'API réelle. Un test de présence de tâche utilisateur par sous-chaîne ne vérifie pas la conservation intégrale du premier message. |
| Reactive et mesure antérieure | `TestOverflowLearningIsWiredIn` contrôle directement le parseur, puis appelle IsOverflow et Reactive sur une vue vide. Il saute l'assertion du plancher s'il est désarmé. Le branchement de l'apprentissage vient de la source. `TestPreIgnoresAnUnreportedTokenCount` lit le compteur de dernière projection, pas le champ providerTokens que Pre pourrait modifier. |
| Parité de consignes | Les deux témoins locaux restent distincts des comparaisons conditionnelles avec les fichiers d'acp-kernel. La table de normalisation effectue cinq remplacements malgré le commentaire qui en annonce quatre. L'absence du fichier externe entraîne un Skip sur le trajet comparatif. Le contrôle par rapport à cette référence reste L4 P. |

[Défenses et témoins d'héritage][noa-defenses] · [Simulations et assertValidRequest][noa-long-tests] · [Parité conditionnelle des consignes][noa-prompts-tests] · [Témoins de pression et de mesure][noa-overflow-tests]

[noa-enable]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/noa.go#L31-L71
[noa-session-new]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L102-L148
[noa-project]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/project.go
[noa-id]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/identity.go#L25-L56
[noa-refs]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/refs.go#L78-L125
[noa-sync]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/sync.go#L9-L68
[noa-pipeline]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/processturn.go#L57-L136
[noa-hide]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/hideconsumed.go#L20-L72
[noa-view]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L176-L305
[noa-bound]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/budget.go#L29-L54
[noa-boundary]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/boundaries.go
[noa-apply]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/compress.go
[noa-merge]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/nudgetext.go#L326-L365
[noa-prompt-render]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/nudgetext.go
[noa-tool-compress]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/tool_compress.go#L16-L92
[noa-session-apply]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L380-L420
[noa-session-tokens]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L458-L470
[noa-reactive]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/compactor.go#L37-L97
[noa-overflow]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/overflow.go#L23-L78
[noa-defenses]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/defenses_test.go#L23-L178
[noa-long-tests]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/longsession_test.go#L198-L580
[noa-prompts-tests]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/prompts_rules_test.go
[noa-overflow-tests]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/overflow_test.go#L43-L124

<a id="persistance"></a>
## Transcripts, archives et reconstruction

### Journal JSONL et effet de Resume

Le journal conserve les records de la conversation. Le record peut contenir UUID, parent, session, agent, indicateur de branche, horodatage, type, message, usage ou métadonnées de frontière. `MainPath` et `AgentPath` séparent transcript principal et journaux de branche. `NewStore` retient la racine sans création de fichier. `Append` crée les répertoires nécessaires, ouvre en ajout et écrit JSON suivi d'un saut de ligne. Le mutex d'ajout appartient à l'instance `Store`. Les modes demandés 0755 pour les répertoires et 0644 pour les fichiers sont soumis à l'umask et aux modes préexistants. Le flush du buffer ne constitue pas un fsync. La protection des journaux, leur rétention et leur intégrité au-delà des conditions locales du writer relèvent de l'hôte.

`Writer` fournit UUID, parent, session et timestamp UTC sous son propre verrou. Le parent avance après un append réussi. La première erreur reste accessible par `Err()` et les appels suivants peuvent continuer. Le callback recorder du harness ne propage pas une erreur d'append au caller du tour. Pour une reprise, `ResumeWriter` repart du dernier UUID physiquement lu. Des writers indépendants sur la même identité peuvent avoir des mémoires de parent différentes. Les identifiants de session et d'agent utilisent 128 bits aléatoires encodés en hexadécimal, avec repli horodaté si la lecture aléatoire échoue. Une identité dans le contexte sert à rattacher la trace, sans conférer d'accès.

`Load` lit dans l'ordre physique, indépendamment du mutex d'append. Une absence de fichier donne un historique vide. Les lignes vides sont ignorées et la taille de scan est bornée à 64 Mio par ligne. Un JSON invalide rend une erreur sans historique, tandis qu'une erreur de scanner peut rendre un préfixe et l'erreur. `Resume` refuse l'erreur dans les deux cas. Il n'y a pas de validation de la chaîne `ParentUUID` par le lecteur ni de réparation d'une dernière ligne incomplète.

`Messages` reconstruit messages et usage à partir des records porteurs. Le type de record boundary est ignoré lors de cette lecture, tandis que le message marker `compact_boundary` reste parmi les messages reconstruits. Un marker peut porter des métadonnées objet, un ancien format entier ou un payload non résolu qui donne des métadonnées vides. `MessagesAfterBoundary` conserve le marqueur le plus récent et son suffixe. `MessagesForAPI` retire les marqueurs et apparie appels/résultats par présence des IDs, sans établir leur ordre causal. Dans F, `Resume` retire les thinkings sans signature non blanche, les messages rendus vides, applique l'appariement à l'historique reconstruit, puis retire les derniers messages assistant porteurs d'appels. L'usage des records reste celui lu. Reprendre cette représentation n'établit pas à lui seul l'état des effets externes ni celui des outils interrompus. [Store.Append, Store.Load et Messages][tr-store] · [NewWriter, ResumeWriter et Writer.write][tr-writer] · [Session.Resume et cleanResumed][tr-resume]

### Archives NOA et registre d'état

| Objet | Écriture et autorité | Limite de continuité |
|---|---|---|
| Markdown d'archive | `RenderArchive` écrit des métadonnées block/tier, étendue, compte de messages ou d'enfants, volume estimé, topic et éléments de session/temps lorsqu'ils sont fournis. Le corps porte résumé et entrées ordonnées. T1 conserve ses textes directs, T2/T3 donnent résumés et liens des enfants absorbés et les entrées libres. Le rendu adapte les fences d'arguments/résultats et le niveau des titres. | Le Markdown porte le contenu de la projection utilisé à l'application, déjà susceptible de contenir stubs et troncatures. Le rendu ne sérialise pas toutes les métadonnées de la requête, du transcript ou de la signature fournisseur. Le lien relatif fabriqué à partir d'un chemin contenant un slash ne vérifie pas la cible. La relocalisation peut casser les chemins absolus historiques. |
| `fileArchiver` | `Write(tier, id, span, bytes)` retourne chemins relatif/absolu et erreur. L'implémentation crée le dossier et un fichier temporaire au voisinage de la destination, écrit, ferme, applique le mode 0644 et renomme. Le verrou est local à l'instance. `Remove` tolère une cible absente. | Le rename est par fichier et peut remplacer une destination préexistante selon la plateforme. Une compensation après un échec ultérieur ne restaure pas l'ancien contenu remplacé. L'interface ne fournit ni transaction avec les autres stores ni verrou inter-processus. Le chemin dit absolu dépend de la racine passée. |
| `reuseArchiver` | Un `Stat` réussi adopte le chemin prévu. Autrement, l'archiver tente une écriture. `Remove` est sans effet pour les archives anciennes comme pour celles créées pendant le rejeu. | La réutilisation ne compare ni type ni contenu. Une réécriture peut subsister si le rejeu rejette ensuite l'état du lot. |
| `StateStore` | Le format 1 conserve l'identité de session, les blocs, la couverture, les chemins, les refs, les snapshots, la cadence et les stats. `Save` clone dans son cache avant d'écrire. `Load` privilégie ce cache, puis le disque. Sans racine, le registre reste en mémoire. | Un échec d'écriture peut laisser mémoire et disque divergents. L'état disque peut ignorer les dernières modifications de `View`. Les mutex sont locaux et le cache ne revalide pas une modification externe. Le format versionné ne valide pas toute la cohérence du registre ni l'existence des archives. `lastView`, sidecar et plancher d'urgence sont transitoires. |

`StateStore.Load` traite un fichier absent comme un registre neuf. Un JSON invalide ou une version non reconnue donne une erreur et un état neuf. Le constructeur peut avertir et poursuivre avec cet état. La présence d'un champ session non vide peut remplacer l'identité initiale. La racine d'archives dépend de l'appelant. Le champ `DerivedFrom` déclaré n'établit pas de filiation à la sérialisation ni à la restauration. Les chemins de sauvegarde installent un fichier par rename, sans validation du graphe ni fsync commun avec les archives ou le journal.

`DeriveChildState` clone le registre, les références, les snapshots et le compteur, change session et racine, réinitialise cadence et statistiques, puis conserve les chemins d'origine. `InheritState` consulte jusqu'à huit identifiants d'ancêtres fournis, ignore les entrées vides et la session elle-même, et adopte le premier état valide et non vide. L'état propre de la nouvelle session a priorité sur cette recherche. Sans ancêtre admissible elle part d'un état neuf. Ce chemin dépend de l'autorité qui fournit la liste. Il ne prouve ni identité de filiation ni autorisation de lecture des archives héritées. La délégation native ne déclenche pas automatiquement cette voie de construction. [RenderArchive et writeBlockEntry][dur-render] · [fileArchiver et reuseArchiver][dur-archiver] · [StateStore.Save, Load et writeAtomic][dur-state] · [DeriveChildState et InheritState][dur-inherit]

### Rejeu, matérialisation et modes de panne

| Chemin | Séquence | Portée du résultat |
|---|---|---|
| Compression live | La vue courante fournit les refs et les textes directs. Les plages valides écrivent des archives, puis l'adaptateur adopte les blocs s'il en existe au moins un et tente de sauvegarder. Le résultat outil est journalisé ultérieurement par la boucle. | Un lot avec un bloc valide et des erreurs d'autres plages peut être adopté. Une erreur de sauvegarde ne retire pas les archives installées. L'état du résultat outil, l'état en mémoire et l'état durable diffèrent. |
| Reconstruction | `RebuildFromHistory` initialise une session et projette le suffixe. `RebuildStateFromLog` commence sur un état neuf. Le dernier résultat `Compress` par ID décide si `PanelBlockCount` reconnaît un succès. Pour chaque appel éligible, le noyau reparse les arguments, calcule une vue sur le préfixe qui inclut l'appel, avec `TokenCount=0`, puis applique la compression avec les options et l'horloge du rejeu. Les résumés sont ceux des arguments historiques. | Le compteur de blocs du panneau est une heuristique de texte, sans preuve authentifiée de réussite. Les vues, références, mesures, configuration et horodatages peuvent différer du live. Si `Errors` est non vide, le rejeu rejette l'état de cet appel même quand des écritures ont déjà réussi. Des fichiers peuvent rester orphelins et un ID alloué par un lot rejeté peut être repris plus tard. Le nouvel état peut être utilisé malgré un échec de sauvegarde avec avertissement. |
| Matérialisation | `Materialize` requiert une racine d'archives, ouvre les options et le registre, rend le tableau d'origine si aucun bloc n'est actif, sinon projette et exécute seulement assign/sync/prune puis réassemble sans tags NOA. | Ce chemin ne sauvegarde ni nouvel état ni transcript. Une archive manquante peut laisser un résumé et un chemin pendant. La stabilité pour une même entrée et des conditions identiques ne prouve pas l'idempotence d'une réinjection de sa propre sortie. |

`Enable`, `newSession` et `Resume` ne lancent pas de reconstruction automatique. L'hôte doit distinguer récupération de projection, lecture d'archive, restitution du brut et compensation d'un effet. Les frontières d'écriture à qualifier séparément sont installation d'archive, publication du registre, adoption du résultat par le transcript et reprise du traitement hôte. [RebuildStateFromLog et RunPruneOnly][dur-rebuild] · [Materialize et RebuildFromHistory][dur-materialize] · [ApplyCompression][dur-apply]

```mermaid
flowchart TD
    H["Projeter l’historique, indexer les panneaux"] --> C{"Reste-t-il un appel candidat ?"}
    C -->|Oui| P["Parser et projeter le préfixe de cet appel"]
    P -->|Pas de plage| C
    P -->|Plages prêtes| A["Appliquer avec reuseArchiver"]
    A --> R{"Au moins un bloc et aucune erreur ?"}
    R -->|Oui| S["Adopter l’état résultant"]
    R -->|Non| O["Garder l’état précédent"]
    S --> C
    O --> C
    C -->|Non| F["Installer l’état reconstruit, tenter Save"]
```

Le parcours boucle aussi après un rejet. Garder l'état précédent dans le rejeu ne retire pas les archives déjà écrites pendant l'application.

### Oracles statiques de continuité

| Témoin | Ce que couvre l'assertion |
|---|---|
| `edge_test.go`, concurrence et état disque | Les goroutines View/Compress réutilisent le même historique et vérifient des invariants locaux. Les saves concurrents ignorent leurs erreurs et relisent le cache du même store. Une fixture de création d'archive en répertoire 0500 contrôle l'absence de bloc et la présence du diagnostic avec un skip sous root ou si le chmod échoue. Ce n'est pas une injection de panne après rename. |
| `state_store_test.go` et `materialize_test.go` | Le premier vérifie un sous-ensemble des champs en relisant un store neuf, et plusieurs issues de chargement ou de version. Le second contrôle notamment un rejeu simple à arguments et panneau construits, l'état disque inchangé à la matérialisation et un fichier préexistant réutilisé avec un contenu divergent de celui demandé. |
| `resilience_test.go`, reprise et reconstruction | Le nombre de blocs, leur tier, le résumé et une vue textuelle simplifiée font l'objet de comparaisons. Le rendu témoin ne compare pas Thinking, signatures, Data, flags de résultat ou métadonnées. Le contrôle de préfixe n'échoue que si le premier octet diverge et une valeur `blocksBefore` calculée reste inutilisée. Les checks de requête comparent notamment des ensembles d'IDs, sans chaîne causale ni validation fournisseur. |
| `resilience_test.go` et `tierchain_test.go`, intégrité des liens | Le probe T1 sur texte retrouvé et long d'au moins 200 octets cherche la sous-chaîne d'octets [100:200]. Il ignore les IDs absents, les textes courts et les blocs inactifs. La marche de chaîne au plus haut tier actif peut être sautée si le tier est inférieur à 2. Elle vérifie la lisibilité et des basenames, avec profondeur bornée et retour booléen racine ignoré. La fixture de chaîne T2 vérifie un marqueur absent du parent et retrouvé dans au moins un des deux enfants. Aucun de ces témoins n'asserte chaque corps intégral. |

[edge_test.go L118–250][dur-edge-tests] · [state_store_test.go L12–195][dur-store-tests] · [materialize_test.go L167–298][dur-materialize-tests] · [resilience_test.go L86–364][dur-resilience-tests] · [tierchain_test.go L28–135][dur-tier-tests]

[tr-store]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/transcript/transcript.go#L69-L153
[tr-writer]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/transcript/transcript.go#L174-L216
[tr-resume]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L401-L450
[dur-render]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/archive.go#L60-L182
[dur-archiver]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/archive.go#L21-L99
[dur-state]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/state_store.go#L61-L180
[dur-inherit]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/inherit.go#L29-L84
[dur-rebuild]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/rebuild.go#L45-L110
[dur-materialize]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/materialize.go#L34-L93
[dur-apply]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/compress.go#L77-L217
[dur-edge-tests]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/edge_test.go#L118-L250
[dur-store-tests]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/state_store_test.go#L12-L195
[dur-materialize-tests]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/materialize_test.go#L167-L298
[dur-resilience-tests]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/resilience_test.go#L86-L364
[dur-tier-tests]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/tierchain_test.go#L28-L135
