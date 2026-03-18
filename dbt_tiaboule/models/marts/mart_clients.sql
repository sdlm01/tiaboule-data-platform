-- Ce mart répond à : "Comment se comporte chaque client ?"
-- Indicateurs clés : volume, conformité, CA, rentabilité

WITH missions AS (
    SELECT * FROM {{ ref('int_missions_enriched') }}
),

-- On pré-agrège la facturation par client
-- Pourquoi à part ? Parce que la granularité est différente :
-- missions = 1 ligne par mission, facturation = 1 ligne par mois.
-- Si on joignait directement, on aurait des doublons.
facturation AS (
    SELECT
        client_id,
        SUM(montant_ht) AS ca_cumule_ht,
        SUM(montant_ttc) AS ca_cumule_ttc,
        SUM(CASE WHEN statut_paiement = 'en_retard' THEN 1 ELSE 0 END) AS nb_factures_en_retard
    FROM {{ ref('stg_facturation') }}
    GROUP BY client_id
)

SELECT
    m.client_id,
    m.nom_entreprise,
    m.secteur,
    m.frequence_missions,
    m.tarif_mission_ht,

    -- Volume
    COUNT(*) AS total_missions,
    SUM(CASE WHEN m.statut = 'réalisé' THEN 1 ELSE 0 END) AS missions_realisees,
    SUM(CASE WHEN m.statut_qualite = 'conforme' THEN 1 ELSE 0 END) AS missions_conformes,
    SUM(CASE WHEN m.statut = 'annulé' THEN 1 ELSE 0 END) AS missions_annulees,

    -- Qualité
    SUM(m.nb_incidents) AS total_incidents,
    ROUND(
        SUM(CASE WHEN m.statut_qualite = 'conforme' THEN 1 ELSE 0 END)::NUMERIC
        / NULLIF(COUNT(*), 0) * 100, 1
    ) AS taux_conformite_pct,

    -- Délégation : missions avec un prestataire assigné (pas NULL)
    -- Ça mesure à quel point tu délègues vs tu fais toi-même
    ROUND(
        SUM(CASE WHEN m.prestataire_id IS NOT NULL THEN 1 ELSE 0 END)::NUMERIC
        / NULLIF(COUNT(*), 0) * 100, 1
    ) AS taux_delegation_pct,

    -- Opérationnel
    ROUND(AVG(CASE WHEN m.statut != 'annulé' THEN m.duree_minutes END), 1) AS duree_moyenne_min,

    -- Financier (vient de la CTE facturation)
    COALESCE(f.ca_cumule_ht, 0) AS ca_cumule_ht,
    COALESCE(f.ca_cumule_ttc, 0) AS ca_cumule_ttc,
    COALESCE(f.nb_factures_en_retard, 0) AS nb_factures_en_retard

FROM missions m
LEFT JOIN facturation f ON m.client_id = f.client_id
GROUP BY
    m.client_id, m.nom_entreprise, m.secteur,
    m.frequence_missions, m.tarif_mission_ht,
    f.ca_cumule_ht, f.ca_cumule_ttc, f.nb_factures_en_retard
ORDER BY ca_cumule_ht DESC