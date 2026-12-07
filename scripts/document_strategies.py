"""Generate docs/STRATEGIES.md from the compiled strategy registry.

Documents every strategy in the current candidate universe: its stable compiled
name, human title, direction, premise, source book and page citation, plus a
per-book contribution summary. Inputs are the compile snapshot written by the
build/compile step:

    research/evidence/compiled_strategies.json   (one entry per unique rule)
    research/evidence/books2_briefs_manifest.json (new-books2 briefs)

    python3 scripts/document_strategies.py
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "src"))

import paths  # noqa: E402


def _load(path: Path, default):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return default


def main() -> int:
    entries = _load(paths.EVIDENCE / "compiled_strategies.json", [])
    new_manifest = _load(paths.EVIDENCE / "books2_briefs_manifest.json", [])
    if not entries:
        raise SystemExit("no compiled_strategies.json; run the compile step first")

    new_books = {m["source_book"] for m in new_manifest}

    by_book: dict[str, list[dict]] = defaultdict(list)
    for e in entries:
        by_book[e["book"]].append(e)
    for book in by_book:
        by_book[book].sort(key=lambda e: (e["title"].lower(), e["strategy"]))

    lines: list[str] = []
    w = lines.append
    w("# Strategy registry")
    w("")
    w("Every entry below is a compiled, causally-validated strategy generated "
      "from a book-derived `StrategyBrief`. Names are stable: "
      "`strategy_gen_<brief-slug>_<fingerprint8>`, where the fingerprint hashes "
      "the entry + exit + direction tree.")
    w("")
    w("**Causality.** Rules are evaluated on information at or before bar close; "
      "the engine shifts signals one bar and fills at the next open. Every "
      "strategy passes the truncation audit in "
      "`tests/test_strategy_causality.py` (identical signals on a truncated "
      "prefix). See `AGENTS.md` §1, §4.")
    w("")
    w("**Exit handling.** The entry rule is the book's edge; stop-loss mode, "
      "stop distance, trailing, breakeven and reward:risk are swept around it "
      "during the walk-forward (AGENTS.md §7), not fixed here.")
    w("")
    w(f"- Unique rule trees: **{len(entries)}**")
    w(f"- Source books: **{len(by_book)}**")
    w(f"- Books from the new `books_2` set contributing strategies: "
      f"**{len(new_books & set(by_book))}**")
    w("")
    w("## Per-book contribution")
    w("")
    w("| Strategies | Book | New (books_2) |")
    w("|---:|---|:---:|")
    for book in sorted(by_book, key=lambda b: (-len(by_book[b]), b.lower())):
        w(f"| {len(by_book[book])} | `{book}` | "
          f"{'yes' if book in new_books else ''} |")
    w("")
    w("## Strategies by book")
    w("")
    for book in sorted(by_book, key=lambda b: (-len(by_book[b]), b.lower())):
        tag = " (new, books_2)" if book in new_books else ""
        w(f"### `{book}`{tag}")
        w("")
        for e in by_book[book]:
            w(f"- **`{e['strategy']}`** — {e['title']}")
            w(f"  - Direction: `{e['direction']}`")
            w(f"  - Premise: {e['premise']}")
            w(f"  - Citation: {e['pages']}")
            if e.get("notes"):
                w(f"  - Notes: {e['notes']}")
        w("")

    out = paths.DOCS / "STRATEGIES.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(f"wrote {out} ({len(entries)} strategies, {len(by_book)} books)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
