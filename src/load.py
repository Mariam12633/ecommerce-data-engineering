
from pathlib import Path
import os
import logging
import pandas as pd

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, Engine

from extract import extract_all
from transform import transform_all
from validate import validate_all


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SQL_DIR = BASE_DIR / "sql"

# Load environment variables
load_dotenv(BASE_DIR / ".env")

logger = logging.getLogger(__name__)


# Dataset to database table mapping
TABLE_MAPPING = {
    "olist_customers_dataset": "customers",
    "olist_geolocation_dataset": "geolocation",
    "olist_order_items_dataset": "order_items",
    "olist_order_payments_dataset": "payments",
    "olist_order_reviews_dataset": "reviews",
    "olist_orders_dataset": "orders",
    "olist_products_dataset": "products",
    "olist_sellers_dataset": "sellers",
    "product_category_name_translation": "category_translation"
}


def get_engine() -> Engine:
    """Create a PostgreSQL database engine."""

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ["POSTGRES_HOST"],
        port=int(os.environ["POSTGRES_PORT"]),
        database=os.environ["POSTGRES_DB"]
    )

    return create_engine(
        database_url,
        pool_pre_ping=True
    )


def test_connection(engine: Engine) -> None:
    """Verify the database connection."""

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_database(), current_user")
        )

        database, user = result.one()

        logger.info(
            "Connected to database: %s as %s",
            database,
            user
        )


def initialize_schemas(engine: Engine) -> None:
    """Initialize database schemas."""

    sql_path = SQL_DIR / "init_schemas.sql"

    sql_script = sql_path.read_text(encoding="utf-8")

    with engine.begin() as connection:

        connection.execute(text(sql_script))

    logger.info("Database schemas initialized successfully")


def load_all(
    datasets: dict[str, pd.DataFrame],
    engine: Engine
) -> None:
    """Load transformed datasets into PostgreSQL."""

    with engine.begin() as connection:

        for name, table_name in TABLE_MAPPING.items():

            df = datasets[name]

            logger.info(
                "Loading %s into staging.%s",
                name,
                table_name
            )

            df.to_sql(
                name=table_name,
                con=connection,
                schema="staging",
                if_exists="replace",
                index=False,
                chunksize=5000
            )

            logger.info(
                "Loaded %d rows into staging.%s",
                len(df),
                table_name
            )

    logger.info("All datasets loaded successfully")


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    engine = get_engine()

    try:

        test_connection(engine)

        initialize_schemas(engine)

        datasets = extract_all()

        transformed = transform_all(datasets)

        validate_all(transformed)

        load_all(transformed, engine)

        logger.info("ETL pipeline completed successfully")

    except Exception:

        logger.exception("ETL pipeline failed")
        raise

    finally:

        engine.dispose()
