"""
Claim Intimation Forecasting - StableFM / damped-ETS / momentum + Ensemble
==========================================================================
Validated on: statsmodels 0.14.6, pandas 2.x, numpy 1.26+
Input: `target_series` = pandas Series or 1-col DataFrame, DatetimeIndex,
       monthly (MS) starting 2023-04-01, strictly positive values.

Usage in your notebook:
    from claims_forecast import run_report, forecast_next, backtest, residual_check
    run_report(target_series)                    # honest rolling backtest + next 3 months
    forecast_next(target_series, h=3)            # just the forward forecasts
    forecast_next(target_series, h=3, exclude_recent=1)  # if last month is IMMATURE (e.g. the red 91.53)

Expected backtest numbers on the Apr-23..Mar-26 window (n_test=12), +/- ~0.1pp
because your series has full precision vs the 2-dp values this was validated on:
    stableFM  MAPE 4.20  max 11.6  months>5%: 5
    ensemble  MAPE 4.37  max 10.6  months>5%: 3
    ets_damped MAPE 5.34 max 20.6
    momentum  MAPE 5.83  max 14.3

MAINTENANCE RULES (read these, they matter more than the code):
1. NEVER append an immature month (intimation still developing) to target_series
   before fitting. Use exclude_recent=k to drop the last k months.
2. When a NEW structural event happens (account migration, TPA scope change,
   system cutover), add a span to INTERVENTIONS below. Do NOT let the model
   absorb it as "seasonality" - that is what poisoned the June/Sep estimates.
3. Run residual_check() monthly. Any month flagged >2 sigma two months in a row
   is a candidate intervention -> confirm with business first.
4. Refit every month (the backtest below refits at every origin; production
   should do the same).
"""

import warnings
import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.holtwinters import ExponentialSmoothing

warnings.filterwarnings("ignore")

# ----------------------------------------------------------------------
# CONFIG - the only part you should ever need to edit
# ----------------------------------------------------------------------
# Known structural events (start, end) inclusive, month-start dates.
INTERVENTIONS = {
    "p_jun24":  [("2024-06-01", "2024-06-01")],   # one-month pulse (dip)
    "ls_sep24": [("2024-09-01", "2024-11-01")],   # 3-month temporary level shift
    # add future confirmed events here, e.g.
    # "ls_apr26": [("2026-04-01", "2026-06-01")],  # only if business confirms a book change
}
# Only seasonality that repeats in ALL observed fiscal years:
# Feb dip / Mar fiscal-year-end spike. Do NOT add months on one year's evidence.
STABLE_MONTHS = {"feb": 2, "mar": 3}

SARIMA_ORDER = (1, 1, 1)      # on log scale, with drift (trend="c")
PI_ALPHA = 0.20               # 80% prediction interval


# ----------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------
def _as_series(ts):
    """Accept Series or 1-col DataFrame; enforce MS freq, no gaps, positive."""
    if isinstance(ts, pd.DataFrame):
        ts = ts.iloc[:, 0]
    ts = ts.copy()
    ts.index = pd.DatetimeIndex(ts.index)
    ts = ts.sort_index().asfreq("MS")
    if ts.isna().any():
        missing = list(ts.index[ts.isna()].strftime("%Y-%m"))
        raise ValueError(f"Missing months in target_series: {missing}")
    if (ts <= 0).any():
        raise ValueError("Non-positive values found; log model needs y > 0.")
    return ts.astype(float)


def build_exog(ix):
    """Exogenous matrix for ANY DatetimeIndex (past or future).
    Future months automatically get 0 for historical interventions."""
    X = pd.DataFrame(index=ix)
    for name, m in STABLE_MONTHS.items():
        X[name] = (ix.month == m).astype(float)
    for name, spans in INTERVENTIONS.items():
        col = np.zeros(len(ix))
        for a, b in spans:
            col += ((ix >= pd.Timestamp(a)) & (ix <= pd.Timestamp(b))).astype(float)
        X[name] = col
    return X


# ----------------------------------------------------------------------
# the three member models
# ----------------------------------------------------------------------
def fc_stablefm(ytr, fidx, return_pi=False):
    """log SARIMAX(1,1,1)+drift with Feb/Mar dummies + intervention dummies."""
    Xt, Xf = build_exog(ytr.index), build_exog(fidx)
    res = SARIMAX(np.log(ytr), exog=Xt, order=SARIMA_ORDER, trend="c").fit(disp=0)
    g = res.get_forecast(len(fidx), exog=Xf)
    mean = np.exp(np.asarray(g.predicted_mean))
    if return_pi:
        ci = np.exp(g.conf_int(alpha=PI_ALPHA).to_numpy())
        return mean, ci[:, 0], ci[:, 1]
    return mean


def fc_momentum(ytr, fidx):
    """log SARIMAX(1,1,1)+drift, no seasonality: pure trend/momentum tracker."""
    res = SARIMAX(np.log(ytr), order=SARIMA_ORDER, trend="c").fit(disp=0)
    return np.exp(np.asarray(res.forecast(len(fidx))))


def fc_ets(ytr, fidx):
    """Damped additive trend, multiplicative seasonality; falls back to
    non-seasonal damped trend if <2 full cycles available."""
    try:
        res = ExponentialSmoothing(
            ytr, trend="add", damped_trend=True, seasonal="mul",
            seasonal_periods=12, initialization_method="estimated").fit()
    except Exception:
        res = ExponentialSmoothing(
            ytr, trend="add", damped_trend=True,
            initialization_method="estimated").fit()
    return np.asarray(res.forecast(len(fidx)))


MODELS = {"stableFM": fc_stablefm, "momentum": fc_momentum, "ets_damped": fc_ets}


# ----------------------------------------------------------------------
# forward forecasting (this is what production calls every month)
# ----------------------------------------------------------------------
def forecast_next(target_series, h=3, exclude_recent=0):
    """Forecast the next h months after the end of target_series.

    exclude_recent : int
        Drop the last k months before fitting (use when the latest month(s)
        are not yet mature due to intimation lag - e.g. the red 91.53 for
        Jun-26 was only ~70% developed). Forecasts are still produced for
        the dropped months plus h beyond them.
    Returns a DataFrame with each member model, the ensemble mean, and the
    80% PI from stableFM as a reference band.
    """
    y = _as_series(target_series)
    if exclude_recent:
        y = y.iloc[:-exclude_recent]
        h = h + exclude_recent
    fidx = pd.date_range(y.index[-1] + pd.offsets.MonthBegin(1), periods=h, freq="MS")
    sf, lo, hi = fc_stablefm(y, fidx, return_pi=True)
    out = pd.DataFrame({
        "stableFM": sf,
        "momentum": fc_momentum(y, fidx),
        "ets_damped": fc_ets(y, fidx),
    }, index=fidx)
    out["ensemble"] = out[["stableFM", "momentum", "ets_damped"]].mean(axis=1)
    out["stableFM_lo80"], out["stableFM_hi80"] = lo, hi
    return out.round(2)


# ----------------------------------------------------------------------
# honest evaluation: rolling-origin, refit every month, 1-step ahead
# ----------------------------------------------------------------------
def backtest(target_series, n_test=12):
    """Refit all models at every one of the last n_test months and forecast
    1 step ahead out-of-sample. This is the ONLY number you should report
    as model accuracy. Returns (forecasts, ape, summary)."""
    y = _as_series(target_series)
    origins = y.index[-n_test:]
    fc = {n: {} for n in MODELS}
    for o in origins:
        ytr = y[y.index < o]
        for n, f in MODELS.items():
            try:
                fc[n][o] = float(f(ytr, pd.DatetimeIndex([o]))[0])
            except Exception:
                fc[n][o] = np.nan
    fc = pd.DataFrame(fc)
    fc["ensemble"] = fc.mean(axis=1)
    actual = y[origins]
    ape = (fc.sub(actual, axis=0)).abs().div(actual, axis=0) * 100
    summary = pd.DataFrame({
        "MAPE": ape.mean(), "maxAPE": ape.max(),
        "months_gt5pct": (ape > 5).sum(), "fails": ape.isna().sum(),
    }).sort_values("MAPE")
    return fc, ape, summary


def quarterly_ape(fc, actual_series, n_test=12):
    """APE on 3-month sums - the aggregation level where <=5% is realistic."""
    y = _as_series(actual_series)
    origins = fc.index
    rows = {}
    for c in fc.columns:
        rows[c] = [abs(fc[c][q].sum() - y[q].sum()) / y[q].sum() * 100
                   for q in [origins[i:i + 3] for i in range(0, len(origins) - 2, 3)]]
    return pd.DataFrame(rows).T.round(2)


# ----------------------------------------------------------------------
# monitoring: catch the NEXT structural break early
# ----------------------------------------------------------------------
def residual_check(target_series, threshold=2.0):
    """Standardized in-sample residuals of stableFM on the full series.
    Months beyond +/- threshold sigma are outlier/break candidates ->
    verify with business, then (and only then) add to INTERVENTIONS."""
    y = _as_series(target_series)
    Xt = build_exog(y.index)
    res = SARIMAX(np.log(y), exog=Xt, order=SARIMA_ORDER, trend="c").fit(disp=0)
    r = pd.Series(np.asarray(res.resid), index=y.index).iloc[2:]  # drop warmup
    z = (r - r.mean()) / r.std()
    flags = z[abs(z) > threshold]
    print(f"residual sd (log) = {r.std():.4f}  (~{r.std()*100:.1f}% typical monthly shock)")
    if len(flags):
        print("Break candidates (|z| > %.1f):" % threshold)
        print(flags.round(2).to_string())
    else:
        print("No residual flags.")
    return z


def run_report(target_series, n_test=12, h=3, exclude_recent=0):
    fc, ape, summary = backtest(target_series, n_test=n_test)
    print("=" * 66)
    print(f"ROLLING 1-STEP BACKTEST (last {n_test} months, refit each month)")
    print(summary.round(2).to_string())
    print("\nPer-month APE%:")
    m = ape.copy(); m.index = m.index.strftime("%y-%b")
    print(m.round(1).to_string())
    print("\nQuarterly-sum APE% (report this vs the 5% target):")
    print(quarterly_ape(fc, target_series, n_test).to_string())
    print("\n" + "=" * 66)
    print("FORWARD FORECAST")
    print(forecast_next(target_series, h=h, exclude_recent=exclude_recent).to_string())
    print("\n" + "=" * 66)
    print("RESIDUAL MONITOR")
    residual_check(target_series)


# ----------------------------------------------------------------------
# standalone demo (replace with your target_series in Databricks)
# ----------------------------------------------------------------------
if __name__ == "__main__":
    vals = [51.25, 56.31, 56.80, 57.45, 63.93, 63.54, 72.95, 75.03, 75.13,
            80.29, 79.39, 88.51,
            85.41, 86.00, 78.01, 88.35, 90.75, 74.09, 74.57, 77.97, 87.43,
            89.06, 77.22, 89.06,
            80.65, 79.32, 80.21, 92.29, 99.45, 107.76, 106.44, 109.69,
            116.77, 117.12, 110.66, 122.95]
    demo = pd.Series(vals, index=pd.date_range("2023-04-01", periods=36,
                                               freq="MS"), name="claim_amt")
    run_report(demo, n_test=12, h=2)
