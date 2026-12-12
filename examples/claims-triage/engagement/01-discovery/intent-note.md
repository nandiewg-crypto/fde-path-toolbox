# Note d'intention de déploiement : tri des déclarations de sinistres

**Pour :** COO · **De :** équipe FDE, avec M. Durand (Head of Claims Operations) · **Date :** 2026-12-18 · **Base :** ARD v1.0 (revu par M. Durand le 2026-12-18)

## Problème
Les gestionnaires passent environ 18 minutes par dossier sur le premier tri des déclarations, pour 4,120 sinistres par mois. Environ 8% des dossiers sont réorientés après une erreur de premier routage, ce qui rallonge le délai pour l'assuré.

## Ce que nous voulons déployer
Un agent qui vérifie la couverture, identifie le type de sinistre, extrait les données des devis PDF et recommande l'orientation (traitement rapide ou expert). Le gestionnaire valide chaque recommandation ; les signaux de fraude restent traités par une personne.

## Périmètre
**Inclus :** premier tri des nouvelles déclarations habitation. **Exclus :** décisions de paiement, travail des experts, communication client.

## Qui est concerné
Les gestionnaires sinistres (moins de saisie, validation des recommandations), le responsable des escalades, la revue fraude hebdomadaire et le tableau de bord sinistres, qui consomment le routage.

## Mesure du succès
| Indicateur | Aujourd'hui | Cible | Source |
|---|---|---|---|
| Temps de tri par dossier | ≈18 min (estimation) | moitié | ARD §5.1 |
| Taux de réorientation | ≈8% (estimation) | au plus le taux actuel | ARD §5.1 |

Les estimations seront confirmées avec les logs avant l'étape 05.

## Principaux risques
1. Pas d'API d'écriture sur l'outil sinistres → recommandation affichée dans l'interface, validée par le gestionnaire (owner : équipe plateforme IT).
2. Seuil de traitement rapide contesté → arbitrage du DRI avant la conception (owner : DRI métier).
3. Contrôle de fraude non documenté → transformé en règle explicite (owner : responsable des escalades).

## Décision attendue
Valider le périmètre et lancer les étapes 03 à 05 (architecture, plateforme, critères d'acceptation), avec une signature des critères d'acceptation visée le 2027-01-29.
