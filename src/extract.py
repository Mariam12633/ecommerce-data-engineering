

from pathlib import Path
import pandas as pd
import logging

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"

# Expected input files
EXPECTED_FILES = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv"
]

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

def validate_input_files() -> None:
    """Check that all required CSV files exist."""

    missing_files = []

    for filename in EXPECTED_FILES:
        file_path = RAW_DATA_DIR / filename

        if not file_path.is_file():
            missing_files.append(filename)

    if missing_files:
        logger.error("Missing input files: %s", missing_files)

        raise FileNotFoundError(
            f"Missing required files: {missing_files}"
        )

    logger.info("All required input files are available")


def extract_csv(file_path: Path) -> pd.DataFrame:
    """Extract data from a CSV file."""

    logger.info("Extracting file: %s", file_path.name)

    try:
        df = pd.read_csv(file_path)

        logger.info(
            "Successfully extracted %s: %d rows, %d columns",
            file_path.name,
            df.shape[0],
            df.shape[1]
        )

        return df

    except Exception:
        logger.exception("Failed to extract %s", file_path.name)
        raise


def extract_all() -> dict[str, pd.DataFrame]:
    """Extract all required CSV files."""

    validate_input_files()

    datasets = {}

    logger.info("Found %d required CSV files", len(EXPECTED_FILES))

    for filename in EXPECTED_FILES:
        file_path = RAW_DATA_DIR / filename
        dataset_name = file_path.stem

        datasets[dataset_name] = extract_csv(file_path)

    logger.info("Extraction completed successfully")

    return datasets

if __name__ == "__main__":
    datasets = extract_all()

    print("\nExtraction summary:")

    for name, df in datasets.items():
        print(f"{name}: {len(df):,} rows")
