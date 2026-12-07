"""Strategy synthesis: safe code generation + lookahead lint.

The agent (with the knowledge layer) proposes a StrategySpec; this module
generates a causal, pre-shifted strategy function and AST-lints it against the
forbidden patterns of AGENTS.md sections 4 and 8. Generated code is written to
strategies.py explicitly (cache key invalidates), never exec()'d for caching.
"""

from __future__ import annotations

import ast
from pathlib import Path

import paths

FORBIDDEN_AGG = {"atr", "close", "high", "low", "open", "pnl", "returns", "volume"}
FORBIDDEN_CALLS = {"exec", "eval", "compile", "__import__"}


class LintError(ValueError):
    pass


def lint_source(code: str) -> list[str]:
    """Return a list of violation messages (empty means clean)."""
    tree = ast.parse(code)
    violations: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id in FORBIDDEN_CALLS:
                violations.append(f"forbidden call: {f.id}")
            if isinstance(f, ast.Attribute):
                if f.attr == "shift" and node.args:
                    a = node.args[0]
                    if isinstance(a, ast.UnaryOp) and isinstance(a.op, ast.USub):
                        violations.append("negative shift (forward indexing)")
                    if isinstance(a, ast.Constant) and isinstance(a.value, (int, float)) and a.value < 0:
                        violations.append("negative shift (forward indexing)")
                if f.attr == "mean" and isinstance(f.value, ast.Name) and f.value.id in FORBIDDEN_AGG:
                    violations.append(
                        f"whole-series aggregate: {f.value.id}.mean() "
                        "(use rolling/expanding look-back)"
                    )
    return violations


def require_clean(code: str) -> None:
    v = lint_source(code)
    if v:
        raise LintError("; ".join(v))


ARCHETYPES = {"donchian_breakout", "ma_cross", "rsi_meanrev"}


def generate_function(spec) -> str:
    """Emit a causal, pre-shifted strategy function for a StrategySpec.

    Uses strategies.py module helpers (_finish, _shared_atr, _sma, _rsi) so the
    generated function lives alongside the hand-written library.
    """
    name = getattr(spec, "name", "generated")
    arch = getattr(spec, "archetype", "")
    params = getattr(spec, "params", {}) or {}
    fn_name = "strategy_gen_" + "".join(ch if ch.isalnum() else "_" for ch in name).lower()

    if arch == "donchian_breakout":
        n = int(params.get("n", 20))
        body = f'''    hi_res = df["High"].rolling({n}, min_periods={n}).max().shift(1)
    lo_res = df["Low"].rolling({n}, min_periods={n}).min().shift(1)
    raw = pd.Series(0.0, index=df.index)
    raw[df["Close"] > hi_res] = 1.0
    raw[df["Close"] < lo_res] = -1.0
    return _finish(raw), _shared_atr(df)'''
    elif arch == "ma_cross":
        fast = int(params.get("fast", 10))
        slow = int(params.get("slow", 30))
        body = f'''    fast, slow = _sma(df["Close"], {fast}), _sma(df["Close"], {slow})
    raw = pd.Series(np.where(fast > slow, 1.0, np.where(fast < slow, -1.0, 0.0)), index=df.index)
    return _finish(raw), _shared_atr(df)'''
    elif arch == "rsi_meanrev":
        period = int(params.get("period", 2))
        lo = float(params.get("low", 10))
        hi = float(params.get("high", 90))
        body = f'''    r = _rsi(df["Close"], {period})
    raw = pd.Series(0.0, index=df.index)
    raw[r < {lo}] = 1.0
    raw[r > {hi}] = -1.0
    return _finish(raw), _shared_atr(df)'''
    else:
        raise ValueError(f"unknown archetype: {arch}")

    code = f'def {fn_name}(df: pd.DataFrame):\n    """Generated: {arch} params={params}"""\n{body}\n'
    require_clean(code)
    return code


def suggest(spec) -> dict:
    """Return generated code + lint result without touching strategies.py."""
    code = generate_function(spec)
    return {"function_name": code.split("(")[0].replace("def ", ""), "code": code,
            "lint": lint_source(code)}


def append_to_strategies(spec, strategies_path: Path | None = None) -> str:
    """Materialise a generated strategy into strategies.py (explicit, on disk).

    Returns the new function name. The caller must then re-run the sweep so the
    signal-cache key (which hashes strategies.py) invalidates.
    """
    sp = strategies_path or (paths.SRC / "strategies.py")
    code = generate_function(spec)
    fn = code.split("(")[0].replace("def ", "")
    src = sp.read_text()
    if f"def {fn}(" in src:
        raise ValueError(f"{fn} already exists in {sp}")
    marker = "\n\n# ---------------------------------------------------------------------------\n# Registry"
    if marker not in src:
        raise RuntimeError("strategies.py registry marker not found")
    src = src.replace(marker, "\n\n" + code + marker, 1)
    sp.write_text(src)
    return fn
