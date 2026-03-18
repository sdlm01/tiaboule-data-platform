import psycopg2
import random
from datetime import date, timedelta

# Connexion PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="tiaboule",
    user="tiaboule_user",
    password="tiaboule_2025"
)
cur = conn.cursor()

# ============================================================
# CLIENTS — 10 PME parisiennes (basé sur ICP Tiaboule)
# ============================================================
clients = [
    ("C001", "Cabinet Moreau Avocats", "juridique", "12 rue de Rivoli, 75004 Paris", "Sophie Moreau", "s.moreau@cabinetmoreau.fr", "2025-01-15", "quotidien", 35.00),
    ("C002", "Clinique Vétérinaire Bastille", "santé", "45 bd Beaumarchais, 75003 Paris", "Dr. Laurent Petit", "contact@vetbastille.fr", "2025-02-01", "hebdo", 40.00),
    ("C003", "Agence Immobilière ParisNest", "immobilier", "8 avenue Daumesnil, 75012 Paris", "Marc Duval", "m.duval@parisnest.fr", "2025-01-20", "quotidien", 30.00),
    ("C004", "Notaire Martin & Associés", "juridique", "22 rue Saint-Antoine, 75004 Paris", "Claire Martin", "c.martin@notairemartin.fr", "2025-03-01", "hebdo", 45.00),
    ("C005", "Centre Médical Diderot", "santé", "67 bd Diderot, 75012 Paris", "Dr. Nadia Benali", "n.benali@cmdiderot.fr", "2025-02-15", "quotidien", 38.00),
    ("C006", "Comptabilité Express", "comptabilité", "15 rue de Lyon, 75012 Paris", "Jean-Pierre Roux", "jp.roux@comptaexpress.fr", "2025-04-01", "mensuel", 50.00),
    ("C007", "Architectes Réunis", "architecture", "3 place de la Bastille, 75011 Paris", "Isabelle Fontaine", "i.fontaine@archireunies.fr", "2025-03-15", "hebdo", 35.00),
    ("C008", "Auto-École Liberté", "formation", "88 rue du Faubourg Saint-Antoine, 75012 Paris", "Karim Touré", "k.toure@aeliberte.fr", "2025-05-01", "mensuel", 42.00),
    ("C009", "Cabinet Dentaire Voltaire", "santé", "55 bd Voltaire, 75011 Paris", "Dr. Émilie Chen", "e.chen@dentairevoltaire.fr", "2025-04-15", "hebdo", 36.00),
    ("C010", "SCI Gestion Belleville", "immobilier", "19 rue de Belleville, 75020 Paris", "Amadou Diallo", "a.diallo@scibelleville.fr", "2025-06-01", "mensuel", 55.00),
]

print("Insertion des clients...")
for c in clients:
    cur.execute("""
        INSERT INTO raw.clients (client_id, nom_entreprise, secteur, adresse, contact_principal, email, date_premier_contrat, frequence_missions, tarif_mission_ht)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (client_id) DO NOTHING
    """, c)

# ============================================================
# PRESTATAIRES — 4 coursiers
# ============================================================
prestataires = [
    ("P001", "Moussa Diakité", "06 12 34 56 78", "Paris Est", "dispo", "2025-01-10"),
    ("P002", "Lucas Bernard", "06 98 76 54 32", "Paris Centre", "dispo", "2025-02-01"),
    ("P003", "Fatou Coulibaly", "06 55 44 33 22", "Paris Nord", "dispo", "2025-03-15"),
    ("P004", "Thomas Legrand", "06 11 22 33 44", "Paris Sud", "backup", "2025-05-01"),
]

print("Insertion des prestataires...")
for p in prestataires:
    cur.execute("""
        INSERT INTO raw.prestataires (prestataire_id, nom, telephone, zone_geo, disponibilite, date_integration)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (prestataire_id) DO NOTHING
    """, p)

# ============================================================
# MISSIONS — ~500 missions sur 6 mois (Oct 2025 - Mars 2026)
# ============================================================
print("Génération des missions...")

freq_map = {
    "quotidien": 22,   # ~22 jours ouvrés par mois
    "hebdo": 4,         # 4 missions par mois
    "mensuel": 1,       # 1 mission par mois
}

statuts = ["réalisé", "réalisé", "réalisé", "réalisé", "réalisé",
           "réalisé", "réalisé", "réalisé", "incident", "annulé"]
# 80% réalisé, 10% incident, 10% annulé

types_flux = ["courrier", "colis", "navette", "documents_sensibles"]

prestataire_ids = ["P001", "P002", "P003", "P004"]

mission_id_counter = 1
missions_inserted = []

start_date = date(2025, 10, 1)
end_date = date(2026, 3, 31)

for client in clients:
    client_id = client[0]
    freq = client[7]
    missions_per_month = freq_map[freq]

    current_date = start_date
    while current_date <= end_date:
        # Nombre de missions ce mois
        month_end = date(current_date.year, current_date.month, 28)
        for _ in range(missions_per_month):
            mission_date = current_date + timedelta(days=random.randint(0, 27))
            if mission_date > end_date:
                break
            # Pas de missions le dimanche
            if mission_date.weekday() == 6:
                mission_date += timedelta(days=1)

            mid = f"M{mission_id_counter:04d}"
            statut = random.choice(statuts)
            type_flux = random.choice(types_flux)
            prestataire = random.choice(prestataire_ids[:3])  # P004 = backup, rarement utilisé
            if random.random() < 0.08:
                prestataire = "P004"  # ~8% des missions par le backup
            duree = random.randint(15, 90)
            if statut == "annulé":
                duree = 0
                prestataire = None

            commentaire = None
            if statut == "incident":
                commentaire = random.choice([
                    "Retard de 20 min — embouteillage",
                    "Mauvaise adresse sur le bon de mission",
                    "Client absent — passage reporté",
                    "Colis endommagé pendant le transport",
                    "Prestataire absent — remplacement en urgence",
                ])

            cur.execute("""
                INSERT INTO raw.missions (mission_id, client_id, prestataire_id, date_mission, type_flux, statut, duree_minutes, commentaire)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (mission_id) DO NOTHING
            """, (mid, client_id, prestataire, mission_date, type_flux, statut, duree, commentaire))

            missions_inserted.append((mid, client_id, mission_date, statut))
            mission_id_counter += 1

        # Passer au mois suivant
        if current_date.month == 12:
            current_date = date(current_date.year + 1, 1, 1)
        else:
            current_date = date(current_date.year, current_date.month + 1, 1)

print(f"  {len(missions_inserted)} missions générées")

# ============================================================
# INCIDENTS — détaillés pour les missions en incident
# ============================================================
print("Génération des incidents...")

incident_counter = 1
incidents_total = 0

types_incidents = ["retard", "absence_presta", "erreur_protocole", "colis_endommagé", "adresse_erronée"]
gravites = ["mineur", "mineur", "mineur", "majeur", "critique"]  # Majorité mineurs

for mid, client_id, mission_date, statut in missions_inserted:
    if statut == "incident":
        iid = f"I{incident_counter:04d}"
        type_inc = random.choice(types_incidents)
        grav = random.choice(gravites)
        desc = random.choice([
            "Retard constaté par le client",
            "Prestataire ne s'est pas présenté",
            "Non-respect du protocole de signature",
            "Colis reçu avec dommages visibles",
            "Livraison effectuée à la mauvaise adresse",
        ])
        resolution = random.choice([
            "Second passage effectué le jour même",
            "Remplacement du prestataire",
            "Rappel du protocole au prestataire",
            "Avoir émis au client",
            "Nouvelle livraison programmée J+1",
        ])
        cur.execute("""
            INSERT INTO raw.incidents (incident_id, mission_id, type_incident, gravite, description, resolution, date_incident)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (incident_id) DO NOTHING
        """, (iid, mid, type_inc, grav, desc, resolution, mission_date))
        incident_counter += 1
        incidents_total += 1

print(f"  {incidents_total} incidents générés")

# ============================================================
# FACTURATION — mensuelle par client
# ============================================================
print("Génération de la facturation...")

facture_counter = 1
mois_list = []
d = start_date
while d <= end_date:
    mois_list.append(d.replace(day=1))
    if d.month == 12:
        d = date(d.year + 1, 1, 1)
    else:
        d = date(d.year, d.month + 1, 1)

for client in clients:
    client_id = client[0]
    tarif = float(client[8])

    for mois in mois_list:
        # Compter les missions réalisées ce mois
        cur.execute("""
            SELECT COUNT(*) FROM raw.missions
            WHERE client_id = %s
            AND date_mission >= %s
            AND date_mission < %s
            AND statut IN ('réalisé', 'incident')
        """, (client_id, mois, date(mois.year + (1 if mois.month == 12 else 0), 1 if mois.month == 12 else mois.month + 1, 1)))

        nb = cur.fetchone()[0]
        if nb == 0:
            continue

        montant_ht = round(nb * tarif, 2)
        montant_ttc = round(montant_ht * 1.20, 2)

        statut_paiement = random.choice(["payée", "payée", "payée", "payée", "en_retard"])
        # Dernier mois = plus souvent "émise"
        if mois == mois_list[-1]:
            statut_paiement = random.choice(["émise", "émise", "payée"])

        fid = f"F{facture_counter:04d}"
        cur.execute("""
            INSERT INTO raw.facturation (facture_id, client_id, mois, nb_missions, montant_ht, montant_ttc, statut_paiement)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (facture_id) DO NOTHING
        """, (fid, client_id, mois, nb, montant_ht, montant_ttc, statut_paiement))
        facture_counter += 1

print(f"  {facture_counter - 1} factures générées")

# ============================================================
conn.commit()
cur.close()
conn.close()

print("\n Données seed générées avec succès !")
print("Base prête pour dbt.")