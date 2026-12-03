# Strix

Relecture sélective de l’étude statique Argos V1, sur Strix au commit
`aa66dc203809235d11a3d117a9f8d524a1d741ee` (Apache-2.0). Les assertions
de tests identifiées dans la revue et les résultats rapportés en amont
ont des portées distinctes. Le benchmark cité par la revue concerne
`v0.4.0`. L’exécution du commit et l’isolation de l’image n’ont pas été
qualifiées. [Étude archivée](https://github.com/JN13012/argos/tree/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/strix) ·
[Licence](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/LICENSE) ·
[Benchmark amont](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/benchmarks/README.md)

- Le dossier d’exécution regroupe journal, artefacts et restitutions. Ces
  fichiers sont publiés séparément. Le seul regroupement dans un dossier
  ne fournit pas de point de restauration atomique. [Étude du cycle de vie](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/docs/research/references/strix/OBSERVABILITY_LIFECYCLE.md) ·
  [Journal local](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/telemetry/logging.py)
- La validation de références de capture dépend de leur présence dans un
  projet de capture accessible. Un identifiant de capture et une empreinte
  de corrélation servent à retrouver un élément. La matérialisation et
  l’intégrité de son contenu exigent leurs propres garanties. [Tests des champs de rapport](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/tests/test_reporting_fields.py)
- La revue distinguait le viewer local, les transferts de sources vers
  le cloud et la télémétrie produit. Chaque flux a une portée et des
  conditions d’accès propres. [Viewer](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/interface/viewer/server.py) ·
  [Télémétrie](https://github.com/usestrix/strix/blob/aa66dc203809235d11a3d117a9f8d524a1d741ee/strix/telemetry/README.md)

**Comparaison historique Argos V1.** Les rapprochements avec les reçus
HTTP et l’atomicité d’un ensemble de preuves concernaient le contrat de
restitution V1. [Reçus V1](https://github.com/JN13012/argos/blob/e28b135aeecbfc5b948efdd1457e7e5f4816ee68/argos/backend/attack/web/receipts.py)
