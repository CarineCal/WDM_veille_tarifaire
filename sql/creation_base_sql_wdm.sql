-- Création de la base WDM
-- DROP DATABASE IF EXISTS wdm_veille_tarifaire;

CREATE DATABASE IF NOT EXISTS wdm_veille_tarifaire
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE wdm_veille_tarifaire;

-- 1. Les tables sans clé étrangère.

-- Une ligne par référence du catalogue WDM.
CREATE TABLE produits_wdm (
    ean           CHAR(13)      PRIMARY KEY,
    racine_article VARCHAR(30)  NOT NULL UNIQUE,
    famille       VARCHAR(50)   NOT NULL,
    marque        VARCHAR(100)  NOT NULL,
    designation   VARCHAR(255)  NOT NULL,
    pays          VARCHAR(100)  NOT NULL,
    degre         DECIMAL(5,2)  NOT NULL CHECK (degre > 0 AND degre <= 100),
    contenance_cl DECIMAL(7,2)  NOT NULL CHECK (contenance_cl > 0),
    pmc_ttc       DECIMAL(10,2) NOT NULL CHECK (pmc_ttc > 0),
    arret_exclu   VARCHAR(100)  NULL
);

-- Une ligne par année de barème fiscal.
CREATE TABLE baremes_fiscaux (
    annee                       INT           PRIMARY KEY,
    accises_eur_hl_ap           DECIMAL(10,2) NOT NULL CHECK (accises_eur_hl_ap >= 0),
    vignettes_eur_hl_ap         DECIMAL(10,2) NOT NULL CHECK (vignettes_eur_hl_ap >= 0),
    accises_rhum_dom_eur_hl_ap   DECIMAL(10,2) NULL
);

-- Une ligne par série INSEE et période de comparaison.
CREATE TABLE ipc_hors_tabac (
    serie         VARCHAR(100) NOT NULL,
    annee_debut   INT          NOT NULL,
    annee_fin     INT          NOT NULL,
    ipc_debut     DECIMAL(8,2) NOT NULL,
    ipc_fin       DECIMAL(8,2) NOT NULL,
    variation_pct DECIMAL(6,2) NOT NULL,
    PRIMARY KEY (serie, annee_debut, annee_fin)
);

-- 2. La table enfant, qui référence le catalogue WDM.

-- Une ligne par EAN observé, par enseigne et par date.
CREATE TABLE releves_prix (
    id_releve   INT           AUTO_INCREMENT PRIMARY KEY,
    ean_releve  CHAR(13)      NOT NULL,
    ean_wdm     CHAR(13)      NULL,
    enseigne    VARCHAR(50)   NOT NULL,
    date_releve DATE          NOT NULL,
    prix_ttc    DECIMAL(10,2) NOT NULL CHECK (prix_ttc > 0),
    UNIQUE (date_releve, enseigne, ean_releve),
    FOREIGN KEY (ean_wdm) REFERENCES produits_wdm (ean)
);