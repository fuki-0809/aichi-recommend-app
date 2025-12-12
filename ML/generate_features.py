"""Feature generation pipeline for spot recommendation vectors."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

DATA_DIR = Path("data")
RAW_DATA_PATH = DATA_DIR / "raw.csv"
FEATURES_PATH = DATA_DIR / "features.parquet"
FEATURE_NAMES_PATH = DATA_DIR / "feature_names.json"

SPOT_ID_COLUMN = "spot_id"
CATEGORY_COLUMN = "category_main"
PRICE_COLUMN = "price_level"
INDOOR_COLUMN = "is_indoor"
OUTDOOR_COLUMN = "is_outdoor"
DATE_COLUMN = "is_date_spot"
FAMILY_COLUMN = "is_family_friendly"
TEXT_COLUMN = "intro_text"


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(f"Missing raw data at {RAW_DATA_PATH}")

    frame = pd.read_csv(RAW_DATA_PATH)
    _validate_columns(frame.columns)

    category_features, category_names = _build_category_features(frame[CATEGORY_COLUMN])
    price_feature = _build_price_feature(frame[PRICE_COLUMN])
    boolean_features, boolean_names = _build_boolean_flags(
        frame[[INDOOR_COLUMN, OUTDOOR_COLUMN, DATE_COLUMN, FAMILY_COLUMN]]
    )
    text_features, text_names = _build_text_features(frame[TEXT_COLUMN])

    feature_matrix = np.hstack(
        [
            category_features,
            price_feature,
            boolean_features,
            text_features,
        ]
    )

    feature_names = list(category_names) + ["price_scaled"] + list(boolean_names) + list(text_names)

    output = pd.DataFrame(
        {
            SPOT_ID_COLUMN: frame[SPOT_ID_COLUMN],
            "spot_vector": feature_matrix.tolist(),
        }
    )
    output.to_parquet(FEATURES_PATH, index=False)

    FEATURE_NAMES_PATH.write_text(json.dumps(feature_names, ensure_ascii=True, indent=2))


def _validate_columns(columns: Iterable[str]) -> None:
    required = {
        SPOT_ID_COLUMN,
        CATEGORY_COLUMN,
        PRICE_COLUMN,
        INDOOR_COLUMN,
        OUTDOOR_COLUMN,
        DATE_COLUMN,
        FAMILY_COLUMN,
        TEXT_COLUMN,
    }
    missing = sorted(required.difference(columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def _build_category_features(series: pd.Series) -> tuple[np.ndarray, list[str]]:
    safe = series.fillna("Unknown")
    dummies = pd.get_dummies(safe, prefix="cat", dtype=float)
    return dummies.to_numpy(), list(dummies.columns)


def _build_price_feature(series: pd.Series) -> np.ndarray:
    numeric = pd.to_numeric(series, errors="coerce")
    filled = numeric.fillna(numeric.median())
    mean = filled.mean()
    std = filled.std(ddof=0)
    if std == 0 or np.isnan(std):
        scaled = filled - mean
    else:
        scaled = (filled - mean) / std
    return scaled.to_numpy().reshape(-1, 1)


def _build_boolean_flags(df: pd.DataFrame) -> tuple[np.ndarray, list[str]]:
    converted = df.apply(_coerce_flag)
    columns = [f"flag_{col}" for col in converted.columns]
    converted.columns = columns
    return converted.to_numpy(dtype=float), columns


def _coerce_flag(series: pd.Series) -> pd.Series:
    truthy = {"1", "true", "t", "yes", "y", "on"}
    falsy = {"0", "false", "f", "no", "n", "off"}

    def to_int(value: object) -> int:
        if isinstance(value, (int, float)) and not pd.isna(value):
            return int(bool(value))
        if isinstance(value, str):
            lowered = value.strip().lower()
            if lowered in truthy:
                return 1
            if lowered in falsy:
                return 0
        return 0

    return series.apply(to_int)


def _build_text_features(series: pd.Series) -> tuple[np.ndarray, list[str]]:
    texts = series.fillna("")
    vectorizer = TfidfVectorizer(
        max_features=100,
        ngram_range=(1, 2),
        token_pattern=r"(?u)\b\w+\b",
    )
    matrix = vectorizer.fit_transform(texts)
    feature_names = [f"tfidf_{name}" for name in vectorizer.get_feature_names_out()]
    return matrix.toarray(), feature_names


if __name__ == "__main__":
    main()
