WITH missions AS (
    SELECT * FROM {{ ref('stg_missions') }}
),

clients AS (
    SELECT * FROM {{ ref('stg_clients') }}
),

-- On pré-agrège les incidents par mission AVANT la jointure
-- Pourquoi ? Parce que si on joignait directement stg_incidents,
-- une mission avec 3 incidents créerait 3 lignes (duplication).
-- Le GROUP BY ici garantit : 1 mission = 1 ligne.
incidents_par_mission AS (
    SELECT
        mission_id,
        COUNT(*) AS nb_incidents,
        MAX(gravite) AS gravite_max
    FROM {{ ref('stg_incidents') }}
    GROUP BY mission_id
)

SELECT
    m.mission_id,
    m.client_id,
    c.nom_entreprise,
    c.secteur,
    c.tarif_mission_ht,
    c.frequence_missions,
    m.prestataire_id,
    m.date_mission,
    m.type_flux,
    m.statut,
    m.duree_minutes,

    -- COALESCE remplace NULL par 0 pour les missions sans incident
    COALESCE(i.nb_incidents, 0) AS nb_incidents,
    i.gravite_max,

    -- Logique métier : on catégorise la qualité de la mission
    CASE
        WHEN m.statut = 'réalisé' AND COALESCE(i.nb_incidents, 0) = 0
            THEN 'conforme'
        WHEN m.statut = 'réalisé' AND COALESCE(i.nb_incidents, 0) > 0
            THEN 'réalisé_avec_incident'
        ELSE m.statut
    END AS statut_qualite

FROM missions m
LEFT JOIN clients c ON m.client_id = c.client_id
LEFT JOIN incidents_par_mission i ON m.mission_id = i.mission_id