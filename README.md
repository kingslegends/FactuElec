# FactuElec

**Calcul des factures d'électricité par la méthode des tranches**
Mini-projet d'algorithmique et Python – ISTB, Lomé

FactuElec est un programme en Python, relié à une base de données MySQL. Il enregistre les clients et leur consommation de chaque mois, calcule chaque facture tranche par tranche et garde tout l'historique.

---

## Le problème

M. Amouzou est propriétaire d'une maison de location à Lomé, et chacun de ses locataires a son propre compteur. À la fin de chaque mois, il relève la consommation de chaque locataire puis calcule sa facture à la main. Ce calcul prend du temps et les erreurs sont fréquentes. FactuElec fait ce calcul en quelques secondes, sans erreur, et garde une trace de tout.

## Le barème

Plus on consomme, plus le kWh coûte cher :

| Tranche | Consommation | Prix du kWh |
|:-:|---|--:|
| 1 | de 0 à 100 kWh | 70 F |
| 2 | de 100 à 200 kWh | 100 F |
| 3 | au-delà de 200 kWh | 130 F |

**Méthode des tranches :** chaque partie de la consommation est facturée au prix de sa propre tranche.

Exemple pour 250 kWh :

```
Tranche 1 : 100 kWh x  70 F =  7 000 F
Tranche 2 : 100 kWh x 100 F = 10 000 F
Tranche 3 :  50 kWh x 130 F =  6 500 F
                      Total = 23 500 F
```

Les tarifs sont des tarifs d'exemple. Pour les changer, il suffit de modifier les prix dans la fonction `calculer_facture` du fichier `factuelec.py`.

## Ce que fait le programme

Un menu s'affiche dans le terminal et revient après chaque action :

1. **Ajouter un client** : nom, prénom et téléphone.
2. **Enregistrer la consommation du mois** : le programme calcule la facture, affiche le détail tranche par tranche et l'enregistre après confirmation.
3. **Voir l'historique d'un client** : tous ses mois, avec les totaux.
4. **Voir le bilan d'un mois** : classement des clients du plus gros au plus petit consommateur, consommation totale et moyenne, total facturé.
5. **Quitter**.

Toutes les saisies sont contrôlées. Le programme ne s'arrête jamais sur une erreur de frappe : il explique le problème et repose la question.

| Situation | Réaction du programme |
|---|---|
| Lettres ou nombre négatif à la place d'un nombre | La question est reposée |
| Choix de menu hors de 1 à 5 | La question est reposée |
| Nom avec des chiffres, téléphone qui n'a pas 8 chiffres | La question est reposée |
| Client qui n'existe pas | « Aucun client ne porte ce numéro » |
| Mois mal écrit ou pas encore arrivé | La question est reposée |
| Deuxième relevé pour le même client et le même mois | Refusé, avec le relevé existant affiché |
| Base de données éteinte ou introuvable | Message qui explique quoi faire |
| Ctrl+C pendant l'utilisation | Le programme se ferme proprement |

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `factuelec.py` | Le programme principal |
| `001_creation_base.sql` | Crée la base `factuelec`, ses deux tables et des données de test |
| `test_calcul.py` | Vérifie le calcul des factures sur six cas connus |
| `requirements.txt` | Le module Python à installer |

## Installation pas à pas

### 1. Ce qu'il faut sur l'ordinateur

- **Python 3** : vérifiez avec `python --version` dans le terminal.
- **Un serveur MySQL** : XAMPP (avec phpMyAdmin) ou MySQL Server (avec MySQL Workbench).

### 2. Installer le module de connexion

Dans le terminal de VS Code, ouvert dans le dossier du projet :

```
pip install -r requirements.txt
```

Cette commande installe `mysql-connector-python`, le module qui permet à Python de parler à MySQL.

### 3. Créer la base de données

**Avec XAMPP et phpMyAdmin**

1. Ouvrez le panneau XAMPP et cliquez sur **Start** en face de **Apache** et de **MySQL**.
2. Allez sur la page http://localhost/phpmyadmin
3. Cliquez sur l'onglet **Importer**, puis sur **Choisir un fichier** et sélectionnez `001_creation_base.sql`.
4. Cliquez sur **Importer** en bas de la page. La base `factuelec` apparaît à gauche.

**Avec MySQL Workbench**

1. Ouvrez votre connexion locale.
2. Menu **File** > **Open SQL Script...** et choisissez `001_creation_base.sql`.
3. Cliquez sur l'éclair pour exécuter tout le script.
4. Cliquez sur le bouton d'actualisation de la zone **Schemas** : la base `factuelec` apparaît.

Le script peut être relancé sans risque : il ne supprime rien et n'ajoute pas deux fois les données de test.

### 4. Régler la connexion

En haut du fichier `factuelec.py`, dans la partie **PARAMÈTRES** :

- avec XAMPP, il n'y a rien à changer (utilisateur `root`, mot de passe vide) ;
- avec MySQL Workbench, écrivez votre mot de passe MySQL entre les guillemets de `MOT_DE_PASSE`.

### 5. Lancer le programme

```
python factuelec.py
```

Pour vérifier le calcul sans base de données :

```
python test_calcul.py
```

## Organisation du code

Le fichier `factuelec.py` contient huit fonctions, lues dans cet ordre :

1. **`calculer_facture`** : le calcul par tranches, trois cas (jusqu'à 100 kWh, de 100 à 200 kWh, au-delà de 200 kWh).
2. **`demander_nombre`** : redemande la saisie tant que ce n'est pas un nombre entier.
3. **`choisir_client`** : affiche la liste des clients et renvoie le numéro choisi.
4. **`ajouter_client`** : saisit le nom, le prénom et le téléphone, puis enregistre le client.
5. **`enregistrer_consommation`** : calcule la facture d'un mois et la range dans la base.
6. **`voir_historique`** : affiche toutes les factures d'un client, avec le total.
7. **`voir_bilan`** : classe les clients d'un mois par consommation, avec les totaux.
8. **`main`** : ouvre la connexion, affiche le menu et appelle la bonne fonction.

## Les notions du cours utilisées

| Notion | Où on la trouve |
|---|---|
| Conditions | Choix de la tranche dans `calculer_facture` ; menu dans `main` |
| Boucle Tant que | Saisies redemandées (`demander_nombre`) ; menu principal (`main`) |
| Fonctions | Une fonction par tâche |
| Base de données | Deux tables, clé primaire, clé étrangère, contrainte d'unicité |
| Requêtes SQL | `INSERT`, `SELECT`, `JOIN`, `WHERE`, `ORDER BY` |

## Auteurs

- KOUASSI Ithiel
- KOUGBANDO Têvi David
- ALAGA Tete David
- TCHAOU Nissi Emmanuella
