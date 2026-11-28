# Facturation

Un petit module de facturation, réparti en cinq fichiers : `monnaie.py`, `catalogue.py`, `remises.py`,
`taxes.py`, `facture.py`. Des clients signalent des totaux faux. Les règles ci-dessous font foi ; le code et ses
commentaires peuvent se tromper. Plusieurs défauts peuvent se cacher dans des fichiers différents.

## API

```python
from decimal import Decimal
from catalogue import Produit
from facture import Facture

stylo = Produit("ST-01", "Stylo", Decimal("1.20"), "normal")
f = Facture()
f.ajouter(stylo, 12)                # quantité, remise saisie facultative en % : f.ajouter(stylo, 3, remise=15)
f.appliquer_bon(Decimal("5.00"))    # bon de réduction HT, facultatif
f.lignes()   # [(ref, quantite, taux_de_remise_appliqué, net_ht_après_bon), ...] dans l'ordre d'ajout
f.totaux()   # {"ht": Decimal, "tva": {"normal": Decimal, ...}, "ttc": Decimal}
```

Taux de TVA (`catalogue.TAUX`) : `normal` 20 %, `intermediaire` 10 %, `reduit` 5,5 %, `super-reduit` 2,1 %.
Un taux inconnu à la création d'un `Produit` lève `ValueError`.

## Règles

1. **Arrondi** : tout arrondi se fait au centime, **au demi supérieur** (0,125 donne 0,13 ; 0,085 donne 0,09).
   Aucun calcul intermédiaire ne passe par un `float`.
2. **Regroupement** : ajouter un produit déjà présent avec la **même remise saisie** augmente la quantité de sa
   ligne existante, au lieu de créer une ligne. Avec une remise saisie différente, c'est une nouvelle ligne.
3. **Remise de volume** : 5 % à partir de 10 unités sur une ligne, 10 % à partir de 50 unités (seuils inclus),
   calculée sur la quantité de la ligne après regroupement.
4. **Remise appliquée** : la plus forte des deux, remise saisie ou remise de volume. Elles ne se cumulent jamais.
5. **Net HT d'une ligne** = prix HT × quantité × (1 − remise / 100), arrondi (règle 1).
6. **Bon de réduction** : un montant HT fixe, réparti entre les lignes au prorata de leur net HT. La part de
   chaque ligne est arrondie (règle 1), sauf celle de la **dernière** ligne, qui reçoit le reste : la somme des
   parts est exactement égale au bon. Plusieurs bons s'additionnent. Si le total des bons dépasse le total HT,
   il est ramené au total HT (la facture tombe à 0, jamais en négatif). La répartition est recalculée à chaque
   appel de `lignes()` ou `totaux()` (un produit ajouté après le bon en reçoit sa part). Un bon négatif lève
   `ValueError`.
7. **TVA** : pour chaque taux présent, la TVA se calcule une seule fois sur la **somme** des nets HT (après bon)
   des lignes à ce taux, puis s'arrondit (règle 1). On ne fait pas la somme de TVA arrondies ligne par ligne.
   Le dictionnaire `tva` ne contient que les taux présents sur la facture.
8. **Totaux** : `ht` = somme des nets HT après bon ; `ttc` = `ht` + somme des TVA.
9. Une quantité doit être un entier ≥ 1, une remise saisie un nombre entre 0 et 100 inclus ; sinon `ValueError`.
   Une facture vide a des totaux nuls et un dictionnaire `tva` vide.
