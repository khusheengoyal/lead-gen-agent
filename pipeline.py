"""
Orchestrates the full lead-personalization pipeline:

    input CSV -> validate -> for each lead: scrape website, generate opener
    -> output CSV

Each lead is processed independently. If one lead fails (dead site,
missing data, unexpected error), that row is marked as failed and the
rest of the run continues - one bad lead never stops the batch.
"""

import pandas as pd

from opener import generate_opener
from scraper import fetch_company_description

REQUIRED_COLUMNS = ["name", "company", "website"]


def validate_leads_csv(df: pd.DataFrame) -> None:
    """
    Raise a clear, friendly error if the CSV is missing required columns
    or required fields are blank. Called before any processing starts so
    we fail fast with a useful message instead of crashing mid-run.
    """
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        raise ValueError(
            f"Your CSV is missing required column(s): {', '.join(missing_columns)}. "
            f"Expected columns: {', '.join(REQUIRED_COLUMNS)}."
        )

    if df.empty:
        raise ValueError("Your CSV has no data rows.")

    blank_rows = df[REQUIRED_COLUMNS].isnull().any(axis=1)
    if blank_rows.any():
        bad_row_numbers = [str(i + 2) for i in df[blank_rows].index]
        raise ValueError(
            f"Row(s) {', '.join(bad_row_numbers)} are missing a name, "
            f"company, or website. Please fill in all required fields."
        )


def process_leads(input_csv_path: str, on_progress=None) -> pd.DataFrame:
    """
    Run the full pipeline on a leads CSV and return a DataFrame of results.

    Each result row includes the original lead info plus a 'description',
    'opener', and 'status' column ('ok' or 'failed').

    on_progress: optional callback called as on_progress(position, total,
        company) after each lead is processed, so a caller (e.g. the
        Streamlit UI) can display live progress.
    """
    df = pd.read_csv(input_csv_path)
    validate_leads_csv(df)

    results = []
    total = len(df)

    for position, row in enumerate(df.itertuples(index=False), start=1):
        print(f"[{position}/{total}] Processing lead at {row.company}...")

        try:
            description = fetch_company_description(row.website)
            description = description or "No description available."
            opener = generate_opener(row.name, row.company, description)
            status = "ok"
        except Exception as exc:
            description = "N/A"
            opener = "N/A"
            status = f"failed: {exc}"

        results.append(
            {
                "name": row.name,
                "company": row.company,
                "website": row.website,
                "description": description,
                "opener": opener,
                "status": status,
            }
        )

        if on_progress:
            on_progress(position, total, row.company)

    return pd.DataFrame(results)


if __name__ == "__main__":
    output_df = process_leads("sample_leads.csv")
    output_df.to_csv("output_leads.csv", index=False)
    print("\nDone! Results written to output_leads.csv")
