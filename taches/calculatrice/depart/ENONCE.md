# Calculatrice exacte

`calc.evaluer(texte, variables=None)` évalue des expressions arithmétiques **exactes** (sans `float`) et renvoie
toujours une `fractions.Fraction`, même pour un entier. Le module existe mais s'écarte de la spécification
ci-dessous, qui fait foi. Toute erreur (syntaxe, nom inconnu, division par zéro…) lève `ErreurCalcul`, qui hérite
de `ValueError`. `variables` est un dictionnaire `nom -> int | Fraction` ; il n'est jamais modifié.

## Lexique

- **Nombre** : des chiffres, éventuellement suivis d'un point et d'au moins un chiffre (`3`, `3.25`). `.5` et `5.`
  sont des erreurs. `3.25` vaut exactement 13/4.
- **Nom** : une lettre ASCII ou `_`, puis des lettres ASCII, chiffres ou `_`. Les noms distinguent la casse.
- **Symboles** : `+ - * / // % ^ ( ) , = ;`. Les espaces sont permis entre deux éléments. Tout autre caractère
  est une erreur.

## Syntaxe et priorités

Du moins prioritaire au plus prioritaire :

1. `+` et `-` binaires, associatifs à gauche ;
2. `*`, `/`, `//`, `%`, associatifs à gauche ;
3. `+` et `-` unaires (préfixes, cumulables : `--2` vaut 2) ;
4. `^` (puissance), **associatif à droite**, et plus prioritaire que le moins unaire placé devant lui :
   `-2^2` vaut -4, `2^3^2` vaut 512. L'exposant peut lui-même commencer par un signe : `2^-1` vaut 1/2,
   `2^-1^2` se lit `2^(-(1^2))` et vaut 1/2.
5. nombres, noms, appels de fonction `nom(arg, arg, …)`, parenthèses.

Deux opérandes qui se suivent sans opérateur sont une erreur : pas de multiplication implicite (`2(3)`, `2 x`,
`(1)(2)`). Un texte qui ne se lit pas en entier est une erreur (`1 + 2)` ou `1 2`).

## Opérations

- `/` est la division exacte. `//` est la division entière **par défaut** (vers moins l'infini) :
  `-7 // 2` vaut -4, et `7/2 // 1` vaut 3. `%` est le reste associé : `a % b = a - b × (a // b)`, du signe de `b`
  (`-7 % 2` vaut 1, `7 % -2` vaut -1) ; il marche aussi sur des fractions (`7/2 % 1` vaut 1/2).
  Diviser par zéro (avec `/`, `//` ou `%`) est une erreur.
- `a ^ b` : `b` doit être un entier (après calcul) dont la valeur absolue ne dépasse pas 1000, sinon erreur.
  `0 ^ 0` vaut 1, `0` élevé à une puissance négative est une erreur.

## Fonctions

Un nom suivi de `(` est un appel de fonction (des espaces peuvent les séparer). Fonctions connues :

- `min(a, …)` et `max(a, …)` : au moins un argument ;
- `abs(x)` : exactement un argument ;
- `arrondi(x, n)` : exactement deux arguments ; `n` est un entier ≥ 0 ; arrondit `x` à `n` décimales, la moitié
  s'arrondissant en s'éloignant de zéro (`arrondi(2.345, 2)` vaut 2.35, `arrondi(-2.5, 0)` vaut -3).

Mauvais nombre d'arguments, fonction inconnue, argument vide (`max(1,)`) : erreur. Un nom de fonction utilisé sans
parenthèses (`abs + 1`) est une erreur, même si `variables` contient ce nom.

## Variables et instructions

- Un nom qui n'est pas suivi de `(` est une variable ; une variable inconnue est une erreur dont le message
  contient son nom.
- Le texte est une suite d'instructions séparées par `;`. Une instruction est soit une expression, soit une
  affectation `nom = expression`. Une affectation crée ou remplace la variable pour les instructions suivantes
  du même texte (sans toucher au dictionnaire `variables` reçu) et vaut la valeur affectée.
- Le résultat est la valeur de la dernière instruction. Les instructions vides (`1;;2`, un `;` final) sont ignorées ;
  un texte sans aucune instruction est une erreur.
- Affecter un nom de fonction (`max = 3`) est une erreur. `=` ailleurs qu'après un nom en début d'instruction
  (`1 = 2`, `a = b = 3`) est une erreur.
