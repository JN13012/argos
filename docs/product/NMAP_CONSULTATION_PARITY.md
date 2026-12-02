# M4.3d.1.9 — Parité de consultation Nmap entre missions et archives

**Qualification sur fixtures et reçus synthétiques soumise à validation.**
M4.3d.1.8.2 est validé hors ligne et ses seuils approuvés sont satisfaits.
Le commit de départ `48bc21973fb3f78ddf5734c3937065476e9ab691` passe
les jobs Python 3.12, Python 3.14 et frontend/navigateur.
[CI du commit de départ](https://github.com/JN13012/argos/actions/runs/46854243305) ·
[Bilan des seuils .1.8.2](NMAP_UNIFIED_READER_READINESS.md)

## Contrat et droits de consultation

L’API Results expose la même route de consultation étendue pour les deux
origines. L’empreinte de reçu est obligatoire et la vue de mission indique
le lien si le job et son reçu concordent avec la preuve déjà vérifiée.

```text
GET /api/v1/results/{source_id}/missions/{mission_id}/evidence/nmap/{job_id}/extended?receipt_sha256={sha256}
```

| Origine dans Results | Autorisation de consultation | Lecture SQLite | Provenance de la réponse |
| --- | --- | --- | --- |
| Source de mission | Opt-in opérateur `nmap_missions` sur la source configurée. La mission doit exister dans ce snapshot et le job lui appartenir. | Connexion `mode=ro`, `query_only=ON`, transaction unique. SQLite lit la version validée, y compris via son journal WAL. | `nmap.mission_summary` v1, `source_id`, mission, job, empreintes de reçu et de XML. |
| Archive | Opt-in opérateur `nmap_archive`, avec identifiant d’archive et missions admises par `ArchiveGrant`. Le job doit appartenir à la mission. | Copie quiescente privée, mode immuable, contrôles de chemin, propriétaire et absence de fichiers auxiliaires, puis contrôle de stabilité. | `nmap.archive_summary` v1, `archive_id`, mission, job, mêmes empreintes pour le même reçu. |
| Sans opt-in ou en dehors de la liste de la source | Consultation étendue refusée. Aucun lien étendu publié. | Aucune ouverture par cette consultation. | HTTP 404. |

Exemple de configuration pour une source de mission dans
`ARGOS_RESULT_SOURCES`.

```json
{
  "mission-results": {
    "label": "Résultats de mission",
    "database": "/chemin/approuve/argos.sqlite3",
    "nmap_missions": ["00000000-0000-0000-0000-000000000001"]
  }
}
```

Une source choisit l’un des deux modes. Le serveur refuse une configuration
qui associe `nmap_archive` et une liste non vide `nmap_missions` pour la
même source. La liste s’applique à chaque demande dans la configuration
du serveur. Elle se retire en désactivant l’opt-in ou en retirant l’UUID.
Le mandat d’exécution d’une mission et sa révocation sont des états
distincts des droits de consultation historique. La configuration
borne les missions consultables pour les appelants ayant accès à
Results. L’identité de ces appelants relève de la protection du
déploiement, comme pour les autres routes Results.
La vue de l’API conserve la liste de champs expurgés et l’en-tête
`Cache-Control: no-store`. Le CLI privé conserve son contrat d’archive.

[Route Results](../../argos/backend/api/routes/results.py) ·
[Configuration Results](../../argos/backend/core/config.py) ·
[Contrat de consultation d’archive](NMAP_CONSOLIDATION.md)

## Autorité, modèle et restitution

Les deux origines transmettent leur connexion à la même lecture par
`JobStore`, avec un contrôle de couple mission/job avant toute
interprétation. Les lecteurs propriétaires vérifient l’état terminal,
l’appartenance, les empreintes des octets, les observations enregistrées
et la cohérence du reçu. Lorsqu’un profil existe, sa liaison au reçu,
le plan, les ports, la cible logique et la cible effective sont contrôlés.
En l’absence historique d’un profil, la restitution utilise le plan
persisté disponible et garde le profil indisponible.

Les octets et le plan vérifiés alimentent le lecteur canonique une fois
par consultation. Les champs privés et expurgés proviennent de cette
seule valeur normalisée. Les versions, diagnostics, sélecteurs et états
sont communs à preuve et plan identiques. La provenance seule identifie
la source de consultation. Le détail de mission et les rapports existants
continuent à restituer les observations stockées sous leurs empreintes
d’origine. Une lecture étendue constitue une projection versionnée.
Elle ne remplace ni ces observations ni les reçus. Une capture incomplète
ou saturée conserve son diagnostic sans devenir une observation
confirmée. La couche de restitution réutilise la même vue bornée pour
préserver les décisions de taille avant expurgation.

Observability et Data Lifecycle conservent leurs références vers les
reçus propriétaires. Le test de cycle de vie crée un paquet à partir d’une
base synthétique, vérifie et restaure le paquet sous une racine isolée,
puis réouvre la preuve via les deux voies. Les références du journal
Pentest, de l’inventaire et les octets de la base restaurée correspondent
à ceux du témoin d’origine.
[Projection commune](../../argos/backend/attack/pentest/nmap_extended.py) ·
[Résumé expurgé](../../argos/backend/attack/pentest/nmap_consultation.py) ·
[Qualification des interfaces](../../tests/test_nmap_archive_consultation.py)

## Matrice de qualification hors ligne

Les attendus reprennent les six divergences et les empreintes épinglées
des contrats .1.7. La qualification vérifie les valeurs, la provenance,
la disponibilité, les refus et les références d’autorité.

| Cas | Résultat observé |
| --- | --- |
| Même preuve et plan, API archive et mission | Même contenu public expurgé. Identifiant de source et schéma conformes à chaque voie. Un appel au lecteur par consultation étendue et zéro pour le détail historique. |
| Six cas de reçus épinglés | Parité des projections privées à provenance de source près. Reçus anciens avec et sans observation structurée, capture avec profil traduit, interruption, XML historiquement absent et saturation. Les preuves et observations historiques gardent leurs empreintes. |
| Capture coupée, sortie saturée, XML absent | Respectivement `interrupted`, `limit_exceeded` et `historical_missing`. Aucune observation confirmée dans la vue étendue. |
| Autorisation absente, autre mission existante ou inconnue, job inconnu | HTTP 404. Aucune lecture XML, empreinte ni sortie brute exposée. Requête sans empreinte obligatoire rejetée par validation HTTP 422. |
| Empreinte fournie différente, octets altérés, ligne de preuve terminale supprimée | HTTP 409. Aucune lecture XML sur ces refus. Concordance de l’erreur d’intégrité avec l’archive. |
| Écriture concurrente synthétique | La voie mission rend la version validée durant une transaction WAL non validée. La voie archive refuse ce chemin avec fichiers auxiliaires. Après validation de l’altération par le test, la voie mission la refuse avec HTTP 409. |
| Restauration réelle d’un paquet synthétique | Mêmes faits et empreintes sous un nouveau localisateur de source. Concordance Pentest Observability et inventaire Lifecycle, identité des octets de la base originale et restaurée. |

Les contrôles portent sur les sources synthétiques et la parité
fonctionnelle. Le nombre de décodages est directement mesuré par les
tests. La campagne .1.8.2 reste la référence de performance du lecteur.
Le coût API de bout en bout et la latence sous contention sont à
qualifier en .1.12. Aucun cache, schéma SQLite ou stockage dérivé
n’a été ajouté.
[Oracles indépendants](NMAP_QUALIFICATION_CONTRACTS.md) ·
[Cadre transversal](TOOL_QUALIFICATION_FRAMEWORK.md)

## Préparation du retrait du parseur historique

Les deux consultations passent par `read_nmap` et le même modèle
canonique. Les entrées de capture encore présentes sont
`ExecutionManager` par `parse_nmap_capture`, et
`AuthorizedNmapRunner` et `NmapRunner` par `parse_nmap_xml`.
Le retrait doit séparer ces entrées des symboles de compatibilité
encore utilisés par la projection, Evidence Store et Observability.
Le passage devra qualifier sur processus synthétiques les résultats
terminaux, les diagnostics, le plan logique et effectif, les observations
stockées, la version de parseur et le retour à la version précédente,
avant de supprimer l’ancien corps de parsing. Les anciennes preuves
restent consultées sous leurs schémas et empreintes épinglés. Le lot
ne modifie aucune voie de capture.
[ADR 0009](../architecture/adr/0009-nmap-reader.md) ·
[Conditions de retrait](NMAP_QUALIFICATION_CONTRACTS.md#retrait-du-code-redondant)

## Reproduction et résultats des vérifications

Les suites utilisent les fixtures locales, les processus synthétiques
et des copies d’archive isolées. Les modes hôte optionnels sont désactivés.

```bash
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30 \
  tests/test_nmap_archive_consultation.py tests/test_nmap_extended.py \
  tests/test_nmap_contracts.py tests/test_results_api.py \
  tests/test_lifecycle_archive.py tests/test_job_store.py
env -u ARGOS_TEST_NETWORK -u ARGOS_TEST_ISOLATION -u ARGOS_TEST_BROWSER \
  python -m pytest -q -o faulthandler_timeout=30
ruff check .
ruff format --check .
pyright
pyright benchmarks/recon_v2/nmap_archive.py benchmarks/recon_v2/nmap_extended.py \
  benchmarks/recon_v2/nmap_profile.py
git diff --check
```

Le rejeu ciblé sur Python 3.14.6 passe **139 tests**. Les premiers
essais ont détecté deux erreurs de montage des témoins, corrigées
avant le rejeu complet. La mission auxiliaire doit avoir un scope et
une action déclarés, et le paquet Lifecycle doit avoir des racines
source et destination disjointes.

| Vérification | Résultat |
| --- | --- |
| Suite complète Python 3.12.15 | 1 627 réussis, 122 ignorés. |
| Suite complète Python 3.14.6 | 1 627 réussis, 122 ignorés. |
| Ruff, formatage, Pyright et bancs explicitement typés | Réussite. |
| Liens et ancres locaux, exemple de configuration, `git diff --check` | Réussite. |

Les essais hôte optionnels et la contention API en charge restent
hors du périmètre de ce bilan.
