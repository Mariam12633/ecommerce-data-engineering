
import pandas as pd
import pytest

import extract


def test_validate_input_files_success(tmp_path, monkeypatch):

    monkeypatch.setattr(
        extract,
        "RAW_DATA_DIR",
        tmp_path
    )

    for filename in extract.EXPECTED_FILES:

        (tmp_path / filename).write_text(
            "id,name\n1,Test\n",
            encoding="utf-8"
        )

    extract.validate_input_files()


def test_validate_input_files_missing(tmp_path, monkeypatch):

    monkeypatch.setattr(
        extract,
        "RAW_DATA_DIR",
        tmp_path
    )

    with pytest.raises(FileNotFoundError):

        extract.validate_input_files()


def test_extract_csv(tmp_path):

    file_path = tmp_path / "test.csv"

    file_path.write_text(
        "id,name\n1,Alice\n2,Bob\n",
        encoding="utf-8"
    )

    result = extract.extract_csv(file_path)

    assert isinstance(result, pd.DataFrame)

    assert result.shape == (2, 2)

    assert result["name"].tolist() == ["Alice", "Bob"]


def test_extract_all(tmp_path, monkeypatch):

    monkeypatch.setattr(
        extract,
        "RAW_DATA_DIR",
        tmp_path
    )

    for filename in extract.EXPECTED_FILES:

        (tmp_path / filename).write_text(
            "id,name\n1,Test\n",
            encoding="utf-8"
        )

    result = extract.extract_all()

    assert isinstance(result, dict)

    assert len(result) == len(extract.EXPECTED_FILES)

    assert all(
        isinstance(df, pd.DataFrame)
        for df in result.values()
    )
