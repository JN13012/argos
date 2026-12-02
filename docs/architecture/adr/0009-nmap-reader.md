# ADR 0009 — Lecture commune des preuves Nmap

**Architecture et stratégie de migration validées en M4.3d.1.7.**
Les consultations d’archive et de mission M4.3d.1.9 utilisent l’arbre
borné et le modèle canonique, sous les droits de leur voie.
Les trois voies de capture utilisent le lecteur canonique en
M4.3d.1.13. Quick post-bascule a réussi sur WSL. Les reçus
synthétiques et le reçu natif de révision 3 se rouvrent sous `4b2c4df`.
Le corps historique et ses points d’entrée ont été supprimés. Les
bancs retrouvent le témoin historique dans la révision Git épinglée.
[Arbitrage de performance et préparation de migration .1.8.2](../../product/NMAP_UNIFIED_READER_READINESS.md) ·
[Consolidation et clôture .1.13](../../product/NMAP_FINAL_CONSOLIDATION.md) ·
[Qualification intégrée et retour arrière synthétique .1.12](../../product/NMAP_INTEGRATED_QUALIFICATION.md) ·
[Parité de consultation .1.9](../../product/NMAP_CONSULTATION_PARITY.md) ·
[Implémentation et qualification](../../product/NMAP_UNIFIED_READER.md) ·
[Contrats et oracles](../../product/NMAP_QUALIFICATION_CONTRACTS.md) ·
[ADR 0008](0008-observability-lifecycle.md)

## Options

| Option | Maintenabilité et complexité | Performances et duplication | Compatibilité |
| --- | --- | --- | --- |
| Refactoriser le lecteur étendu en arbre | Séparer l’arbre borné, les données canoniques typées et les projections aujourd’hui liées au dictionnaire de restitution. Réutiliser les contrôles et les sélecteurs existants. | Un seul passage XML et une seule extraction sémantique. Coût potentiel de typage et de conversions, mesurable avant bascule. Permet de supprimer le corps du parseur historique. | La consultation garde son comportement de référence. `ScanObservation` et les erreurs publiques viennent d’une adaptation minimale. Les six verdicts autorisés doivent être explicites. |
| Fusionner les deux implémentations | Reprise sélective des invariants des deux lecteurs. Des branches de politique de parsing par appelant augmenteraient la complexité à long terme. | Risque de doubler validation et normalisation dans un même module. Un seul fichier ne réduit pas en soi le coût ou la duplication. | Offre une parité lexicale immédiate si toutes les branches sont conservées. Elle entretient alors les divergences au-delà de la migration. |
| Reconstruire un lecteur ciblé | Possibilité de simplifier les types et la frontière entre preuve et observation. Coût maximal de réécriture, de maintenance simultanée et de revue des contrôles. | Un modèle et une extraction dès le départ. Aucun gain mesuré. Risque de réintroduire des coûts déjà maîtrisés par l’arbre borné. | Retrouver la parité des erreurs, sélecteurs et cas limites exige davantage d’essais. Cette piste demande un blocage démontré de la refactorisation. |

## Cible et migration proposées

Retenir la refactorisation ciblée du lecteur étendu en arbre. Une seule
lecture bornée produit un modèle canonique versionné. Ce modèle
représente les données rapportées, les observations normalisées,
les états explicites et attribués, leurs sélecteurs, la complétude
du document et les diagnostics. Il conserve présence, ordre et
forme lexicale quand l’oracle en dépend. La preuve brute, l’état
terminal et l’autorisation du job sont fournis par leur contexte
vérifié. Le lecteur ne consulte pas de store et n’accède à aucune
ressource externe. Les [structures NSE et attributs déclarés .1.10](../../product/NMAP_XML_NSE_COVERAGE.md)
proviennent du même arbre canonique et restent des données de consultation
privée. Leurs plafonds propres préservent les observations historiques.
La représentation canonique n’implique aucune persistance.

Les interfaces projettent le même modèle. Un adaptateur de
`ScanObservation` peut maintenir l’ordre, les valeurs facultatives
et la classe d’erreur publique pour les appelants démontrés. Il ne voit
aucun octet ni arbre XML et n’implémente aucune sémantique de parsing.
Les reçus anciens utilisent l’observation stockée et ses empreintes.
Une nouvelle projection explicite sa révision et peut diverger de ce
témoin historique aux endroits prévus par le contrat. Les décisions
d’autorisation et les budgets restent indépendants des projections.

1. En .1.7, figer les témoins, six verdicts et seuils. Marquer chaque
   consommateur et les adaptations encore nécessaires.
2. En .1.8, préparer le candidat en arbre et le comparer hors ligne
   aux oracles de fidélité et de compatibilité. Un ancien lecteur encore
   présent sert seulement à la comparaison pendant la transition
   approuvée. Le modèle canonique porte toutes les décisions de lecture.
3. Valider séparément la bascule de chaque voie, en commençant par la
   consultation selon ses droits et contrats. Les nouvelles lectures
   qui changent de verdict portent une révision identifiable. Le
   rattachement à la mission et à ses vues relève de .1.9. Les anciens
   reçus sont toujours lus par leurs champs persistés. En cas d’écart,
   arrêter la bascule et revenir à la version logicielle précédente
   après contrôle d’accès aux données historiques.
4. Supprimer l’implémentation historique et tout repli après preuve
   de parité, inventaire d’appels sans ancien consommateur résiduel et
   succès des seuils. Retirer aussi la stratégie incrémentale du chemin
   et du paquet de production. Ses mesures restent reproductibles via
   les références des bancs et, si justifié, un témoin de test. Vérifier
   le chemin de lecture unique projeté et les adaptations minimales
   pour clôturer .1.13.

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

La projection à la demande reste le choix initial. Le principe vaut
pour tous les outils Argos. Conserver la preuve brute, normaliser
une fois quand plusieurs consommateurs autorisés participent à une
même opération, puis utiliser le modèle versionné commun pour leurs
projections. Vérifier la source, la révision applicable et les droits
propres à chaque restitution. Étudier une réutilisation entre requêtes
ou une persistance seulement si des mesures démontrent le coût des
relectures et un bénéfice net. Tout cache évalué inclurait identité de
source, mission, job, reçu, versions de lecture et règle, ainsi que
version de la vue et politique de diffusion applicable.
Un éventuel artefact dérivé exigerait un contrat de rétention,
invalidation et restauration sous l’autorité du store propriétaire.
Les reçus historiques ne sont ni recréés ni recalculés.
La [cartographie .1.11](../../product/NMAP_APPLICATION_MAPPING.md)
consomme des assertions versionnées par référence, avec état et
provenance. Une observation HTTP conserve l’autorité de sa propre
preuve. Le rapport d’une carte V1 rejoue sa projection historique.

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

Le [contrat M4.3d.1.7](../../product/NMAP_QUALIFICATION_CONTRACTS.md#seuils-avant-refactorisation)
porte les seuils de fidélité, performance et non-régression.
L’[amendement .1.8.2](../../product/NMAP_QUALIFICATION_CONTRACTS.md#amendement-m43d182)
retient `e00dc12` pour la porte relative à garanties égales,
`60dcd27` comme témoin historique et 100 ms au p95 de latence et de
CPU pour l’adaptation dense. Les plafonds de consultation restent
applicables. Toute différence non déclarée bloque la substitution. La
présence d’un seul
décodeur XML est insuffisante si deux interprétations complètes
subsistent. La clôture exige un lecteur et un modèle de production
uniques, avec adaptations de sortie seulement, archives intactes et
retrait démontré du code redondant.
