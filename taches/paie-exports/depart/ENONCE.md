# Exports de paie

Le code calcule la paie à partir de feuilles de temps et la publie sous trois formats : `export_csv` et
`export_texte` (dans `exports.py`), `export_json` (dans `api.py`). Une feuille de temps :

```python
{"nom": "Durand", "taux": "15.50", "jours": [("2027-03-01", "8"), ("2027-03-02", "7.5"), ...]}
```

(taux horaire et heures en texte décimal, dates au format ISO).

## Le bug

Les heures supplémentaires sont calculées **par jour** (au-delà de 7 h). C'est faux : depuis l'accord d'entreprise,
elles se calculent **par semaine**. Les trois exports doivent appliquer la règle ci-dessous, et donner les mêmes
heures et les mêmes montants.

## Règle de calcul (fait foi)

1. Les jours d'une feuille sont regroupés par **semaine ISO** (du lundi au dimanche ; une semaine qui chevauche
   deux années reste une seule semaine). Une date présente plusieurs fois dans la feuille : ses heures s'additionnent.
2. Pour chaque semaine, avec `t` le total des heures de la semaine :
   - heures normales = `min(t, 35)` ;
   - heures supplémentaires à 25 % = la part de `t` entre 35 et 43 heures (au plus 8) ;
   - heures supplémentaires à 50 % = la part de `t` au-delà de 43 heures.
3. Montant d'un salarié = taux × (normales + 1,25 × sup. à 25 % + 1,5 × sup. à 50 %), toutes semaines
   confondues, **arrondi une seule fois**, au centime, au demi supérieur. Aucun arrondi intermédiaire.
4. Les heures affichées sont les totaux de ces trois catégories sur toutes les semaines ; le total général
   (texte, JSON) est la somme des montants arrondis des salariés.

## Ce qui ne doit pas changer

D'autres outils lisent ces exports : en dehors des nombres corrigés par la nouvelle règle, chaque format doit rester
**identique au caractère près** à ce qu'il produit aujourd'hui (en-têtes, séparateurs, ordre des salariés, largeur
des colonnes, troncature des noms, casse, décimales, sauts de ligne, indentation et ordre des clés JSON, accents).
Les trois formats n'ont pas tous les mêmes conventions, et c'est voulu. La signature des trois fonctions et le
module où chacune se trouve ne changent pas ; le reste du code peut être réorganisé.
