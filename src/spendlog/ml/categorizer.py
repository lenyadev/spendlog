import io
import math
import re
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any

import joblib
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import StandardScaler

MIN_SAMPLES = 25
MIN_CLASSES = 2
CONFIDENCE_THRESHOLD = 0.65

_PUNCT_RE = re.compile(r"[^\w\s]+", re.UNICODE)


class CorruptedModelError(Exception):
    """Бинарник модели повреждён или несовместим с текущей версией библиотеки."""


@dataclass(frozen=True, slots=True)
class TrainingSample:
    comment: str
    amount: Decimal
    occurred_at: datetime
    category_id: int


@dataclass(frozen=True, slots=True)
class Prediction:
    category_id: int
    confidence: float


class _TextSelector(BaseEstimator, TransformerMixin):
    def fit(
        self, X: list[tuple[str, Decimal, datetime]], y: Any = None
    ) -> "_TextSelector":
        return self

    def transform(self, X: list[tuple[str, Decimal, datetime]]) -> list[str]:
        return [
            " ".join(_PUNCT_RE.sub(" ", comment.lower()).split()) for comment, _, _ in X
        ]


class _NumericExtractor(BaseEstimator, TransformerMixin):
    def fit(
        self, X: list[tuple[str, Decimal, datetime]], y: Any = None
    ) -> "_NumericExtractor":
        return self

    def transform(self, X: list[tuple[str, Decimal, datetime]]) -> np.ndarray:
        return np.array(
            [
                [
                    math.log1p(max(float(amount), 0.0)),
                    float(dt.hour),
                    float(dt.weekday()),
                ]
                for _, amount, dt in X
            ],
            dtype=np.float64,
        )


def _build_features() -> FeatureUnion:
    return FeatureUnion(
        transformer_list=[
            (
                "char_tfidf",
                Pipeline(
                    [
                        ("select", _TextSelector()),
                        (
                            "tfidf",
                            TfidfVectorizer(
                                analyzer="char_wb",
                                ngram_range=(3, 5),
                                min_df=1,
                                max_features=5000,
                                sublinear_tf=True,
                            ),
                        ),
                    ]
                ),
            ),
            (
                "word_tfidf",
                Pipeline(
                    [
                        ("select", _TextSelector()),
                        (
                            "tfidf",
                            TfidfVectorizer(
                                analyzer="word",
                                ngram_range=(1, 2),
                                min_df=1,
                                max_features=2000,
                                sublinear_tf=True,
                            ),
                        ),
                    ]
                ),
            ),
            (
                "num",
                Pipeline(
                    [
                        ("extract", _NumericExtractor()),
                        ("scale", StandardScaler()),
                    ]
                ),
            ),
        ]
    )


def train_model(samples: list[TrainingSample]) -> bytes | None:
    valid = [s for s in samples if s.comment and s.comment.strip()]
    if len(valid) < MIN_SAMPLES:
        return None

    y = np.array([s.category_id for s in valid], dtype=np.int64)
    if len(np.unique(y)) < MIN_CLASSES:
        return None

    X = [(s.comment, s.amount, s.occurred_at) for s in valid]
    clf = Pipeline(
        steps=[
            ("features", _build_features()),
            (
                "clf",
                LogisticRegression(
                    alpha=0.2, max_iter=500, class_weight="balanced", random_state=42
                ),
            ),
        ]
    )
    clf.fit(X, y)

    buf = io.BytesIO()
    joblib.dump(clf, buf, compress=3)
    return buf.getvalue()


def predict_category(
    model_blob: bytes,
    comment: str,
    amount: Decimal,
    occurred_at: datetime,
    allowed_category_ids: set[int] | None = None,
    threshold: float = CONFIDENCE_THRESHOLD,
) -> Prediction | None:
    if not comment or not comment.strip():
        return None

    try:
        clf: Pipeline = joblib.load(io.BytesIO(model_blob))
    except Exception as exc:
        raise CorruptedModelError("Failed to deserialize ML model") from exc

    X = [(comment, amount, occurred_at)]
    features_union: FeatureUnion = clf.named_steps["features"]
    char_matrix = features_union.transformer_list[0][1].transform(X)
    if char_matrix.nnz == 0:
        return None

    probs = clf.predict_proba(X)[0]

    best_category_id: int | None = None
    best_prob = -1.0

    for cat_id, prob in zip(clf.classes_, probs, strict=True):
        cid = int(cat_id)
        if allowed_category_ids is not None and cid not in allowed_category_ids:
            continue
        if float(prob) > best_prob:
            best_prob = float(prob)
            best_category_id = cid

    if best_category_id is None or best_prob < threshold:
        return None

    return Prediction(category_id=best_category_id, confidence=round(best_prob, 4))
