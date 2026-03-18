WITH source AS (
    SELECT * FROM {{ source('raw', 'facturation') }}
)
SELECT
    facture_id,
    client_id,
    mois,
    nb_missions,
    montant_ht,
    montant_ttc,
    LOWER(TRIM(statut_paiement)) AS statut_paiement,
    created_at
FROM source
WHERE facture_id IS NOT NULL