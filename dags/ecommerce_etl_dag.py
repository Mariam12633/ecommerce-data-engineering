
from datetime import timedelta
from pathlib import Path
import logging
import pendulum

from airflow.sdk import dag, task

BASE_DIR = Path("/opt/project")
SQL_DIR = BASE_DIR / "sql"

logger = logging.getLogger(__name__)

@dag(
    dag_id="ecommerce_etl_pipeline",
    description="E-commerce ETL and dimensional data warehouse",
    start_date=pendulum.datetime(2026, 12, 15, tz="UTC"),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args={
        "owner": "data_engineering",
        "retries": 2,
        "retry_delay": timedelta(minutes=1)
    },
    tags=["ecommerce", "etl", "postgresql", "warehouse"]
)
def ecommerce_etl_pipeline():

    @task
    def extract_transform_validate():

        from extract import extract_all
        from transform import transform_all, save_processed_data
        from validate import validate_all

        datasets = extract_all()

        transformed = transform_all(datasets)

        validate_all(transformed)

        save_processed_data(transformed)

        logger.info("Data preparation completed successfully")

    @task
    def load_staging():

        import pandas as pd

        from load import (
            get_engine,
            test_connection,
            initialize_schemas,
            load_all,
            TABLE_MAPPING
        )
        from transform import normalize_zip_codes, convert_dates
        from validate import validate_all

        datasets = {}

        for name in TABLE_MAPPING:

            file_path = BASE_DIR / "data" / "processed" / f"{name}.csv"

            df = pd.read_csv(file_path)

            df = normalize_zip_codes(df)

            df = convert_dates(df)

            datasets[name] = df

        validate_all(datasets)

        engine = get_engine()

        try:

            test_connection(engine)

            initialize_schemas(engine)

            load_all(datasets, engine)

        finally:

            engine.dispose()

    @task
    def build_warehouse():

        from load import get_engine

        engine = get_engine()

        try:

            with engine.begin() as connection:

                for filename in [
                    "create_warehouse.sql",
                    "populate_warehouse.sql"
                ]:

                    sql_script = (
                        SQL_DIR / filename
                    ).read_text(encoding="utf-8")

                    connection.exec_driver_sql(sql_script)

                    logger.info("Executed %s", filename)

        finally:

            engine.dispose()

    @task
    def validate_warehouse():

        from load import get_engine
        from sqlalchemy import text

        engine = get_engine()

        try:

            with engine.connect() as connection:

                result = connection.execute(text("""
                    SELECT
                        (SELECT COUNT(*) FROM staging.order_items)
                            AS source_count,

                        (SELECT COUNT(*) FROM warehouse.fact_sales)
                            AS target_count,

                        (SELECT SUM(price::NUMERIC(12,2))
                         FROM staging.order_items)
                            AS source_price,

                        (SELECT SUM(price)
                         FROM warehouse.fact_sales)
                            AS target_price,

                        (SELECT SUM(freight_value::NUMERIC(12,2))
                         FROM staging.order_items)
                            AS source_freight,

                        (SELECT SUM(freight_value)
                         FROM warehouse.fact_sales)
                            AS target_freight
                """)).mappings().one()

                checks = {
                    "Row count": (
                        result["source_count"] ==
                        result["target_count"]
                    ),
                    "Total price": (
                        result["source_price"] ==
                        result["target_price"]
                    ),
                    "Total freight": (
                        result["source_freight"] ==
                        result["target_freight"]
                    )
                }

                for name, passed in checks.items():

                    logger.info(
                        "%s: %s",
                        name,
                        "PASS" if passed else "FAIL"
                    )

                    if not passed:
                        raise ValueError(f"{name} validation failed")

                logger.info("Warehouse validation completed")

        finally:

            engine.dispose()

    preparation = extract_transform_validate()
    staging = load_staging()
    warehouse = build_warehouse()
    validation = validate_warehouse()

    preparation >> staging >> warehouse >> validation

ecommerce_etl_pipeline()