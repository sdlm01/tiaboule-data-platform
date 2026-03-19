from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime

# Configuration du DAG
# schedule='@daily' = s'exécute une fois par jour à minuit
# catchup=False = ne pas rattraper les jours manqués au démarrage
with DAG(
    'tiaboule_daily_pipeline',
    description='Pipeline quotidien Tiaboule : dbt run → dbt test → dbt docs',
    schedule='@daily',
    start_date=datetime(2025, 10, 1),
    catchup=False,
    tags=['tiaboule', 'dbt', 'production'],
) as dag:

    # Tâche 1 : transformer les données (staging → intermediate → marts)
    # --profiles-dir pointe vers le profiles.yml Docker
    # --project-dir pointe vers le projet dbt monté dans le container
    dbt_run = BashOperator(
        task_id='dbt_run',
        bash_command='dbt run --profiles-dir /home/airflow/.dbt --project-dir /opt/airflow/dbt_tiaboule',
    )

    # Tâche 2 : lancer les 24 tests de qualité
    # Si un test échoue, cette tâche est en FAILED → tu le vois dans l'UI
    dbt_test = BashOperator(
        task_id='dbt_test',
        bash_command='dbt test --profiles-dir /home/airflow/.dbt --project-dir /opt/airflow/dbt_tiaboule',
    )

    # Tâche 3 : régénérer la documentation
    dbt_docs = BashOperator(
        task_id='dbt_docs_generate',
        bash_command='dbt docs generate --profiles-dir /home/airflow/.dbt --project-dir /opt/airflow/dbt_tiaboule',
    )

    # L'ordre d'exécution : run d'abord, puis test, puis docs
    # Le >> signifie "dépend de" (comme un tuyau)
    dbt_run >> dbt_test >> dbt_docs