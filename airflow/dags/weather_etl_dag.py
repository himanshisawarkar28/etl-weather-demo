from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.cncf.kubernetes.operators.spark_kubernetes import SparkKubernetesOperator
from datetime import datetime, timedelta
from pathlib import Path
import os

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG('weather_etl_pipeline', start_date=datetime(2025,1,1), schedule_interval='@daily', default_args=default_args, catchup=False) as dag:

    def extract_callable(**kwargs):
        import subprocess
        dag_dir = Path(__file__).parent.parent
        cmd = ['python', str(dag_dir / 'src' / 'extract_weather.py'), '--cities', 'London', 'Paris', '--out_dir', str(dag_dir / 'data' / 'raw')]
        env = os.environ.copy()
        env['OPENWEATHER_API_KEY'] = env.get('OPENWEATHER_API_KEY', '')
        subprocess.check_call(cmd, env=env)

    extract = PythonOperator(
        task_id='extract_weather',
        python_callable=extract_callable,
    )

    transform = SparkKubernetesOperator(
        task_id='transform_weather',
        namespace='default',
        application_file='k8s/spark-application-weather.yaml'
    )

    def load_callable(**kwargs):
        import subprocess
        dag_dir = Path(__file__).parent.parent
        cmd = ['python', str(dag_dir / 'src' / 'load_postgres.py'), '--input_dir', str(dag_dir / 'data' / 'processed' / 'parquet'), '--pg_uri', 'postgresql://postgres:postgres@postgres:5432/weather']
        subprocess.check_call(cmd)

    load = PythonOperator(
        task_id='load_postgres',
        python_callable=load_callable
    )

    extract >> transform >> load
