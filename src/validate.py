import pandas as pd
import logging

from extract import extract_all
from transform import transform_all, save_processed_data

logger = logging.getLogger(__name__)


def validate_primary_key(
    df: pd.DataFrame,
    columns: list[str],
    table_name: str
) -> None:
    """Validate primary key uniqueness and completeness."""

    null_count = df[columns].isna().any(axis=1).sum()

    duplicate_count = df.duplicated(
        subset=columns
    ).sum()

    if null_count > 0 or duplicate_count > 0:

        raise ValueError(
            f"Invalid primary key in {table_name}: "
            f"{null_count} null rows, "
            f"{duplicate_count} duplicate keys"
        )

    logger.info(
        "Primary key validation passed: %s (%s)",
        table_name,
        ", ".join(columns)
    )

PRIMARY_KEYS = {
    "olist_customers_dataset": ["customer_id"],
    "olist_orders_dataset": ["order_id"],
    "olist_products_dataset": ["product_id"],
    "olist_sellers_dataset": ["seller_id"],

    "olist_order_items_dataset": [
        "order_id",
        "order_item_id"
    ],

    "olist_order_payments_dataset": [
        "order_id",
        "payment_sequential"
    ],

    "product_category_name_translation": [
        "product_category_name"
    ]
}


def validate_primary_keys(
    datasets: dict[str, pd.DataFrame]
) -> None:
    """Validate all defined primary keys."""

    for name, columns in PRIMARY_KEYS.items():

        validate_primary_key(
            datasets[name],
            columns,
            name
        )

    logger.info("All primary key validations passed")

def validate_foreign_key(
    child_df: pd.DataFrame,
    parent_df: pd.DataFrame,
    child_column: str,
    parent_column: str,
    relationship_name: str
) -> None:
    """Validate referential integrity between two datasets."""

    invalid_rows = child_df[
        ~child_df[child_column].isin(
            parent_df[parent_column]
        )
    ]

    invalid_count = len(invalid_rows)

    if invalid_count > 0:

        logger.error(
            "Foreign key violation in %s: %d orphan rows",
            relationship_name,
            invalid_count
        )

        raise ValueError(
            f"Invalid foreign key in {relationship_name}: "
            f"{invalid_count} orphan rows"
        )

    logger.info(
        "Foreign key validation passed: %s",
        relationship_name
    )

FOREIGN_KEYS = [
    (
        "olist_orders_dataset",
        "customer_id",
        "olist_customers_dataset",
        "customer_id"
    ),
    (
        "olist_order_items_dataset",
        "order_id",
        "olist_orders_dataset",
        "order_id"
    ),
    (
        "olist_order_items_dataset",
        "product_id",
        "olist_products_dataset",
        "product_id"
    ),
    (
        "olist_order_items_dataset",
        "seller_id",
        "olist_sellers_dataset",
        "seller_id"
    ),
    (
        "olist_order_payments_dataset",
        "order_id",
        "olist_orders_dataset",
        "order_id"
    ),
    (
        "olist_order_reviews_dataset",
        "order_id",
        "olist_orders_dataset",
        "order_id"
    )
]

def validate_foreign_keys(
    datasets: dict[str, pd.DataFrame]
) -> None:
    """Validate all defined foreign keys."""

    for child, child_col, parent, parent_col in FOREIGN_KEYS:

        validate_foreign_key(
            datasets[child],
            datasets[parent],
            child_col,
            parent_col,
            f"{child}.{child_col} -> {parent}.{parent_col}"
        )

    logger.info("All foreign key validations passed")

def validate_all(
    datasets: dict[str, pd.DataFrame]
) -> None:
    """Execute all data integrity validations."""

    validate_primary_keys(datasets)

    validate_foreign_keys(datasets)

    logger.info("All data integrity validations passed")    

if __name__ == "__main__":

    datasets = extract_all()

    transformed = transform_all(datasets)

    validate_all(transformed)

    save_processed_data(transformed)