"""Strategy causality: truncation audit over every registered strategy.

A strategy must produce identical signals for a prefix of the data whether it
sees the full future or not. Negative controls prove the audit has teeth: a
whole-history aggregate and a future-row read must FAIL it.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import strategies


@pytest.mark.parametrize("name", sorted(strategies.REGISTRY))
def test_signal_truncation_invariance(name, ohlc_df):
    fn = strategies.REGISTRY[name]
    sig_full, atr_full = fn(ohlc_df)
    for k in (300, 450):
        sig_k, atr_k = fn(ohlc_df.iloc[:k].reset_index(drop=True))
        np.testing.assert_array_equal(sig_k, sig_full[:k], err_msg=f"{name} sig leak at k={k}")
        np.testing.assert_allclose(atr_k, atr_full[:k], equal_nan=True,
                                   err_msg=f"{name} atr leak at k={k}")


@pytest.mark.parametrize("name", sorted(strategies.REGISTRY))
def test_signal_values_and_warmup(name, ohlc_df):
    sig, atr = strategies.REGISTRY[name](ohlc_df)
    assert set(np.unique(sig)).issubset({-1, 0, 1})
    assert not np.isnan(sig).any()
    # ATR is NaN only during warm-up, never after bar 20
    assert not np.isnan(atr[20:]).any()


def test_negative_control_whole_history_aggregate(ohlc_df):
    def leaky(df):
        thr = df["Close"].mean()  # whole-history aggregate -> lookahead
        return (df["Close"] > thr).astype(float).shift(1).fillna(0).to_numpy()

    full = leaky(ohlc_df)
    prefix = leaky(ohlc_df.iloc[:300].reset_index(drop=True))
    assert not np.array_equal(prefix, full[:300]), "audit failed to catch whole-history aggregate"


def test_negative_control_future_row_read(ohlc_df):
    def leaky(df):
        return df["Close"].shift(-1).to_numpy()

    full = leaky(ohlc_df)
    prefix = leaky(ohlc_df.iloc[:300].reset_index(drop=True))
    # the prefix cannot know close[300]; the full series can -> must differ
    assert not np.array_equal(prefix, full[:300], equal_nan=True), \
        "audit failed to catch future-row read"
