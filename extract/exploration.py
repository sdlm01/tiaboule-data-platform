import psycopg2
import pandas as pd

conn = psycopg2.connect(
    host="localhost", port=5432,
    dbname="tiaboule", user="tiaboule_user", password="tiaboule_2025"
)

def query(sql, title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    df = pd.read_sql(sql, conn)
    print(df.to_string(index=False))
    return df

# ============================================================
# PARTIE 1 — ÉTAT DE LA BASE INITIALE
# ============================================================
print("\n" + "#"*60)
print("#  PARTIE 1 — ÉTAT DE LA BASE INITIALE (raw)")
print("#"*60)

query("""
    SELECT 'clients' AS table_name, COUNT(*) AS nb_lignes FROM raw.clients
    UNION ALL SELECT 'missions', COUNT(*) FROM raw.missions
    UNION ALL SELECT 'prestataires', COUNT(*) FROM raw.prestataires
    UNION ALL SELECT 'incidents', COUNT(*) FROM raw.incidents
    UNION ALL SELECT 'facturation', COUNT(*) FROM raw.facturation
    ORDER BY table_name
""", "Volume par table")

query("SELECT * FROM raw.clients LIMIT 5", "Aperçu raw.clients (5 premières lignes)")

query("SELECT * FROM raw.missions LIMIT 5", "Aperçu raw.missions (5 premières lignes)")

query("""
    SELECT
        MIN(date_mission) AS premiere_mission,
        MAX(date_mission) AS derniere_mission,
        COUNT(DISTINCT client_id) AS nb_clients_actifs,
        COUNT(DISTINCT prestataire_id) AS nb_prestataires_actifs
    FROM raw.missions
""", "Périmètre temporel et couverture")

# ============================================================
# PARTIE 2 — ANALYSE EXPLORATOIRE : ANOMALIES ET NETTOYAGE
# ============================================================
print("\n" + "#"*60)
print("#  PARTIE 2 — ANOMALIES ET ÉLÉMENTS À NETTOYER")
print("#"*60)

# --- Valeurs NULL ---
query("""
    SELECT
        COUNT(*) AS total_missions,
        SUM(CASE WHEN client_id IS NULL THEN 1 ELSE 0 END) AS client_id_null,
        SUM(CASE WHEN prestataire_id IS NULL THEN 1 ELSE 0 END) AS prestataire_null,
        SUM(CASE WHEN date_mission IS NULL THEN 1 ELSE 0 END) AS date_null,
        SUM(CASE WHEN type_flux IS NULL THEN 1 ELSE 0 END) AS type_flux_null,
        SUM(CASE WHEN statut IS NULL THEN 1 ELSE 0 END) AS statut_null,
        SUM(CASE WHEN duree_minutes IS NULL THEN 1 ELSE 0 END) AS duree_null
    FROM raw.missions
""", "ANOMALIE 1 — Valeurs NULL dans raw.missions")

# --- Espaces et casse incohérente ---
query("""
    SELECT DISTINCT statut, LENGTH(statut) AS longueur
    FROM raw.missions
    ORDER BY statut
""", "ANOMALIE 2 — Valeurs distinctes de 'statut' (vérif casse/espaces)")

query("""
    SELECT DISTINCT type_flux, LENGTH(type_flux) AS longueur
    FROM raw.missions
    ORDER BY type_flux
""", "ANOMALIE 3 — Valeurs distinctes de 'type_flux'")

query("""
    SELECT DISTINCT secteur, LENGTH(secteur) AS longueur
    FROM raw.clients
    ORDER BY secteur
""", "ANOMALIE 4 — Valeurs distinctes de 'secteur' (clients)")

query("""
    SELECT DISTINCT frequence_missions
    FROM raw.clients
    ORDER BY frequence_missions
""", "ANOMALIE 5 — Valeurs distinctes de 'frequence_missions'")

# --- Durées suspectes ---
query("""
    SELECT
        MIN(duree_minutes) AS duree_min,
        MAX(duree_minutes) AS duree_max,
        ROUND(AVG(duree_minutes), 1) AS duree_moy,
        SUM(CASE WHEN duree_minutes = 0 THEN 1 ELSE 0 END) AS missions_duree_zero,
        SUM(CASE WHEN duree_minutes > 120 THEN 1 ELSE 0 END) AS missions_plus_2h
    FROM raw.missions
""", "ANOMALIE 6 — Durées suspectes (0 min ou > 2h)")

query("""
    SELECT mission_id, client_id, statut, duree_minutes
    FROM raw.missions
    WHERE duree_minutes = 0 AND statut != 'annulé'
    LIMIT 10
""", "ANOMALIE 7 — Durée = 0 mais statut ≠ annulé (incohérence ?)")

# --- Missions sans prestataire ---
query("""
    SELECT statut, COUNT(*) AS nb
    FROM raw.missions
    WHERE prestataire_id IS NULL
    GROUP BY statut
    ORDER BY nb DESC
""", "ANOMALIE 8 — Missions SANS prestataire (par statut)")

# --- Clés étrangères orphelines ---
query("""
    SELECT m.mission_id, m.client_id
    FROM raw.missions m
    LEFT JOIN raw.clients c ON m.client_id = c.client_id
    WHERE c.client_id IS NULL
""", "ANOMALIE 9 — Missions avec un client_id inexistant (FK orpheline)")

query("""
    SELECT i.incident_id, i.mission_id
    FROM raw.incidents i
    LEFT JOIN raw.missions m ON i.mission_id = m.mission_id
    WHERE m.mission_id IS NULL
""", "ANOMALIE 10 — Incidents avec un mission_id inexistant")

# --- Distribution des incidents ---
query("""
    SELECT
        type_incident,
        gravite,
        COUNT(*) AS nb
    FROM raw.incidents
    GROUP BY type_incident, gravite
    ORDER BY nb DESC
""", "DISTRIBUTION — Incidents par type et gravité")

# --- Facturation cohérence ---
query("""
    SELECT
        f.facture_id,
        f.client_id,
        f.mois,
        f.nb_missions AS nb_facturé,
        actual.nb_reel
    FROM raw.facturation f
    LEFT JOIN (
        SELECT
            client_id,
            DATE_TRUNC('month', date_mission) AS mois,
            COUNT(*) AS nb_reel
        FROM raw.missions
        WHERE statut IN ('réalisé', 'incident')
        GROUP BY client_id, DATE_TRUNC('month', date_mission)
    ) actual ON f.client_id = actual.client_id AND f.mois = actual.mois
    WHERE f.nb_missions != actual.nb_reel
    LIMIT 10
""", "ANOMALIE 11 — Factures où nb_missions ≠ nb réel de missions")

# --- Résumé ---
print("\n" + "#"*60)
print("#  RÉSUMÉ — CE QUE LE STAGING dbt DOIT CORRIGER")
print("#"*60)
print("""
1. TRIM + LOWER sur tous les champs texte (statut, type_flux, secteur, etc.)
   → On évite les doublons causés par la casse ou les espaces

2. Filtrer les lignes avec des clés primaires NULL
   → WHERE mission_id IS NOT NULL, etc.

3. Les missions annulées ont durée = 0 et prestataire = NULL
   → C'est un comportement attendu, pas une anomalie

4. Les clés étrangères sont cohérentes (pas d'orphelins)
   → Bon signe, mais le staging doit quand même tester ça (dbt tests)

5. Les valeurs distinctes de statut, type_flux, secteur sont propres
   → Le staging standardise quand même en prévention

→ C'est exactement ce que les modèles stg_*.sql font déjà !
""")

conn.close()
print("Exploration terminée.")