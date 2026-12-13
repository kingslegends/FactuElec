-- ============================================================
-- FactuElec : création de la base de données
-- À exécuter dans MySQL Workbench (bouton éclair) ou à importer
-- dans phpMyAdmin (onglet Importer).
-- Le script peut être relancé sans risque : il ne supprime rien
-- et n'ajoute pas deux fois les mêmes données de test.
-- ============================================================

CREATE DATABASE IF NOT EXISTS factuelec
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE factuelec;

-- Les clients (les locataires de M. Amouzou)
CREATE TABLE IF NOT EXISTS clients (
    id_client  INT AUTO_INCREMENT PRIMARY KEY,
    nom        VARCHAR(50) NOT NULL,
    prenom     VARCHAR(50) NOT NULL,
    telephone  VARCHAR(8)  NOT NULL
) ENGINE = InnoDB;

-- Les relevés : une consommation et une facture par client et par mois
CREATE TABLE IF NOT EXISTS releves (
    id_releve     INT AUTO_INCREMENT PRIMARY KEY,
    id_client     INT     NOT NULL,
    mois          CHAR(7) NOT NULL,   -- format AAAA-MM, par exemple 2026-12
    consommation  INT     NOT NULL,   -- en kWh
    montant       INT     NOT NULL,   -- en francs CFA
    CONSTRAINT fk_releves_clients FOREIGN KEY (id_client) REFERENCES clients (id_client),
    CONSTRAINT un_releve_par_mois UNIQUE (id_client, mois),
    CONSTRAINT ck_consommation_positive CHECK (consommation >= 0)
) ENGINE = InnoDB;

-- ------------------------------------------------------------
-- Données de test
-- INSERT IGNORE : si la ligne existe déjà, elle est simplement sautée.
-- ------------------------------------------------------------
INSERT IGNORE INTO clients (id_client, nom, prenom, telephone) VALUES
    (1, 'AGBEKO', 'Kossi',  '90123456'),
    (2, 'MENSAH', 'Afi',    '91234567'),
    (3, 'LAWSON', 'Edem',   '92345678'),
    (4, 'ADJOVI', 'Yawa',   '93456789'),
    (5, 'KPODAR', 'Komlan', '70123456'),
    (6, 'SOSSOU', 'Ama',    '99887766');

-- Montants calculés avec le barème : 70 F (0 à 100 kWh),
-- 100 F (100 à 200 kWh), 130 F (au-delà de 200 kWh)
INSERT IGNORE INTO releves (id_client, mois, consommation, montant) VALUES
    (1, '2026-10',  85,  5950),
    (2, '2026-10', 140, 11000),
    (3, '2026-10', 260, 24800),
    (4, '2026-10', 100,  7000),
    (5, '2026-10', 190, 16000),
    (6, '2026-10',  45,  3150),
    (1, '2026-11',  92,  6440),
    (2, '2026-11', 155, 12500),
    (3, '2026-11', 310, 31300),
    (4, '2026-11', 120,  9000),
    (5, '2026-11', 200, 17000),
    (6, '2026-11',  60,  4200);
