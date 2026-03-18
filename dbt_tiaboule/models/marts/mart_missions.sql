-- Ce mart répond à : "Comment se porte l'activité mois par mois ?"
-- Il sera la source principale du dashboard opérationnel.

WITH missions AS (
    SELECT * FROM {{ ref('int_missions_enriched') }}
)

SELECT
    -- DATE_TRUNC ramène toutes les dates d'un mois au 1er du mois
    -- Ex: 2025-10-15 → 2025-10-01, ce qui permet le GROUP BY mensuel
    DATE_TRUNC('month', date_mission)::DATE AS mois,

    COUNT(*) AS total_missions,

    -- Comptage conditionnel : on compte 1 à chaque fois que la condition est vraie
    SUM(CASE WHEN statut = 'réalisé' THEN 1 ELSE 0 END) AS missions_realisees,
    SUM(CASE WHEN statut = 'annulé' THEN 1 ELSE 0 END) AS missions_annulees,
    SUM(CASE WHEN statut = 'incident' THEN 1 ELSE 0 END) AS missions_incident,
    SUM(CASE WHEN statut_qualite = 'conforme' THEN 1 ELSE 0 END) AS missions_conformes,

    -- Taux de conformité : missions sans aucun problème / total
    -- NULLIF évite la division par zéro si un mois n'a aucune mission
    ROUND(
        SUM(CASE WHEN statut_qualite = 'conforme' THEN 1 ELSE 0 END)::NUMERIC
        / NULLIF(COUNT(*), 0) * 100, 1
    ) AS taux_conformite_pct,

    -- Durée moyenne (on exclut les annulées qui ont durée = 0)
    ROUND(AVG(CASE WHEN statut != 'annulé' THEN duree_minutes END), 1) AS duree_moyenne_min,

    -- Nombre de clients et prestataires actifs ce mois
    COUNT(DISTINCT client_id) AS nb_clients_actifs,
    COUNT(DISTINCT prestataire_id) AS nb_prestataires_actifs

FROM missions
GROUP BY DATE_TRUNC('month', date_mission)
ORDER BY mois