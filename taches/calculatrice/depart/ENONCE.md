# Calculatrice exacte

`calc.evaluer(texte, variables=None)` évalue des expressions arithmétiques **exactes** (sans `float`) et renvoie
toujours une `fractions.Fraction`, même pour un entier. Le module existe mais s'écarte de la spécification
ci-dessous, qui fait foi. `variables` est un dictionnaire `nom -> int | Fraction` ; il n'est jamais modifié.

Toute erreur lève `ErreurCalcul` (qui hérite de `ValueError`), avec un attribut entier `position` (voir « Erreurs »).

## Lexique

Le texte est découpé de gauche à droite ; les espaces sont permis entre deux éléments.

- **Nombre** : `[0-9](_?[0-9])*`, éventuellement suivi d'un point et de chiffres de la même forme, puis
  éventuellement d'un exposant `e` ou `E`, d'un signe facultatif et de chiffres de la même forme.
  Exemples : `3`, `3.25` (13/4 exactement), `1_000`, `1.5e3`, `2E-2`, `1e+2`. Le `_` n'est permis qu'entre deux
  chiffres. Un nombre (lu selon cette forme, le plus long possible) immédiatement suivi d'un chiffre, d'un `.` ou
  d'un `_` est mal formé (`5.`, `1_`, `1__0`, `1.5.2`, `1._5`). Un `e` qui n'est pas suivi d'un exposant valide
  ne fait pas partie du nombre (`1e` est le nombre `1` suivi du nom `e`).
- **Nom** : une lettre ASCII ou `_`, puis des lettres ASCII, chiffres ou `_`. Les noms distinguent la casse.
- **Symboles** : `+ - * / // % ^ ! ( ) , = ; == != < <= > >=`. On prend toujours le symbole **le plus long**
  possible : `3!=6` se lit `3 != 6`.
- Tout autre caractère est une erreur (`.5` commence par un caractère invalide).

## Syntaxe et priorités

Du moins prioritaire au plus prioritaire :

1. comparaisons `== != < <= > >=` : **non associatives** (`1 < 2 < 3` est une erreur) ; elles valent 1 (vrai) ou 0 ;
2. `+` et `-` binaires, associatifs à gauche ;
3. `*`, `/`, `//`, `%`, associatifs à gauche ;
4. `+` et `-` unaires (préfixes, cumulables : `--2` vaut 2) ;
5. `^` (puissance), **associatif à droite**, plus prioritaire que le moins unaire placé devant lui : `-2^2` vaut -4,
   `2^3^2` vaut 512. L'exposant peut commencer par un signe : `2^-1` vaut 1/2 ; `2^-1^2` se lit `2^(-(1^2))` ;
6. `!` (factorielle, suffixe, répétable) : `3!!` vaut 720, `-3!` vaut -6, `2^3!` vaut 64, `3!^2` vaut 36 ;
7. nombres, noms, appels de fonction `nom(arg, …)`, parenthèses. Parenthèses et arguments contiennent une
   expression complète (comparaison comprise).

Deux opérandes qui se suivent sans opérateur sont une erreur : pas de multiplication implicite (`2(3)`, `2 x`,
`(1)(2)`). Le texte doit se lire en entier (`1 + 2)` et `1 2` sont des erreurs).

## Opérations

- `/` est la division exacte. `//` est la division entière **par défaut** (vers moins l'infini) : `-7 // 2` vaut -4,
  `7/2 // 1` vaut 3. `%` est le reste associé : `a % b = a - b × (a // b)`, du signe de `b` (`-7 % 2` vaut 1,
  `7 % -2` vaut -1, `7/2 % 1` vaut 1/2). Diviser par zéro (`/`, `//` ou `%`) est une erreur.
- `a ^ b` : `b` doit être un entier dont la valeur absolue ne dépasse pas 1000. `0 ^ 0` vaut 1 ; `0` à une
  puissance négative est une erreur.
- `n!` : `n` doit être un entier entre 0 et 1000 inclus.

## Fonctions

Un nom suivi de `(` (des espaces peuvent les séparer) est un appel. Fonctions connues :

- `min(a, …)` et `max(a, …)` : au moins un argument ;
- `abs(x)` : exactement un argument ;
- `arrondi(x, n)` : exactement deux arguments ; `n` doit valoir un entier ≥ 0 ; arrondit `x` à `n` décimales, la
  moitié s'arrondissant en s'éloignant de zéro (`arrondi(2.345, 2)` vaut 2.35, `arrondi(-2.5, 0)` vaut -3).

Fonction inconnue, mauvais nombre d'arguments, argument vide (`max(1,)`), nom de fonction sans parenthèses
(`abs + 1`, même si `variables` contient ce nom) : erreur.

## Variables et instructions

- Un nom qui n'est pas suivi de `(` est une variable ; une variable inconnue est une erreur dont le message contient
  son nom.
- Le texte est une suite d'instructions séparées par `;`. Une instruction est une expression, ou une affectation
  `nom = expression` (un nom suivi de `=` au début de l'instruction). L'affectation crée ou remplace la variable
  pour les instructions suivantes du même texte, sans toucher au dictionnaire reçu, et vaut la valeur affectée.
- Le résultat est la valeur de la dernière instruction. Les instructions vides sont ignorées (`1;;2`, `;` final) ;
  un texte sans aucune instruction est une erreur.
- Affecter un nom de fonction (`max = 3`) est une erreur ; un `=` ailleurs (`1 = 2`, `a = b = 3`, `3! = 6`) aussi.

## Erreurs : ordre et position

Le traitement se fait en trois temps, et la première erreur rencontrée est levée :

1. **lexique** : tout le texte est découpé ; la première erreur de lexique l'emporte sur tout le reste ;
2. **analyse** : tout le texte est analysé, dans l'ordre de lecture ; la première erreur de syntaxe l'emporte sur
   toute erreur de calcul, même placée avant elle ;
3. **évaluation** : les instructions sont évaluées dans l'ordre ; dans une opération, l'opérande gauche, puis le
   droit, puis l'opération elle-même ; les arguments d'une fonction de gauche à droite, puis la fonction.

`position` est l'indice (à partir de 0) d'un caractère du texte :

| Erreur | Temps | `position` |
|---|---|---|
| caractère invalide | lexique | ce caractère |
| nombre mal formé | lexique | le premier caractère du nombre |
| élément inattendu (y compris un `=` mal placé, une 2e comparaison) | analyse | le premier caractère de cet élément |
| texte qui s'arrête trop tôt, texte sans instruction | analyse | `len(texte)` |
| fonction inconnue, nom de fonction sans parenthèses, affectation d'un nom de fonction | analyse | le début du nom, signalé dès la lecture du nom |
| mauvais nombre d'arguments | analyse | le début du nom de la fonction, signalé à la lecture de la parenthèse fermante de l'appel (une erreur dans les arguments passe donc avant) |
| variable inconnue | évaluation | le début du nom |
| division par zéro | évaluation | l'opérateur (`/`, `//` ou `%`) |
| exposant invalide, zéro à une puissance négative | évaluation | le `^` |
| factorielle invalide | évaluation | le `!` |
| `n` invalide dans `arrondi` | évaluation | le début du nom `arrondi` |
