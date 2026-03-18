WITH source AS (
    SELECT * FROM {{ source('raw', 'missions') }}
)
SELECT
    mission_id,
    client_id,
    prestataire_id,
    date_mission,
    LOWER(TRIM(type_flux)) AS type_flux,
    LOWER(TRIM(statut)) AS statut,
    duree_minutes,
    commentaire,
    created_at
FROM source
WHERE mission_id IS NOT NULL