"""Prioritised, resumable ingestion of the remaining strategy-critical books.

Runs for a soft time budget (``--max-minutes``) then exits cleanly; re-run to
continue. Idempotent by SHA-256, so already-indexed books are skipped.

    python3 scripts/ingest_priority.py --max-minutes 20
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "src"))

import paths  # noqa: E402
from knowledge.ingest import ingest_file, load_manifest, sha256_file  # noqa: E402
from knowledge.store import ChromaStore, FastEmbedder  # noqa: E402

# (filename substring, chunk cap). Duplicates/Elliott-heavy/encrypted skipped.
PRIORITY = [
    ("Trading_Price_Action_Trends_Technical", 700),
    ("Al Brooks - Trading Price Action Ranges", 900),
    ("Al Brooks - Trading Price Action Reversals", 900),
    ("[Al_Brooks]_Reading_Price_Charts_Bar_by_Bar", 800),
    ("Technical_Analysis_of_Gaps", 900),
    ("Stan_Weinstein", 900),
    ("alexander-elder-trading-for-a-living", 900),
    ("The New Trading for a Living", 900),
    ("John_Burford_Tramline", 900),
    ("PAVLeader Handbook on Price Action", 900),
    ("Oliver_L_Velez", 900),
    ("How_to_See_a_Breakout", 700),
    ("trading in the zone", None),
    ("How_to_make_money_in_intraday_trading", 800),
    ("Visual Guide to Elliott Wave Trading", 600),
    ("Superyeti - ICT PA Model 3 Notes", 500),
    ("How to Trade Flag Patterns", None),
]


def resolve(books_dir: Path) -> list[tuple[Path, int | None]]:
    out = []
    used: set[str] = set()
    for pattern, cap in PRIORITY:
        for p in books_dir.iterdir():
            if p.name in used or p.suffix.lower() not in {".pdf", ".epub", ".txt", ".md"}:
                continue
            if pattern.lower() in p.name.lower():
                out.append((p, cap))
                used.add(p.name)
                break
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", default=str(paths.BOOKS))
    ap.add_argument("--max-minutes", type=float, default=20.0)
    args = ap.parse_args(argv)

    books_dir = Path(args.books)
    manifest = load_manifest(books_dir)
    store = ChromaStore()
    emb = FastEmbedder(threads=4)
    budget = args.max_minutes * 60.0
    t0 = time.time()
    print(f"store chunks: {store.count()}", flush=True)
    pending = resolve(books_dir)
    done = 0
    for path, cap in pending:
        if time.time() - t0 >= budget:
            break
        t = time.time()
        try:
            n = ingest_file(path, store, emb, manifest, verbose=False,
                            batch=64, max_chunks=cap)
        except Exception as exc:
            print(f"ERROR {path.name}: {exc}", flush=True)
            done += 1
            continue
        done += 1
        what = f"+{n} chunks" if n else "skipped"
        print(f"[{done}/{len(pending)}] {what:12s} {time.time()-t:6.1f}s  "
              f"store={store.count()}  {path.name}", flush=True)
    remaining = [p.name for p, _ in pending
                 if not store.book_sha_present(sha256_file(p))]
    print(f"elapsed {time.time()-t0:.0f}s | store chunks: {store.count()} | "
          f"still pending: {len(remaining)}", flush=True)
    for name in remaining:
        print("  pending:", name, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
