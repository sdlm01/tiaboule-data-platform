-- Ce mart répond à : "Quel prestataire est fiable, lequel pose problème ?"
-- Permet de décider : garder, recadrer ou remplacer un coursier.

WITH missions AS (
    SELECT * FROM {{ ref('int_missions_enriched') }}
),

-- Infos de base des prestataires (zone, disponibilité)
prestas AS (
    SELECT * FROM {{ ref('stg_prestataires') }}
)

SELECT
    m.prestataire_id,
    p.nom,
    p.zone_geo,
    p.disponibilite,
    p.date_integration,

    -- Volume de missions
    COUNT(*) AS total_missions,
    SUM(CASE WHEN m.statut = 'réalisé' THEN 1 ELSE 0 END) AS missions_realisees,

    -- Qualité
    SUM(m.nb_incidents) AS total_incidents,
    ROUND(
        SUM(m.nb_incidents)::NUMERIC
        / NULLIF(COUNT(*), 0) * 100, 1
    ) AS taux_incident_pct,

    ROUND(
        SUM(CASE WHEN m.statut_qualite = 'conforme' THEN 1 ELSE 0 END)::NUMERIC
        / NULLIF(COUNT(*), 0) * 100, 1
    ) AS taux_conformite_pct,

    -- Polyvalence : combien de clients différents il dessert
    COUNT(DISTINCT m.client_id) AS nb_clients_servis,

    -- Opérationnel
    ROUND(AVG(m.duree_minutes), 1) AS duree_moyenne_min

FROM missions m
LEFT JOIN prestas p ON m.prestataire_id = p.prestataire_id
-- On exclut les missions annulées (pas de prestataire assigné)
WHERE m.prestataire_id IS NOT NULL
GROUP BY
    m.prestataire_id, p.nom, p.zone_geo,
    p.disponibilite, p.date_integration
ORDER BY total_missions DESC