
import pandas as pd

REQUIRED_COLUMNS = [
    "name",
    "business_email",
    "research"
]

def validate_csv(file_path):

    if not file_path.lower().endswith(".csv"):
        raise ValueError("Only CSV files are allowed")

    try:
        df = pd.read_csv(file_path, encoding="utf-8-sig")
    except Exception as error:
        raise ValueError(f"Invalid CSV file: {error}")
    if df.empty:
        raise ValueError("CSV file is empty")

    missing = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    return df