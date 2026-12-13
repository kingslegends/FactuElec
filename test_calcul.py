"""
Vérification du calcul des factures (sans base de données).
Lancement : python test_calcul.py
"""

from factuelec import calculer_facture

# (consommation en kWh, montant attendu en F)
CAS = [
    (0, 0),
    (80, 5600),        # tout dans la tranche 1
    (100, 7000),       # pile à la limite de la tranche 1
    (150, 12000),      # 100 x 70 + 50 x 100
    (200, 17000),      # pile à la limite de la tranche 2
    (250, 23500),      # 100 x 70 + 100 x 100 + 50 x 130
]

reussis = 0
for consommation, attendu in CAS:
    montant, details = calculer_facture(consommation)
    if montant == attendu:
        print(f"OK      {consommation:>4} kWh -> {montant} F")
        reussis = reussis + 1
    else:
        print(f"ERREUR  {consommation:>4} kWh -> {montant} F au lieu de {attendu} F")

print(f"\n{reussis} cas réussis sur {len(CAS)}.")
