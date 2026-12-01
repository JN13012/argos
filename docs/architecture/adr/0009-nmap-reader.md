# ADR 0009 — Lecture commune des preuves Nmap

**Statut proposé, M4.3d.1.6.** Décision soumise à validation. Le code de
départ contient un parseur historique et un lecteur étendu dont
l’arbre est la référence de consultation. Les reçus déjà produits
gardent leur contrat et leur identité. Les divergences reproduites
font partie de la décision.
[Audit et témoins](../../product/NMAP_COVERAGE_REVIEW.md#écarts-reproduits-hors-ligne) ·
[ADR 0008](0008-observability-lifecycle.md)

## Options

| Option | Bénéfice | Coût et risque |
| --- | --- | --- |
| Maintenir deux parseurs | Contrats actuels préservés à court terme. | Correctifs et contrôles XML en double, mêmes champs normalisés différemment, divergence à chaque évolution. |
| Remplacer immédiatement l’historique par la vue étendue | Un point de lecture. | Les verdicts divergent sur des entrées observables. Le remplacement peut modifier une observation nouvelle, dégrader une restitution historique ou introduire des limites de consultation dans le contrat historique. |
| Partager le décodage et les primitives d’extraction, garder deux adaptations versionnées | Logique commune vérifiable avec un seul passage XML et séparation des contrats. | Des règles historiques demeurent pour les cas où elles protègent une compatibilité démontrée. La réduction de duplication se mesure après qualification. |

## Proposition

Retenir la troisième option. Le lecteur en arbre fait une seule lecture
bornée des octets pour chaque projection. Il extrait des nœuds ou
valeurs communs avec leurs positions, préserve la présence, l’ordre et
les occurrences pertinentes et distingue valeurs lexicales et
normalisées quand le contrat l’exige. Il renvoie un résultat de lecture
structuré ou un diagnostic borné. Aucun accès aux stores, résolution
externe, logique d’autorisation ou construction d’action dans cette
couche. Éviter un nouveau schéma persistant intermédiaire, et éviter un
second parcours complet de validation XML. Le lecteur incrémental
demeure un témoin expérimental tant que sa valeur n’a pas été réévaluée.

L’adaptation historique restitue `ScanObservation`, l’ordre, les valeurs
facultatives et les erreurs publiques préservées sur le périmètre
accepté. Une adaptation étendue produit la vue versionnée et distingue
donnée rapportée, provenance d’attribution et diagnostic. Le contrat
d’adaptation fixe le contexte de lecture, dont plan logique et effectif.
Une règle commune peut appliquer deux conventions explicites si une
différence est historiquement requise, par exemple la valeur par défaut
d’`addrtype` ou la représentation lexicale du compte. Préserver les
différences observées pendant le relevé de parité. Si les limites
strictes du lecteur commun rendraient un document historiquement accepté
illisible, garder l’ancien chemin pour les cas concernés jusqu’à une
décision versionnée et un corpus démontrant la transition. Les faits
persistés d’un ancien reçu restent sa représentation historique.

Les interfaces obtiennent un contexte vérifié avant de demander une
projection. En archive, le grant, le job, l’empreinte et la copie
quiescente passent leurs propres contrôles. En consultation depuis une
mission, la lecture doit s’appuyer sur l’autorité du store et
l’autorisation de cette voie, avec lecture cohérente de la mission, du
job, du reçu et des octets et identité de source distincte. Ne pas traiter
une base ouverte par le runtime comme une archive immuable. Les mêmes
octets, plan, politique de diffusion et versions donnent les mêmes
faits et motifs de disponibilité. Les identifiants de provenance de
la source et les champs qu’une interface peut diffuser restent propres
à cette interface. La source détachée de son job ou l’historique sans
preuve ne donne lieu à aucun résultat reconstruit.

La projection à la demande reste le choix initial. Tout cache évalué
inclurait identité de source, mission, job, reçu, versions de lecture
et règle, ainsi que version de la vue et politique de diffusion
applicable. Vérifier la source et le droit de lecture avant réutilisation.
Un éventuel artefact dérivé exigerait un contrat de rétention,
invalidation et restauration sous l’autorité du store propriétaire.
Les reçus historiques ne sont ni recréés ni recalculés. L’intégration
à Mapping consomme des assertions versionnées, par référence, avec
états et provenance. Un constat de service HTTP ou une identité
observée doit garder l’autorité de sa preuve propre.

## Responsabilités

| Composant | Responsabilité | Interface et frontière |
| --- | --- | --- |
| Tool Adapter | Décrire capacités intégrées, types d’entrée/sortie, identité et préconditions. Adapter le plan autorisé et interpréter la preuve avec des versions explicites. | Une option inconnue ou une preuve incomplète produit un refus ou un diagnostic. L’adaptateur ne décide ni du mandat ni de la politique réseau. |
| Policy Engine | Décider et journaliser périmètre, effets, approbation, règles de consultation et motifs. | Décision associée à la révision du plan et portée par un mandat applicable. Un fait extrait, un nom ou un profil n’a aucune autorité. |
| Mission Profile Engine futur | Résoudre préférences et plafonds Mission → Phase → Outil, conserver origine, unité, valeur demandée/effective et motif. | Produit une configuration versionnée à soumettre aux contrôles. L’autorisation et les garde-fous s’appliquent à chaque révision. |
| Runtime | Contrôler admission et lancement, appliquer les décisions, comptabiliser, isoler, révoquer, arrêter et enregistrer les résultats terminaux. | Même politique, limites, isolation et vérification au lancement. Les stores restent autorités des reçus. Observability et Data Lifecycle vérifient et consultent leurs références. |

## Exigence future de changement de profil en cours de mission

Une révision de profil doit être explicite, attribuée à un acteur
habilité, horodatée, motivée et liée à la révision antérieure. Le journal
conserve les profils demandés et effectifs, les décisions et les limites
encore disponibles. Le runtime revalide les demandes en attente contre
les révisions applicables à l’admission et au lancement. Un travail en
cours reste identifié sous sa révision de lancement et soumis à l’arrêt
ou à la révocation existants. Un changement de profil ne remet pas les
compteurs de consommation à zéro et ne confère aucun droit. Les reçus
et décisions antérieurs gardent leur provenance.

Une observation peut être réutilisée sous une autre révision seulement
si son reçu est vérifiable, qu’elle reste accessible dans la même
mission, que les conditions de cible, de méthode, de qualité, de
fraîcheur et de portée couvrent le besoin et qu’aucune révocation,
contradiction ou invalidation ne l’exclut. Les durées de validité et
règles d’équivalence demandent une décision du domaine. Consigner la
réutilisation comme référence à l’observation originale avec motif,
sans nouvelle attestation d’exécution. Les cas périmés, contradictoires
ou incomplets restent identifiables, avec leur historique en lecture.
[Étude Mission Profile Engine](../../product/MISSION_PROFILE_ENGINE.md)

## Validation de la décision

.1.7 fige les oracles et écarts avant un prototype de lecture commune.
La comparaison doit couvrir les reçus de différents âges, les cas
aux limites, les refus et les lectures vues par les consommateurs.
Aucune substitution silencieuse si un verdict, une disponibilité ou
un état de couverture change. Relever coût et complexité en comparant
le lecteur commun aux deux chemins actuels, avant toute adoption.
