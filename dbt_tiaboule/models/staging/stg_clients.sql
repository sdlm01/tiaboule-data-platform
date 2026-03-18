WITH source AS (
    SELECT * FROM {{ source('raw', 'clients') }}
)
SELECT
    client_id,
    TRIM(nom_entreprise) AS nom_entreprise,
    LOWER(TRIM(secteur)) AS secteur,
    adresse,
    contact_principal,
    LOWER(TRIM(email)) AS email,
    date_premier_contrat,
    LOWER(TRIM(frequence_missions)) AS frequence_missions,
    tarif_mission_ht,
    created_at
FROM source
WHERE client_id IS NOT NULL