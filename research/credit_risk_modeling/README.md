# Twelve-month probability of default: a temporal validation experiment

This standalone research case demonstrates a simple credit risk modelling and validation process. It does not change the RIVA calculation engine or replace its existing PD inputs.

## Data and prediction contract

All 14,000 borrowers are invented, with one observation per unique borrower and 2,000 observations on 1 January of each year from 2017 through 2023. The year labels define a simulated timeline, not actual historical conditions. The target is a Bernoulli draw representing a default in the following 12 months, with its label available exactly one calendar year after observation. There are no censored rows, repeat borrowers or observed repayment histories.

| Feature | Available at | Synthetic definition |
| --- | --- | --- |
| Utilization | Observation | Beta draw with a gradually higher level across cohorts, clipped to [0, 1] |
| Log coverage | Observation | Normally distributed log cash-flow coverage proxy with declining mean; about 7% randomly masked |
| Prior arrears | Observation | Poisson count representing prior late payments |
| Cash-flow volatility | Observation | Beta-distributed volatility proxy on [0, 1] |

The data generator uses `logit(PD) = -3.5 + 2*utilization - 0.8*log_coverage + 0.65*prior_arrears + 1.4*cashflow_volatility + shift`. The shift is 0 in training cohorts, 0.65 in validation cohorts, and 0.8 in test cohorts. The model does not see the shift, the latent probability, the dates or the target as features. The distribution and event rates are invented to illustrate drift, not estimated from lending data. Missing coverage is introduced independently of the outcome after generating it. The code is the complete data provenance; no external data or personal identifiers are used.

## Experimental design

| Stage | Observation years | Rows | Defaults | Observed rate |
| --- | --- | ---: | ---: | ---: |
| Train | 2017-2019 | 6,000 | 582 | 9.70% |
| Validation | 2020-2021 | 4,000 | 798 | 19.95% |
| Test | 2022-2023 | 4,000 | 986 | 24.65% |

The last training label is available on 1 January 2020 and the last validation label on 1 January 2022. The synthetic clock orders label finalization before model fitting and scoring later on that same calendar date (an inclusive maturity cutoff). There is no purge gap or simulated reporting delay. This is valid only under that ordering assumption: if finalization were delayed or could occur after scoring, those labels would have to be excluded or scoring postponed. Every split is disjoint and contains both classes; the test labels are mature by 1 January 2024. No real-world operational label availability is established. The four-feature allowlist excludes identifiers, dates and labels. Median imputation and standardization are fitted on training observations only; logistic regression uses L2 regularization (`C=1`) without resampling or class weighting. No model or hyperparameter is selected on the test data. Logistic regression is chosen for a transparent baseline. A constant training default-rate prediction provides a naive comparator.

Recalibration fits one intercept offset to the validation log odds so that mean predicted PD equals the validation default rate; coefficients and ranking remain unchanged. The test is used only for evaluation. This demonstrates a prevalence correction, not an assumption that real-world drift is always intercept-only.

## Executed holdout results

| Model | ROC-AUC | Gini | Brier | Log loss | Mean PD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Constant training prevalence | 0.500 | 0.000 | 0.2081 | 0.6520 | 9.70% |
| Logistic regression | 0.697 | 0.394 | 0.1844 | 0.5670 | 12.74% |
| Validation intercept recalibration | 0.697 | 0.394 | 0.1680 | 0.5130 | 22.10% |

![ROC and calibration curves on the simulated test cohort](outputs/validation.svg)

AUC measures ranking and Gini is `2*AUC - 1`. Brier is the mean squared probability error; log loss penalizes confident wrong probabilities. Lower Brier and log loss are better when evaluated on the same sample. The validation-only intercept offset is about +0.715 log odds. It improves probability errors without improving discrimination. The observed test default rate remains 24.65%, above even recalibrated mean PD by about 2.55 percentage points. Matching the validation mean does not ensure calibration within every probability band or in a later population. The calibration chart shows populated fixed-width bins with at least 30 observations; all bin counts and sparse bins are retained in the results. The ROC curve is sampled for plotting; AUC uses the full test predictions. These are one fixed-seed outcomes, not population estimates or regulatory thresholds. No confidence intervals are claimed; repeated synthetic seeds or bootstrap intervals are a useful extension.

### Interpretation and stability

The fitted conditional odds ratios per one standard deviation of the median-imputed training feature are about 1.45 for utilization, 0.63 for log coverage, 1.40 for arrears and 1.18 for volatility. Other modelled variables are held constant; these associations are not causal. Standardization, L2 regularization, missingness and correlation affect coefficient magnitude; no inference of individual coefficient significance is made. The generator is deliberately close to the selected model family. A different functional form, selection policy, correlated borrowers or noisy labels could produce substantially different results.

The raw-score PSI between train and test is about 0.212, computed using training deciles and 0.5-count smoothing. The JSON also contains feature PSI after training-median imputation, missingness rates, yearly observed and predicted rates, test PD quantiles and calibration counts. PSI is a descriptive drift measure; conventional alert thresholds are heuristics, not universal statistical cutoffs. There is no fixed decision threshold, because costs and approval policy are not defined.

## Connection to pricing

An illustrative exposure with EAD 100,000 and LGD 40% would have expected loss 5,094.55 at the uncalibrated mean test PD and 8,839.53 at the recalibrated mean test PD (rounded). This uses the respective average predictions as an invented scenario input, not a portfolio EL estimate: actual portfolio EL is the sum of row-level PD times LGD times EAD. It does not alter RIVA, imply borrower-level accuracy or justify lending decisions.

## Reproduce

Use Python 3.13.5, from this directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py --output-dir outputs
python -m pytest -q test_run.py
```

[Full executed results](outputs/metrics.json) include library versions, dataset hash, coefficients, quantiles and plot data. The generator and experiment are in [run.py](run.py); [tests](test_run.py) check reproducibility, label maturity, data contracts, preprocessing isolation, calibration ranking and metric identities, plus reproduction of checked-in metrics within tolerance. The example was executed locally twice with identical result files in the same environment. Cross-platform floating-point differences may occur. The module uses no database, network, model tracking service or production inputs.

This is educational research using invented defaults. It is not empirical credit risk validation, a regulatory model or an IRB-compliant implementation.
