"""Facture : lignes, bons de réduction, totaux."""

from decimal import Decimal

from monnaie import ZERO, arrondir
from remises import remise_appliquee
from taxes import ventiler


PORT = Decimal("4.90")
FRANCO = Decimal("50.00")


class Facture:
    def __init__(self):
        self._lignes = []   # [produit, quantite, remise_saisie]
        self._bons = Decimal(0)

    def ajouter(self, produit, quantite, remise=0):
        if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite < 1:
            raise ValueError("quantité invalide")
        remise = Decimal(remise)
        if not (0 <= remise <= 100):
            raise ValueError("remise invalide")
        for ligne in self._lignes:
            if ligne[0].ref == produit.ref and ligne[2] == remise:
                ligne[1] += quantite
                return
        self._lignes.append([produit, quantite, remise])

    def appliquer_bon(self, montant):
        montant = Decimal(montant)
        if montant < 0:
            raise ValueError("bon négatif")
        self._bons += montant

    def _nets(self):
        """(produit, quantité, remise appliquée, net HT avant bon) pour chaque ligne."""
        familles: dict[str, int] = {}
        for produit, quantite, _ in self._lignes:
            if produit.famille is not None:
                familles[produit.famille] = familles.get(produit.famille, 0) + quantite
        nets = []
        for produit, quantite, saisie in self._lignes:
            volume = familles[produit.famille] if produit.famille is not None else quantite
            taux = remise_appliquee(volume, saisie)
            nets.append((produit, quantite, taux,
                         arrondir(produit.prix_ht * quantite * (1 - taux / Decimal(100)))))
        return nets

    def lignes(self):
        nets = self._nets()
        total = sum((n for *_, n in nets), Decimal(0))
        bon = min(self._bons, total)
        parts = []
        if total > 0 and bon > 0:
            for _, _, _, net in nets[:-1]:
                parts.append(arrondir(bon * net / total))
            parts.append(bon - sum(parts, Decimal(0)))
        else:
            parts = [Decimal(0)] * len(nets)
        return [(p.ref, q, t, arrondir(net - part)) for (p, q, t, net), part in zip(nets, parts)]

    def totaux(self):
        lignes = self.lignes()
        produits = {p.ref: p for p, _, _ in self._lignes}
        ht = sum((l[3] for l in lignes), ZERO)
        port = PORT if lignes and ht < FRANCO else ZERO
        bases = [(produits[ref].taux, net) for ref, _, _, net in lignes]
        if port:
            bases.append(("normal", port))
        tva = ventiler(bases)
        ht += port
        return {"ht": arrondir(ht), "port": port, "tva": tva, "ttc": arrondir(ht + sum(tva.values(), ZERO))}
