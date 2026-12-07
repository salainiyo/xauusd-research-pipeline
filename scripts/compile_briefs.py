"""Compile all StrategyBriefs into the generated strategy module.

Deterministic, idempotent pipeline step:

  1. load every brief in research/briefs/
  2. de-duplicate by rule_text (first file wins; files are name-sorted)
  3. compile each representative into src/generated_strategies.py
  4. prune generated_registry.json to exactly the current representatives
     (removes stale entries left by earlier/edited briefs)
  5. write research/evidence/compiled_strategies.json for documentation

    python3 scripts/compile_briefs.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "src"))

import paths  # noqa: E402
from knowledge.brief import load_briefs  # noqa: E402
from knowledge import compiler  # noqa: E402


def main() -> int:
    briefs = load_briefs(paths.BRIEFS)
    seen: dict[str, object] = {}
    for b in briefs:
        seen.setdefault(b.rule_text(), b)
    print(f"briefs: {len(briefs)} | unique rules: {len(seen)}", flush=True)

    entries = []
    expected = set()
    failed = 0
    for b in seen.values():
        try:
            name = compiler.compile_brief(b)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print(f"SKIP {b.name}: {exc}", flush=True)
            continue
        expected.add(name)
        entries.append({
            "strategy": name,
            "name": b.name,
            "title": b.title or b.name,
            "book": b.source_book,
            "direction": b.direction,
            "premise": b.premise,
            "pages": b.citations[0] if b.citations else "",
            "notes": b.notes,
        })

    # prune stale registry entries (briefs removed or edited since last compile)
    reg = compiler.load_registry()
    stale = sorted(set(reg["strategies"]) - expected)
    for k in stale:
        del reg["strategies"][k]
    tmp = compiler.REGISTRY_JSON.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(reg, indent=2, default=str))
    tmp.replace(compiler.REGISTRY_JSON)
    compiler.regenerate()
    compiler.refresh_registry()

    out = paths.EVIDENCE / "compiled_strategies.json"
    out.write_text(json.dumps(entries, indent=2))
    print(f"compiled: {len(entries)} | failed: {failed} | pruned: {len(stale)}")
    print(f"registry size: {len(compiler.compiled_names())}")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
