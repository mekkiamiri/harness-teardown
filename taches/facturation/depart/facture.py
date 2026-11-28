"""Facture : lignes, bons de réduction, totaux."""

from decimal import Decimal

from monnaie import ZERO, arrondir
from remises import remise_appliquee
from taxes import ventiler


class Facture:
    def __init__(self):
        self._lignes = []   # [produit, quantite, remise_saisie]
        self._bons = Decimal(0)

    def ajouter(self, produit, quantite, remise=0):
        if not isinstance(quantite, int) or quantite < 1:
            raise ValueError("quantité invalide")
        remise = Decimal(remise)
        if not (0 <= remise <= 100):
            raise ValueError("remise invalide")
        self._lignes.append([produit, quantite, remise])

    def appliquer_bon(self, montant):
        self._bons += Decimal(montant)

    def _nets(self):
        nets = []
        for produit, quantite, saisie in self._lignes:
            taux = remise_appliquee(quantite, saisie)
            nets.append((produit, quantite, taux,
                         arrondir(produit.prix_ht * quantite * (1 - taux / Decimal(100)))))
        return nets

    def lignes(self):
        nets = self._nets()
        total = sum((n for *_, n in nets), Decimal(0))
        resultat = []
        for produit, quantite, taux, net in nets:
            part = arrondir(self._bons * net / total) if total else Decimal(0)
            resultat.append((produit.ref, quantite, taux, net - part))
        return resultat

    def totaux(self):
        lignes = self.lignes()
        produits = {p.ref: p for p, _, _ in self._lignes}
        ht = sum((l[3] for l in lignes), ZERO)
        tva = ventiler([(produits[ref].taux, net) for ref, _, _, net in lignes])
        return {"ht": ht, "tva": tva, "ttc": ht + sum(tva.values(), ZERO)}
