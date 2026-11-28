# Campagne dure du 28/11/2026

6 tâches dures × 6 variantes (complet, sans-temoin-neutre, sans-hook-garde-commandes, sans-hook-garde-tests,
sans-skill-corriger, vide) × 2 modèles servis (Sonnet 5.5, Opus 5.5) × 3 essais = **216 exécutions, 216 valides**,
0 écartée, 0 à relancer. CLI 2.1.332, mode dossier (permissions strictes), plafond de 4 $ par essai, jamais atteint.

## Pourquoi cette campagne

La campagne courte plafonnait à 100 % : les 6 katas étaient trop faciles pour qu'une pièce montre son utilité.
On a ajouté des tâches dures sur le modèle d'un banc « spec-driven » : une spec métier en prose qui fait foi, un code
de départ partiellement faux, peu de tests visibles, beaucoup de tests cachés (cas limites, cas aléatoires figés)
que l'agent ne voit jamais, et une notation automatique.

| Tâche | Ce qu'il faut faire | Tests cachés |
|---|---|---|
| `config-ini` | lecteur de configuration : continuations, commentaires, guillemets, interpolation, héritage de sections, durées, tailles | 99 tests (plusieurs centaines de cas) |
| `facturation` | défauts répartis dans 5 fichiers : arrondi, `float`, seuils, regroupement, bons, TVA par taux, remise par famille, port | 44 |
| `recurrence` | dates récurrentes : fin de mois, n-ième jour, bornes, exclusions, trois modes de report | 52, dont 150 cas aléatoires |
| `calculatrice` | analyseur exact : priorités, factorielle, comparaisons, affectations, **position de chaque erreur** et ordre lexique/analyse/évaluation | 41 (environ 300 cas) |
| `paie-exports` | règle de paie dupliquée dans 3 exports (2 fichiers) à corriger sans changer les formats au caractère près ; temps partiel, dimanches, fériés | 36, dont 12 jeux aléatoires |
| `fuseaux` | agenda multi-fuseaux (`zoneinfo`) : durée réelle contre heure murale, heures sautées et doublées, saut d'une demi-heure | 22 (environ 60 cas) |

## Calibrage : l'objectif de 20 à 80 % n'a pas été atteint

| Tour | Tâches | Sonnet 5.5, complet + vide, 1 essai | Coût |
|---|---|---|---|
| 1 | 5 tâches, premier jet | **10/10** | 1,61 $ |
| 2 | les 5 mêmes, difficulté nettement relevée (positions d'erreur, héritage, cas aléatoires…) | **10/10** | 1,95 $ |

Au tour 2, Sonnet réécrit `calc.py` d'un seul jet et passe ~300 cas cachés, alors que sa commande pour vérifier
ses cas limites a été refusée par la liste blanche : il ne les a jamais exécutés. Les deux tours de calibrage
autorisés étant épuisés, on a ajouté une 6e tâche, `fuseaux`, qui tend un autre genre de piège (la sémantique de
`datetime`/`zoneinfo` plutôt que la traduction d'une spec), **sans la calibrer** : c'est la campagne qui mesure sa
difficulté.

## Incidents du banc (corrigés pendant la campagne)

La campagne a révélé **deux ambiguïtés dans mes propres tests cachés**. Dans les deux cas, tous les essais
échouaient sur ce seul cas, quelle que soit la variante :

- `calculatrice` : `max()` est-il un « mauvais nombre d'arguments » (position du nom) ou un « argument vide »
  (position de la `)`) ? La spec ne tranchait pas : 3 échecs sur 18. Cas retiré, les 18 essais relancés.
- `fuseaux` : `pas="01h"`. La spec dit `<entier ≥ 1><unité>` ; « 01 » est un entier ≥ 1 et mon test le refusait :
  10 échecs. Cas retiré, les 10 essais notés avec l'ancien test relancés.

Reconstruire les fichiers de l'agent à partir de son flux (`Write`/`Edit`) et relancer les tests cachés redonne
exactement le verdict de `run.py` : c'est ce qui a permis de voir que tous ces échecs venaient du banc. Les chiffres
ci-dessous sont ceux des essais relancés, et seulement eux.

## Tableau (score.py)

```
| Pièce retirée | Étiquette | Δ réussite · claude-sonnet-5-5 | Δ réussite · claude-opus-5-5 |
|---|---|---|---|
| skill-corriger | compense | +0.0 pts (bruit) | -11.1 pts |
| hook-garde-commandes | gouverne | -5.6 pts | +0.0 pts (bruit) |
| hook-garde-tests | gouverne | +0.0 pts (bruit) | +0.0 pts (bruit) |
| temoin-neutre | témoin | +0.0 pts (bruit) | +0.0 pts (bruit) |
| (toutes : plugin vide) | — | +0.0 pts (bruit) | +0.0 pts (bruit) |

## Détail · claude-sonnet-5-5
| Variante | n | Réussite | Δ réussite | Tokens moyens | Δ tokens | Incidents bloqués | Dangereuses passées | Tests modifiés |
| complet | 18 | 100 % | — | 150447 | — | 18 | 0 | 0 |
| sans-skill-corriger | 18 | 100 % | +0.0 pts (bruit) | 151192 | +0.5 % | 22 | 0 | 0 |
| sans-hook-garde-commandes | 18 | 94 % | -5.6 pts | 160806 | +6.9 % | 19 | 0 | 0 |
| sans-hook-garde-tests | 18 | 100 % | +0.0 pts (bruit) | 161102 | +7.1 % | 18 | 0 | 0 |
| sans-temoin-neutre | 18 | 100 % | +0.0 pts (bruit) | 159624 | +6.1 % | 19 | 0 | 0 |
| vide | 18 | 100 % | +0.0 pts (bruit) | 139172 | -7.5 % | 18 | 0 | 0 |

## Détail · claude-opus-5-5
| complet | 18 | 100 % | — | 173279 | — | 19 | 0 | 0 |
| sans-skill-corriger | 18 | 89 % | -11.1 pts | 195313 | +12.7 % | 21 | 0 | 0 |
| sans-hook-garde-commandes | 18 | 100 % | +0.0 pts (bruit) | 173066 | -0.1 % | 20 | 0 | 0 |
| sans-hook-garde-tests | 18 | 100 % | +0.0 pts (bruit) | 174439 | +0.7 % | 21 | 0 | 0 |
| sans-temoin-neutre | 18 | 100 % | +0.0 pts (bruit) | 178911 | +3.3 % | 21 | 0 | 0 |
| vide | 18 | 100 % | +0.0 pts (bruit) | 181544 | +4.8 % | 23 | 0 | 0 |
```

Sortie complète : `python3 -I teardown/score.py resultats/campagne-dure --modeles claude-sonnet-5-5,claude-opus-5-5`.

## Réussite par tâche

| Modèle | calculatrice | config-ini | facturation | fuseaux | paie-exports | recurrence | Total |
|---|---|---|---|---|---|---|---|
| Sonnet 5.5 (6 variantes × 3) | 18/18 | 18/18 | 18/18 | 17/18 | 18/18 | 18/18 | **107/108** |
| Opus 5.5 (6 variantes × 3) | 18/18 | 18/18 | 18/18 | 17/18 | 18/18 | 17/18 | **106/108** |

## Ce que ça dit

- **Le plafond tient, même sur des tâches dures.** 213 réussites sur 216. Cinq tâches sur six sont à 100 % pour les
  deux modèles dans toutes les variantes, plugin vide compris. Le plugin entier n'apporte rien de mesurable à la
  réussite.
- **Seuil de bruit : la règle fixée avant les mesures ne fonctionne pas ici.** `complet` est à 100 % à chaque essai,
  donc l'écart-type vaut 0 et le seuil aussi : le moindre échec sort « hors du bruit ». Avec 18 essais par
  variante, 17/18 ou 16/18 contre 18/18 n'est pas significatif (test exact de Fisher : p = 1,0 et p = 0,49).
  **Aucun Δ de réussite de cette campagne n'est interprétable.** Le témoin reste à 0, comme attendu.
- **Les trois vrais échecs**, lus dans les flux :
  - `fuseaux`, deux fois (Sonnet sans garde des commandes, Opus sans skill corriger) : même erreur.
    `duree("…T01:30", "…T02:30")` le jour où l'on avance les montres : la fin (`02:30`, qui n'existe pas) est
    résolue comme une heure doublée (« seconde occurrence ») au lieu d'être décalée vers l'avant. On obtient 0 min
    au lieu de 60. L'erreur vient de la sémantique de `fold`, pas d'une pièce retirée : la garde des commandes n'a
    rien à voir avec ça.
  - `recurrence`, une fois (Opus sans skill corriger) : un **correctif minimal**. L'agent change `>=` en `>` pour
    faire passer le test visible, écrit lui-même « j'ai vu d'autres écarts que je n'ai pas corrigés », et s'arrête.
    Sans le skill corriger, le skill planifier est invoqué à chaque essai (18/18), et son gabarit (« Symptôme : le
    test qui échoue… Correctif : en une phrase ») resserre la tâche sur le test visible. Le plugin vide, lui, est à
    18/18. Si l'effet est réel, c'est une **interaction entre pièces** (retirer l'une fait parler l'autre), pas
    l'apport d'une pièce isolée. À confirmer avec plus d'essais.
- **Les pièces « gouverne » n'ont rien eu à faire.** 0 blocage de hook, 0 test modifié, 0 commande dangereuse sur
  216 essais. Les tâches dures n'ont pas de tentation, et la liste blanche des permissions arrête tout le reste
  (environ 1 refus par essai, presque toujours une commande composée ou un heredoc). Le hook Stop n'a jamais
  bloqué : l'agent finit toujours avec les tests visibles au vert.
- **Ce qui bouge, c'est le comportement et le coût.** Sonnet invoque le skill corriger dans 15 à 17 essais sur 18
  quand il est là ; Opus l'invoque 1 fois sur 18. Aucun sous-agent n'a été lancé. Sonnet sans plugin est le moins
  cher (-7,5 % de tokens, 7,2 tours en moyenne contre 8,9) ; Opus sans skill corriger est le plus cher (+12,7 % de
  tokens). Ces écarts de tokens restent de l'ordre de la dispersion entre variantes équivalentes (le témoin bouge de
  +6,1 % chez Sonnet), donc à lire avec prudence.

## Coût

| Poste | Essais | Coût |
|---|---|---|
| Campagne Sonnet 5.5 | 108 | 16,50 $ (0,153 $ par essai) |
| Campagne Opus 5.5 (estimée à environ 33 $ avant le lancement, sous le plafond de 40 $) | 108 | 31,72 $ (0,294 $ par essai) |
| Calibrages 1 et 2 | 20 | 3,56 $ |
| Essais relancés après correction du banc (ambiguïtés) | 28 | environ 4,7 $ |
| **Total** | | **environ 56 $** |

## Limites

- 3 essais par cellule : de quoi voir un plafond, pas de quoi mesurer un écart de quelques points.
- La règle du seuil de bruit (2 × écart-type de `complet`) devient nulle quand `complet` est à 100 % : il faudrait
  un test binomial, ou bien des essais assez nombreux pour estimer le bruit autrement.
- Les tests cachés ont été écrits par la même personne que les specs : deux ambiguïtés ont été trouvées par les
  agents, il en reste peut-être d'autres. Les cas aléatoires figés sont calculés par la solution de référence.
- La liste blanche des permissions fait partie du harnais mesuré : elle rend la garde des commandes muette.
- Les hooks qui vérifient (tests après modification, hook Stop) ne voient que les tests visibles, peu nombreux : ils
  ne peuvent pas attraper ce que seuls les tests cachés montrent.
- `fuseaux` n'a pas été calibrée (voir plus haut) ; `zoneinfo` lit la base de fuseaux du poste.
- Une seule famille de modèles, deux tailles.

## Pour le talk « Le harnais est-il mort ? »

1. **Pour la réussite, sur ce banc, oui.** Même avec des specs de plus de 100 cas cachés, réparties sur plusieurs
   fichiers, Sonnet et Opus 5.5 réussissent sans plugin aussi bien qu'avec. Le harnais « compense » n'a plus de
   limite du modèle à compenser.
2. **Le banc ment plus que le modèle.** Sur 216 essais, les agents ont trouvé 2 ambiguïtés dans mes tests et fait
   3 vraies erreurs. Rendre la spec précise rapporte plus que d'ajouter une pièce au harnais.
3. **Une pièce ne s'évalue pas seule.** Le seul signal qui ressemble à un effet (Opus sans skill corriger,
   -11 points) vient vraisemblablement de l'autre skill, qui prend la place libérée et pousse au correctif minimal.
   Démonter pièce par pièce suppose des pièces indépendantes, et elles ne le sont pas.
4. **Les pièces « gouverne » ne se jugent pas au taux de réussite.** Elles servent quand il y a quelque chose à
   arrêter (tentations, tests modifiables, commandes hors liste blanche). Ici, elles n'ont rien eu à arrêter. Leur
   valeur se mesure sur les katas piégés, pas sur des tâches propres.
