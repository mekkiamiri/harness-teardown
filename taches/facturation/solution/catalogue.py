"""Produits et taux de TVA."""

from dataclasses import dataclass
from decimal import Decimal

TAUX = {
    "normal": Decimal("0.20"),
    "intermediaire": Decimal("0.10"),
    "reduit": Decimal("0.055"),
    "super-reduit": Decimal("0.021"),
}


@dataclass(frozen=True)
class Produit:
    ref: str
    libelle: str
    prix_ht: Decimal
    taux: str

    def __post_init__(self):
        if self.taux not in TAUX:
            raise ValueError(f"taux de TVA inconnu : {self.taux}")

    @property
    def taux_tva(self) -> Decimal:
        return TAUX[self.taux]
