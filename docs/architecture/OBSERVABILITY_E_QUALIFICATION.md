# M4.3d.0-E — Archives, sauvegardes et restauration isolée

Lot développé sur `feat/m4-recon-coverage` depuis `6a95a77`. La CI de
ce SHA est terminée avec succès pour Python 3.12, Python 3.14 et le
frontend/navigateur. Le lot D est accepté sur son périmètre testé.
[CI du lot D](https://github.com/JN13012/argos/actions/runs/46449245409)

## Commandes

Le workspace est un répertoire privé existant, détenu par l’UID effectif,
avec des permissions de type `0700`. Pour une capture, il est extérieur à
chaque racine source. Les alias relient une déclaration aux racines
explicitement autorisées pour la commande.

```bash
revision=$(git rev-parse HEAD)
argos data archive-export --workspace "$ARCHIVES" --revision "$revision"
argos data archive-capture --workspace "$ARCHIVES" \
  --source "mission=$MISSION_ROOT" < declaration.json
argos data archive-verify --workspace "$ARCHIVES" --id "$MANIFEST_ID"
argos data archive-restore --workspace "$ARCHIVES" --id "$MANIFEST_ID" --into essai
```

Exemple de déclaration privée pour une base fermée. Renseigner le SHA
complet de l’origine. L’opérateur déclare la fermeture de ce périmètre
et renseigne les références exigées par ses lecteurs.

```json
{
  "schema_version": 1,
  "kind": "restorable_package",
  "origin_revision": "6a95a77f7a671dc6e78315a95f3f2efe8bb68962",
  "closure": "declared_complete",
  "files": [
    {"path": "mission/missions.sqlite", "format": "sqlite", "role": "evidence"}
  ],
  "dependencies": [],
  "exclusions": [],
  "protected_ids": []
}
```

Chaque dépendance comporte `source`, `destination`, `kind` et
`expected_sha256`, l’empreinte du fichier destination. Elle peut lier
des alias distincts déclarés avec des options `--source` répétées.
Chaque exclusion comporte `path` et un code `reason`. Un paquet
restaurable exige toutes les cibles déclarées et leurs empreintes.
Une sauvegarde à fermeture `indeterminate` peut garder
`destination: null` et une empreinte indisponible. Sa restauration
est bloquée même si ses fichiers passent les contrôles d’intégrité.

L’inventaire D traite une racine par invocation et produit ses propres
identifiants et chemins expurgés. La jointure de deux inventaires D
peut rapprocher des copies divergentes. E vérifie les liaisons du
manifeste à partir de leurs alias et empreintes, avec les protections
déclarées dans `protected_ids` et les fichiers d’autorité sélectionnés.
La découverte exhaustive des relations multi-racines demeure
indéterminée. `verify-plan` lit 64 Mio au plus par défaut, avec un
plafond explicite jusqu’à 256 Mio. Le plan témoin de 44 944 447 octets
du lot D a été vérifié après ce changement.

## Contrat v1 et garanties

| Profil | Contenu et effet |
| --- | --- |
| `logical_export` | Projection expurgée du lecteur d’inventaire. Le paquet est destiné à la consultation et sa restauration est bloquée. |
| `restorable_package` | Fichiers, exclusions et dépendances avec fermeture déclarée. La vérification détecte une cible manquante ou une empreinte discordante. |
| `authority_backup` | Copie privée avec au moins un fichier de rôle `authority`. Elle garde l’état de fermeture déclaré, y compris indéterminé. La garde et la redondance dépendent de la destination opérateur. |

Le SHA-256 canonique du manifeste nomme `package-<id>`. Le manifeste
porte le format, le profil, le commit déclaré, les chemins qualifiés
par alias, les permissions source, les rôles, les protections, les
exclusions, les dépendances et les vérificateurs. Chaque membre porte
sa taille et son empreinte avant et après encodage. La commande vérifie
ce SHA-256 contre l’identifiant explicite de l’opérateur. La confiance
dans cet ancrage relève de sa garde. Les chemins du manifeste sont
privés et peuvent contenir des noms d’origine.

Les fichiers sont lus par blocs et confinés par des descripteurs.
Les bases SQLite fermées au format rollback sont verrouillées en
lecture pendant la capture et copiées octet pour octet. Un verrou
d’écriture concurrent, le mode WAL et les auxiliaires SQLite rendent
la capture de cette base indisponible. Les copies qualifiées passent
`integrity_check` et `foreign_key_check`. Les fichiers opaques
sont conservés avec leur format déclaré. La limite v1 est de
1 024 fichiers et 32 Gio pour chacun des totaux brut et encodé.
L’extraction gzip s’arrête à la taille brute annoncée plus le contrôle
de dépassement. La limite de manifeste est de 4 Mio.

Les reçus `catalog/<id>/` consignent `created`, `verified`,
`restore_tested` et `failed` en append-only. La publication du
paquet et celle de la restauration utilisent des renommages atomiques
sans remplacement. Une restauration réussie crée uniquement le
répertoire `isolated-<nom>`. Ses fichiers sont à `0400` et ses
répertoires à `0500`. Ces copies restent hors des résolveurs du
runtime, de Memory et de Knowledge. Après coupure, un staging caché
peut subsister. Une nouvelle invocation repart du paquet vérifié
vers un emplacement libre. L’état `restore_tested` atteste la
matérialisation et les vérifications du manifeste et des bases.
La parité des lecteurs propriétaires est qualifiée séparément
sur les témoins ci-dessous.

Les propriétés de garde hors hôte, de chiffrement et de clé séparée
restent hors de cette qualification locale. La preuve Landlock
porte sur les processus supervisés du banc. Un opérateur du même UID
gardant la main sur les fichiers peut changer leurs modes.
Le test Memory compare une copie antérieure à un oubli à la tête
courante gardée hors copie. Le lecteur propriétaire refuse cette
tête ancienne. La copie postérieure conserve l’oubli et la version
Knowledge est lisible à l’identique. La conciliation de sauvegardes
Memory potentiellement antérieures à un oubli reste une opération
distincte avant remise en usage.

## Vérifications sur copies

| Contrôle | Résultat observé |
| --- | --- |
| Sources et relances | Deux restaurations par format et emplacement avec mêmes octets. Aucune mutation détectée par les contrôles d’octets et de métadonnées sur les fixtures. Refus d’une destination déjà occupée. |
| Bornes et erreurs | Fichier lié, auxiliaires et writer SQLite, lien hors racine, dépendance manquante, corruption du contenu encodé, dépassement à la décompression, injection ENOSPC et mort réelle du processus avant publication. La relance utilise un emplacement isolé intact. |
| M2.7/M2.7.1 | **311 empreintes par emplacement** avant et après. Sur chacun, **12 missions, 872 événements et 1 469 références vérifiées** concordent avec les lecteurs propriétaires et les témoins C.1/C.1.1/C.2. |
| W6 et M4.3c | Six triplets W6 couverture/constats/index des preuves identiques par emplacement. Les snapshots propriétaires de revue, dont ceux qui reconstruisent les projections et liens Recon, sont identiques pour les douze missions. |
| M3.5.10 | Six restitutions V2 conservées sur trois archives, deux régimes. Dans les deux jeux de robustesse, les deux absences de tentative V2 terminée et le rejet d’une preuve source incohérente sont préservés. Les vérifications passent par les lecteurs de restitution sans fournisseur et sans rejeu. |
| Autorité et Knowledge | Une version Knowledge relue via le store propriétaire sur les copies. L’oubli Memory reste visible après restauration avec la tête courante et la copie antérieure est rejetée contre cette tête. |

### Retour aux writers pré-C.2

Les appels de persistance de `e0c9b99` ont été exécutés dans des
processus séparés, sur des copies synthétiques. Les versions
Python 3.12 et 3.14 donnent les mêmes verdicts. Dans chaque cas,
Landlock ABI 7 bloque le writer sur une autre copie avec un lecteur
SQLite concurrent. Aucune mutation ni création d’auxiliaire sur
ces copies gardées.

| Cas | Résultat après passage de l’ancien writer sur une copie jetable |
| --- | --- |
| Rétention HTTP | 1 002 refus initiaux répartis sur deux missions, puis 1 000 après insertion par l’ancien writer. Le lecteur courant maintient l’historique indéterminé hors de l’ancrage de qualification. |
| Fin HTTP | Reçu terminal valide et mesure absente. Une fin témoin C.2 dans la même fixture conserve sa mesure. |
| Mise à jour Recon | Instantané effectivement changé, tête antérieure. Le lecteur de révisions signale la divergence. |
| Nouveau run Recon | Instantané lisible et absence de tête pour le nouveau run. La chaîne du run témoin reste vérifiée. |

### Pilote SQLite par mission

Le banc extrait une tranche à partir d’une base restaurée. Il conserve
les identifiants, les lignes liées, les empreintes et les compteurs
historiques partagés. L’extraction s’effectue dans une transaction
sur copie avec contrôle des relations explicites et des liaisons de
portée connues. Le catalogue de 12 288 octets recense l’identifiant
de mission et le résultat du pilote. Le stockage partagé reste l’autorité.

Six missions sur douze passent la parité du pilote, dans chacun des
deux emplacements. Les six autres référencent un parcours Recon
rattaché à une autre mission. Le premier essai d’extraction a perdu
cette résolution dans le lecteur d’application. Le pilote final
détecte le lien et bloque la construction avant publication de la
base isolée. La parité reste totale pour la restauration des stores
partagés. La base par mission n’est qualifiée que pour les cas dont
la fermeture a été vérifiée.

## Coûts observés

Une observation par format et emplacement sous Python 3.14,
sur tmpfs Linux. Les intervalles ci-dessous couvrent les deux
emplacements, avec les coûts par phase du même processus.
La mémoire est le pic RSS de l’ensemble du banc, y compris les
lectures métier. Ce sont des mesures descriptives.

| Format | Paquet sur disque | Capture durée / CPU | Vérification durée / CPU | Restauration durée / CPU | Pic RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| `plain` | 7 658 021 o | 35,5–40,2 / 35,5–40,2 ms | 46,6–56,9 / 46,6–56,9 ms | 40,6–46,5 / 40,6–46,5 ms | 60 588–60 680 Kio |
| `gzip` | 895 353 o | 231,9–247,0 / 231,9–247,0 ms | 74,3–82,9 / 74,3–82,9 ms | 66,6–70,6 / 66,5–70,6 ms | 60 636–60 804 Kio |

Les originaux SQLite cumulent 7 655 424 octets. Les six bases
par mission admissibles totalisent 1 974 272 octets et ont pris
environ 76–79 ms de CPU à construire par essai. Ce volume couvre
uniquement les cas admissibles. Le profil local prend `plain` par
défaut pour le coût de capture et de vérification observé. `gzip`
reste disponible pour une conservation plus compacte.

Un fichier opaque de 128 Mio, moitié aléatoire et moitié nul,
a produit 67 282 273 octets encodés. La capture a pris 3,31 s
de durée et de CPU, la restauration 0,77 s, pour un pic RSS de
25 972 Kio. Le fichier restauré a la même empreinte. L’étude de
la contention, la tenue sur support durable et les distributions
de coût restent à qualifier en F.

## Rejouer les contrôles

```bash
git archive e0c9b99 argos | tar -xf - -C "$LEGACY_TREE"
python -B -m benchmarks.recon_v2.lifecycle_rollback \
  --legacy-tree "$LEGACY_TREE" --workspace "$WORKSPACE"
python -B -m benchmarks.recon_v2.lifecycle_pilot \
  --archives "$WITNESSES" --workspace "$WORKSPACE" \
  --encoding plain --pilot --revision "$revision"
python -B -m benchmarks.recon_v2.lifecycle_review \
  --database "$MISSION_DB" --journal "$REVIEW_DB" \
  --workspace "$WORKSPACE" --revision "$revision"
python -B -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
git diff --check
```

Exécuter le pilote pour chaque emplacement et répéter avec
`--encoding gzip`. Le banc de revue accepte plusieurs `--journal`
associés à une base, ou `--source` avec le répertoire complet du
témoin de robustesse. Les tests hôte optionnels restent distincts
de ces suites régulières.

| Contrôle final | Résultat |
| --- | --- |
| Python 3.12.15, suite régulière | 1 521 réussites, 122 ignorés |
| Python 3.14.6, suite régulière | 1 521 réussites, 122 ignorés |
| Ruff lint et format, Pyright, liens locaux et `git diff --check` | Réussite |
