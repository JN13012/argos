# M4.3d.0-D — Inventaire et simulation du cycle de vie

Implémentation locale sur `feat/m4-recon-coverage` à partir de
`24bbd63`. Les contrats de référence figurent dans la
[conception](OBSERVABILITY_LIFECYCLE.md) et l’[ADR 0008](adr/0008-observability-lifecycle.md).
D a été validé fonctionnellement sur son périmètre testé. Le SHA
`6a95a77` a passé Python 3.12, Python 3.14 et les tests frontend/navigateur.
[CI GitHub Actions](https://github.com/JN13012/argos/actions/runs/46449245409)

## Commandes

```bash
argos data inventory
argos data inventory --mission-id "$MISSION_ID"
argos data inventory --root "$ARCHIVE" --mission-id "$MISSION_ID" \
  --db missions.sqlite --journal review.sqlite --artifact reports/evidence.json
argos data simulate --as-of 2026-11-30T00:00:00Z > plan.json
argos data verify-plan < plan.json
```

La racine par défaut suit `ARGOS_DATA_HOME`. L’inventaire opère avec l’UID
effectif. La racine doit appartenir à cet UID et avoir des permissions
privées. Chaque invocation autorise une racine. Une archive, un ancien home,
ou un stockage configuré séparément pour Memory ou Ollama se déclare avec
`--root`. Les options `--db`, `--journal` et `--artifact` sont répétables
et désignent des chemins relatifs à cette racine. Leur présence restreint la
lecture aux sources déclarées et aux éventuels auxiliaires SQLite. Les copies
situées dans une racine explicite sont traitées comme historiques. Pour une
racine de données d’exploitation personnalisée, utiliser `ARGOS_DATA_HOME`.

La vue UID inventorie les zones connues de la racine de données. Une vue de
mission sous cette racine sélectionne par défaut `missions/missions.sqlite3`
et, si disponible, la mémoire canonique de cet UID et de cette mission.
Déclarer ses sources pour une vue de mission sous `--root`. Cette vue expose
des objets logiques attribuables à la mission, avec les exports W6 explicitement
sélectionnés. La taille et l’empreinte physiques d’un store partagé sont
réservées à la vue UID. La sortie conserve en clair les composants
structurels autorisés par liste positive. Les autres composants deviennent des identifiants
opaques préfixés par `@`. Les documents et commandes restent locaux.

Le JSON contient les entrées, les arêtes de dépendance et leurs motifs,
l’identifiant d’inventaire et sa génération. Les champs inconnus sont nuls
ou portent un motif explicite. Un `read` reconnu décrit un format identifié.
Un `read` vérifié demande l’invariant du lecteur propriétaire sur l’objet.
Un marqueur, une version de schéma ou une chaîne valide en interne ne suffit
pas à attribuer le dernier writer ou établir la complétude historique. Une
référence enregistrée désigne une liaison présente dans la source. Son
empreinte peut rester à vérifier ou différer de la cible actuelle.

La simulation version 1 lie sa génération d’inventaire, la politique, l’UID,
la date de référence, les identifiants, les dépendances, les protections,
les motifs et les tailles. La vérification recalcule SHA-256 sur le JSON
canonique sans `id` ni `sha256`. Les clés sont triées, les séparateurs sont
`,` et `:` sans espaces et les caractères non ASCII sont échappés. Cette
vérification porte sur l’intégrité du document. Pour vérifier sa correspondance
avec les sources actuelles, relancer la simulation avec les mêmes paramètres. Le
plafond d’entrée de `verify-plan` est de 64 Mio par défaut. Au besoin,
`--max-bytes` autorise un plafond jusqu’à 256 Mio par invocation.

Ajouter `--policy-stdin` pour lire les épingles et les attestations d’activité
fournies par l’opérateur. Les raisons d’épingle sont `retention`,
`open_anomaly`, `reproducibility` et `customer_commitment`.

```json
{
  "schema_version": 1,
  "pins": [],
  "test_missions": [
    {
      "mission_id": "3efec7e6-443e-45b7-8186-e25e50c6890b",
      "last_activity": "2026-10-31T00:00:00Z"
    }
  ]
}
```

Une épingle comporte `object_id` issu de l’inventaire, `author` sous
forme d’UUID, `reason` et `recorded_at` avec fuseau. L’entrée est
une déclaration fournie pour cette simulation. La politique v1 émet
`review_retention` au seuil de 30 jours pour une mission de test
terminée ou révoquée dont la classe et l’activité sont déclarées et
dont les protections applicables sont levées. La date la plus récente
connue est utilisée. Les plans estiment zéro octet récupérable et tous
leurs objets portent le blocage `removal_disabled`.

## Frontière de lecture et limites

- Sous Linux x86-64 et AArch64, la résolution complète sous le descripteur
  de racine utilise `openat2`. Les liens symboliques, montages descendants,
  liens physiques multiples, types de fichier spéciaux et autres UID
  sont exclus. Un changement détecté de racine ou de répertoire
  invalide la consultation. Aucune lecture dégradée sur une plateforme
  qui ne fournit pas cette résolution. Les essais ont été réalisés sur x86-64.
- Les lecteurs SQLite reçoivent une copie en mémoire, avec requêtes en lecture
  seule. La source reste ouverte en lecture seule pendant une copie
  vérifiée, sans mise à jour de l’atime. Le verrou de lecture non bloquant
  détecte un writer SQLite en cours. La présence de WAL, SHM, journal ou
  d’un mode de journal non attesté bloque l’interprétation de la source
  principale. La taille maximale d’une copie SQLite est de 64 Mio.
- Les adaptateurs vérifient les transitions et preuves disponibles avec
  les lecteurs Web/Pentest/Recon, les journaux et la chaîne mémoire, et
  le contrat de collection Knowledge. Les rapports W6 et inventaires
  de sauvegarde historiques fournissent des liaisons enregistrées.
  Les tailles physiques, l’appartenance et les états inconnus
  restent visibles pour les formats opaques. Les autres bases de banc
  sous `qualification/` restent au niveau fichier par défaut et peuvent
  être sélectionnées explicitement.
- Les risques HTTP pré-C.2 sont l’écrêtage global des refus et la
  finalisation sans mesure. Le marqueur de rétention ne prouve pas la
  complétude. Les risques Recon pré-C.2 sont un instantané modifié
  sans révision et un parcours sans tête. Une tête discordante est
  incohérente et une tête manquante laisse l’historique non attesté.
  Aucune exécution d’un writer historique sur les archives.
- Les chemins historiques enregistrés restent des références et
  les destinations hors racine restent non résolues. Les alias et les identités
  dérivent d’une seule racine et ses fichiers visibles. Deux inventaires D
  ne fournissent pas une table commune de résolution. Un identifiant
  métier identique entre racines peut désigner des copies divergentes.
  Les déclarations de dépendance d’un paquet doivent donc qualifier
  explicitement chaque origine et conserver les liens inconnus. Les tailles des
  lignes logiques SQLite ne sont pas imputées aux fichiers partagés.
  Les attestations exactes de binaires, la fermeture multi-racines, le
  cas de retour binaire sur copie et la qualification de la garde
  d’ouverture externe restent à établir. La campagne du lot D porte
  sur la lecture, l’expurgation et la simulation.

## Qualification du 30 novembre 2026

| Vérification | Périmètre observé |
| --- | --- |
| Mutation des sources | Test sur octets, atime, mtime, ctime, fichiers auxiliaires et inventaires répétés. En archives, vérification des manifestes épinglés avant et après les inventaires. |
| Racine et cloisonnement | Liens symboliques et physiques, chemin absolu ou traversant, remplacement d’un parent après inspection, propriétaire étranger simulé et mémoire sous un autre UID. La vue d’une mission reste identique après modification d’une autre mission du store et les canaris de chemins et de payloads sont absents. |
| Knowledge et revue | Une collection de mission et une citation de revue vérifiées sur fixture, avec contrôle du canari, de l’isolement de la seconde mission et des octets des deux bases. |
| SQLite | Verrou d’un writer synthétique, rollback journal, WAL et SHM présents, puis base WAL fermée sans auxiliaires. Le lecteur propriétaire est exclu sur chacun de ces cas. |
| Protections et compatibilité | Épingle, activité, interruption, état inconnu, rapport et preuve indisponible, absence de tête Recon, divergence de snapshot, refus HTTP historique et finalisation sans mesure. Plan vérifié, plan altéré rejeté, seuil de 30 jours traité en suggestion. |
| Témoins historiques | **311 empreintes par emplacement**, soit 135 M2.7 et 176 M2.7.1. **12 missions**, 1 577 entrées et 4 969 dépendances de cycle de vie par emplacement. Chaque vue de mission a été lue deux fois par emplacement et par version Python. Les inventaires et plans correspondent à date figée. Les plans conservent toutes les entrées de ces archives. |
| Lecteurs C.1/C.1.1/C.2 | **872 événements et 1 469 références vérifiées distinctes** par emplacement. Signatures par mission identiques aux lecteurs propriétaires et aux témoins conservés. Les signatures de la sortie normalisée et de l’export complet concordent avec C.2. |

Les vérifications ont utilisé les [manifestes épinglés](../../benchmarks/recon_v2/corpus.json)
dans les deux emplacements historiques privés. Pour rejouer la comparaison
sur un emplacement autorisé, définir `ARCHIVES` puis utiliser les mêmes
commandes sur l’autre emplacement.

```bash
python -B -m benchmarks.recon_v2.observability --archives "$ARCHIVES" --mode baseline
python -B -m benchmarks.recon_v2.observability --archives "$ARCHIVES" --mode federated
python -B -m benchmarks.recon_v2.observability_performance --archives "$ARCHIVES" \
  --mode traversal --operation common --repeats 1 --verify
python -B -m benchmarks.recon_v2.observability_performance --archives "$ARCHIVES" \
  --mode traversal --operation complete --repeats 1 --verify
python -B -m pytest -q tests/test_lifecycle.py tests/test_lifecycle_policy.py
python -B -m pytest -q -o faulthandler_timeout=30
```

L’essai sur la racine par défaut a recensé 27 578 entrées et 58 272
dépendances. Le CLI a vérifié le SHA-256 du plan de 44 944 447 octets
produit à partir de cette racine. Le contrôle du lot sur les archives a
donné les mêmes décomptes sous Python 3.12 et 3.14.

Les premiers essais réguliers ont été interrompus sur une attente AnyIO
dans le sandbox. Sur l’hôte, le premier essai Python 3.12 a révélé un
chemin d’installation de test absent et un échec de budget dans un
test navigateur. Une relance avec un masque de permissions trop restrictif
a également faussé deux fixtures. Le chemin d’installation a été corrigé
dans l’environnement temporaire et les suites ont été relancées
séquentiellement avec le masque `022`.

| Contrôle final | Résultat |
| --- | --- |
| Python 3.12.15, suite régulière | 1 507 réussites, 122 ignorés |
| Python 3.14.6, suite régulière | 1 507 réussites, 122 ignorés |
| Tests du lot D, sur les deux versions | 12 réussites |
| Ruff lint et format, Pyright, liens locaux, `git diff --check` | Réussite |

Les campagnes réseau et d’isolation hôte optionnelles restent distinctes
de cette qualification.
