# ============================================================
# CELL 1 — build exog (run AFTER target_series is defined)
# ============================================================
import pandas as pd

exog = pd.DataFrame(index=target_series.index)
exog["jun25"] = (target_series.index == "2025-06-01").astype(float)   # Jun'25 anomaly pulse
exog["sep25"] = (target_series.index == "2025-09-01").astype(float)   # Sep'25 anomaly pulse
exog["festival"] = target_series.index.month.isin([10, 11]).astype(float)  # Diwali window Oct-Nov
# optional but tested-best variant: regime shift instead of one-off pulse
# exog["step_sep25"] = (target_series.index >= "2025-09-01").astype(float)

# ============================================================
# CELL 2 — your function, 3 changed lines marked with  # <<< CHANGED
# ============================================================
def sarima_grid_search_rolling_forecast(y, param_grid, seasonal_param_grid,
                                        exog=None, validation_periods=6):   # <<< CHANGED (added exog)
    best_score, best_cfg = float("inf"), None
    split_idx = len(y) - validation_periods

    for order in param_grid:
        for seas in seasonal_param_grid:
            try:
                preds = []
                for t in range(validation_periods):
                    end_idx = split_idx + t
                    y_tr = y.iloc[:end_idx]
                    X_tr = exog.iloc[:end_idx] if exog is not None else None            # <<< CHANGED
                    X_next = exog.iloc[end_idx:end_idx+1] if exog is not None else None # <<< CHANGED

                    mod = SARIMAX(
                        y_tr,
                        exog=X_tr,                                                      # <<< CHANGED
                        order=order,
                        seasonal_order=seas,
                        enforce_stationarity=True,     # <<< CHANGED from False: prevents the 190-Cr explosive fits
                        enforce_invertibility=True     # <<< CHANGED from False
                    ).fit(disp=False)

                    yhat = mod.forecast(steps=1, exog=X_next)                           # <<< CHANGED
                    preds.append(float(yhat.iloc[0]))

                y_true = y.iloc[split_idx:]
                mape = mean_absolute_percentage_error(y_true, preds)

                if mape < best_score:
                    best_score, best_cfg = mape, (order, seas)
                print(f"SARIMAX{order}{seas} Mape={mape:.3f}")
            except Exception as e:
                print(f"Error with {order}{seas}: {e}")
                continue

    return best_score, best_cfg

# ============================================================
# CELL 3 — the call (one added argument)
# ============================================================
best_score, best_params = sarima_grid_search_rolling_forecast(
    y=target_series,
    param_grid=pdq,
    seasonal_param_grid=seasonal_pdq,
    exog=exog,                      # <<< CHANGED
    validation_periods=6
)

# NOTE for forward forecasting later: refit best model on all data with exog,
# then build a future exog frame — pulses = 0, festival from calendar,
# step_sep25 = 1 — and pass it: mod.forecast(steps=N, exog=future_exog)
