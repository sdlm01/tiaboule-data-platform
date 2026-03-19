# Tiaboule Data Platform

> Pipeline data complet pour le pilotage opérationnel d'une activité de gestion de flux B2B, construit avec le modern data stack.

Tiaboule est un service B2B de gestion de flux physiques récurrents (logistique, courrier, navettes) pour les PME parisiennes. Ce projet construit l'infrastructure data permettant de piloter l'activité de bout en bout : suivi des missions, performance clients, fiabilité des prestataires et pilotage financier.

---

## Chiffres clés

| Métrique | Valeur |
|---|---|
| Modèles dbt | **10** (5 staging, 1 intermediate, 4 marts) |
| Tests qualité | **24 dbt tests** (unique, not_null, accepted_values, relationships) |
| Dashboards | **4** (opérationnel, clients, prestataires, financier) |
| Orchestration | **Airflow** (DAG quotidien) |
| Infrastructure | **100% Docker Compose** |

---

## Architecture

```
Sources (CSV, API HubSpot)
        │
        ▼
  Ingestion Python → PostgreSQL (schéma raw)
        │
        ▼
  dbt (staging → intermediate → marts)
        │
        ▼
  dbt tests (validation qualité — 24 tests)
        │
        ▼
  Airflow (orchestration quotidienne)
        │
        ▼
  Metabase (4 dashboards de pilotage)
```

![dbt lineage](docs/screenshots/lineage_graph.png)
![Airflow DAG](docs/screenshots/airflow.png)

---

## Stack technique

| Composant | Technologie |
|---|---|
| Ingestion | Python |
| Stockage | PostgreSQL 16 |
| Transformation | dbt (3 couches : staging, intermediate, marts) |
| Data quality | dbt tests (24 tests : unique, not_null, FK, accepted_values) |
| Orchestration | Apache Airflow |
| Visualisation | Metabase |
| Infrastructure | Docker, Docker Compose |

---

## Structure du projet

```
tiaboule-data-platform/
├── extract/
│   ├── generate_seed_data.py       # Génération de données réalistes
│   ├── exploration.py              # Analyse exploratoire de la base de données
│   └── init.sql                    # Schéma PostgreSQL initial
├── dbt_tiaboule/                   # Projet dbt
│   ├── models/
│   │   ├── staging/                # Nettoyage et typage
│   │   ├── intermediate/           # Jointures et logique métier
│   │   └── marts/                  # Tables finales d'analyse
│   │       ├── mart_missions.sql
│   │       ├── mart_clients.sql
│   │       ├── mart_prestataires.sql
│   │       └── mart_financier.sql
│   ├── tests/
│   ├── seeds/                      # Données de référence
│   └── dbt_project.yml
├── airflow/
│   ├── dags/
│   │   └── tiaboule_pipeline.py    # DAG quotidien
│   ├── Dockerfile                  # Image Airflow custom avec dbt
│   └── docker_profiles.yml         # Profil dbt pour Docker
├── docs/
│   └── screenshots/                # Captures pour le README
├── docker-compose.yml
├── .env
├── .gitignore
└── README.md
```

---

## Dashboards

**1. Vue opérationnelle** — Missions par mois, statuts, taux de conformité, incidents.

![Évolution mensuelle](docs/screenshots/Evolution.png)

**2. Performance clients** — CA par client, taux de conformité, évolution mensuelle.

![Performance clients](docs/screenshots/Clients.png)

**3. Fiabilité prestataires** — Classement par taux d'incidents, zones géographiques couvertes.

![Fiabilité prestataires](docs/screenshots/Fiabilite.png)

**4. Pilotage financier** — CA mensuel, panier moyen, évolution et cumul.

![CA mensuel](docs/screenshots/CA.png)

---

## Lancement rapide

```bash
# Cloner le repo
git clone https://github.com/sdlm01/tiaboule-data-platform.git
cd tiaboule-data-platform

# Lancer l'infrastructure
docker-compose up -d --build

# Charger les données
pip install psycopg2-binary
python extract/generate_seed_data.py

# Lancer les transformations dbt
cd dbt_tiaboule
dbt run

# Lancer les tests
dbt test

# Accéder aux services
# PostgreSQL :  localhost:5432
# Airflow :     localhost:8080 (admin / admin)
# Metabase :    localhost:3000
```

---

## Contexte

Ce projet est construit sur un cas métier réel. Tiaboule est une micro-entreprise B2B que je dirige en parallèle de mon activité principale. Les données sont générées de manière réaliste à partir des paramètres opérationnels réels de l'activité (tarification, fréquences, types de flux). L'objectif est double : piloter l'activité avec des données fiables, et démontrer une maîtrise du modern data stack dans un contexte de production.

---

## Auteur

**Samuel Wankebosua** — Data Engineer certifié (Mines ParisTech) · Fondateur de Tiaboule
- [LinkedIn](https://linkedin.com/in/samuel-wankebosua)
- [GitHub](https://github.com/sdlm01)
