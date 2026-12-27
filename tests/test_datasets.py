"""Check dataset provenance, reproducible generation, and non-destructive CSV export."""

import csv
import statistics

import pytest

from astra_x_core.datasets import (
    dataset_metadata,
    export_dataset_csv,
    generate_photometric_dataset,
    list_datasets,
    load_dataset,
)


@pytest.mark.parametrize("dataset_id", list_datasets())
def test_builtin_metadata_and_independent_copy(dataset_id):
    data = load_dataset(dataset_id)
    metadata = dataset_metadata(dataset_id)
    assert metadata["synthetic"] is True
    assert metadata["source"]
    assert metadata["sample_count"] == len(data["values"])
    assert "values" not in metadata
    original = data["values"][0]
    data["values"][0] = -999
    assert load_dataset(dataset_id)["values"][0] == original


def test_unknown_dataset():
    with pytest.raises(KeyError):
        load_dataset("not-a-dataset")
    with pytest.raises(TypeError):
        load_dataset(123)


def test_seeded_photometry_and_noise_scale():
    data = generate_photometric_dataset(12, 0.1, 4000, seed=71)
    assert data == generate_photometric_dataset(12, 0.1, 4000, seed=71)
    assert data["sample_count"] == len(data["values"]) == 4000
    assert data["synthetic"] is True
    assert data["unit"] == "mag"
    assert statistics.mean(data["values"]) == pytest.approx(12, abs=0.01)
    assert statistics.stdev(data["values"]) == pytest.approx(0.1, abs=0.01)


def test_csv_roundtrip_and_no_overwrite(tmp_path):
    destination = tmp_path / "dataset.csv"
    data = {"unit": "arcsec", "values": [0.1, 0.2]}
    export_dataset_csv(data, destination)
    with destination.open(newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))
    assert rows == [
        ["index", "value", "unit"],
        ["0", "0.1", "arcsec"],
        ["1", "0.2", "arcsec"],
    ]
    original = destination.read_bytes()
    with pytest.raises(FileExistsError):
        export_dataset_csv(data, destination)
    assert destination.read_bytes() == original


@pytest.mark.parametrize(
    ("data", "error"),
    [
        ([], TypeError),
        ({"unit": "m", "values": "abc"}, ValueError),
        ({"unit": "m", "values": []}, ValueError),
        ({"values": [1]}, ValueError),
        ({"unit": " =1+2", "values": [1]}, ValueError),
        ({"unit": "m", "values": [True]}, TypeError),
        ({"unit": "m", "values": [float("inf")]}, ValueError),
    ],
)
def test_invalid_csv_data_does_not_create_file(tmp_path, data, error):
    destination = tmp_path / "invalid.csv"
    with pytest.raises(error):
        export_dataset_csv(data, destination)
    assert not destination.exists()
