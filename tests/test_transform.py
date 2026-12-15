
import pandas as pd
import pytest

from transform import (
    remove_duplicates,
    normalize_zip_codes,
    convert_dates,
    clean_products
)


def test_remove_duplicates():

    df = pd.DataFrame({
        "id": [1, 1, 2],
        "name": ["A", "A", "B"]
    })

    result = remove_duplicates(df)

    assert len(result) == 2

    assert result.duplicated().sum() == 0


def test_normalize_zip_codes():

    df = pd.DataFrame({
        "customer_zip_code_prefix": [123, 1234, 12345]
    })

    result = normalize_zip_codes(df)

    assert result["customer_zip_code_prefix"].tolist() == [
        "00123",
        "01234",
        "12345"
    ]


def test_convert_dates():

    df = pd.DataFrame({
        "order_purchase_timestamp": [
            "2018-01-01",
            "2018-02-15"
        ]
    })

    result = convert_dates(df)

    assert pd.api.types.is_datetime64_any_dtype(
        result["order_purchase_timestamp"]
    )


def test_convert_invalid_dates():

    df = pd.DataFrame({
        "order_purchase_timestamp": ["invalid_date"]
    })

    with pytest.raises(ValueError):

        convert_dates(df)


def test_clean_products():

    df = pd.DataFrame({
        "product_category_name": ["electronics", None],
        "product_name_lenght": [10, None],
        "product_description_lenght": [100, None],
        "product_photos_qty": [2, None],
        "product_weight_g": [100, 200],
        "product_length_cm": [10, 20],
        "product_height_cm": [5, 10],
        "product_width_cm": [8, 15]
    })

    result = clean_products(df)

    assert "product_name_length" in result.columns

    assert "product_description_length" in result.columns

    assert result["product_category_name"].iloc[1] == "unknown"

    assert str(result["product_name_length"].dtype) == "Int64"
