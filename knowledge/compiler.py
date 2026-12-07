"""Compile StrategyBriefs into causal, lint-clean strategies.

The source of truth is ``knowledge/generated_registry.json``; the module
``src/generated_strategies.py`` is regenerated from it on every change (never
hand-edited). Generated functions call ``strategy_dsl.build`` which pre-shifts
the signal, so the engine's no-lookahead contract holds by construction.
"""

from __future__ import annotations

import json
import pprint
import re
from pathlib import Path

import paths
from .gen_strategy import require_clean

REGISTRY_JSON = paths.ROOT / "knowledge" / "generated_registry.json"
MODULE = paths.SRC / "generated_strategies.py"


class CompileError(ValueError):
    pass


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return (s or "strategy")[:48]


def _empty() -> dict:
    return {"strategies": {}}


def load_registry() -> dict:
    if not REGISTRY_JSON.exists():
        return _empty()
    data = json.loads(REGISTRY_JSON.read_text())
    data.setdefault("strategies", {})
    return data


def _function_source(name: str, entry: dict) -> str:
    brief = entry["brief"]
    title = brief.get("title") or brief.get("name", "")
    cites = entry.get("citations", [])
    cite_line = "; ".join(c[:110] for c in cites[:3])
    long_tree = pprint.pformat(brief["entry_long"], width=96, sort_dicts=True)
    short_tree = pprint.pformat(brief["entry_short"], width=96, sort_dicts=True)
    return (
        f"def {name}(df):\n"
        f'    """Generated from {title!r}. derived={entry.get("derived", True)}.\n'
        f'    Citations: {cite_line}"""\n'
        f"    return _dsl.build(\n"
        f"        df,\n"
        f"        {long_tree},\n"
        f"        {short_tree},\n"
        f"    )\n"
    )


def regenerate() -> Path:
    reg = load_registry()
    blocks = []
    names = []
    for name in sorted(reg["strategies"]):
        entry = reg["strategies"][name]
        code = _function_source(name, entry)
        require_clean(code)
        blocks.append(code)
        names.append(name)
    header = (
        '"""Auto-generated strategy module (see knowledge/compiler.py).\n\n'
        "Do not edit by hand: regenerate from knowledge/generated_registry.json.\n"
        '"""\n\n'
        "from __future__ import annotations\n\n"
        "import pandas as pd  # noqa: F401\n\n"
        "import strategy_dsl as _dsl  # noqa: F401\n\n"
    )
    tail = "\n\nGENERATED_REGISTRY = {\n" + "".join(
        f'    "{n}": {n},\n' for n in names
    ) + "}\n"
    MODULE.write_text(header + "\n\n".join(blocks) + tail)
    return MODULE


def compile_brief(brief) -> str:
    """Validate + register a StrategyBrief, regenerate the module, return name."""
    data = brief.model_dump()
    fp = brief.fingerprint()
    base = f"strategy_gen_{slug(brief.name)}_{fp[:8]}"
    reg = load_registry()
    reg["strategies"][base] = {
        "brief": data,
        "fingerprint": fp,
        "title": brief.title or brief.name,
        "citations": list(brief.citations),
        "derived": bool(brief.derived),
        "source_book": brief.source_book,
    }
    REGISTRY_JSON.parent.mkdir(parents=True, exist_ok=True)
    tmp = REGISTRY_JSON.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(reg, indent=2, default=str))
    tmp.replace(REGISTRY_JSON)
    regenerate()
    return base


def refresh_registry() -> dict:
    """Reload the generated module and merge it into strategies.REGISTRY.

    Safe to call after compile_brief in a long-running process (campaign
    runner); returns the generated registry mapping.
    """
    import importlib
    import sys

    if str(paths.SRC) not in sys.path:
        sys.path.insert(0, str(paths.SRC))
    import generated_strategies

    generated_strategies = importlib.reload(generated_strategies)
    try:
        import strategies

        strategies.REGISTRY.update(generated_strategies.GENERATED_REGISTRY)
    except Exception:
        pass
    return dict(generated_strategies.GENERATED_REGISTRY)


def compiled_names() -> list[str]:
    return sorted(load_registry()["strategies"])
