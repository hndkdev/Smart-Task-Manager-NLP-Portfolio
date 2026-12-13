from pathlib import Path
import sys

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from app.core.preprocessing import clean_text


DATA_PATH = BASE_DIR / "data" / "raw" / "synthetic_final.csv"
MODEL_DIR = BASE_DIR / "models" / "nlp_v1"
REQUIRED_COLUMNS = {"text", "kategori", "prioritas", "sumber"}


def train() -> None:
    if not DATA_PATH.is_file():
        raise FileNotFoundError(
            f"Synthetic dataset not found: {DATA_PATH}. "
            "Run generate_dataset.py and convert_to_csv.py first."
        )

    df = pd.read_csv(DATA_PATH)
    missing_columns = REQUIRED_COLUMNS.difference(df.columns)
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing_columns)}")

    sources = set(df["sumber"].dropna().astype(str).str.strip())
    if sources != {"sintetis"} or df["sumber"].isna().any():
        raise ValueError(
            "Demo training accepts only rows marked sumber='sintetis'. "
            "Do not use survey or mixed research data in this portfolio copy."
        )

    if df.empty or df[["text", "kategori", "prioritas"]].isna().any().any():
        raise ValueError("Dataset must contain non-empty text and labels.")

    texts = df["text"].astype(str).map(clean_text)
    keep_rows = texts.str.strip().ne("")
    texts = texts[keep_rows]
    df = df.loc[keep_rows]
    if df.empty:
        raise ValueError("No usable text remains after preprocessing.")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for label_column, model_name in (
        ("kategori", "model_kategori.pkl"),
        ("prioritas", "model_prioritas.pkl"),
    ):
        labels = df[label_column].astype(str)
        if labels.nunique() < 2 or labels.value_counts().min() < 2:
            raise ValueError(
                f"Column '{label_column}' needs at least two classes "
                "with two or more examples per class."
            )

        X_train, X_test, y_train, y_test = train_test_split(
            texts,
            labels,
            test_size=0.2,
            random_state=42,
            stratify=labels,
        )
        model = Pipeline(
            [
                ("tfidf", TfidfVectorizer()),
                ("svm", SVC(kernel="linear", probability=True, random_state=42)),
            ]
        )
        model.fit(X_train, y_train)
        score = model.score(X_test, y_test)
        joblib.dump(model, MODEL_DIR / model_name)
        print(f"{label_column} synthetic holdout accuracy: {score:.3f}")

    print(f"Synthetic demo models saved locally in {MODEL_DIR}")
    print("These scores are not thesis or real-world performance results.")


if __name__ == "__main__":
    train()
