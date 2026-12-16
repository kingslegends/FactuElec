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

## Guide : comprendre le programme pas à pas

Cette partie explique le programme depuis le début, sans rien supposer. Lisez-la dans l'ordre.

### 1. Ce que fait le programme

FactuElec enregistre des clients, calcule leur facture d'électricité à partir de leur consommation en kWh, et garde tout dans une base de données MySQL. Il se pilote avec un menu, dans le terminal.

### 2. Les mots utilisés dans le programme

- **Variable** : une boîte qui garde une valeur. Par exemple, `conso = 250` range 250 dans la boîte `conso`.
- **Fonction** : une recette qui a un nom. On l'appelle quand on en a besoin. Elle reçoit des informations (on les appelle les paramètres) et renvoie un résultat avec `return`. Exemple : `calculer_facture(250)` renvoie `23500`.
- **Condition** : une question qui décide quoi faire. `if` (si), `elif` (sinon si), `else` (sinon).
- **Boucle** : une action répétée. `while` veut dire « tant que ». `while True` tourne jusqu'à ce qu'on fasse `break` pour sortir.
- **`input()`** : affiche un texte et attend que l'utilisateur tape quelque chose puis Entrée. Ce que l'utilisateur tape devient du texte dans une variable.
- **`int()`** : transforme du texte en nombre entier. Par exemple, `int("250")` donne `250`.
- **Base de données, table, SQL** : la base contient des tables (comme des feuilles de tableur). `SELECT` lit des lignes, `INSERT` ajoute une ligne. Le programme écrit ces ordres SQL dans son code.

### 3. Le fichier `factuelec.py`, de haut en bas

1. **Les premières lignes** : une description du programme, puis `import mysql.connector`. Cette ligne charge la bibliothèque qui permet à Python de parler à MySQL.
2. **Les constantes** : `HOTE`, `UTILISATEUR`, `MOT_DE_PASSE`, `BASE`. Ce sont les informations de connexion. Elles ne changent pas pendant le programme.
3. **Les fonctions** : huit fonctions, dans cet ordre, expliquées ci-dessous.
4. **La fin du fichier** : `if __name__ == "__main__": main()`. Cette ligne dit : « quand on lance ce fichier, commence par la fonction `main` ».

### 4. Les huit fonctions, une par une

**`calculer_facture(conso)`**
- Reçoit : une consommation en kWh (par exemple 250).
- Renvoie : le montant à payer en francs.
- Fonctionnement : trois cas. Si la consommation est jusqu'à 100 kWh, on multiplie par 70. Si elle est jusqu'à 200 kWh, on compte 100 × 70 pour la première tranche, puis le reste à 100 F. Au-delà de 200 kWh, on ajoute la dernière tranche à 130 F.
- Exemple avec 250 kWh : 100 × 70 = 7 000, plus 100 × 100 = 10 000, plus 50 × 130 = 6 500, soit 23 500.

**`demander_nombre(message)`**
- Reçoit : un texte à afficher, par exemple « Consommation du mois en kWh : ».
- Renvoie : un nombre entier.
- Fonctionnement : elle demande une saisie. Si ce n'est pas un nombre (`isdigit()` teste si le texte ne contient que des chiffres), elle affiche un message et redemande. Tant que la réponse est fausse, la boucle `while True` continue.

**`choisir_client(conn)`**
- Reçoit : la connexion à la base (`conn`).
- Renvoie : le numéro du client choisi, ou `0` pour annuler.
- Fonctionnement : elle lit tous les clients dans la table `clients` (`SELECT ... ORDER BY id_client`, donc dans l'ordre des numéros), les affiche, puis demande un numéro. Elle vérifie que ce numéro est dans la liste des numéros valides.

**`ajouter_client(conn)`**
- Reçoit : la connexion.
- Ne renvoie rien. Elle enregistre un nouveau client.
- Fonctionnement : elle demande le nom (mis en majuscules), le prénom (première lettre en majuscule), puis le téléphone (8 chiffres, espaces retirés). Chaque saisie est redemandée tant qu'elle est fausse. Ensuite, `INSERT INTO clients` ajoute la ligne, `commit()` valide l'ajout dans la base.

**`enregistrer_consommation(conn)`**
- Reçoit : la connexion.
- Fonctionnement, dans l'ordre :
  1. appelle `choisir_client` pour obtenir le numéro du client ;
  2. demande le mois, au format `AAAA-MM` ;
  3. demande la consommation en kWh avec `demander_nombre` ;
  4. calcule le montant avec `calculer_facture` ;
  5. affiche le montant et demande une confirmation (`o` ou `n`) ;
  6. si c'est `o`, ajoute la ligne dans la table `releves`. Si ce client a déjà une facture pour ce mois, la base refuse et le programme affiche « Une facture existe déjà ».

**`voir_historique(conn)`**
- Reçoit : la connexion.
- Fonctionnement : elle choisit un client, lit toutes ses lignes dans `releves` (`WHERE id_client = ...`), les affiche mois par mois et calcule le total des kWh et des francs.

**`voir_bilan(conn)`**
- Reçoit : la connexion.
- Fonctionnement : elle demande un mois, lit les factures de ce mois avec le nom des clients (`JOIN` relie les deux tables), les trie de la plus grande consommation à la plus petite (`ORDER BY ... DESC`), puis affiche le classement, le nombre de factures, la consommation totale, la moyenne et le total facturé.

**`main()`**
- Reçoit : rien.
- Fonctionnement :
  1. ouvre la connexion avec `mysql.connector.connect(...)` ; si elle échoue, elle affiche le message et s'arrête ;
  2. affiche le menu et lit le choix ;
  3. appelle la fonction correspondante : 1 pour `ajouter_client`, 2 pour `enregistrer_consommation`, 3 pour `voir_historique`, 4 pour `voir_bilan` ;
  4. si le choix est `5`, elle sort de la boucle avec `break`, ferme la connexion et dit au revoir.

### 5. Un parcours complet : enregistrer 250 kWh

1. L'utilisateur tape `2` dans le menu. `main` appelle `enregistrer_consommation`.
2. `choisir_client` affiche la liste des clients. L'utilisateur tape `6`.
3. Le programme demande le mois. L'utilisateur tape `2026-12`.
4. `demander_nombre` demande la consommation. L'utilisateur tape `250`.
5. `calculer_facture(250)` renvoie `23500`. Le programme l'affiche.
6. Le programme demande « Enregistrer cette facture ? ». L'utilisateur tape `o`.
7. Le programme exécute `INSERT INTO releves ...` avec le client 6, le mois `2026-12`, 250 kWh et 23 500 F. La base enregistre la ligne.
8. Le menu revient.

### 6. Où l'utilisateur tape quelque chose

| Fonction | Ce qui est demandé |
|---|---|
| `main` | Le choix du menu (1 à 5) |
| `ajouter_client` | Nom, prénom, téléphone |
| `choisir_client` (appelée par deux fonctions) | Le numéro du client, ou `0` |
| `enregistrer_consommation` | Mois, consommation en kWh, confirmation `o` ou `n` |
| `voir_historique` | Le numéro du client (via `choisir_client`) |
| `voir_bilan` | Le mois |

### 7. La base de données

Le fichier `001_creation_base.sql` crée la base `factuelec` et deux tables :

- **`clients`** : une ligne par client. Colonnes : `id_client` (numéro unique), `nom`, `prenom`, `telephone`.
- **`releves`** : une ligne par facture. Colonnes : `id_releve`, `id_client` (le client concerné), `mois`, `consommation`, `montant`.

Les deux tables sont reliées par `id_client`. La base refuse aussi un deuxième relevé pour le même client et le même mois. Cette règle est la contrainte d'unicité.

### 8. Pour vérifier que tout marche

1. `python test_calcul.py` : vérifie le calcul sans la base.
2. `python factuelec.py` : lance le programme complet, MySQL démarré.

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
