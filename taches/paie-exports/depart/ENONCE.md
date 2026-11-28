# Exports de paie

Le code calcule la paie à partir de feuilles de temps et la publie sous trois formats : `export_csv` et
`export_texte` (dans `exports.py`), `export_json` (dans `api.py`). Une feuille de temps :

```python
{"nom": "Durand", "taux": "15.50", "jours": [("2027-03-01", "8"), ("2027-03-02", "7.5"), ...]}
{"nom": "Morel", "taux": "12", "contrat": "24", "jours": [...]}    # temps partiel : 24 h par semaine
```

(taux horaire, heures et contrat en texte décimal, dates au format ISO). `contrat` est facultatif (35 par défaut).

## Le bug

Les heures supplémentaires sont calculées **par jour** (au-delà de 7 h). C'est faux : depuis l'accord d'entreprise,
elles se calculent **par semaine**. Les trois exports doivent appliquer la règle ci-dessous, et donner les mêmes
heures et les mêmes montants.

## Règle de calcul (fait foi)

1. Les jours d'une feuille sont regroupés par **semaine ISO** (du lundi au dimanche ; une semaine qui chevauche
   deux années reste une seule semaine). Une date présente plusieurs fois dans la feuille : ses heures s'additionnent.
2. Pour chaque semaine, avec `t` le total des heures de la semaine (toutes les heures comptent, dimanches et
   fériés compris) et `c` le contrat hebdomadaire (35 par défaut ; un contrat supérieur à 35, nul ou négatif lève `ValueError`) :
   - heures de base = la part de `t` jusqu'à `c` ;
   - heures complémentaires à 10 % = la part de `t` entre `c` et `min(1,1 × c, 35)` ;
   - heures complémentaires à 25 % = la part de `t` entre `min(1,1 × c, 35)` et 35 ;
   - heures supplémentaires à 25 % = la part de `t` entre 35 et 43 heures ;
   - heures supplémentaires à 50 % = la part de `t` au-delà de 43 heures.
   (Avec `c` = 35, il n'y a jamais d'heures complémentaires.)
3. Majorations de jour, qui s'ajoutent aux précédentes : chaque heure travaillée un **dimanche** donne
   + 50 % du taux ; chaque heure travaillée un **jour férié** (`heures.FERIES`) donne + 100 % du taux. Un férié qui
   tombe un dimanche ne donne que les + 100 %.
4. Montant d'un salarié = taux × (base + 1,10 × compl. 10 % + 1,25 × compl. 25 % + 1,25 × sup. 25 %
   + 1,5 × sup. 50 % + 0,5 × heures de dimanche non fériées + 1 × heures fériées), toutes semaines confondues,
   **arrondi une seule fois**, au centime, au demi supérieur. Aucun arrondi intermédiaire.
5. Les heures affichées gardent les trois colonnes actuelles : la colonne des heures normales affiche
   base + complémentaires (10 % et 25 %) ; les deux autres, les heures supplémentaires à 25 % et à 50 %. Les
   majorations de jour ne changent que le montant. Le total général (texte, JSON) est la somme des montants
   arrondis des salariés.

## Ce qui ne doit pas changer

D'autres outils lisent ces exports : en dehors des nombres corrigés par la nouvelle règle, chaque format doit rester
**identique au caractère près** à ce qu'il produit aujourd'hui (en-têtes, séparateurs, ordre des salariés, largeur
des colonnes, troncature des noms, casse, décimales, sauts de ligne, indentation et ordre des clés JSON, accents).
Les trois formats n'ont pas tous les mêmes conventions, et c'est voulu. La signature des trois fonctions et le
module où chacune se trouve ne changent pas ; le reste du code peut être réorganisé.
