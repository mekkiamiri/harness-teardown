"""Export JSON pour le portail des salariés (ajouté plus tard, par une autre équipe)."""

import json
from decimal import Decimal

from heures import centimes

SEUIL = 7
PALIER = 2


def export_json(feuilles) -> str:
    employes = []
    total = Decimal(0)
    for f in sorted(feuilles, key=lambda f: f["nom"]):
        taux = Decimal(f["taux"])
        cumul = {"normales": Decimal(0), "sup25": Decimal(0), "sup50": Decimal(0)}
        montant = Decimal(0)
        for _, texte in f["jours"]:
            h = Decimal(texte)
            sup = max(h - SEUIL, 0)
            jour = {"normales": h - sup, "sup25": min(sup, PALIER), "sup50": max(sup - PALIER, 0)}
            for k, v in jour.items():
                cumul[k] += v
            montant += centimes(taux * (jour["normales"] + jour["sup25"] * Decimal("1.25")
                                        + jour["sup50"] * Decimal("1.5")))
        total += montant
        employes.append({"nom": f["nom"], "heures": {k: f"{v:.2f}" for k, v in cumul.items()},
                         "montant": f"{montant:.2f}"})
    return json.dumps({"employes": employes, "total": f"{total:.2f}"}, ensure_ascii=False, sort_keys=True, indent=2)
