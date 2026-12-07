"""StrategyBrief + synthesis provenance tests."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from knowledge.brief import StrategyBrief
from knowledge.synth import auto_brief, brief_from_interpretation

TREE_LONG = {"op": "gt", "a": {"src": "close"},
             "b": {"op": "ind", "name": "donchian_high", "n": 20}}
TREE_SHORT = {"op": "lt", "a": {"src": "close"},
              "b": {"op": "ind", "name": "donchian_low", "n": 20}}
CITES = ["Pring <pring.pdf> ch.PART II p.51"]


def _brief(**kw):
    base = dict(name="b", entry_long=TREE_LONG, entry_short=TREE_SHORT,
                citations=CITES, rule_citations={"entry_long": [0],
                                                 "entry_short": [0]})
    base.update(kw)
    return StrategyBrief(**base)


def test_requires_citations():
    with pytest.raises(ValidationError):
        _brief(citations=[])


def test_requires_rule_citations():
    with pytest.raises((ValidationError, ValueError)):
        _brief(rule_citations={})


def test_rejects_out_of_range_citation_index():
    with pytest.raises(ValidationError):
        _brief(rule_citations={"entry_long": [5], "entry_short": [0]})


def test_fingerprint_tracks_rules():
    a = _brief()
    b = _brief(entry_long={"op": "lt", "a": {"src": "close"}, "b": {"const": 1}})
    assert a.fingerprint() != b.fingerprint()
    assert _brief().fingerprint() == a.fingerprint()


def _pack():
    return {
        "book": "pring.pdf",
        "title": "Pring on Price Patterns",
        "topics": {
            "breakout": [
                {"text": "Volume expands on a valid breakout.",
                 "chapter": "PART II", "page": 51,
                 "citation": "Pring on Price Patterns <pring.pdf> ch.PART II p.51",
                 "score": 0.8},
            ]
        },
    }


def test_auto_brief_cites_pack():
    b = auto_brief(_pack(), "breakout")
    assert b is not None
    assert b.citations == ["Pring on Price Patterns <pring.pdf> ch.PART II p.51"]
    assert b.derived is True
    assert b.source_book == "pring.pdf"


def test_interpretation_rejects_fabricated_citation():
    interp = dict(name="x", entry_long=TREE_LONG, entry_short=TREE_SHORT,
                  citations=["Invented <nope.pdf> ch.1 p.1"])
    with pytest.raises(ValueError):
        brief_from_interpretation(_pack(), interp)


def test_interpretation_accepts_real_citation():
    interp = dict(name="x", entry_long=TREE_LONG, entry_short=TREE_SHORT,
                  citations=["Pring on Price Patterns <pring.pdf> ch.PART II p.51"])
    b = brief_from_interpretation(_pack(), interp)
    assert b.source_book == "pring.pdf"
