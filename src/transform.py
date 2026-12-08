from pathlib import Path
import pandas as pd
import logging

from extract import extract_all

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

logger = logging.getLogger(__name__)

def profile_dataset(
    name: str,
    df: pd.DataFrame
) -> None:
    """Generate an initial data quality profile."""

    logger.info("Profiling dataset: %s", name)

    print(f"\n{'=' * 60}")
    print(f"Dataset: {name}")
    print(f"{'=' * 60}")

    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Duplicate rows: {df.duplicated().sum():,}")

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nData types:")
    print(df.dtypes)
   
def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:

    """Remove completely duplicated rows."""

    initial_rows = len(df)

    df = df.drop_duplicates().copy()

    removed_rows = initial_rows - len(df)

    logger.info(
        "Removed %d duplicate rows",
        removed_rows
    )

    return df    

def normalize_zip_codes(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Normalize Brazilian ZIP code prefixes."""

    df = df.copy()

    zip_columns = [
        col for col in df.columns
        if col.endswith("zip_code_prefix")
    ]

    for col in zip_columns:

        df[col] = df[col].astype("string").str.zfill(5)

        logger.info(
            "Normalized ZIP code column: %s",
            col
        )

    return df

def convert_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert date columns to datetime."""

    df = df.copy()

    date_columns = [
        col for col in df.columns
        if col.endswith(
            ("_date", "_timestamp", "_at")
        )
    ]

    for col in date_columns:

        df[col] = pd.to_datetime(
            df[col],
            errors="raise"
        )

        logger.info(
            "Converted date column: %s",
            col
        )

    return df

def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    """Apply product-specific transformations."""

    df = df.copy()

    # Fix column names
    df = df.rename(columns={
        "product_name_lenght": "product_name_length",
        "product_description_lenght": "product_description_length"
    })

    # Handle missing categories
    missing_categories = df["product_category_name"].isna().sum()

    df["product_category_name"] = (
        df["product_category_name"].fillna("unknown")
    )

    logger.info(
        "Replaced %d missing product categories",
        missing_categories
    )

    # Convert integer columns
    integer_columns = [
        "product_name_length",
        "product_description_length",
        "product_photos_qty"
    ]

    for col in integer_columns:
        df[col] = df[col].astype("Int64")

    logger.info("Product cleaning completed")

    return df

def transform_all(
    datasets: dict[str, pd.DataFrame]
) -> dict[str, pd.DataFrame]:
    """Transform all extracted datasets."""

    transformed = {}

    for name, df in datasets.items():

        logger.info("Transforming dataset: %s", name)

        df = remove_duplicates(df)

        df = normalize_zip_codes(df)

        df = convert_dates(df)

        if name == "olist_products_dataset":
            df = clean_products(df)

        transformed[name] = df

    logger.info("All transformations completed")

    return transformed

def save_processed_data(
    datasets: dict[str, pd.DataFrame]
) -> None:
    """Save transformed datasets as CSV files."""

    PROCESSED_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    for name, df in datasets.items():

        output_path = PROCESSED_DATA_DIR / f"{name}.csv"

        df.to_csv(
            output_path,
            index=False,
            encoding="utf-8"
        )

        logger.info(
            "Saved %s: %d rows",
            output_path.name,
            len(df)
        )

    logger.info("All processed datasets saved")

if __name__ == "__main__":

    datasets = extract_all()

    transformed = transform_all(datasets)

    print("\nTransformation summary:")

    for name, df in transformed.items():
        print(f"{name}: {len(df):,} rows")

    products = transformed["olist_products_dataset"]

    print("\nProducts data types:")
    print(products.dtypes)

    print("\nProducts missing values:")
    print(products.isnull().sum())

    print("\nUnknown categories:")
    print(
        (products["product_category_name"] == "unknown").sum()
    )