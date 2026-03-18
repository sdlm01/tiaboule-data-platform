-- Création du schéma raw
CREATE SCHEMA IF NOT EXISTS raw;

-- Table missions
CREATE TABLE raw.missions (
    mission_id          TEXT PRIMARY KEY,
    client_id           TEXT NOT NULL,
    prestataire_id      TEXT,
    date_mission        DATE NOT NULL,
    type_flux           TEXT,
    statut              TEXT,
    duree_minutes       INTEGER,
    commentaire         TEXT,
    created_at          TIMESTAMP DEFAULT NOW()
);

-- Table clients
CREATE TABLE raw.clients (
    client_id           TEXT PRIMARY KEY,
    nom_entreprise      TEXT NOT NULL,
    secteur             TEXT,
    adresse             TEXT,
    contact_principal   TEXT,
    email               TEXT,
    date_premier_contrat DATE,
    frequence_missions  TEXT,
    tarif_mission_ht    NUMERIC(10,2),
    created_at          TIMESTAMP DEFAULT NOW()
);

-- Table prestataires
CREATE TABLE raw.prestataires (
    prestataire_id      TEXT PRIMARY KEY,
    nom                 TEXT NOT NULL,
    telephone           TEXT,
    zone_geo            TEXT,
    disponibilite       TEXT,
    date_integration    DATE,
    created_at          TIMESTAMP DEFAULT NOW()
);

-- Table incidents
CREATE TABLE raw.incidents (
    incident_id         TEXT PRIMARY KEY,
    mission_id          TEXT REFERENCES raw.missions(mission_id),
    type_incident       TEXT,
    gravite             TEXT,
    description         TEXT,
    resolution          TEXT,
    date_incident       DATE,
    created_at          TIMESTAMP DEFAULT NOW()
);

-- Table facturation
CREATE TABLE raw.facturation (
    facture_id          TEXT PRIMARY KEY,
    client_id           TEXT REFERENCES raw.clients(client_id),
    mois                DATE,
    nb_missions         INTEGER,
    montant_ht          NUMERIC(10,2),
    montant_ttc         NUMERIC(10,2),
    statut_paiement     TEXT,
    created_at          TIMESTAMP DEFAULT NOW()
);