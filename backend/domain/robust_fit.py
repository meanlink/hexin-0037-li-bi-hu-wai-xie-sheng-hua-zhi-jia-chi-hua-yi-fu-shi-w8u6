from hashlib import sha256
import json

from core import thread_env  # noqa: F401  # must precede numpy/sklearn import

import numpy as np
from sklearn.linear_model import HuberRegressor
from sklearn.metrics import median_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from domain import features


class TrialCoverage(ValueError):
    """The trial series cannot support a reliable model."""


# A setup calculation only depends on the shared calibration history, so a
# batch of orders reuses one fitted model. Keyed by the history digest; any
# newly appended observation changes the key and triggers a refit.
_MODEL_CACHE: dict[str, tuple[object, dict]] = {}
_MODEL_CACHE_LIMIT = 8


def pipeline():
    return make_pipeline(
        PolynomialFeatures(degree=2, include_bias=False),
        StandardScaler(),
        HuberRegressor(epsilon=1.35, alpha=0.8, max_iter=1200, tol=0.0001),
    )


def history_digest(trials) -> str:
    return sha256(json.dumps(trials, sort_keys=True, default=str).encode()).hexdigest()


def fit(trials):
    series = sorted({row["series"] for row in trials})
    if len(trials) < 48 or len(series) < 5 or len({row["pad_code"] for row in trials}) < 3:
        raise TrialCoverage("cross_pad_calibration_too_sparse")
    x = features.matrix(trials)
    y = np.asarray([row["slip_mm"] for row in trials])
    held = np.asarray([row["series"] == series[-1] for row in trials])
    if len(y[held]) < 6 or len(y[~held]) < 36 or np.ptp(y[~held]) < 2:
        raise TrialCoverage("calibration_series_lacks_holdout_or_slippage_range")
    digest = history_digest(trials)
    cached = _MODEL_CACHE.get(digest)
    if cached is not None:
        return cached
    validation = pipeline().fit(x[~held], y[~held])
    model = pipeline().fit(x, y)
    meta = {
        "method": "PolynomialFeatures(2) + HuberRegressor",
        "sample_count": len(trials),
        "heldout_series": series[-1],
        "heldout_median_absolute_error": round(float(median_absolute_error(y[held], validation.predict(x[held]))), 5),
        "polynomial_terms": model.named_steps["polynomialfeatures"].n_output_features_,
        "downweighted_trials": int(np.count_nonzero(model.named_steps["huberregressor"].outliers_)),
        "digest": digest,
    }
    _MODEL_CACHE[digest] = (model, meta)
    while len(_MODEL_CACHE) > _MODEL_CACHE_LIMIT:
        _MODEL_CACHE.pop(next(iter(_MODEL_CACHE)))
    return model, meta


def clear_cache():
    _MODEL_CACHE.clear()


def forecast(model, configuration):
    return round(max(0.0, float(model.predict(features.matrix([configuration]))[0])), 4)
