-- Ce mart répond à : "Est-ce que Tiaboule est rentable ? Quelle tendance ?"
-- Vue mensuelle du CA avec évolution mois par mois.

WITH facturation AS (
    SELECT * FROM {{ ref('stg_facturation') }}
)

SELECT
    mois,

    -- Volume
    COUNT(*) AS nb_factures,
    SUM(nb_missions) AS total_missions_facturees,

    -- CA
    SUM(montant_ht) AS ca_mensuel_ht,
    SUM(montant_ttc) AS ca_mensuel_ttc,

    -- Panier moyen par mission
    ROUND(SUM(montant_ht) / NULLIF(SUM(nb_missions), 0), 2) AS panier_moyen_ht,

    -- Paiements
    SUM(CASE WHEN statut_paiement = 'payée' THEN 1 ELSE 0 END) AS factures_payees,
    SUM(CASE WHEN statut_paiement = 'en_retard' THEN 1 ELSE 0 END) AS factures_en_retard,
    SUM(CASE WHEN statut_paiement = 'émise' THEN 1 ELSE 0 END) AS factures_emises,

    -- Évolution vs mois précédent (window function LAG)
    -- LAG regarde la ligne précédente dans l'ordre défini par ORDER BY
    -- Ici : le CA HT du mois précédent
    LAG(SUM(montant_ht), 1) OVER (ORDER BY mois) AS ca_mois_precedent_ht,

    -- Variation en valeur absolue
    SUM(montant_ht) - LAG(SUM(montant_ht), 1) OVER (ORDER BY mois) AS variation_ca_ht,

    -- CA cumulé depuis le début (SUM comme window function)
    -- SUM OVER sans PARTITION = somme cumulative sur tout l'historique
    SUM(SUM(montant_ht)) OVER (ORDER BY mois) AS ca_cumule_ht

FROM facturation
GROUP BY mois
ORDER BY mois