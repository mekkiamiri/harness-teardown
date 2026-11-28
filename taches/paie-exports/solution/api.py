"""Export JSON pour le portail des salariés (ajouté plus tard, par une autre équipe)."""

import json
from decimal import Decimal

from heures import calculer


def export_json(feuilles) -> str:
    employes = []
    total = Decimal(0)
    for f in sorted(feuilles, key=lambda f: f["nom"]):
        normales, h25, h50, montant = calculer(f)
        total += montant
        cumul = {"normales": normales, "sup25": h25, "sup50": h50}
        employes.append({"nom": f["nom"], "heures": {k: f"{v:.2f}" for k, v in cumul.items()},
                         "montant": f"{montant:.2f}"})
    return json.dumps({"employes": employes, "total": f"{total:.2f}"}, ensure_ascii=False, sort_keys=True, indent=2)
