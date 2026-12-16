"""
FactuElec - calcul des factures d'électricité par la méthode des tranches.
Lancement : python factuelec.py
"""

import mysql.connector

# Connexion à la base de données (XAMPP : le mot de passe de root est vide)
HOTE = "localhost"
UTILISATEUR = "root"
MOT_DE_PASSE = ""
BASE = "factuelec"


def calculer_facture(conso):
    """Renvoie le montant à payer, en francs, pour une consommation en kWh.
    Tranche 1 : 0 à 100 kWh à 70 F
    Tranche 2 : 100 à 200 kWh à 100 F
    Tranche 3 : au-delà de 200 kWh à 130 F"""
    if conso <= 100:
        return conso * 70
    elif conso <= 200:
        return 100 * 70 + (conso - 100) * 100
    else:
        return 100 * 70 + 100 * 100 + (conso - 200) * 130


def demander_nombre(message):
    """Redemande tant que la réponse n'est pas un nombre entier positif."""
    while True:
        reponse = input(message).strip()
        if reponse.isdigit():
            return int(reponse)
        print("  -> Tapez un nombre entier.")


def choisir_client(conn):
    """Affiche la liste des clients et renvoie le numéro choisi (0 = annuler)."""
    cur = conn.cursor()
    cur.execute("SELECT id_client, nom, prenom, telephone FROM clients ORDER BY id_client")
    clients = cur.fetchall()
    cur.close()

    for id_client, nom, prenom, telephone in clients:
        print(f"  {id_client}. {nom} {prenom} ({telephone})")

    numeros_valides = [client[0] for client in clients]
    while True:
        numero = demander_nombre("Numéro du client (0 pour annuler) : ")
        if numero == 0 or numero in numeros_valides:
            return numero
        print("  -> Ce numéro n'existe pas dans la liste.")


def ajouter_client(conn):
    """Demande les informations d'un client et l'enregistre dans la base."""
    nom = input("Nom : ").strip().upper()
    while not nom.replace(" ", "").replace("-", "").isalpha():
        nom = input("  -> Lettres uniquement. Nom : ").strip().upper()

    prenom = input("Prénom : ").strip().capitalize()
    while not prenom.replace(" ", "").replace("-", "").isalpha():
        prenom = input("  -> Lettres uniquement. Prénom : ").strip().capitalize()

    telephone = input("Téléphone (8 chiffres) : ").replace(" ", "")
    while len(telephone) != 8 or not telephone.isdigit():
        telephone = input("  -> 8 chiffres exactement. Téléphone : ").replace(" ", "")

    cur = conn.cursor()
    cur.execute(
        "INSERT INTO clients (nom, prenom, telephone) VALUES (%s, %s, %s)",
        (nom, prenom, telephone),
    )
    conn.commit()
    print(f"Client enregistré : {nom} {prenom}, numéro {cur.lastrowid}.")
    cur.close()


def enregistrer_consommation(conn):
    """Calcule la facture d'un client pour un mois et la range dans la base."""
    numero = choisir_client(conn)
    if numero == 0:
        return

    mois = input("Mois (AAAA-MM, par exemple 2026-12) : ").strip()
    while len(mois) != 7 or mois[4] != "-" or not (mois[:4] + mois[5:]).isdigit():
        mois = input("  -> Format AAAA-MM. Mois : ").strip()

    conso = demander_nombre("Consommation du mois en kWh : ")
    montant = calculer_facture(conso)
    print(f"Montant à payer : {montant} F")

    if input("Enregistrer cette facture ? (o/n) : ").strip().lower() != "o":
        print("Facture non enregistrée.")
        return

    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO releves (id_client, mois, consommation, montant) VALUES (%s, %s, %s, %s)",
            (numero, mois, conso, montant),
        )
        conn.commit()
        print("Facture enregistrée.")
    except mysql.connector.IntegrityError:
        print("Une facture existe déjà pour ce client ce mois-là.")
    finally:
        cur.close()


def voir_historique(conn):
    """Affiche toutes les factures d'un client, mois par mois, avec le total."""
    numero = choisir_client(conn)
    if numero == 0:
        return

    cur = conn.cursor()
    cur.execute(
        "SELECT mois, consommation, montant FROM releves WHERE id_client = %s ORDER BY mois",
        (numero,),
    )
    lignes = cur.fetchall()
    cur.close()

    if not lignes:
        print("Aucune facture pour ce client.")
        return

    total_kwh = 0
    total_francs = 0
    for mois, conso, montant in lignes:
        print(f"  {mois}   {conso:>5} kWh   {montant:>8} F")
        total_kwh = total_kwh + conso
        total_francs = total_francs + montant
    print(f"  TOTAL   {total_kwh:>5} kWh   {total_francs:>8} F")


def voir_bilan(conn):
    """Classe les clients d'un mois par consommation et affiche les totaux."""
    mois = input("Mois (AAAA-MM) : ").strip()

    cur = conn.cursor()
    cur.execute(
        "SELECT c.nom, c.prenom, r.consommation, r.montant "
        "FROM releves r JOIN clients c ON c.id_client = r.id_client "
        "WHERE r.mois = %s ORDER BY r.consommation DESC",
        (mois,),
    )
    lignes = cur.fetchall()
    cur.close()

    if not lignes:
        print("Aucune facture pour ce mois.")
        return

    total_kwh = 0
    total_francs = 0
    for rang, (nom, prenom, conso, montant) in enumerate(lignes, start=1):
        print(f"  {rang}. {nom} {prenom} : {conso} kWh, {montant} F")
        total_kwh = total_kwh + conso
        total_francs = total_francs + montant
    print(f"  Nombre de factures   : {len(lignes)}")
    print(f"  Consommation totale  : {total_kwh} kWh")
    print(f"  Consommation moyenne : {total_kwh / len(lignes):.1f} kWh")
    print(f"  Total facturé        : {total_francs} F")


def main():
    """Ouvre la connexion puis affiche le menu jusqu'à ce que l'utilisateur quitte."""
    try:
        conn = mysql.connector.connect(
            host=HOTE, user=UTILISATEUR, password=MOT_DE_PASSE, database=BASE
        )
    except mysql.connector.Error as erreur:
        print(f"Connexion impossible : {erreur}")
        print("Vérifiez que MySQL est démarré et que le mot de passe est correct.")
        return

    while True:
        print("\n---- MENU ----")
        print("1. Ajouter un client")
        print("2. Enregistrer la consommation du mois")
        print("3. Voir l'historique d'un client")
        print("4. Voir le bilan d'un mois")
        print("5. Quitter")
        choix = input("Votre choix (1-5) : ").strip()

        try:
            if choix == "1":
                ajouter_client(conn)
            elif choix == "2":
                enregistrer_consommation(conn)
            elif choix == "3":
                voir_historique(conn)
            elif choix == "4":
                voir_bilan(conn)
            elif choix == "5":
                break
            else:
                print("  -> Tapez un chiffre de 1 à 5.")
        except mysql.connector.Error as erreur:
            print(f"Erreur de base de données : {erreur}")

    conn.close()
    print("Merci d'avoir utilisé FactuElec. À bientôt !")


if __name__ == "__main__":
    main()
