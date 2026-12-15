
import pandas as pd
import pytest

from validate import (
    validate_primary_key,
    validate_foreign_key
)


def test_primary_key_valid():

    df = pd.DataFrame({
        "id": [1, 2, 3]
    })

    validate_primary_key(
        df,
        ["id"],
        "test_table"
    )


def test_primary_key_duplicates():

    df = pd.DataFrame({
        "id": [1, 1, 2]
    })

    with pytest.raises(ValueError):

        validate_primary_key(
            df,
            ["id"],
            "test_table"
        )


def test_primary_key_null():

    df = pd.DataFrame({
        "id": [1, None, 3]
    })

    with pytest.raises(ValueError):

        validate_primary_key(
            df,
            ["id"],
            "test_table"
        )


def test_composite_primary_key_valid():

    df = pd.DataFrame({
        "order_id": ["A", "A", "B"],
        "order_item_id": [1, 2, 1]
    })

    validate_primary_key(
        df,
        ["order_id", "order_item_id"],
        "order_items"
    )


def test_composite_primary_key_duplicates():

    df = pd.DataFrame({
        "order_id": ["A", "A", "B"],
        "order_item_id": [1, 1, 2]
    })

    with pytest.raises(ValueError):

        validate_primary_key(
            df,
            ["order_id", "order_item_id"],
            "order_items"
        )


def test_foreign_key_valid():

    parent = pd.DataFrame({
        "id": [1, 2, 3]
    })

    child = pd.DataFrame({
        "parent_id": [1, 2, 2]
    })

    validate_foreign_key(
        child_df=child,
        parent_df=parent,
        child_column="parent_id",
        parent_column="id",
        relationship_name="child_to_parent"
    )


def test_foreign_key_invalid():

    parent = pd.DataFrame({
        "id": [1, 2, 3]
    })

    child = pd.DataFrame({
        "parent_id": [1, 2, 99]
    })

    with pytest.raises(ValueError):

        validate_foreign_key(
            child_df=child,
            parent_df=parent,
            child_column="parent_id",
            parent_column="id",
            relationship_name="child_to_parent"
        )
