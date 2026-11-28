# Agenda multi-fuseaux

`agenda.py` planifie des réunions entre des équipes de plusieurs pays. Les fuseaux sont des noms IANA
(`Europe/Paris`, `America/New_York`, `UTC`…), lus avec `zoneinfo` (bibliothèque standard). Le module existe, mais
des utilisateurs signalent des heures fausses autour des changements d'heure. Les règles ci-dessous font foi.

## Formats

- Une **heure locale** s'écrit exactement `AAAA-MM-JJTHH:MM` (`2027-03-28T02:30`) : ni secondes, ni décalage, chiffres
  sur 2 ou 4 positions. Tout autre texte, ou une date qui n'existe pas au calendrier, lève `ValueError`.
- Un **affichage** s'écrit `AAAA-MM-JJTHH:MM±HH:MM` : l'heure locale dans le fuseau demandé, suivie du décalage avec
  UTC de cet instant (`2027-03-28T03:30+02:00`, `2027-01-10T08:00-03:30`, `2027-01-10T12:00+00:00`).
- Un nom de fuseau inconnu ou invalide lève `ValueError` (et pas une autre exception).

## Résoudre une heure locale

Une heure locale désigne un **instant** (un point du temps réel) :

1. si elle existe une seule fois dans le fuseau, c'est cet instant ;
2. si elle existe **deux fois** (on recule les montres : `02:30` à Paris le 31 octobre 2027), c'est la **première**
   des deux, sauf indication contraire (règle 7) ;
3. si elle **n'existe pas** (on avance les montres : `02:30` à Paris le 28 mars 2027), elle est décalée vers l'avant
   de la durée du saut : `02:30` donne l'instant affiché `03:30+02:00`. Le saut ne dure pas toujours une heure
   (30 minutes à `Australia/Lord_Howe`).

## API

4. `convertir(heure, de, vers) -> str` : résout `heure` dans le fuseau `de`, et l'affiche dans le fuseau `vers`.
5. `repeter(debut, fuseau, pas, nombre) -> list[str]` : `nombre` (entier ≥ 0) occurrences affichées dans `fuseau`,
   la première étant `debut` résolue. `pas` s'écrit `<entier ≥ 1><unité>`, unité `min`, `h`, `j` ou `mois`
   (`90min`, `2h`, `1j`, `7j`, `1mois`) :
   - `min` et `h` : des durées **réelles** écoulées (une réunion « toutes les 24 h » qui traverse un changement
     d'heure ne retombe pas à la même heure affichée) ;
   - `j` et `mois` : la **même heure locale** que `debut`, tous les `n` jours ou `n` mois du calendrier, chaque
     occurrence étant résolue à partir de l'heure locale d'origine (règles 1 à 3) : une occurrence décalée par un
     saut ne décale pas les suivantes. Pour `mois`, un jour qui n'existe pas dans le mois (31 avril) devient le
     dernier jour du mois.
   - Un `pas` ou un `nombre` invalide lève `ValueError`.
6. `duree(debut, fin, fuseau) -> int` : le nombre de minutes **réellement écoulées** entre les deux heures locales
   (négatif si `fin` est avant `debut`).
7. Dans `duree`, `fin` est la fin d'un créneau : si elle est ambiguë (règle 2), c'est la **seconde** occurrence.
   `debut` suit la règle 2 (la première).
