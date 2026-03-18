-- Règle métier Tiaboule : une mission annulée ne doit jamais
-- avoir un prestataire assigné (le prestataire n'est pas parti)
-- Le test PASSE si cette requête retourne 0 lignes.
-- Chaque ligne retournée = une anomalie.

SELECT
    mission_id,
    client_id,
    statut,
    prestataire_id
FROM {{ ref('stg_missions') }}
WHERE statut = 'annulé'
  AND prestataire_id IS NOT NULL