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


def _utc_ns(index: pd.Index) -> np.ndarray[Any, np.dtype[np.int64]]:
    """UTC nanosecond timestamps for a datetime-like index."""
    return pd.DatetimeIndex(pd.to_datetime(index, utc=True)).as_unit("ns").asi8


def _calendar_day_gap_mask(index: pd.Index) -> np.ndarray[Any, np.dtype[np.bool_]]:
    """Mark rows whose calendar day is more than one day after the previous row."""
    n = len(index)
    mask = np.zeros(n, dtype=bool)
    if n <= 1:
        return mask
    days = _utc_ns(index) // 86_400_000_000_000
    mask[1:] = np.diff(days) > 1
    return mask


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
    ns = _utc_ns(index)
    days = ns // 86_400_000_000_000
    elapsed_s = np.diff(ns) / 1_000_000_000
    mask[1:] = (np.diff(days) > 1) | (elapsed_s < MIN_DAILY_SPACING_SECONDS)
    return mask


def _require_daily_cadence(index: pd.Index, *, column: str | None = None) -> None:
    """Reject a timestamp index whose observed spacing is not daily."""
    if len(index) < 3:
        return
    diffs_s = np.diff(_utc_ns(index)) / 1e9
    if diffs_s[-1] < MIN_DAILY_SPACING_SECONDS:
        diffs_s = diffs_s[:-1]
    daily = diffs_s[diffs_s >= MIN_DAILY_SPACING_SECONDS]
    spacing_s = float(np.median(daily)) if len(daily) else 0.0
    if (
        len(daily) <= (len(diffs_s) - len(daily))
        or spacing_s < MIN_DAILY_SPACING_SECONDS
    ):
        where = f"column {column!r} " if column is not None else ""
        raise ValueError(
            f"return panels must be daily; {where}"
            f"{len(daily)} of {len(diffs_s)} intervals meet daily spacing"
        )


def simple_returns_from_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Compute simple returns from each column's previous valid price."""
    values = prices.to_numpy(dtype=float, copy=True)
    out = np.full(values.shape, np.nan)
    for col in range(values.shape[1]):
        prev = np.nan
        for row, price in enumerate(values[:, col]):
            if not np.isfinite(price):
                continue
            if np.isfinite(prev) and prev != 0.0:
                out[row, col] = price / prev - 1.0
            prev = price
    return pd.DataFrame(out, index=prices.index, columns=prices.columns)


def mask_gap_boundary_returns(
    returns: pd.DataFrame, *, prices: pd.DataFrame | None = None
) -> pd.DataFrame:
    """Set gap-boundary and sub-daily stub rows to NaN so only daily returns remain."""
    idx = require_datetime_index(returns)
    if not idx.is_monotonic_increasing:
        raise ValueError("return panels must have a monotonically increasing index")
    source = returns if prices is None else prices
    if prices is not None:
        if not source.index.equals(returns.index) or list(source.columns) != list(
            returns.columns
        ):
            raise ValueError("price panels must align with the return panel")
        require_datetime_index(source)
    out = returns.copy()
    out.loc[_calendar_day_gap_mask(idx)] = np.nan
    for col, column in enumerate(returns.columns):
        positions = np.flatnonzero(source.iloc[:, col].notna().to_numpy())
        obs_idx = idx.take(positions)
        _require_daily_cadence(obs_idx, column=str(column))
        if len(positions) == 0:
            continue
        flagged = positions[gap_boundary_mask(obs_idx)]
        if len(flagged):
            out.iloc[flagged, col] = np.nan
    return out


def mask_nonpositive_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Replace non-positive and non-finite prices with NaN."""
    out = prices.copy()
    values = out.to_numpy(dtype=float)
    return out.mask(~np.isfinite(values) | (values <= 0))
