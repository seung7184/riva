import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from run import FEATURES, adjusted, evaluate, fit, generate, metrics, psi, split


def test_deterministic_data_and_mature_chronological_splits():
    first = generate(rows_per_year=500)
    pd.testing.assert_frame_equal(first, generate(rows_per_year=500))
    parts = split(first)
    assert [len(p) for p in parts.values()] == [1500, 1000, 1000]
    assert parts['train'].label_available_date.max() <= parts['validation'].observation_date.min()
    assert parts['validation'].label_available_date.max() <= parts['test'].observation_date.min()
    assert not set(parts['train'].borrower_id) & set(parts['test'].borrower_id)
    assert set(FEATURES).isdisjoint({'default_12m', 'borrower_id', 'label_available_date'})


def test_test_labels_and_features_do_not_change_fit():
    parts = split(generate(rows_per_year=500))
    first, a = fit(parts)
    parts['test'].loc[:, 'default_12m'] = 1 - parts['test'].default_12m
    parts['test'].loc[:, 'utilization'] = 999
    second, b = fit(parts)
    assert a == b
    np.testing.assert_array_equal(first.named_steps['logisticregression'].coef_,
                                  second.named_steps['logisticregression'].coef_)
    median = parts['train'][FEATURES].median().to_numpy()
    np.testing.assert_allclose(first.named_steps['simpleimputer'].statistics_, median)


def test_calibration_matches_validation_and_preserves_ranking():
    parts = split(generate(rows_per_year=500))
    model, offset = fit(parts)
    val = parts['validation']
    p = model.predict_proba(val[FEATURES])[:, 1]
    calibrated = adjusted(p, offset)
    assert calibrated.mean() == pytest.approx(val.default_12m.mean(), abs=1e-10)
    assert metrics(val.default_12m, p)['roc_auc'] == pytest.approx(metrics(val.default_12m, calibrated)['roc_auc'])


@pytest.mark.parametrize('kind', ['future', 'duplicate', 'horizon', 'label'])
def test_invalid_input_contract(kind):
    df = generate(rows_per_year=20)
    if kind == 'future':
        df.loc[0, 'feature_as_of'] = df.loc[0, 'observation_date'] + pd.Timedelta(days=1)
    elif kind == 'duplicate':
        df.loc[0, 'borrower_id'] = df.loc[1, 'borrower_id']
    elif kind == 'horizon':
        df.loc[0, 'label_available_date'] += pd.Timedelta(days=1)
    else:
        df.loc[0, 'default_12m'] = 2
    with pytest.raises(ValueError):
        split(df)


def test_metric_identities_and_psi():
    result = evaluate(generate())
    test = result['test']
    assert test['logistic']['n'] == 4000
    assert test['logistic']['gini'] == pytest.approx(2 * test['logistic']['roc_auc'] - 1)
    assert test['constant_train_rate']['roc_auc'] == pytest.approx(.5)
    assert test['recalibrated']['roc_auc'] == pytest.approx(test['logistic']['roc_auc'])
    assert sum(b['n'] for b in result['calibration']['logistic']) == 4000
    assert psi(np.arange(100), np.arange(100)) == pytest.approx(0)
    assert psi(np.arange(100), np.arange(100) + 30) > 0


def test_published_metrics_reproduce():
    report = evaluate(generate())
    published = json.loads((Path(__file__).parent / 'outputs' / 'metrics.json').read_text())
    for name in report['test']:
        assert report['test'][name] == pytest.approx(published['test'][name], rel=1e-6, abs=1e-8)
    assert report['intercept_offset'] == pytest.approx(published['intercept_offset'], rel=1e-6)
    assert report['raw_score_psi_train_to_test'] == pytest.approx(published['raw_score_psi_train_to_test'], rel=1e-6)


@pytest.mark.parametrize('year', [2019, 2021])
def test_mature_horizon_still_rejects_late_labels(year):
    frame = generate(rows_per_year=500)
    index = frame.index[frame.observation_date.dt.year == year][0]
    late = frame.loc[index, 'observation_date'] + pd.Timedelta(days=1)
    frame.loc[index, ['observation_date', 'feature_as_of']] = late
    frame.loc[index, 'label_available_date'] = late + pd.DateOffset(years=1)
    with pytest.raises(ValueError, match='Labels are not mature at next stage'):
        split(frame)


def test_validation_changes_cannot_refit_preprocessing_or_model():
    parts = split(generate(rows_per_year=500))
    original, offset = fit(parts)
    validation = parts['validation']
    validation.loc[:, 'log_coverage'] = 50.0
    validation.loc[:, 'default_12m'] = 1 - validation.default_12m
    updated, new_offset = fit(parts)
    assert new_offset != pytest.approx(offset)
    for name, attr in [('simpleimputer', 'statistics_'),
                       ('standardscaler', 'mean_'),
                       ('standardscaler', 'scale_'),
                       ('logisticregression', 'coef_'),
                       ('logisticregression', 'intercept_')]:
        np.testing.assert_array_equal(getattr(original.named_steps[name], attr),
                                      getattr(updated.named_steps[name], attr))
