# Événements récurrents

`recurrence.occurrences` calcule les dates d'un événement récurrent (réunion d'équipe, échéance de facture…).
Le module existe mais se trompe dans plusieurs cas. Les règles ci-dessous font foi.

```python
occurrences(debut: date, frequence: str, *, intervalle=1, jours=None, jour_du_mois=None,
            jour_semaine=None, rang=None, nombre=None, jusqu_au=None, exclusions=(),
            ouvres=False, report="suivant", feries=()) -> list[date]
```

## Paramètres

- `frequence` : `"quotidien"`, `"hebdo"`, `"mensuel"` ou `"annuel"`. Autre chose : `ValueError`.
- `intervalle` : entier ≥ 1 (tous les `intervalle` jours, semaines, mois ou années). Sinon `ValueError`.
- `jours` (hebdo seulement) : liste non vide de noms de jours parmi `lun mar mer jeu ven sam dim`.
  Par défaut : le jour de la semaine de `debut`.
- `jour_du_mois` (mensuel seulement) : de 1 à 31, ou -1 pour le dernier jour du mois. Par défaut : le jour de `debut`.
- `jour_semaine` et `rang` (mensuel seulement, toujours ensemble, jamais avec `jour_du_mois`) : le `rang`-ième
  `jour_semaine` du mois (`jour_semaine` parmi `lun … dim` ; `rang` de 1 à 5, ou de -1 à -5 en partant de la fin :
  -1 est le dernier). Exemple : `jour_semaine="mar", rang=2` donne le 2e mardi de chaque mois.
- Donner `jours` avec une autre fréquence que hebdo, `jour_du_mois`, `jour_semaine` ou `rang` avec une autre
  fréquence que mensuel, `jour_semaine` sans `rang` (ou l'inverse), `jour_du_mois` avec `jour_semaine`,
  ou une valeur hors de ces listes : `ValueError`.
- `report` : `"suivant"` (par défaut), `"precedent"` ou `"suivant_modifie"` (voir règle 8). Une autre valeur :
  `ValueError`. Il n'a d'effet qu'avec `ouvres=True`.
- Il faut au moins une borne : `nombre` (entier ≥ 0) ou `jusqu_au` (date, **incluse**). Sans aucune : `ValueError`.
  Avec les deux, la série s'arrête à la première borne atteinte.

## Dates candidates

1. **quotidien** : `debut`, puis tous les `intervalle` jours.
2. **hebdo** : les semaines commencent le lundi. La semaine 0 est celle qui contient `debut` ; on garde les
   semaines 0, `intervalle`, 2 × `intervalle`… Dans chaque semaine gardée, chaque jour de `jours`, dans l'ordre
   du calendrier. Les jours de la semaine 0 antérieurs à `debut` sont ignorés.
3. **mensuel** : le mois 0 est celui de `debut` ; on garde les mois 0, `intervalle`, 2 × `intervalle`… Dans chaque
   mois gardé, le jour `jour_du_mois` ; si le mois est trop court (31 en avril, 30 en février), c'est le dernier
   jour de **ce** mois. Chaque mois est calculé à partir de `jour_du_mois`, jamais à partir de l'occurrence
   précédente : avec le 31, on obtient 31 janvier, 28 (ou 29) février, 31 mars. Une date antérieure à `debut`
   (mois 0) est ignorée.
   Avec `jour_semaine` et `rang`, la date du mois est le `rang`-ième jour demandé ; un mois qui n'en a pas
   (pas de 5e lundi) ne produit **aucune** candidate (il ne compte pas dans `nombre`).
4. **annuel** : le même jour et le même mois que `debut`, tous les `intervalle` ans. Un 29 février donne le
   28 février les années non bissextiles.

## Bornes, exclusions, jours ouvrés

5. `jusqu_au` s'applique aux dates candidates : la série s'arrête à la première candidate postérieure à `jusqu_au`.
6. `nombre` compte les dates candidates, **y compris celles qui seront exclues** : avec `nombre=3` et une
   exclusion qui tombe sur la 2e candidate, on obtient 2 dates.
7. `exclusions` : les candidates égales à l'une de ces dates sont retirées (la comparaison se fait sur la
   candidate, avant tout report).
8. `ouvres=True` : une candidate (non exclue) qui tombe un samedi, un dimanche ou un jour de `feries` est
   reportée sur un jour ouvré (ni samedi, ni dimanche, ni férié) :
   - `"suivant"` : le prochain jour ouvré ;
   - `"precedent"` : le jour ouvré précédent ;
   - `"suivant_modifie"` : le prochain jour ouvré, sauf s'il tombe dans un autre mois que la candidate ; dans ce
     cas, le jour ouvré précédent la candidate.
   Une date reportée peut sortir de `[debut, jusqu_au]` : elle est gardée.
9. Le résultat est trié par ordre croissant, sans doublon (deux candidates reportées au même jour n'en donnent
   qu'une).
