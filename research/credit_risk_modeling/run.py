"""Standalone, synthetic 12-month PD research; no RIVA pricing imports."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import platform

import numpy as np
import pandas as pd
import sklearn
from scipy.special import expit, logit
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score, roc_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42
ROWS_PER_YEAR = 2000
FEATURES = ["utilization", "log_coverage", "prior_arrears", "cashflow_volatility"]
YEARS = {"train": (2017, 2018, 2019), "validation": (2020, 2021), "test": (2022, 2023)}


def generate(seed=SEED, rows_per_year=ROWS_PER_YEAR):
    """One invented borrower per row; features observed at cohort date."""
    if rows_per_year < 1:
        raise ValueError("rows_per_year must be positive")
    rng = np.random.default_rng(seed)
    frames = []
    for year in range(2017, 2024):
        n = rows_per_year
        util = np.clip(rng.beta(2.5, 3.5, n) + 0.025 * (year - 2017), 0, 1)
        coverage = rng.normal(0.5 - 0.025 * (year - 2017), 0.6, n)
        arrears = rng.poisson(0.35, n)
        volatility = rng.beta(2, 5, n)
        # A deliberate prevalence shift, not a historical macroeconomic estimate.
        shift = 0 if year <= 2019 else 0.65 if year <= 2021 else 0.8
        probability = expit(-3.5 + 2.0 * util - 0.8 * coverage
                            + 0.65 * arrears + 1.4 * volatility + shift)
        date = pd.Timestamp(year, 1, 1)
        frame = pd.DataFrame({
            "borrower_id": [f"SYN-{year}-{i:05d}" for i in range(n)],
            "observation_date": date, "feature_as_of": date,
            "label_available_date": date + pd.DateOffset(years=1),
            "utilization": util, "log_coverage": coverage,
            "prior_arrears": arrears, "cashflow_volatility": volatility,
            "default_12m": rng.binomial(1, probability),
        })
        # Missing at random by construction; no future information in imputation.
        frame.loc[rng.random(n) < 0.07, "log_coverage"] = np.nan
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def split(frame):
    if frame.borrower_id.duplicated().any():
        raise ValueError("Duplicate borrower identifiers")
    if (frame.feature_as_of > frame.observation_date).any():
        raise ValueError("Future-dated feature")
    if frame[["observation_date", "feature_as_of", "label_available_date"]].isna().any().any():
        raise ValueError("Missing date")
    if not (frame.label_available_date == frame.observation_date + pd.DateOffset(years=1)).all():
        raise ValueError("Invalid target horizon")
    if not frame.default_12m.isin([0, 1]).all():
        raise ValueError("Non-binary target")
    if not frame.observation_date.dt.year.isin(range(2017, 2024)).all():
        raise ValueError("Unexpected observation cohort")
    parts = {name: frame.loc[frame.observation_date.dt.year.isin(years)].copy()
             for name, years in YEARS.items()}
    if any(p.empty or p.default_12m.nunique() != 2 for p in parts.values()):
        raise ValueError("Each split needs both target classes")
    if any(parts[a].label_available_date.max() > parts[b].observation_date.min()
           for a, b in [("train", "validation"), ("validation", "test")]):
        raise ValueError("Labels are not mature at next stage")
    return parts


def recalibrate_intercept(probabilities, labels):
    """Fit only an intercept offset: mean validation PD equals default rate."""
    logits = logit(np.clip(probabilities, 1e-12, 1 - 1e-12))
    target = np.mean(labels)
    if not 0 < target < 1:
        raise ValueError("Calibration needs both classes")
    lo, hi = -60.0, 60.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if expit(logits + mid).mean() < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def adjusted(probabilities, offset):
    return expit(logit(np.clip(probabilities, 1e-12, 1 - 1e-12)) + offset)


def fit(parts):
    """Explicit allowlist: target, identifiers and dates never become features."""
    train, validation = parts["train"], parts["validation"]
    model = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                          LogisticRegression(C=1.0, max_iter=1000, random_state=SEED))
    model.fit(train[FEATURES], train.default_12m)
    raw = model.predict_proba(validation[FEATURES])[:, 1]
    offset = recalibrate_intercept(raw, validation.default_12m)
    return model, offset


def metrics(y, p):
    auc = roc_auc_score(y, p)
    return {"n": len(y), "defaults": int(np.sum(y)), "default_rate": float(np.mean(y)),
            "mean_pd": float(np.mean(p)), "roc_auc": float(auc), "gini": float(2 * auc - 1),
            "brier": float(brier_score_loss(y, p)), "log_loss": float(log_loss(y, p, labels=[0, 1]))}


def reliability(y, p, bins=10):
    """Fixed equal-width probability bins; retain counts, omit empty bins."""
    idx = np.minimum((np.asarray(p) * bins).astype(int), bins - 1)
    y = np.asarray(y)
    return [{"bin": int(i), "n": int((idx == i).sum()),
             "mean_pd": float(np.mean(p[idx == i])), "observed": float(y[idx == i].mean())}
            for i in range(bins) if (idx == i).any()]


def psi(reference, current):
    """Training-decile bins with 0.5 count smoothing in each sample/bin."""
    cuts = np.unique(np.quantile(reference, np.arange(1, 10) / 10))
    edges = np.r_[-np.inf, cuts, np.inf]
    a, b = np.histogram(reference, edges)[0] + 0.5, np.histogram(current, edges)[0] + 0.5
    a, b = a / a.sum(), b / b.sum()
    return float(np.sum((b - a) * np.log(b / a)))


def evaluate(frame):
    parts = split(frame)
    model, offset = fit(parts)
    raw = {name: model.predict_proba(part[FEATURES])[:, 1] for name, part in parts.items()}
    train_rate = float(parts["train"].default_12m.mean())
    test = parts["test"]
    y, p = test.default_12m.to_numpy(), raw["test"]
    calibrated = adjusted(p, offset)
    fpr, tpr, _ = roc_curve(y, p)
    # Plot sampling only: metrics above use every prediction.
    sample = np.unique(np.linspace(0, len(fpr) - 1, min(41, len(fpr))).astype(int))
    scaler = model.named_steps["standardscaler"]
    coef = model.named_steps["logisticregression"].coef_[0]
    report = {
        "config": {"cohort_counts": {str(y): int(n) for y, n in frame.observation_date.dt.year.value_counts().sort_index().items()},
                   "versions": {"python": platform.python_version(), "numpy": np.__version__,
                                "pandas": pd.__version__, "scikit_learn": sklearn.__version__},
                   "dataset_sha256": hashlib.sha256(frame.to_csv(index=False, float_format="%.12g").encode()).hexdigest()},
        "splits": {name: metrics(part.default_12m, raw[name]) for name, part in parts.items()},
        "test": {"constant_train_rate": metrics(y, np.full(len(y), train_rate)),
                 "logistic": metrics(y, p), "recalibrated": metrics(y, calibrated)},
        "intercept_offset": float(offset), "validation_calibrated_mean": float(adjusted(raw["validation"], offset).mean()),
        "coefficients": [{"feature": name, "standardized_log_odds": float(c),
                          "odds_ratio_per_training_sd": float(np.exp(c)), "training_sd": float(sd)}
                         for name, c, sd in zip(FEATURES, coef, scaler.scale_)],
        "test_pd_quantiles": {name: [float(v) for v in np.quantile(values, [0, .1, .5, .9, 1])]
                              for name, values in [("logistic", p), ("recalibrated", calibrated)]},
        "raw_score_psi_train_to_test": psi(raw["train"], p),
        "roc": [[float(fpr[i]), float(tpr[i])] for i in sample],
        "calibration": {"logistic": reliability(y, p), "recalibrated": reliability(y, calibrated)},
        "feature_drift": {}, "cohorts": [],
    }
    train_features = parts["train"][FEATURES]
    test_features = test[FEATURES]
    medians = train_features.median()
    for feature in FEATURES:
        report["feature_drift"][feature] = {
            "train_missing_rate": float(train_features[feature].isna().mean()),
            "test_missing_rate": float(test_features[feature].isna().mean()),
            "imputed_feature_psi": psi(train_features[feature].fillna(medians[feature]),
                                       test_features[feature].fillna(medians[feature]))}
    for name, part in parts.items():
        for year in YEARS[name]:
            mask = part.observation_date.dt.year.to_numpy() == year
            report["cohorts"].append({"year": year, "split": name, "n": int(mask.sum()),
                "observed": float(part.default_12m.to_numpy()[mask].mean()),
                "raw_mean_pd": float(raw[name][mask].mean())})
    return report


def chart_svg(report):
    """Two panels, generated directly from executed test predictions."""
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 400" role="img">',
           '<title>Synthetic PD model test ROC and calibration</title>',
           '<rect width="920" height="400" fill="white"/>',
           '<g font-family="Arial,sans-serif" font-size="13" fill="#243244">',
           '<text x="28" y="28" font-size="20" font-weight="bold">12-month PD | synthetic 2022-2023 holdout</text>']
    for left, title, xlabel, ylabel in [(70, "ROC curve", "False-positive rate", "True-positive rate"),
                                       (535, "Calibration", "Mean predicted PD", "Observed default rate")]:
        x = lambda v: left + 300 * v
        y = lambda v: 323 - 235 * v
        out.append(f'<text x="{left}" y="58" font-weight="bold">{title}</text>')
        for v in (0, .25, .5, .75, 1):
            out.append(f'<path d="M{left} {y(v):.1f} H{left+300}" stroke="#e2e8f0"/><text x="{left-8}" y="{y(v)+4:.1f}" text-anchor="end">{v:.2f}</text><text x="{x(v):.1f}" y="342" text-anchor="middle">{v:.2f}</text>')
        out.append(f'<path d="M{left} 323 V88 M{left} 323 H{left+300}" stroke="#64748b" fill="none"/><path d="M{left} 323 L{left+300} 88" stroke="#94a3b8" stroke-dasharray="5 4"/>')
        out.append(f'<text x="{left+150}" y="365" text-anchor="middle">{xlabel}</text><text transform="translate({left-50} 205) rotate(-90)" text-anchor="middle">{ylabel}</text>')
        series = [("logistic", "#1d4ed8", report["roc"])] if left == 70 else [
            (name, color, [(p["mean_pd"], p["observed"]) for p in report["calibration"][name] if p["n"] >= 30])
            for name, color in [("logistic", "#1d4ed8"), ("recalibrated", "#0f766e")]]
        for name, color, points in series:
            coords = ' '.join(f'{x(a):.1f},{y(b):.1f}' for a, b in points)
            out.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2.5"/>')
            if left != 70:
                out.extend(f'<circle cx="{x(a):.1f}" cy="{y(b):.1f}" r="3" fill="{color}"/>' for a, b in points)
    out.append(f'<text x="70" y="78">AUC {report["test"]["logistic"]["roc_auc"]:.3f}; ranking unchanged by intercept shift</text>')
    out.append('<text x="535" y="78" fill="#1d4ed8">Logistic</text><text x="615" y="78" fill="#0f766e">Recalibrated</text>')
    out.append('<text x="535" y="388" font-size="11">Bins with fewer than 30 rows omitted here; counts in metrics.json.</text>')
    out.append('</g></svg>')
    return '\n'.join(out) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = evaluate(generate())
    report["config"].update(seed=SEED, rows_per_year=ROWS_PER_YEAR)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "metrics.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    (args.output_dir / "validation.svg").write_text(chart_svg(report), encoding="utf-8")
    print(json.dumps({"test": report["test"], "psi": report["raw_score_psi_train_to_test"],
                      "intercept_offset": report["intercept_offset"]}, indent=2))


if __name__ == "__main__":
    main()
