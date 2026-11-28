# Lecteur de configuration

`config.py` lit un texte de configuration et donne accès aux valeurs. Le module existe, mais il ne respecte pas
toute la spécification ci-dessous : c'est elle qui fait foi, pas le code ni ses docstrings.

## API

- `lire(texte: str) -> Config`
- `Config.sections() -> list[str]` : les sections, dans l'ordre de leur première apparition, sans doublon
  (une section vide compte).
- `Config.cles(section) -> list[str]` : les clés de la section, dans l'ordre d'apparition.
  Section inconnue : `CleAbsente`.
- `Config.get(section, cle, defaut=<absent>) -> str` : la valeur, interpolée (voir plus bas).
- `Config.get_int(...)`, `Config.get_bool(...)`, `Config.get_liste(...)` : mêmes paramètres, valeur interpolée
  puis convertie.
- Si la section ou la clé n'existe pas : `defaut` est renvoyé tel quel s'il est fourni (sans conversion ni
  interpolation), sinon `CleAbsente` est levée.
- Toutes les erreurs sont des `ErreurConfig`. `CleAbsente` hérite à la fois de `ErreurConfig` et de `KeyError`.
  Une erreur de lecture contient dans son message `ligne N`, où N est le numéro (à partir de 1) de la ligne
  physique où commence la ligne logique fautive.

## Lignes

1. Une ligne vide (ou faite d'espaces) est ignorée.
2. Une ligne dont le premier caractère non blanc est `#` ou `;` est un commentaire.
3. **Continuation** : une ligne (hors commentaire) qui se termine par `\` (espaces de fin ignorés) continue sur
   la ligne physique suivante. On retire le `\` et les espaces qui le précèdent, on ajoute **un** espace, puis
   la ligne suivante privée de ses espaces de début. La ligne suivante fait toujours partie de la ligne logique,
   même si elle commence par `#`. Un `\` final sur la dernière ligne du texte est simplement retiré.
4. **En-tête de section** : `[nom]`. Le nom est débarrassé de ses espaces et mis en minuscules. Après le `]`,
   on ne tolère que des espaces ou un commentaire (`#` ou `;`). Un nom vide, ou un texte après le `]` qui n'est
   pas un commentaire, est une erreur. Une section peut être rouverte plus loin : ses clés s'ajoutent à la suite.
5. **Clé/valeur** : la clé et la valeur sont séparées par le premier caractère `=` ou `:` de la ligne (celui des
   deux qui vient en premier). La clé est débarrassée de ses espaces et mise en minuscules ; elle ne contient que
   des lettres ASCII, des chiffres, `_` et `-` (le nom d'une section aussi), sinon erreur. Une valeur peut être vide.
6. Une clé avant toute section, une clé déjà définie dans la même section (même si la section a été rouverte),
   ou une ligne qui n'est ni vide, ni commentaire, ni en-tête, ni clé/valeur : erreur.

Les noms de section et de clé sont insensibles à la casse partout, y compris dans `get` et dans l'interpolation.

## Valeurs

7. La valeur est débarrassée de ses espaces de début et de fin.
8. **Commentaire en fin de ligne** : un `#` ou un `;` commence un commentaire s'il est le premier caractère de la
   valeur ou s'il suit un espace ou une tabulation. Sinon il fait partie de la valeur : `url = http://hote/page#ancre`
   garde `#ancre`.
9. **Guillemets** : une valeur qui commence par `"` est une chaîne entre guillemets. Elle s'arrête au prochain `"`
   non échappé ; après lui, seuls des espaces ou un commentaire sont permis (sinon erreur), et un guillemet jamais
   fermé est une erreur. Entre les guillemets, `#` et `;` ne sont pas des commentaires, les espaces sont gardés,
   et les échappements `\"`, `\\`, `\n` (saut de ligne) et `\t` (tabulation) sont traduits. Tout autre
   échappement est une erreur. Les apostrophes `'` n'ont rien de spécial.

## Interpolation (à la lecture, par `get` et les conversions)

10. `${cle}` est remplacé par la valeur de `cle` dans la même section ; `${section.cle}` par celle d'une autre section.
11. La valeur substituée est elle-même interpolée d'abord (récursivement). Une référence à une clé absente est une
    erreur ; une référence circulaire est une erreur dont le message contient `cycle`.
12. `$$` donne un `$` littéral. Le texte produit par une substitution ou par `$$` n'est **jamais** relu : si
    `a = $${x}` alors `a` vaut `${x}`, et `b = ${a}` vaut aussi `${x}`. Un `$` suivi d'autre chose que `$` ou `{`
    reste tel quel ; `${` sans `}` est une erreur.

## Conversions

13. `get_int` : un entier écrit en base 10, avec un signe `+` ou `-` facultatif et des `_` permis **entre deux
    chiffres** (`1_000`). Tout le reste (`12.5`, `0x10`, texte vide, `_1`, `1__0`, chiffres non ASCII) lève
    `ErreurConfig`.
14. `get_bool` : vrai pour `oui`, `vrai`, `true`, `yes`, `on`, `1` ; faux pour `non`, `faux`, `false`, `no`, `off`, `0` ;
    sans tenir compte de la casse. Tout le reste lève `ErreurConfig`.
15. `get_liste` : la valeur découpée sur les virgules, chaque élément débarrassé de ses espaces, les éléments vides
    retirés (`"a, ,b,"` donne `["a", "b"]`, une valeur vide donne `[]`).
