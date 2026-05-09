import os
os.environ["DB_HOST"] = "tfl-postgres"
os.environ["DB_PORT"] = "5432"
os.environ["DB_NAME"] = "tfl_db"
os.environ["DB_USER"] = "postgres"
os.environ["DB_PASSWORD"] = "postgres"

from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys

sys.path.insert(0, '/opt/airflow/scripts')

from fetch_tfl import fetch_line_status
from transform import transform
from load import load

default_args = {
    'owner': 'airflow',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def run_fetch():
    df = fetch_line_status()
    df.to_csv('/opt/airflow/data/raw/tube_status.csv', index=False)
    print("✅ Fetch complete")

def run_transform():
    transform(
        input_path  = '/opt/airflow/data/raw/tube_status.csv',
        output_path = '/opt/airflow/data/processed/tube_status_clean.csv'
    )
    print("✅ Transform complete")

def run_load():
    load('/opt/airflow/data/processed/tube_status_clean.csv')
    print("✅ Load complete")

with DAG(
    dag_id='tfl_pipeline',
    default_args=default_args,
    description='Fetches TFL tube status every hour',
    schedule='@hourly',
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=['tfl', 'pipeline'],
) as dag:

    fetch_task = PythonOperator(
        task_id='fetch_tfl_data',
        python_callable=run_fetch,
    )

    transform_task = PythonOperator(
        task_id='transform_data',
        python_callable=run_transform,
    )

    load_task = PythonOperator(
        task_id='load_to_postgres',
        python_callable=run_load,
    )

    fetch_task >> transform_task >> load_task