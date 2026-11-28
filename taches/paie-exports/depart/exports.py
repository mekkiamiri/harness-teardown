"""Exports de paie historiques : CSV pour la comptabilité, texte pour l'affichage."""

from decimal import Decimal

from heures import PALIER_25, SEUIL_JOUR, centimes, heures_jour


def _virgule(x: Decimal) -> str:
    return f"{x:.2f}".replace(".", ",")


def export_csv(feuilles) -> str:
    lignes = ["NOM;HEURES;HS25;HS50;MONTANT"]
    for f in sorted(feuilles, key=lambda f: f["nom"].lower()):
        taux = Decimal(f["taux"])
        normales = h25 = h50 = montant = Decimal(0)
        for _, h in heures_jour(f):
            n = min(h, SEUIL_JOUR)
            sup = max(h - SEUIL_JOUR, Decimal(0))
            s25 = min(sup, PALIER_25)
            s50 = sup - s25
            normales += n
            h25 += s25
            h50 += s50
            montant += centimes(taux * (n + s25 * Decimal("1.25") + s50 * Decimal("1.5")))
        lignes.append(";".join([f["nom"].upper(), _virgule(normales), _virgule(h25), _virgule(h50),
                                _virgule(montant)]))
    return "\n".join(lignes) + "\n"


def export_texte(feuilles) -> str:
    lignes = []
    total = Decimal(0)
    for f in feuilles:
        taux = Decimal(f["taux"])
        normales = Decimal(0)
        h25 = Decimal(0)
        h50 = Decimal(0)
        montant = Decimal(0)
        for jour, h in heures_jour(f):
            if h > SEUIL_JOUR:
                sup = h - SEUIL_JOUR
                normales += SEUIL_JOUR
                if sup > PALIER_25:
                    h25 += PALIER_25
                    h50 += sup - PALIER_25
                    montant += centimes(taux * (SEUIL_JOUR + PALIER_25 * Decimal("1.25")
                                                + (sup - PALIER_25) * Decimal("1.5")))
                else:
                    h25 += sup
                    montant += centimes(taux * (SEUIL_JOUR + sup * Decimal("1.25")))
            else:
                normales += h
                montant += centimes(taux * h)
        total += montant
        lignes.append(f"{f['nom'][:12]:<12} {normales:>7.2f} {h25:>6.2f} {h50:>6.2f} {montant:>10.2f}")
    lignes.append("-" * 45)
    lignes.append(f"{'TOTAL':<12} {'':>7} {'':>6} {'':>6} {total:>10.2f}")
    return "\n".join(lignes) + "\n"
