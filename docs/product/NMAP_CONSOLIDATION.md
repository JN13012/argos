# M4.3d.1.5 — Consolidation du lecteur Nmap étendu

**Consultation sur archives synthétiques, en attente de validation.**
M4.3d.1.4 est validé sur son périmètre hors ligne. Le lecteur en arbre
est la référence de consultation. La CI de départ est verte pour Python
3.12, Python 3.14 et le frontend sur
`eaa24b2b1f39693835452d4a410d60a1b47d5a80`.
[Qualification M4.3d.1.4](NMAP_EXTENDED_XML_QUALIFICATION.md) ·
[CI du commit de départ](https://github.com/JN13012/argos/actions/runs/46667687398)

La [revue M4.3d.1.6](NMAP_COVERAGE_REVIEW.md) reprend les écarts de
lecture, la parité entre mission et archive et les critères de clôture.

## Interfaces de consultation

Le CLI restitue la projection versionnée complète d’un reçu à la fois.
L’opérateur fournit une copie SQLite quiescente, une racine privée,
l’identité de l’archive, l’identifiant de mission, l’identifiant de job
et l’empreinte du reçu. Le chemin de la base doit être relatif à cette
racine. L’empreinte est celle du reçu de base, telle qu’affichée par la
vue de consultation existante.

```bash
argos data archive-nmap-receipt --root "$ARCHIVE_ROOT" --db jobs.sqlite3 \
  --archive-id "$ARCHIVE_ID" --mission-id "$MISSION_ID" --job-id "$JOB_ID" \
  --receipt-sha256 "$RECEIPT_SHA256"
```

La sortie JSON du CLI peut contenir des noms, adresses, produits, CPE
et données de topologie issus de la cible. Elle est destinée au même
périmètre privé que la copie de l’archive. Les octets XML et stderr
restent dans le store propriétaire.
[Commande](../../argos/archive_cli.py) ·
[Projection](../../argos/backend/attack/pentest/nmap_extended.py)

L’API Results expose un résumé expurgé via
`GET /api/v1/results/{source_id}/missions/{mission_id}/evidence/nmap/{job_id}/extended`,
avec `receipt_sha256` obligatoire. Activer explicitement la consultation
sur une source configurée avec `nmap_archive`. Le modèle suivant utilise
des identifiants fictifs.

```json
{
  "lab": {
    "label": "Copie synthétique",
    "database": "/chemin/prive/archive/jobs.sqlite3",
    "nmap_archive": {
      "archive_id": "00000000-0000-0000-0000-000000000001",
      "missions": ["00000000-0000-0000-0000-000000000002"]
    }
  }
}
```

Ce bloc est un sous-ensemble de `ARGOS_RESULT_SOURCES`. La liste limite
le nouveau résumé à des missions explicitement admises et relève de
la configuration opérateur de l’API locale. La vue de mission indique
`extended_url` lorsque le job et son empreinte figurent dans son propre
périmètre. Une ancienne preuve détachée de son job reste visible via la
consultation historique et ne reçoit pas de lien étendu.

Le résumé rend les états des ports et leur provenance, les compteurs
d’agrégats, les ports non attribués, la confiance de service et les
nombres d’adresses, noms, CPE, candidats OS et sauts présents dans la
projection. Il restitue aussi les diagnostics bornés, l’état de capture
et le lien au reçu. Les valeurs d’identité de cible et les textes XML
ne figurent pas dans ce résumé. L’API garde l’en-tête `Cache-Control: no-store`.
[Configuration](../../argos/backend/core/config.py) ·
[Route](../../argos/backend/api/routes/results.py) ·
[Résumé](../../argos/backend/attack/pentest/nmap_consultation.py)

## Intégrité et frontières

Les deux interfaces utilisent le même lecteur d’archive propriétaire
en lecture seule. La base et son répertoire doivent être privés et
détenus par l’UID courant, sans liens ni fichiers auxiliaires SQLite.
Le lecteur vérifie l’appartenance du job à la mission avant de lire les
preuves. Une autre mission reste exclue même si le même opérateur
dispose d’un grant pour les deux. Une empreinte divergente du reçu ou
une preuve altérée fait échouer la consultation.

La projection associe l’empreinte XML et le reçu historique aux
sélecteurs du document. La règle versionnée d’attribution agrégée
référence le plan de lecture et les ports explicites écartés. Les
diagnostics des documents incomplets restent distincts des
observations. Observability et Data Lifecycle continuent d’exposer
les références existantes au reçu. La lecture étendue s’effectue à la
demande et ne crée aucune source journalisée ou dépendance de
restauration. Les copies synthétiques de qualification contrôlent
empreintes, octets SQLite, références inchangées et absence d’auxiliaires.
[Contrat d’archive](../../argos/backend/core/observability/journal.py) ·
[Tests des interfaces](../../tests/test_nmap_archive_consultation.py)

## Champs XML encore ignorés

Inventaire par comparaison du lecteur actuel avec la
[DTD Nmap](https://nmap.org/book/nmap-dtd.html). Les éléments ignorés
peuvent rester dans la preuve brute si elle les contient.

| Famille | Champs ou sections encore hors projection |
| --- | --- |
| NSE | `prescript`, `hostscript`, `postscript` et scripts rattachés aux ports. Identifiants, attribut `output`, texte et arbres imbriqués `table` / `elem`. La fixture de consultation confirme l’absence de restitution de ce contenu. Un inventaire éventuel reste un sujet de lecture hors ligne. |
| En-tête et progression | `scanner`, `args`, `startstr`, `profile_name`, `scanflags`, verbosité et débogage. Sections `target`, `hosthint`, `taskbegin` et `taskend`. Identifiant de tâche, temps restant et estimation de fin dans la progression. |
| Hôte et états | Horaires et commentaire d’hôte, `smurf`, TTL et adresse de la raison, informations propriétaires de port, `uptime`, séries de séquences et statistiques de temps. |
| Service et OS | Métadonnées RPC, OS ou type d’appareil déclarés par le service, empreinte brute de service, `portused`, ligne de correspondance OS et empreinte brute OS. |
| Fin et annexes | Texte de résumé ou erreur du producteur, horaire mis en forme, sortie interactive intégrée et extensions XML inconnues. |

Les champs ci-dessus ne sont ni validés sémantiquement ni transformés
en constats. La lecture du document reste bornée même pour un champ
ignoré. Le lecteur projette une première occurrence pour les
sous-sections à lecture singulière telles que `trace` et `distance`.

## Bilan de maturité

| Statut | Périmètre |
| --- | --- |
| Existant | La voie Nmap supervisée reste limitée au plan TCP et aux preuves bornées. Ses [essais de cartographie réseau](NETWORK_RECON.md) conservent leur portée historique. |
| Implémenté | Lecture en arbre d’un reçu archivé, sortie complète du CLI, résumé expurgé et opt-in de l’API avec un lien depuis le reçu. |
| Qualifié sur synthétiques | Parité des reçus et références, restitution de la provenance explicite et agrégée, filtrage de texte, accès refusé ou empreinte divergente. La qualification M4.3d.1.4 couvre le modèle et les diagnostics sur son corpus. |
| Expérimental | Lecteur incrémental conservé pour comparaison hors ligne. Les interprétations CPE, OS et topologie décrivent le producteur sur le corpus prévu et restent des indices. |
| Restant | NSE et autres champs ci-dessus, consultation de documents externes hors reçus et formats secondaires, validation sur des archives représentatives autorisées. Le profil de charge multi-lecteurs et une éventuelle persistance demandent une décision distincte. |

## Reconstruction et persistance

Le [banc d’archives](../../benchmarks/recon_v2/nmap_archive.py) mesure
une relecture chaude de SQLite synthétique avec vérification du reçu,
arbre XML, projection et sérialisation JSON, pour les sorties CLI et
API. Les mesures excluent démarrage CLI, transport HTTP et réponse ASGI.
L’empreinte de sortie doit rester stable à chaque lecture. Le banc
contrôle que les octets de chaque base restent inchangés.

Trente répétitions par cas et par vue, après les suites, sur un CPU
logique d’un AMD Ryzen 7 7735HS sous Linux WSL2 x86_64. Le témoin
« reçu seul » ouvre l’archive et vérifie les preuves dans le même
périmètre. Il situe le coût plancher d’une lecture qui doit rester
vérifiable, y compris si une projection est conservée à l’avenir.

| Python | Charge | XML / projection CLI / résumé API (octets) | Reçu seul médiane / p95 (ms) | CLI médiane / p95 (ms) | API médiane / p95 (ms) |
| --- | --- | ---: | ---: | ---: | ---: |
| 3.12.15 | Fixture épinglée | 640 / 4499 / 2137 | 0.685 / 1.054 | 1.242 / 1.815 | 1.201 / 1.660 |
| 3.12.15 | 32 ports | 2081 / 14090 / 8316 | 0.906 / 1.505 | 2.149 / 3.242 | 2.014 / 3.017 |
| 3.12.15 | Près du plafond d’éléments | 501081 / 14145 / 8369 | 1.960 / 2.385 | 110.129 / 128.571 | 111.082 / 137.722 |
| 3.14.6 | Fixture épinglée | 640 / 4499 / 2137 | 0.641 / 0.939 | 1.200 / 1.721 | 1.127 / 1.566 |
| 3.14.6 | 32 ports | 2081 / 14090 / 8316 | 0.837 / 1.330 | 1.811 / 2.088 | 1.799 / 2.734 |
| 3.14.6 | Près du plafond d’éléments | 501081 / 14145 / 8369 | 2.030 / 2.477 | 98.657 / 111.582 | 96.426 / 125.523 |

Les empreintes de sortie concordent entre versions Python. Le p95
du cas à 32 ports reste sous 3,3 ms pour les deux vues. Le cas
artificiel proche du plafond approche 138 ms au p95. Sa charge vient
de l’analyse XML et se retrouve dans les deux vues malgré des sorties
courtes. Le document synthétique dense déclare `addrtype` explicitement
pour rester compatible avec le parseur historique, qui le requiert.

La consolidation retient **la reconstruction à la demande** pour
la consultation individuelle. Le corpus laisse le coût des lectures
concurrentes et le bénéfice réel d’un cache ouverts. La persistance
impliquerait notamment une nouvelle version d’artefact, sa rétention
et la vérification des liens à la source lors de la restauration.
Réexaminer ce compromis si une charge représentative montre un coût
répétitif significatif. Le banc ne fournit pas de seuil de production.

## Vérifications

```bash
taskset -c 4 python -m benchmarks.recon_v2.nmap_archive
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
git diff --check
```

| Contrôle | Résultat |
| --- | --- |
| Lecture, interfaces et compatibilité ciblées | 83 réussites sur Python 3.14.6. |
| Suite Python 3.12.15 | 1 602 réussites, 122 ignorés. |
| Suite Python 3.14.6 | 1 602 réussites, 122 ignorés. |
| Ruff, formatage, Pyright, liens locaux, `git diff --check` | Réussite. |

Les mesures et tests dédiés utilisent uniquement des copies créées
pour le protocole et des entrées synthétiques. Les essais hôte
optionnels et la qualification d’exécution réseau sont hors lot.
