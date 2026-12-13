
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from config import Config
from utils.text_preprocessing import clean_text


def train_sms_model() -> None:

    # Load original SMS dataset
    dataset_path = (
        Config.BASE_DIR / "data" / "raw" / "sms_dataset.csv"
    )

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"SMS dataset not found: {dataset_path}"
        )

    frame = pd.read_csv(dataset_path)

    # Validate dataset columns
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

    # Keep only valid labels
    frame = frame[
        frame["label"].isin(["ham", "spam"])
    ].copy()

    # Clean SMS messages
    frame["message"] = frame["message"].apply(clean_text)

    # Remove empty messages
    frame = frame[
        frame["message"].str.len() > 0
    ].copy()

    # Remove duplicate records
    frame = frame.drop_duplicates(
        subset=["label", "message"]
    )

    # Check dataset
    if frame.empty or frame["label"].nunique() != 2:
        raise ValueError(
            "Dataset must contain both ham and spam messages."
        )

    print("\nSMS DATASET INFORMATION")
    print("=" * 40)
    print("Total messages:", len(frame))
    print("\nLabel distribution:")
    print(frame["label"].value_counts())

    # Separate features and labels
    X = frame["message"]
    y = frame["label"]

    # Split dataset into training and testing
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    # Build machine learning pipeline
    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                ngram_range=(1, 2),
                min_df=2,
                max_features=20000,
                sublinear_tf=True
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    # Train model
    print("\nTraining SMS detection model...")

    model.fit(X_train, y_train)

    # Evaluate model
    predictions = model.predict(X_test)

    print("\nSMS MODEL EVALUATION")
    print("=" * 40)

    print(
        "Accuracy:",
        round(accuracy_score(y_test, predictions) * 100, 2),
        "%"
    )

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            labels=["ham", "spam"],
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")
    print(
        confusion_matrix(
            y_test,
            predictions,
            labels=["ham", "spam"]
        )
    )

    # Save trained model
    model_path = Path(Config.SMS_MODEL_PATH)

    model_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(model, model_path)

    print("\nSMS MODEL TRAINING COMPLETED")
    print("=" * 40)
    print("Model saved at:")
    print(model_path)


if __name__ == "__main__":
    train_sms_model()
