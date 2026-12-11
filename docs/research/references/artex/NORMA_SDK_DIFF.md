# Norma SDK — Filiation et différences C/F/O/P

Référence statique des quatre révisions épinglées. F est la base de [la référence native](NORMA_SDK.md) et la substitution déclarée dans [l'intégration ARTEX](NORMA_SDK_INTEGRATION.md). Les assertions de tests décrivent les témoins présents dans les sources. **L5 reste NE.**

## Identités et filiation

| Alias | Version établie | Commit | Arbre Git |
|---|---|---|---|
| C | `v0.4.4`, ancêtre commun | `70d12d96de11030137b968e7637385fb09529109` | `5146bccd8892324b48dbd0bb52b75ee3255a1ba7` |
| F | BaaRai/Norma `v0.4.12` | `6f8b270a424f028cd4657b6a91dd92277b13163b` | `7e6a10a1f7ba52c1fcc8952601fdde0c7674e9a1` |
| O | Autumn-27/Norma, comparateur aussi nommé U | `d79faab3c2ae4dd27484f7f9934449edd3196bf5` | `9fbc151b0e0df8932214442c21dd96fdb11f86d1` |
| P | BaaRai/Norma `v0.4.13` | `ab72477cc131c52c93dc843f4513c8e280a821c8` | `325d3cfdf01f096b26e5f93ec084ec02f7849449` |

F et O se séparent après C, avec 22 et 11 commits distincts respectivement, merges compris. P a F pour parent direct. Le dépôt BaaRai est référencé comme fork d'Autumn-27 dans les métadonnées historiques. Plusieurs merges reprennent le même arbre que le second parent. D'autres unissent des changements de leurs parents. Une intention de commit ou une identité de patch ne suffit pas à attribuer un nouveau mécanisme au résultat d'un merge.

Le tag annoté BaaRai `v0.4.12` cible F via l'objet `3211ccc39b107c515c5e63757ccf71dad0b3d385`, déclaré sans signature dans la preuve de provenance. Le tag BaaRai `v0.4.11` pointe sur `facbfad0e8dcfaa4015522ced21290b148f8a61f`. La révision recherchée sous le nom `v0.4.11` d'Autumn-27 n'a pas été résolue dans les vues historiques interrogées. Cela laisse ouverte sa disponibilité historique ou au proxy Go. O reste défini par son commit. Le `require` de la version originale et le `replace` vers F dans ARTEX décrivent une substitution déclarée. Les sommes `go.sum` attestent les valeurs inscrites au manifeste et aucune résolution de build n'est qualifiée ici. [Module et remplacement AX][diff-ax-mod] · [Module F][diff-f-mod] · [Module O][diff-o-mod]

| Comparaison de chemins terminaux | Identiques par chemin, mode et blob | Modifiés | Ajoutés dans la cible | Retirés dans la cible |
|---|---:|---:|---:|---:|
| C → F | 189 | 29 | 14 | 0 |
| C → O | 207 | 11 | 5 | 0 |
| F → O | 187 | 31 | 5 | 14 |
| F → P | 229 | 3 | 0 | 0 |

F compte 232 chemins feuilles et O 223. Leur union contient 237 chemins et 268 unités distinctes chemin/blob/mode. Les deux arbres ont 110 sources Go de production, 117 et 108 fichiers Go de test et cinq autres fichiers. Une lecture peut être mutualisée sur un blob commun. L'assertion d'un test commun peut cependant traverser des dépendances ou des modes d'assemblage différents. Lorsque le contexte diffère, vérifier le code sélectionné et les assertions avant de transporter la qualification.

Les quatre révisions Norma partagent le blob de licence racine Apache-2.0. F et O déclarent le même module nominal et les mêmes dépendances directes. Cette déclaration laisse le graphe effectif du consommateur et les licences transitives à qualifier. [Licence de F][diff-f-license] · [Module F][diff-f-mod] · [Module O][diff-o-mod]

## Raisonnement, représentation et reprise

| Contrat | C | F et P | O |
|---|---|---|---|
| Porte locale Anthropic | Tout thinking global non vide autorise initialement le rejeu. Avec override non vide, le test local porte sur `enabled`. Le global `disabled` et le même override ont donc des effets de filtrage différents. | Après précédence, test uniforme `enabled`. Les thinkings conservés sont remis avant les autres blocs dans ce chemin. Le mode `adaptive` peut être transmis au service bien que la projection locale filtre le thinking. | Après précédence, `enabled` ou `adaptive`. Défaut et override `disabled` filtrent. Le chemin n'ajoute pas le réordonnancement F. |
| Bloc signé vide et bloc opaque | Modèle de types antérieur à l'extension F. | Signature seule conservée à l'accumulation. `redacted_thinking` avec Data opaque dans les types, les parseurs, le flux et la projection. Le texte d'un thinking signé n'est pas réécrit en NOA. | Modèle sans champ opaque natif et accumulateur qui attend du texte pour sortir le résultat du builder. L'adaptateur peut remplacer le texte avant de restaurer la signature. |
| `Resume` | Le nettoyage terminal de la queue est distinct du filtrage global de F. | Filtre les thinkings sans signature, écarte les messages vidés et applique l'appariement à l'historique, puis retire les derniers messages assistant porteurs d'appels. | Conserve le nettoyage terminal de la queue sans les deux nettoyages additionnels F. La vue API a son propre appariement. |

L'extension des blocs opaques et à signature seule apparaît dans F à partir de `077d1dd` et de son intégration `b22b2ae`. Le filtre strict après résolution, le réordonnancement et le nettoyage de reprise correspondent au commit terminal F. L'adaptation au thinking adaptatif sur O provient de `4aff761` et de son intégration `d79faab`. Pour un consommateur de transcript, décoder un record et préserver son contenu, sa signature et sa forme de rejeu sont trois conditions distinctes. Les fixtures ne démontrent ni une validité cryptographique ni la compatibilité avec tous les modèles Anthropic. [Anthropic C, buildBody][diff-c-anthropic] · [Anthropic F, buildBody][diff-f-anthropic] · [Anthropic O, buildBody et filtre][diff-o-anthropic] · [Resume F][diff-f-resume] · [Resume O][diff-o-resume]

## Contexte, NOA et localisation

### Débordement et projection

Reactive vérifie dans les quatre pins deux conditions conjointes. La nouvelle vue doit être strictement plus petite si la mesure précédente est connue. Elle doit être sous le plafond si celui-ci est armé. En cas d'échec, la session efface le plafond et le désarme après avoir déjà construit la vue. L'apprentissage reste en mémoire. Dans F/P, `IsOverflow` appelle le parseur de fenêtre après la classification et transmet la valeur à `learn`. C/O ont le même parseur mais le laissent hors de cette chaîne. Le mécanisme se replie sur la fenêtre configurée si aucune valeur apprise n'est disponible. F/P ajoutent après réassemblage une réduction de certaines copies de résultats quand la taille estimée dépasse 70 % du plafond local effectif. C/O n'ont pas cette seconde valve dans la voie comparée.

Les changements NOA de `d097665` dans F touchent la projection de thinking, l'apprentissage de fenêtre et la vue finale. Le noyau des seuils de tier et de cadence n'est pas réécrit par ce delta. Les cas simulés de non-coopération ont des attentes opposées en F et O. F contrôle notamment un résultat eager estimé à 70 % ou moins, là où O attend un dépassement de sa fenêtre dans la fixture. La simulation de 120 tours à fenêtre 40 000 attend un bloc T2 dans F et son absence dans O malgré les règles natives communes. Les trajectoires, l'ordre des compressions et les vues doivent être distingués de la seule formule de cadence. Le scénario de non-coopération de `longsession_test.go` vérifie le nombre de nudges et l'absence de compression, et laisse un dépassement possible. Aucune attente de ces fixtures ne démontre à elle seule une causalité unique ou un plafond de tokens fournisseur. [Compactor C][diff-c-reactive] · [Compactor F][diff-f-reactive] · [Compactor O][diff-o-reactive] · [Session.View F][diff-f-view] · [tiering_test F][diff-f-tier] · [tiering_test O][diff-o-tier]

### Archives et messages lisibles

`RenderArchive` conserve le front matter, les identifiants, les spans, les résumés et la structure des liens dans les variantes comparées. Le changement de langue F/P contre C/O affecte quatre libellés, dont le préfixe de chemin absolu (`Absolute path` en F/P et `绝对路径` dans C/O). `tierchain_test.go` adapte son extraction au préfixe de la variante. Le scénario suit deux archives d'enfant à partir d'un T2 et cherche un marqueur dans au moins l'une d'elles. Il ne valide ni tous les corps, ni une chaîne T3, ni la portabilité des chemins. Le test `ArchivesRemainComplete` vérifie un libellé et certains marqueurs de structure. Une chaîne lisible dans chaque langue ne rend pas les parseurs de texte interchangeables. Le commit de traduction F `c425109` explique également les changements d'oracles de langue et de notices de tâches.

Les erreurs, notices et descriptions de lecture PTY changent de langue entre F et O. Les branches `NewShellRead` comparées gardent la structure de résultat et les clés, notamment l'ID de session et les indicateurs de progression. L'égalité des clés ne dit rien de l'égalité du texte. De même, le seuil constaté par un test de notification « completed » peut être satisfait par l'élément du statut même lorsque le résumé a changé. La correction F `68d3484` utilise une cause pour le libellé PTY de dispatch. Le statut tâche reste distinct de l'issue de l'attente et de la fin physique du processus. [Archives F][diff-f-archive] · [Archives O][diff-o-archive] · [Test de chaîne F][diff-f-chain] · [Test de chaîne O][diff-o-chain] · [ShellRead F][diff-f-pty] · [ShellRead O][diff-o-pty]

## Ressources, contrôles et variations d'interface

| Domaine | Changement établi | Portée pour un consommateur |
|---|---|---|
| Sorties capturées | F/P disposent d'une enveloppe pour sorties non fiables, opt-in. Une réserve et le traitement de marqueurs précèdent la restitution finale. La voie supplémentaire qui transporte ces options aux enfants est dans les blobs F/P. C/O portent le modèle de capture sans cette extension. | La longueur du texte visible, l'autorité du contenu `Result.Extra` et la persistance du spill ont des contrôles distincts. Un test de cadrage ne prouve pas une protection complète contre les entrées non fiables. |
| Objets de spill | F/P demandent 0700 pour les nouveaux répertoires et 0600 pour les nouveaux fichiers. C/O demandent 0755 et 0644. La reconnaissance de `CaptureOnce` dans F/P ajoute un contrôle de taille effective avec tolérance de 4 096 octets. | L'existant, l'umask, les ACL et le système restent déterminants. Les tests de mode posent des conditions de nouveau fichier et de plateforme. Un marqueur ne prouve pas la provenance. |
| Délégation | C/O partagent les mêmes blobs de sous-agent et coordinateur. F/P ajoutent les trois options de capture et d'enveloppe enfant déjà présentes sur la voie native F. Les différences de point d'entrée, d'héritage explicite et d'ordre indexé restent des propriétés de la construction. | Comparer les contrôles réellement transmis par l'hôte et les objets partagés. Une conversation distincte ne garantit pas la séparation des processus, du réseau ou des budgets. |
| WebFetch | F/P exposent des callbacks hôtes supplémentaires pour redirection, connexion et contrôle du repli direct. Le chemin F a reçu le clonage de transport par défaut dans la branche dialer seul et un traitement de réutilisation des connexions. C/O ont une interface plus étroite. | L'existence d'options permet une composition défensive. L'autorisation et le trajet effectivement utilisé restent à établir pour chaque branche de l'hôte. |
| Recherche documentaire par fournisseur | C sélectionne DDGS, Brave, Tavily et DeepSeek. F et O ajoutent Keenable comme choix explicite, et conservent DDGS par défaut. Les variantes F/O ont des blobs terminaux identiques pour le code et son test, malgré des commits de branche différents. Le traitement spécifique HTTP 429 conserve le Retry-After dans le diagnostic sans relance automatique de ce backend. | Le fournisseur et le transport sont des autorités distinctes. Le code identique du catalogue ne tranche ni disponibilité du service ni identité du constructeur de transport. |

[Capture et spill F][diff-f-spill] · [Capture et spill O][diff-o-spill] · [Config de sous-agent F][diff-f-subagent] · [Config de sous-agent O][diff-o-subagent] · [WebFetch F][diff-f-web] · [WebFetch O][diff-o-web] · [Recherche C][diff-c-search] · [Recherche F][diff-f-search]

### Garde mémoire sous Linux

O ajoute un garde périodique pour les tâches gérées, et les voies synchrones et PTY ont des contrats distincts. La première version avait un échantillonnage RSS par filiation PPID et par tâche. Le pin final utilise un passage commun par Manager, cadencé à deux secondes, borné par son contexte racine et regroupé par PGID. Le repli par membre sur RSS intervient si PSS n'est pas mesurable. Après dépassement RSS, une PSS disponible et inférieure ou égale au seuil reporte l'arrêt. En cas de confirmation globale indisponible, la condition de sursis n'est pas remplie et la voie de terminaison est appelée. Deux mesures positives ne sont donc pas nécessaires au comportement terminal.

Le seuil par défaut met en cache le budget cgroup ou RAM lu et utilise `max(512 MiB, floor(budget/5) × 4)`, ou 2 GiB faute de budget. Le plancher peut dépasser un budget inférieur. La surcharge est lue aux ticks, avec zéro/off pour désactivation et repli par défaut sur valeur non analysable. Le seuil affiché au moment de la restitution n'identifie pas forcément celui de l'échantillon initial. Bash, TaskList et TaskOutput d'O peuvent restituer une raison mémoire ou volume au lieu du code de sortie. L'état logique et la notification précèdent parfois la fin physique. L'intervalle de contrôle autorise des dépassements intermédiaires et le garde demeure un mécanisme Linux de tâches gérées. C, F et P n'héritent pas de ce watchdog du seul fait de leur filiation. [O memGuardPass et defaultMemCap][diff-o-guard] · [O mesures Linux][diff-o-measure] · [O contrat Bash géré][diff-o-bash]

## P — Synchronisation de la référence de contexte

P change exactement `harness/query.go`, `harness/streaming.go` et `harness/tools.go`. Un `RWMutex` protège `toolCtx` via accesseurs. Le changement organise la lecture dans `execOne`. `streamExec.finish` capture la référence une fois par itération et emploie la même valeur pour `Err()` et `Done()`. La transition vers la clôture continue à remplacer le contexte d'outil par le parent vivant lorsque la branche correspondante est prise. Les appels qui ont déjà reçu le contexte antérieur gardent leur propre contexte. La protection de cette référence n'établit ni la jonction d'une goroutine d'outil non coopérative ni la synchronisation de tous les autres états du harness.

Le témoin partagé `TestSettlementOnToolOverrunsBudget` utilise un fournisseur simulé, un outil lent et un budget de 100 ms. Il contrôle `ReasonTimeout`, la présence du marqueur de clôture et deux appels modèle. Le fichier contient aussi un scénario d'annulation du parent. Aucun test n'est modifié dans P. La preuve du correctif vient du diff des trois accès. Le message de commit rapporte un détecteur de courses, qui reste hors de la qualification de cette étude. Ce correctif n'est pas présent dans F déclaré par le manifest AX. [P setToolCtx et getToolCtx][diff-p-setter] · [P streamExec.finish][diff-p-finish] · [P execOne][diff-p-exec] · [Test de settlement commun][diff-f-settle]

## Différences d'oracles et décisions de qualification

| Témoin | Différence de conditions et de statut |
|---|---|
| Retry HTTP 503 | Le fichier porte cinq fonctions Test par variante C/F/P/O. C/F/P appellent `doStream` sans client HTTP sur cette fixture. O ajoute le client du serveur de test et conserve les assertions. Lecture complète de l'assertion et oracle partiel dans C/F/P peuvent coexister. La correction du montage ne démontre pas de changement dans la production. |
| Replay opaque | Le témoin des blocs opaques est propre à F/P. Il faut conserver séparément l'assertion sur un thinking vide mais signé et celle sur les données opaques. |
| Responses | Le blob témoin est commun aux quatre pins. L'oracle de flux fourni par ce blob contrôle texte, appel et usage, et ne vérifie pas le résumé de reasoning qu'il fournit. L'oracle synchrone vérifie explicitement le bloc. Cette différence est dans la portée des deux modes. |
| Parité de consignes NOA | Les assertions locales peuvent être lues et qualifiées. La comparaison de texte avec acp-kernel dépend d'un fichier tiers absent ou susceptible de déclencher un Skip. Garder la portée L4 P de cette comparaison. |
| Archives en mémoire | La doublure supporte les oracles des tests consommateurs. Elle ne contient pas d'assertion autonome de durabilité et sa qualification autonome est NA. |

Les différences ci-dessus sont conditionnées aux pins, à l'assemblage et à la branche exercée. L'adoption d'une autre version demanderait de fixer le protocole consommé, les champs ou autorités concernés, le témoin discriminant et l'impact sur la reprise. Les comparaisons Python relèvent des études frameworks et recommandations et ne déterminent aucun choix dans cette référence. [Fixture 503 F][diff-f-retry] · [Fixture 503 O][diff-o-retry] · [Responses, assertions Stream et Complete][diff-f-response]

[diff-ax-mod]: https://github.com/JN13012/ARTEX/blob/becc47a58fa8859274a9fcd5cd9e599173f5445b/go.mod#L1-L83
[diff-f-mod]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/go.mod#L1-L11
[diff-o-mod]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/go.mod#L1-L11
[diff-f-license]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/LICENSE#L1-L11
[diff-c-anthropic]: https://github.com/BaaRai/Norma/blob/70d12d96de11030137b968e7637385fb09529109/llm/anthropic.go#L50-L83
[diff-f-anthropic]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/anthropic.go#L50-L83
[diff-o-anthropic]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/llm/anthropic.go#L52-L84
[diff-f-resume]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/agentcore/agentcore.go#L401-L450
[diff-o-resume]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/agentcore/agentcore.go
[diff-c-reactive]: https://github.com/BaaRai/Norma/blob/70d12d96de11030137b968e7637385fb09529109/noaadapter/compactor.go#L37-L75
[diff-f-reactive]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/compactor.go#L37-L81
[diff-o-reactive]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/noaadapter/compactor.go#L37-L75
[diff-f-view]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/session.go#L176-L237
[diff-f-tier]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/tiering_test.go#L88-L114
[diff-o-tier]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/noaadapter/tiering_test.go#L88-L129
[diff-f-archive]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noa/archive.go#L60-L146
[diff-o-archive]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/noa/archive.go#L60-L146
[diff-f-chain]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/noaadapter/tierchain_test.go#L28-L135
[diff-o-chain]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/noaadapter/tierchain_test.go#L28-L135
[diff-f-pty]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/shell_tools.go#L252-L307
[diff-o-pty]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/tool/shell_tools.go#L252-L307
[diff-f-spill]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/helpers.go
[diff-o-spill]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/tool/helpers.go#L79-L102
[diff-f-subagent]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/subagent/subagent.go#L29-L47
[diff-o-subagent]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/subagent/subagent.go#L29-L41
[diff-f-web]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/webfetch.go#L23-L148
[diff-o-web]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/tool/webfetch.go#L22-L98
[diff-c-search]: https://github.com/BaaRai/Norma/blob/70d12d96de11030137b968e7637385fb09529109/tool/websearch.go#L104-L142
[diff-f-search]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/tool/websearch.go#L113-L167
[diff-o-guard]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/tool/task.go#L495-L568
[diff-o-measure]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/tool/mem_linux.go#L45-L147
[diff-o-bash]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/tool/bash.go#L133-L152
[diff-p-setter]: https://github.com/BaaRai/Norma/blob/ab72477cc131c52c93dc843f4513c8e280a821c8/harness/query.go#L282-L294
[diff-p-finish]: https://github.com/BaaRai/Norma/blob/ab72477cc131c52c93dc843f4513c8e280a821c8/harness/streaming.go#L161-L185
[diff-p-exec]: https://github.com/BaaRai/Norma/blob/ab72477cc131c52c93dc843f4513c8e280a821c8/harness/tools.go#L94-L111
[diff-f-settle]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/harness/timeout_settle_test.go#L38-L74
[diff-f-retry]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/retry_config_test.go#L65-L82
[diff-o-retry]: https://github.com/Autumn-27/Norma/blob/d79faab3c2ae4dd27484f7f9934449edd3196bf5/llm/retry_config_test.go#L65-L83
[diff-f-response]: https://github.com/BaaRai/Norma/blob/6f8b270a424f028cd4657b6a91dd92277b13163b/llm/openai_responses_test.go#L39-L107
