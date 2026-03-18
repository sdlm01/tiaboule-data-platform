WITH source AS (
    SELECT * FROM {{ source('raw', 'incidents') }}
)
SELECT
    incident_id,
    mission_id,
    LOWER(TRIM(type_incident)) AS type_incident,
    LOWER(TRIM(gravite)) AS gravite,
    description,
    resolution,
    date_incident,
    created_at
FROM source
WHERE incident_id IS NOT NULL