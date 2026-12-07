"""Compiler tests: brief -> lint-clean, importable, causal strategy module."""

from __future__ import annotations

import importlib.util
import sys

import numpy as np
import pytest

from conftest import make_ohlc
from knowledge.brief import StrategyBrief
from knowledge import compiler

BRIEF = dict(
    name="Compiler Smoke Breakout",
    title="Compiler smoke",
    entry_long={"op": "and", "args": [
        {"op": "gt", "a": {"src": "close"},
         "b": {"op": "ind", "name": "donchian_high", "n": 20}},
        {"op": "volume_confirm", "n": 20, "mult": 1.1},
    ]},
    entry_short={"op": "lt", "a": {"src": "close"},
                 "b": {"op": "ind", "name": "donchian_low", "n": 20}},
    citations=["Book A <a.pdf> ch.1 p.2"],
    rule_citations={"entry_long": [0], "entry_short": [0]},
    derived=False,
)


@pytest.fixture
def temp_compiler(tmp_path, monkeypatch):
    monkeypatch.setattr(compiler, "REGISTRY_JSON", tmp_path / "reg.json")
    monkeypatch.setattr(compiler, "MODULE", tmp_path / "gen_test_mod.py")
    return tmp_path


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_compile_is_importable_and_idempotent(temp_compiler):
    brief = StrategyBrief(**BRIEF)
    name = compiler.compile_brief(brief)
    assert name.startswith("strategy_gen_")
    mod = _load(temp_compiler / "gen_test_mod.py", "gen_test_mod_a")
    assert name in mod.GENERATED_REGISTRY
    # compiling the same brief again must not duplicate
    compiler.compile_brief(brief)
    reg = compiler.load_registry()
    assert list(reg["strategies"]).count(name) == 1


def test_generated_strategy_is_truncation_causal(temp_compiler):
    brief = StrategyBrief(**BRIEF)
    name = compiler.compile_brief(brief)
    mod = _load(temp_compiler / "gen_test_mod.py", "gen_test_mod_b")
    fn = mod.GENERATED_REGISTRY[name]
    df = make_ohlc(n=500, start="2026-02-01", freq="h", seed=3)
    df.index = __import__("pandas").DatetimeIndex(df["Date"])
    sig, atr = fn(df)
    sig2, atr2 = fn(df.iloc[:320].copy())
    assert np.array_equal(sig[:320], sig2)
    assert np.array_equal(np.nan_to_num(atr[:320]), np.nan_to_num(atr2))


def test_generated_source_has_no_negative_shift(temp_compiler):
    compiler.compile_brief(StrategyBrief(**BRIEF))
    src = (temp_compiler / "gen_test_mod.py").read_text()
    assert ".shift(-" not in src
    assert "eval(" not in src
    assert "exec(" not in src
