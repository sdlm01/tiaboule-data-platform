WITH source AS (
    SELECT * FROM {{ source('raw', 'prestataires') }}
)
SELECT
    prestataire_id,
    TRIM(nom) AS nom,
    telephone,
    LOWER(TRIM(zone_geo)) AS zone_geo,
    LOWER(TRIM(disponibilite)) AS disponibilite,
    date_integration,
    created_at
FROM source
WHERE prestataire_id IS NOT NULL