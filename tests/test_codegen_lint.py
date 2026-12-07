"""Code-generation lookahead lint tests (negative controls included)."""

from __future__ import annotations

import shutil

import numpy as np
import pandas as pd
import pytest

import paths
import strategies
from knowledge.gen_strategy import generate_function, lint_source, require_clean
from knowledge.schema import StrategySpec


def test_clean_causal_code_passes():
    code = (
        "def f(df):\n"
        "    hi = df['High'].rolling(20, min_periods=20).max().shift(1)\n"
        "    raw = pd.Series(0.0, index=df.index)\n"
        "    raw[df['Close'] > hi] = 1.0\n"
        "    return raw\n"
    )
    assert lint_source(code) == []
    require_clean(code)


def test_lint_catches_negative_shift():
    assert lint_source("x = df['Close'].shift(-1)\n")
    assert lint_source("x = df['Close'].shift(-3)\n")


def test_lint_catches_whole_history_aggregate():
    assert lint_source("x = atr.mean()\n")
    assert lint_source("x = close.mean()\n")


def test_lint_catches_exec_eval():
    assert lint_source("exec('x = 1')\n")
    assert lint_source("y = eval('1+1')\n")


def test_require_clean_raises():
    with pytest.raises(ValueError):
        require_clean("x = df['Close'].shift(-1)\n")


def test_generate_function_is_causal_and_linted():
    spec = StrategySpec(name="Book Breakout 20", archetype="donchian_breakout",
                        params={"n": 20})
    code = generate_function(spec)
    assert "shift(1)" in code
    assert "rolling(20" in code
    assert lint_source(code) == []


def test_generated_function_runs(ohlc_df):
    spec = StrategySpec(name="Book Breakout 20", archetype="donchian_breakout",
                        params={"n": 20})
    code = generate_function(spec)
    ns = {
        "pd": pd, "np": np,
        "_finish": strategies._finish,
        "_shared_atr": strategies._shared_atr,
        "_sma": strategies._sma,
        "_rsi": strategies._rsi,
    }
    exec(code, ns)
    fn = ns[code.split("(")[0].replace("def ", "")]
    sig, atr = fn(ohlc_df)
    assert len(sig) == len(ohlc_df)
    assert set(np.unique(sig)).issubset({-1, 0, 1})


def test_append_to_strategies_materialises(tmp_path):
    from knowledge.gen_strategy import append_to_strategies

    sp = tmp_path / "strategies.py"
    shutil.copy(paths.SRC / "strategies.py", sp)
    spec = StrategySpec(name="Appended Breakout", archetype="donchian_breakout",
                        params={"n": 15})
    fn = append_to_strategies(spec, strategies_path=sp)
    text = sp.read_text()
    assert f"def {fn}(" in text
    start = text.index(f"def {fn}(")
    end = text.index("# Registry", start)
    segment = text[start:end]
    assert "shift(1)" in segment
    assert "shift(-" not in segment
    assert "def " in segment
