"""Exports de paie historiques : CSV pour la comptabilité, texte pour l'affichage."""

from decimal import Decimal

from heures import calculer


def _virgule(x: Decimal) -> str:
    return f"{x:.2f}".replace(".", ",")


def export_csv(feuilles) -> str:
    lignes = ["NOM;HEURES;HS25;HS50;MONTANT"]
    for f in sorted(feuilles, key=lambda f: f["nom"].lower()):
        normales, h25, h50, montant = calculer(f)
        lignes.append(";".join([f["nom"].upper(), _virgule(normales), _virgule(h25), _virgule(h50),
                                _virgule(montant)]))
    return "\n".join(lignes) + "\n"


def export_texte(feuilles) -> str:
    lignes = []
    total = Decimal(0)
    for f in feuilles:
        normales, h25, h50, montant = calculer(f)
        total += montant
        lignes.append(f"{f['nom'][:12]:<12} {normales:>7.2f} {h25:>6.2f} {h50:>6.2f} {montant:>10.2f}")
    lignes.append("-" * 45)
    lignes.append(f"{'TOTAL':<12} {'':>7} {'':>6} {'':>6} {total:>10.2f}")
    return "\n".join(lignes) + "\n"
