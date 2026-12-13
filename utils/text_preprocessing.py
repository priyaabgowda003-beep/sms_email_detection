
import re
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

from config import Config


def clean_text(text: object) -> str:

    if not isinstance(text, str):
        return ""

    # Remove HTML tags
    text = BeautifulSoup(text, "html.parser").get_text(" ")

    # Convert to lowercase
    text = text.lower()

    # Replace URLs
    text = re.sub(r"https?://\S+", " url ", text)

    # Replace email addresses
    text = re.sub(
        r"\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b",
        " email ",
        text
    )

    # Remove special characters
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


def prepare_sms_dataset() -> Path:

    input_path = (
        Config.BASE_DIR / "data" / "raw" / "sms_dataset.csv"
    )

    output_path = (
        Config.BASE_DIR / "data" / "processed" / "cleaned_sms.csv"
    )

    # Check input file
    if not input_path.exists():
        raise FileNotFoundError(
            f"SMS dataset not found: {input_path}"
        )

    # Load dataset
    frame = pd.read_csv(input_path)

    # Validate columns
    required_columns = {"label", "message"}

    if not required_columns.issubset(frame.columns):
        raise ValueError(
            "Dataset must contain label and message columns."
        )

    # Remove missing records
    frame = frame.dropna(
        subset=["label", "message"]
    ).copy()

    # Standardize labels
    frame["label"] = (
        frame["label"]
        .astype(str)
        .str.lower()
        .str.strip()
    )

    # Keep valid labels
    frame = frame[
        frame["label"].isin(["ham", "spam"])
    ].copy()

    # Clean messages
    frame["message"] = frame["message"].apply(clean_text)

    # Remove empty messages
    frame = frame[
        frame["message"].str.len() > 0
    ].copy()

    # Remove duplicate records
    frame = frame.drop_duplicates(
        subset=["label", "message"]
    )

    # Check cleaned dataset
    if frame.empty:
        raise ValueError("No valid SMS records found after cleaning.")

    # Create output directory
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save processed dataset
    frame.to_csv(
        output_path,
        index=False,
        encoding="utf-8"
    )

    # Display results
    print("\nSMS PREPROCESSING COMPLETED")
    print("=" * 40)

    print("Total SMS messages:", len(frame))

    print("\nLabel distribution:")
    print(frame["label"].value_counts())

    print("\nDataset preview:")
    print(frame.head())

    print("\nSaved cleaned dataset:")
    print(output_path)

    return output_path


if __name__ == "__main__":
    prepare_sms_dataset()
