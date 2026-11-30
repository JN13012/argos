# M4.3d.0-F — Qualification et performances

La CI E du SHA `1f60049` est terminée avec succès sur Python 3.12,
Python 3.14 et le frontend/navigateur. Le lot E est accepté sur son
périmètre testé. [CI du lot E](https://github.com/JN13012/argos/actions/runs/46453530513)

## Protocole avant la campagne

Le stockage SQLite partagé est la référence. Les comparaisons de coût
portent sur des sorties équivalentes. Le writer pré-C.2 sert seulement à
décomposer le coût de l’historique durable. La décision de topologie dépend
aussi de la fermeture des dépendances, de l’intégrité et du retour.
[ADR 0008](adr/0008-observability-lifecycle.md) · [R&D.6 et incertitude](../research/synthesis/TARGET_ARCHITECTURE.md)

Unité d’écriture Recon, une nouvelle base et 120 enregistrements homogènes
avec 32 Kio de snapshot. Comparer la référence `1f60049`, le candidat de
persistance et le repère pré-C.2, en ordre tournant. Fixer 60 blocs. Évaluer
le plafond provisoire de +10 % de médiane CPU et p95 de durée sur les
variantes avec le même historique, et +32 Mio de RSS. Mesurer séparément
les CPU du superviseur et d'un enfant synthétique collecté avec `wait4`.
L’arbre natif de mission demeure indisponible sans observation équivalente.

À l’échelle, préparer 10 000 missions synthétiques et 1 000 000 de références
d’audit, puis 100 000 références dans une mission distincte. Mesurer une page
de 100 identités et les premières pages de 100 dossiers propriétaires, puis
la première et la deuxième page de la mission volumineuse. Budget provisoire
de 250 ms au p95 pour 100 dossiers à chaud, 5 s par lecture froide et 2 Gio
de RSS pour inventaire et plan à cette échelle. Inclure deux lecteurs
concurrents et un writer SQLite synthétique à part. Une lecture froide au
sens de ce banc ouvre un nouveau lecteur après avis Linux `DONTNEED`. La
gestion de la mémoire par le noyau et par l’hôte WSL reste observable
indirectement. Aucune purge globale du cache noyau.

Pour les archives, comparer `plain` et `gzip` sur le même extrait de
données inertes avec 30 paires alternées par format. Budgets d’essai local
de 5 s par phase pour une fixture de 8 Mio, 128 Mio de RSS et une enveloppe
disque transitoire de quatre fois la taille source plus 16 Mio. Exercer
séparément une base SQLite dépassant 64 Mio. Le support est le filesystem
ext4 de travail sous WSL. Le coût de `fsync` est inclus. La survie à une
coupure électrique et la perte de support relèvent d’une autre qualification.

P95 au rang empirique supérieur, avec publication de l’effectif, des erreurs,
des expirations et des bornes par statistiques d’ordre sous hypothèse
d’indépendance. Les blocs sur un seul hôte partagent le cache, la charge et
le filesystem. Le résultat descriptif garde cette limite. Pour 30 succès,
le rang est 29 et la probabilité théorique de manquer le vrai p95 même au
maximum est 21,5 %. Aucun p95 global n’agrège froid, chaud et contention.
