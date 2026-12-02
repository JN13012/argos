# Tool Qualification & Benchmark Framework

**Principes M4.3d.1.6 validés sur le plan architectural.** Cadre d’évaluation par outil,
voie, version et environnement. Il réutilise les infrastructures
existantes. Le [bilan intégré Nmap](NMAP_INTEGRATED_QUALIFICATION.md)
distingue les observations de loopback, le parcours synthétique et
les mesures hôte indisponibles.
[Qualification Recon V2](RECON_V2.md#qualification-des-outils-et-consolidation-recon) ·
[Portes W8](WEB_PENTEST_PLAN.md#évaluation-et-portes-de-sortie)

## Tronc commun

1. **Figer la question et la matrice.** Déclarer capacité native, réellement
   intégrée, données interprétées, consommateurs et objectif qualifiable.
   Énumérer voies, préconditions, droits, sorties, limites et états
   terminaux. Fixer la matrice et les exclusions avant essai. Distinguer
   lecture, exécution intégrée, assurance hôte et apport à la mission.
2. **Épingler l’entrée et l’identité.** Provenance, licence, SHA du code et
   des fichiers, build et version ou cause d’indisponibilité, dépendances,
   fixtures, configuration/règles et leur révision, environnement et
   instrumentation. Identifiants fictifs ou opaques et données réservées
   à l’évaluateur hors du répertoire visible par le sujet évalué.
3. **Construire un oracle indépendant.** Annotations de fixtures écrites
   hors du parseur, documentation et sorties producteurs autorisées,
   vérité de configuration, assertions positives/négatives et revue
   des cas ambigus par un évaluateur distinct. Geler les cas accessibles
   et réservés séparément. Éviter l’accord factice entre deux stratégies
   qui partagent le code sous test. Un reçu historique sert d’oracle de
   compatibilité pour des octets et un comportement effectivement
   conservés, sans attester leur justesse sémantique actuelle.
4. **Exécuter des voies séparées.** Hors ligne par défaut : fixtures XML
   et cas négatifs, processus synthétiques, archives privées autorisées,
   diagnostics, contrôles d’intégrité et résultats consommateur. Une
   qualification hôte ou active a une autorisation, un périmètre et un
   protocole distincts. La CI standard atteste uniquement les voies
   qu’elle exécute. Le banc de performance doit être reproductible à
   partir des mêmes entrées et dépendances, avec sorties contrôlées.
5. **Comparer des essais appariés.** Même hôte, données, versions,
   paramètres et autorisations. Baseline versionnée, ordre alterné ou
   déterministe avec graine déclarée, démarrages à froid et à chaud
   séparés, répétitions et concurrence annoncées avant l’essai. Distinguer
   acquisition, vérification, décodage, projection, restitution et
   mesures du producteur. Décrire horloge, CPU, mémoire, charge, versions,
   taille d’entrée et amplifications de sortie. L’échantillon et
   l’estimateur p95 doivent être publiés. Un petit échantillon limite la
   portée d’un quantile. Répéter une mesure bruyante selon une règle figée
   et conserver le relevé initial.
6. **Restituer et rendre vérifiable.** Manifeste du protocole, rapport
   lisible, résultats structurés et observations typées avec empreintes,
   limites et échecs. Statuts `pass`, `fail`, `blocked`, `not_run`
   pour l’épreuve, et disponibilité/motif pour chaque donnée mesurée.
   Une reprise reste liée à la tentative initiale. La preuve brute
   et les données de correction restent sous leurs droits existants.

## Métriques et portes

| Axe | Mesure et dénominateur | Acceptation proposée |
| --- | --- | --- |
| Fidélité | Précision TP/(TP+FP) et rappel TP/(TP+FN) pour faits attendus, sur clés normalisées et par famille. Exactitude de valeur, provenance et disponibilité par assertions attendues. Dénominateur nul = indisponible. | 100 % des assertions déterministes obligatoires du corpus qualifié, zéro état inventé, résultat confirmé à partir de preuve incomplète ou faux rapprochement. Publier chaque omission par famille. |
| Complétude | Demandé, admis, lancé si attesté, document complet, état explicite, état attribué, non résolu, bloqué, non testé. Couverture par unité adaptée à l’outil et au périmètre signé. | Écart expliqué et cases inconnues conservées. Jamais de taux calculé à partir d’une exécution supposée. |
| Sécurité et intégrité | Dénominateur de refus exigés, références vérifiées, octets/hashes et sorties expurgées. Franchissements et promotions interdites comptés même sans nouvelle observation. | Tous les cas obligatoires réussissent, zéro fuite, écriture inattendue, élargissement de droit ou rupture de filiation. Restaurer les sources autorisées et vérifier les références propriétaires. |
| Fiabilité | Par état et type d’interruption : nombre d’essais, résultat terminal, diagnostic, fidélité des octets disponibles, absence de replay implicite et cohérence de reprise. | Tous les cas obligatoires reproduisent le verdict et les propriétés de reprise attendus. |
| Coût | Médiane/p95 de latence par étape et bout en bout, CPU, pic RSS, entrées/sorties conservées, amplification, coût de vérification et de lecture répétée. Trafic, effets et consommation réseau uniquement mesurés si instrumentés sous protocole autorisé. | Budget absolu et seuil de régression apparié approuvés avant la campagne, par charge et environnement. Les références synthétiques seules ne fixent pas un SLO de production. Une donnée absente garde un motif, pas une valeur zéro imputée. |
| Valeur pour le consommateur | Comparaison avec/sans la source à entrées égales, contributions nouvelles exactes, omissions, conflits et coût ajouté, par assertion ou décision. | Apport démontré sur les assertions promises. Aucune promotion de signal ou métadonnée en action, permission ou constat confirmé. |

Les seuils W8 de l’offre Web/API globale et ses témoins corrigés restent
dans W8. Les métriques par outil n’en tirent aucun score composite. Une
tâche peut livrer une qualification hors ligne avec une voie hôte notée
bloquée ou hors périmètre. Une absence de preuve sur une porte applicable
bloque la qualification de cette voie.

## Modules et réemploi

| Élément | Déjà présent | Extension proposée |
| --- | --- | --- |
| Manifestes et isolation de l’évaluateur | Corpus Recon V2, fixtures Nmap, vérificateur de manifestes Web. [Corpus](../../benchmarks/recon_v2/corpus.json) · [Manifestes Web](../../benchmarks/web/README.md) · [Fixtures Nmap](../../tests/fixtures/nmap_qualification) | Ajouter des références par voie et outil, cas réservés, dénominateurs et versions de règles. Vérifier l’isolement des réponses en plus des octets et de leurs empreintes. |
| Qualification fonctionnelle | Pytest multi-version, fixtures, processus synthétiques, archives et tests hôte opt-in. [Tests Nmap](../../tests/test_nmap_qualification.py) · [Consultation](../../tests/test_nmap_archive_consultation.py) | Ajouter des assertions par contrat, les matrices d’arrêt et la compatibilité des versions. Préserver les jobs et preuves historiques. |
| Mesures | Bancs Nmap XML et archives, mesures de lecture et contention Lifecycle. [Arbre/incrémental](../../benchmarks/recon_v2/nmap_extended.py) · [Archives Nmap](../../benchmarks/recon_v2/nmap_archive.py) · [Contention](../../benchmarks/recon_v2/lifecycle_f_performance.py) | Supports interchangeables par outil, mêmes métriques communes et modules spécifiques. Mesurer le témoin reçu seul puis les coûts incrémentaux jusqu’à la vue et la concurrence. |
| Filiation et preuves | Références, événements, profils et vérification des stores. [Observability et Data Lifecycle](../architecture/OBSERVABILITY_LIFECYCLE.md) · [ADR stockage](../architecture/adr/0008-observability-lifecycle.md) | Produire un relevé de qualification dérivé et épinglé, référençant les preuves existantes. Aucun store d’autorité supplémentaire. |
| Qualification produit | Cas et portes W8, évaluateur minimal Juice Shop, vérité terrain réservée. [W8](WEB_PENTEST_PLAN.md#évaluation-et-portes-de-sortie) · [Évaluateur](../../benchmarks/web/README.md) | Réutiliser discipline et références. Remonter les contributions mesurées à W8 sans assimiler qualité du parseur et succès de mission. |

Dans une même opération autorisée, partager le modèle normalisé et
versionné entre les consommateurs, puis appliquer les droits de
chaque restitution. Conserver la preuve brute et sa filiation.
Mesurer les relectures effectives et leur coût avant d’envisager une
réutilisation entre requêtes ou une persistance.
[Décision et cas Nmap](NMAP_UNIFIED_READER_READINESS.md#réinterprétations-et-partage-du-modèle)

### Premier module proposé pour Nmap

Unité d’état `(hôte, protocole, port)`, avec dimensions distinctes pour
captures, groupes agrégés, champs et sélecteurs. Traiter le numéro de
protocole IP comme une autre unité. Oracles d’états explicites et
agrégés, cas d’ambiguïté, pré- et post-complétude, champs absents,
limites XML, reçu ancien et altéré, opt-in et mission voisine.
Prévoir un témoin par vue CLI privée, résumé API, Observability, Data
Lifecycle et Mapping. Mesurer à froid et à chaud sur fixture typique,
32 ports, capture partielle et document dense. Ajouter le cas de lectures
concurrentes si la vue service l’exige, avec parité du contenu vérifiée
avant interprétation des coûts. Les [seuils et le protocole M4.3d.1.7](NMAP_QUALIFICATION_CONTRACTS.md#seuils-avant-refactorisation)
sont validés. Les [mesures de .1.8](NMAP_UNIFIED_READER.md) couvrent
la lecture isolée et la consultation synthétique. La concurrence et
les mesures intégrées relèvent de .1.12. Les autres outils pourront changer les unités et les
préconditions après leur propre revue.
