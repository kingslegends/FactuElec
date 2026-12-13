"""
FactuElec - Calcul des factures d'électricité par la méthode des tranches

Mini-projet d'algorithmique et Python (ISTB, Lomé).
Le programme enregistre les clients et leur consommation mensuelle,
calcule chaque facture tranche par tranche et garde tout l'historique
dans une base de données MySQL.

Lancement : python factuelec.py
"""

from datetime import date

try:
    import mysql.connector
except ImportError:
    print("Le module mysql-connector-python n'est pas installé.")
    print("Installez-le avec la commande : pip install mysql-connector-python")
    raise SystemExit


# ============================================================
# 1. PARAMÈTRES
# ============================================================

# Connexion à la base (avec XAMPP, le mot de passe de root est vide).
HOTE = "localhost"
UTILISATEUR = "root"
MOT_DE_PASSE = ""
BASE = "factuelec"

# Barème : un tableau d'enregistrements, une ligne par tranche.
# "limite" = dernier kWh de la tranche ; None = pas de limite (dernière tranche).
# Pour changer un tarif, il suffit de modifier cette liste.
BAREME = [
    {"limite": 100, "prix": 70},
    {"limite": 200, "prix": 100},
    {"limite": None, "prix": 130},
]

CONSOMMATION_MAX = 99999      # en kWh, pour éviter les fautes de frappe énormes
LIGNE = "=" * 56
TIRETS = "-" * 56


# ============================================================
# 2. LE CALCUL DE LA FACTURE (méthode des tranches)
# ============================================================

def calculer_facture(consommation):
    """Découpe la consommation en tranches.
    Renvoie le montant total et le détail de chaque tranche utilisée."""
    montant = 0
    details = []
    debut = 0                          # premier kWh de la tranche en cours

    for i in range(len(BAREME)):
        tranche = BAREME[i]
        if consommation > debut:       # il reste des kWh à facturer
            # Jusqu'où va-t-on dans cette tranche ?
            if tranche["limite"] is None or consommation <= tranche["limite"]:
                fin = consommation
            else:
                fin = tranche["limite"]

            quantite = fin - debut
            sous_total = quantite * tranche["prix"]
            details.append({"tranche": i + 1, "quantite": quantite,
                            "prix": tranche["prix"], "sous_total": sous_total})
            montant = montant + sous_total
            debut = fin

    return montant, details


# ============================================================
# 3. OUTILS DE SAISIE ET D'AFFICHAGE
# ============================================================

def en_francs(montant):
    """23500 -> '23 500 F'"""
    return f"{montant:,}".replace(",", " ") + " F"


def saisir_entier(message, minimum, maximum):
    """Redemande tant que la saisie n'est pas un entier entre minimum et maximum.
    Python n'a pas de boucle Répéter ... Jusqu'à : on l'imite avec while True."""
    while True:
        saisie = input(message).strip()
        if not saisie.isdecimal():
            print("  -> Tapez un nombre entier, sans lettres ni signe moins.")
        elif int(saisie) < minimum or int(saisie) > maximum:
            print(f"  -> Le nombre doit être compris entre {minimum} et {maximum}.")
        else:
            return int(saisie)


def est_un_nom_valide(texte):
    """Un nom ne contient que des lettres, des espaces, des tirets ou des apostrophes."""
    if texte == "" or len(texte) > 50:
        return False
    nb_lettres = 0
    for caractere in texte:
        if caractere.isalpha():
            nb_lettres = nb_lettres + 1
        elif caractere not in " -'":
            return False
    return nb_lettres > 0


def saisir_nom(message):
    while True:
        texte = input(message).strip()
        if est_un_nom_valide(texte):
            return texte
        print("  -> Lettres uniquement (50 au maximum), sans chiffres.")


def saisir_telephone():
    """Numéro togolais : 8 chiffres, avec ou sans espaces (ex. 90 12 34 56)."""
    while True:
        numero = input("Téléphone (8 chiffres) : ").replace(" ", "")
        if numero.isdecimal() and len(numero) == 8:
            return numero
        print("  -> Le numéro doit contenir exactement 8 chiffres.")


def mois_valide(texte):
    """Vérifie le format AAAA-MM, par exemple 2026-12."""
    if len(texte) != 7 or texte[4] != "-":
        return False
    annee = texte[0:4]
    mois = texte[5:7]
    if not annee.isdecimal() or not mois.isdecimal():
        return False
    return int(annee) >= 2000 and 1 <= int(mois) <= 12


def saisir_mois():
    """Demande un mois ; la touche Entrée choisit le mois en cours."""
    mois_actuel = date.today().strftime("%Y-%m")
    while True:
        texte = input(f"Mois (AAAA-MM, Entrée = {mois_actuel}) : ").strip()
        if texte == "":
            return mois_actuel
        if not mois_valide(texte):
            print("  -> Format attendu : AAAA-MM, par exemple 2026-12.")
        elif texte > mois_actuel:
            print("  -> Ce mois n'est pas encore arrivé.")
        else:
            return texte


def confirmer(question):
    while True:
        reponse = input(question).strip().lower()
        if reponse in ("o", "oui"):
            return True
        if reponse in ("n", "non"):
            return False
        print("  -> Répondez par o (oui) ou n (non).")


def titre(texte):
    print()
    print(LIGNE)
    print(texte.center(56))
    print(LIGNE)


def pause():
    input("\nAppuyez sur Entrée pour revenir au menu...")


def afficher_bareme():
    debut = 0
    for i in range(len(BAREME)):
        tranche = BAREME[i]
        if tranche["limite"] is None:
            intervalle = f"au-delà de {debut} kWh"
        else:
            intervalle = f"de {debut} à {tranche['limite']} kWh"
            debut = tranche["limite"]
        print(f"   Tranche {i + 1} : {intervalle:<22}{tranche['prix']:>4} F le kWh")


def afficher_facture(client, mois, consommation, montant, details):
    titre(f"FACTURE D'ÉLECTRICITÉ - {mois}")
    print(f" Client       : {client['nom']} {client['prenom']} (n° {client['id_client']})")
    print(f" Consommation : {consommation} kWh")
    print(TIRETS)
    if len(details) == 0:
        print(" Aucune consommation ce mois-ci.")
    for ligne in details:
        print(f" Tranche {ligne['tranche']} : {ligne['quantite']:>5} kWh x {ligne['prix']:>3} F"
              f" = {en_francs(ligne['sous_total']):>23}")
    print(TIRETS)
    print(f" MONTANT À PAYER {en_francs(montant):>39}")
    print(LIGNE)


# ============================================================
# 4. ACCÈS À LA BASE DE DONNÉES
# ============================================================

def lire(connexion, requete, valeurs=()):
    """Exécute un SELECT et renvoie les lignes sous forme d'enregistrements (dictionnaires)."""
    curseur = connexion.cursor(dictionary=True)
    curseur.execute(requete, valeurs)
    lignes = curseur.fetchall()
    curseur.close()
    return lignes


def ecrire(connexion, requete, valeurs=()):
    """Exécute un INSERT, le valide, et renvoie le numéro créé."""
    curseur = connexion.cursor()
    curseur.execute(requete, valeurs)
    connexion.commit()
    numero = curseur.lastrowid
    curseur.close()
    return numero


def choisir_client(connexion):
    """Affiche la liste des clients et renvoie celui choisi (ou None si on annule)."""
    clients = lire(connexion, "SELECT id_client, nom, prenom, telephone "
                              "FROM clients ORDER BY nom, prenom")
    if len(clients) == 0:
        print("\nAucun client enregistré. Commencez par l'option 1.")
        return None

    print(f"\n {'N°':>4}  {'Client':<32}{'Téléphone':>12}")
    for client in clients:
        nom_complet = client["nom"] + " " + client["prenom"]
        print(f" {client['id_client']:>4}  {nom_complet:<32}{client['telephone']:>12}")

    while True:
        numero = saisir_entier("\nNuméro du client (0 pour annuler) : ", 0, 999999)
        if numero == 0:
            return None
        # Recherche séquentielle du client dans la liste
        for client in clients:
            if client["id_client"] == numero:
                return client
        print("  -> Aucun client ne porte ce numéro.")


def trier_par_consommation(releves):
    """Tri par sélection : du plus gros au plus petit consommateur."""
    n = len(releves)
    for i in range(n - 1):
        indice_max = i
        for j in range(i + 1, n):
            if releves[j]["consommation"] > releves[indice_max]["consommation"]:
                indice_max = j
        # On échange les deux cases
        temporaire = releves[i]
        releves[i] = releves[indice_max]
        releves[indice_max] = temporaire
    return releves


# ============================================================
# 5. LES OPTIONS DU MENU
# ============================================================

def ajouter_client(connexion):
    titre("AJOUTER UN CLIENT")
    nom = saisir_nom("Nom : ").upper()
    prenom = saisir_nom("Prénom : ").title()
    telephone = saisir_telephone()

    numero = ecrire(connexion,
                    "INSERT INTO clients (nom, prenom, telephone) VALUES (%s, %s, %s)",
                    (nom, prenom, telephone))
    print(f"\nClient enregistré : {nom} {prenom}, numéro {numero}.")


def enregistrer_consommation(connexion):
    titre("ENREGISTRER LA CONSOMMATION DU MOIS")
    client = choisir_client(connexion)
    if client is None:
        return

    mois = saisir_mois()

    # Un seul relevé par client et par mois
    deja_la = lire(connexion, "SELECT consommation, montant FROM releves "
                              "WHERE id_client = %s AND mois = %s",
                   (client["id_client"], mois))
    if len(deja_la) > 0:
        print(f"\nLe relevé de {mois} existe déjà pour ce client : "
              f"{deja_la[0]['consommation']} kWh, {en_francs(deja_la[0]['montant'])}.")
        return

    consommation = saisir_entier("Consommation du mois en kWh : ", 0, CONSOMMATION_MAX)
    montant, details = calculer_facture(consommation)
    afficher_facture(client, mois, consommation, montant, details)

    if confirmer("\nEnregistrer cette facture ? (o/n) : "):
        ecrire(connexion,
               "INSERT INTO releves (id_client, mois, consommation, montant) "
               "VALUES (%s, %s, %s, %s)",
               (client["id_client"], mois, consommation, montant))
        print("Facture enregistrée.")
    else:
        print("Facture annulée : rien n'a été enregistré.")


def afficher_historique(connexion):
    titre("HISTORIQUE D'UN CLIENT")
    client = choisir_client(connexion)
    if client is None:
        return

    releves = lire(connexion, "SELECT mois, consommation, montant FROM releves "
                              "WHERE id_client = %s ORDER BY mois",
                   (client["id_client"],))

    print(f"\n {client['nom']} {client['prenom']} (n° {client['id_client']})")
    if len(releves) == 0:
        print(" Aucun relevé enregistré pour ce client.")
        return

    print(TIRETS)
    print(f" {'Mois':<12}{'Consommation':>18}{'Montant':>18}")
    total_kwh = 0
    total_francs = 0
    for releve in releves:
        print(f" {releve['mois']:<12}{releve['consommation']:>14} kWh{en_francs(releve['montant']):>18}")
        total_kwh = total_kwh + releve["consommation"]
        total_francs = total_francs + releve["montant"]
    print(TIRETS)
    print(f" {'TOTAL':<12}{total_kwh:>14} kWh{en_francs(total_francs):>18}")


def afficher_bilan(connexion):
    titre("BILAN D'UN MOIS")
    mois = saisir_mois()

    releves = lire(connexion,
                   "SELECT c.nom, c.prenom, r.consommation, r.montant "
                   "FROM releves r JOIN clients c ON r.id_client = c.id_client "
                   "WHERE r.mois = %s", (mois,))
    if len(releves) == 0:
        print(f"\nAucune facture enregistrée pour {mois}.")
        return

    releves = trier_par_consommation(releves)

    print(f"\n Classement des consommateurs - {mois}")
    print(TIRETS)
    print(f" {'Rang':<6}{'Client':<24}{'Conso.':>11}{'Montant':>14}")
    total_kwh = 0
    total_francs = 0
    for i in range(len(releves)):
        r = releves[i]
        nom_complet = r["nom"] + " " + r["prenom"]
        print(f" {i + 1:<6}{nom_complet[:23]:<24}{r['consommation']:>7} kWh{en_francs(r['montant']):>14}")
        total_kwh = total_kwh + r["consommation"]
        total_francs = total_francs + r["montant"]

    moyenne = total_kwh / len(releves)
    print(TIRETS)
    print(f" Nombre de factures   : {len(releves)}")
    print(f" Consommation totale  : {total_kwh} kWh")
    print(f" Consommation moyenne : {moyenne:.1f} kWh".replace(".", ","))
    print(f" Total facturé        : {en_francs(total_francs)}")


def afficher_menu():
    print()
    print(" ---------------------- MENU ----------------------")
    print("  1. Ajouter un client")
    print("  2. Enregistrer la consommation du mois")
    print("  3. Voir l'historique d'un client")
    print("  4. Voir le bilan d'un mois")
    print("  5. Quitter")
    print(" --------------------------------------------------")


# ============================================================
# 6. PROGRAMME PRINCIPAL
# ============================================================

def se_connecter():
    """Ouvre la connexion et explique clairement le problème en cas d'échec."""
    try:
        return mysql.connector.connect(host=HOTE, user=UTILISATEUR,
                                       password=MOT_DE_PASSE, database=BASE)
    except mysql.connector.Error as erreur:
        print("\nImpossible de se connecter à la base de données.")
        if erreur.errno == 2003:
            print("Le serveur MySQL ne répond pas : démarrez MySQL dans XAMPP (bouton Start).")
        elif erreur.errno == 1045:
            print("Utilisateur ou mot de passe incorrect : vérifiez les PARAMÈTRES en haut du fichier.")
        elif erreur.errno == 1049:
            print("La base 'factuelec' n'existe pas : importez d'abord le fichier 001_creation_base.sql.")
        else:
            print("Détail :", erreur)
        return None


def main():
    connexion = se_connecter()
    if connexion is None:
        return

    titre("FACTUELEC - FACTURES D'ÉLECTRICITÉ")
    print(" Calcul par la méthode des tranches :")
    afficher_bareme()

    choix = 0
    try:
        while choix != 5:
            afficher_menu()
            choix = saisir_entier("Votre choix (1-5) : ", 1, 5)
            try:
                if choix == 1:
                    ajouter_client(connexion)
                elif choix == 2:
                    enregistrer_consommation(connexion)
                elif choix == 3:
                    afficher_historique(connexion)
                elif choix == 4:
                    afficher_bilan(connexion)
            except mysql.connector.Error as erreur:
                print("\nProblème avec la base de données :", erreur.msg)
                print("L'opération a été annulée. Vérifiez que MySQL est toujours démarré.")
            if choix != 5:
                pause()
    except (KeyboardInterrupt, EOFError):
        print("\n\nArrêt demandé.")

    connexion.close()
    print("\nMerci d'avoir utilisé FactuElec. À bientôt !")


if __name__ == "__main__":
    main()
