from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from config import Config
from utils.text_preprocessing import clean_text


def train_email_model() -> None:
    dataset_path = Config.BASE_DIR / "data" / "raw" / "email_dataset.csv"
    frame = pd.read_csv(dataset_path)
    if not {"label", "message"}.issubset(frame.columns):
        raise ValueError("Email dataset must contain label and message columns.")

    frame = frame.dropna(subset=["label", "message"]).copy()
    frame["message"] = frame["message"].map(clean_text)
    frame = frame[frame["message"].str.len() > 0]
    if frame["label"].nunique() < 2:
        raise ValueError("Email dataset must contain both ham and spam labels.")

    x_train, x_test, y_train, y_test = train_test_split(
        frame["message"],
        frame["label"],
        test_size=0.25,
        random_state=42,
        stratify=frame["label"],
    )
    model = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )
    model.fit(x_train, y_train)
    print(classification_report(y_test, model.predict(x_test)))

    model_path = Path(Config.EMAIL_MODEL_PATH)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    print(f"Email model saved to {model_path}")


if __name__ == "__main__":
    train_email_model()
