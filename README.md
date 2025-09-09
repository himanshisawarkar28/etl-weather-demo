        # ETL Weather Data Project (Demo)

        This demo shows an ETL pipeline that extracts weather data from a public API,
        transforms it using Spark, and loads processed results into Postgres. The pipeline
        is orchestrated using Airflow and is designed to run on Kubernetes with the Spark Operator.

        Components:
- Extract: src/extract_weather.py — pulls data from OpenWeatherMap (or similar API)
- Transform: src/transform_spark.py — PySpark job performing cleaning & aggregations
- Load: src/load_postgres.py — loads processed data into Postgres
- Orchestration: airflow/dags/weather_etl_dag.py
- Kubernetes: k8s/ (Postgres / Airflow Helm values, SparkApplication CR)
- CI: Jenkinsfile and GitHub Actions workflow (basic)

Quick local testing (without K8s):
  1. Start local Postgres using docker-compose (see docker-compose.yml)
  2. Install deps: pip install -r requirements.txt
  3. Run extractor: python src/extract_weather.py --cities London Paris --out_dir data/raw
  4. Run spark transform locally: spark-submit --master local[2] src/transform_spark.py --input_dir data/raw --output_dir data/processed
  5. Load into Postgres: python src/load_postgres.py --input_dir data/processed --pg_uri postgresql://postgres:postgres@localhost:5432/weather
