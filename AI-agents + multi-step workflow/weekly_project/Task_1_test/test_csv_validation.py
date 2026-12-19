
import sys
import csv
from pathlib import Path

import pytest

# Find the existing project tools folder
PROJECT_ROOT = (
    Path(__file__).resolve().parents[1]
    / "Multi-Step-Sales-Outreach-Agent"
)

TOOLS_DIR = PROJECT_ROOT / "tools"
sys.path.insert(0, str(TOOLS_DIR))

from csv_reader import load_prospects


# Create a temporary CSV file for testing
def create_csv(tmp_path, rows):
    file_path = tmp_path / "test_prospects.csv"

    fieldnames = [
        "company",
        "contact_name",
        "email",
        "industry",
        "size"
    ]

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return file_path


# Test 1: Valid CSV should load successfully
def test_valid_csv(tmp_path):
    rows = [
        {
            "company": "ABC Technologies",
            "contact_name": "John",
            "email": "john@abc.com",
            "industry": "IT",
            "size": "100"
        }
    ]

    file_path = create_csv(tmp_path, rows)

    result = load_prospects(file_path)

    assert len(result) == 1
    assert result[0]["company"] == "ABC Technologies"


# Test 2: Invalid email should be rejected
def test_invalid_email(tmp_path):
    rows = [
        {
            "company": "ABC Technologies",
            "contact_name": "John",
            "email": "invalid-email",
            "industry": "IT",
            "size": "100"
        }
    ]

    file_path = create_csv(tmp_path, rows)

    result = load_prospects(file_path)

    assert len(result) == 0


# Test 3: Missing required field should be rejected
def test_missing_required_field(tmp_path):
    rows = [
        {
            "company": "ABC Technologies",
            "contact_name": "",
            "email": "john@abc.com",
            "industry": "IT",
            "size": "100"
        }
    ]

    file_path = create_csv(tmp_path, rows)

    result = load_prospects(file_path)

    assert len(result) == 0


# Test 4: Multiple valid prospects should load
def test_multiple_valid_prospects(tmp_path):
    rows = [
        {
            "company": "ABC Technologies",
            "contact_name": "John",
            "email": "john@abc.com",
            "industry": "IT",
            "size": "100"
        },
        {
            "company": "XYZ Solutions",
            "contact_name": "Mary",
            "email": "mary@xyz.com",
            "industry": "Finance",
            "size": "200"
        }
    ]

    file_path = create_csv(tmp_path, rows)

    result = load_prospects(file_path)

    assert len(result) == 2


# Test 5: Missing CSV file should raise an error
def test_missing_csv_file():
    with pytest.raises(FileNotFoundError):
        load_prospects("missing_file.csv")
