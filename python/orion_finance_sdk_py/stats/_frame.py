"""Shared conversion helpers for return panels."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from orion_finance_sdk_py.stats.constants import MIN_DAILY_SPACING_SECONDS


def as_dataframe(
    data: pd.Series | pd.DataFrame, *, default_name: str = "asset"
) -> pd.DataFrame:
    """Coerce a Series or DataFrame of values to a two-dimensional frame."""
    if isinstance(data, pd.Series):
        name = data.name if data.name is not None else default_name
        return data.to_frame(name=name)
    if isinstance(data, pd.DataFrame):
        return data.copy()
    raise TypeError("expected a pandas Series or DataFrame")


def require_datetime_index(frame: pd.DataFrame) -> pd.DatetimeIndex:
    """Return the frame index if it is a ``DatetimeIndex``."""
    index = frame.index
    if not isinstance(index, pd.DatetimeIndex):
        raise TypeError("return and price panels require a DatetimeIndex")
    return index


def gap_boundary_mask(index: pd.Index) -> np.ndarray[Any, np.dtype[np.bool_]]:
    """Mark rows that are not one day after the previous observation.

    A row is masked when its calendar gap from the previous observation exceeds
    1 day, or when it follows the previous observation by less than
    ``MIN_DAILY_SPACING_SECONDS`` (a sub-daily stub, such as the end-of-range
    sample appended by ``share_price_history`` / ``price_history``).
    """
    n = len(index)
    mask = np.zeros(n, dtype=bool)
    if n == 0:
        return mask
    di = pd.DatetimeIndex(pd.to_datetime(index, utc=True)).as_unit("ns")
    ns = di.asi8
    days = ns // 86_400_000_000_000
    elapsed_s = np.diff(ns) / 1_000_000_000
    mask[1:] = (np.diff(days) > 1) | (elapsed_s < MIN_DAILY_SPACING_SECONDS)
    return mask


def mask_gap_boundary_returns(returns: pd.DataFrame) -> pd.DataFrame:
    """Set gap-boundary and sub-daily stub rows to NaN so only daily returns remain."""
    idx = require_datetime_index(returns)
    if not idx.is_monotonic_increasing:
        raise ValueError("return panels must have a monotonically increasing index")
    if len(idx) >= 3:
        diffs_s = np.diff(idx.as_unit("ns").asi8) / 1e9
        if diffs_s[-1] < MIN_DAILY_SPACING_SECONDS:
            diffs_s = diffs_s[:-1]
        daily = diffs_s[diffs_s >= MIN_DAILY_SPACING_SECONDS]
        spacing_s = float(np.median(daily)) if len(daily) else 0.0
        if len(daily) <= (len(diffs_s) - len(daily)) or spacing_s < MIN_DAILY_SPACING_SECONDS:
            report_s = spacing_s if len(daily) else (
                float(np.median(diffs_s)) if len(diffs_s) else 0.0
            )
            raise ValueError(
                "return panels must be daily; median spacing is "
                f"{report_s / 3600:.2f}h"
            )
    out = returns.copy()
    out.loc[gap_boundary_mask(idx)] = np.nan
    return out


def mask_nonpositive_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Replace non-positive prices with NaN."""
    out = prices.copy()
    return out.mask(out <= 0)
