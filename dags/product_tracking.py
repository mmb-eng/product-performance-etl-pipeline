import os
import tempfile
import datetime
import shelve

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.http.sensors.http import HttpSensor
from airflow.providers.postgres.hooks.postgres import PostgresHook

from seleniumweb.main import import_my_website_data
from ETL_functions.ETL import (
    load_data_to_staging,
    transform_data,
    store_transformed_data,
    validate_transformed_data
)
from utils.logging_config import setup_logger


logger = setup_logger(__name__)

# Temporary database path
temp_dir = tempfile.mkdtemp()
TEMP_DB_PATH = os.getenv("TEMP_DB_PATH", os.path.join(temp_dir, "temp_shelve_db"))


def get_products_list():
    """Fetch product list from PostgreSQL and store it in shelve."""
    logger.info("Fetching product list from database.")

    hook = PostgresHook(postgres_conn_id="PostgreSQL")

    query = """
        SELECT product_name, min_price, max_price, product_id
        FROM staging.products_list
    """

    results = hook.get_records(query)

    with shelve.open(TEMP_DB_PATH, writeback=True) as db:
        db["products_list"] = results

    logger.info("Product list stored in shelve DB.")


def import_products_task():
    """Load product list from shelve and start scraping."""
    with shelve.open(TEMP_DB_PATH) as db:
        product_list = db.get("products_list", [])

    import_my_website_data(
        product_list=product_list,
        min_price=800,
        max_price=1200,
        temp_db_path=TEMP_DB_PATH,
    )


default_args = {
    "owner": "airflow",
    "retries": 2,
    "retry_delay": datetime.timedelta(minutes=5),
}

with DAG(
    dag_id="product_tracking",
    default_args=default_args,
    schedule_interval="@daily",
    start_date=datetime.datetime(2025, 1, 1),
    catchup=False,
) as dag:

    website_check = HttpSensor(
        task_id="website_check",
        http_conn_id="my_website_website",
        endpoint="/",
        method="GET",
        headers={"User-Agent": "Mozilla/5.0"},
        response_check=lambda response: response.status_code == 200,
        poke_interval=5,
        timeout=25,
    )

    getting_products_list = PythonOperator(
        task_id="get_products_list",
        python_callable=get_products_list,
    )

    import_website_data = PythonOperator(
        task_id="import_my_website_data",
        python_callable=import_products_task,
    )

    load_data_to_staging_task = PythonOperator(
        task_id="load_data_to_staging",
        python_callable=load_data_to_staging,
        op_kwargs={"temp_db_path": TEMP_DB_PATH},
    )

    transform_data_task = PythonOperator(
        task_id="transform_data",
        python_callable=transform_data,
        op_kwargs={"temp_db_path": TEMP_DB_PATH},
    )

    validate_transformed_data_task = PythonOperator(
        task_id="validate_transformed_data",
        python_callable=validate_transformed_data,
        op_kwargs={"temp_db_path": TEMP_DB_PATH},   
)

    load_transformed_data = PythonOperator(
        task_id="load_transformed_data",
        python_callable=store_transformed_data,
        op_kwargs={"temp_db_path": TEMP_DB_PATH},
    )

    (
        website_check
        >> getting_products_list
        >> import_website_data
        >> load_data_to_staging_task
        >> transform_data_task
        >> validate_transformed_data_task 
        >> load_transformed_data
    )