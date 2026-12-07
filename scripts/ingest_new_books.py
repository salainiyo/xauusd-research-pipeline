"""Ingest only the genuinely new books_2 files (idempotent by SHA-256).

books_2 is a superset of books/: 116 of its 152 files are exact SHA-256
duplicates of books/ and are skipped by the store's book_sha_present() guard.
This script resolves the new set explicitly, applies a per-book chunk cap so
the two ~100 MB PDFs cannot blow up the corpus, and ingests them.

    python3 scripts/ingest_new_books.py [--max-minutes 60]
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
from knowledge.ingest import SUPPORTED, ingest_file, sha256_file  # noqa: E402
from knowledge.store import ChromaStore, FastEmbedder  # noqa: E402

NEW_DIR = ROOT = paths.ROOT / "books_2"

# chunk caps: bound the giant scans, leave meaty books uncapped
CAPS = {
    "51 Trading Strategies by Zebra Learn": 1200,
    "A_Complete_Guide_To_The_Futures_Market": 1200,
    "Pivots,_Patterns,_and_Intraday_Swing_Trades": 900,
    "Mastering_the_Trade": 900,
    "The_Wyckoff_Methodology_in_Depth": 900,
    "Trading_&_Exchanges": 700,
    "Trading_the_Measured_Move": 700,
    "Price_Action_Trading_Secrets": 700,
    "The_Market_Maker's_Edge": 700,
    "Fundamental_analysis_and_position_trading": 400,
}

# informative-only: not a source of causal entry rules for H1/M15 XAUUSD
SKIP = [
    "Positional Option Trading",
    "The_Truth_About_Day_Trading",
]


def new_files() -> list[Path]:
    """Genuinely new, unique, supported files from books_2."""
    old = {
        sha256_file(p)
        for p in paths.BOOKS.iterdir()
        if p.is_file() and p.name != "MANIFEST.yaml"
    }
    out, seen = [], set()
    for p in sorted(NEW_DIR.iterdir()):
        if not p.is_file() or p.suffix.lower() not in SUPPORTED:
            continue
        if any(s.lower() in p.name.lower() for s in SKIP):
            continue
        h = sha256_file(p)
        if h in old or h in seen:
            continue
        seen.add(h)
        out.append(p)
    return out


def cap_for(name: str) -> int | None:
    for key, cap in CAPS.items():
        if key.lower() in name.lower():
            return cap
    return 800


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-minutes", type=float, default=90)
    ap.add_argument("--threads", type=int, default=4)
    args = ap.parse_args(argv)

    files = new_files()
    store = ChromaStore()
    emb = FastEmbedder(threads=args.threads)
    print(f"new unique books: {len(files)} | store chunks: {store.count()}",
          flush=True)

    t0 = time.time()
    budget = args.max_minutes * 60
    done = 0
    for path in files:
        if time.time() - t0 > budget:
            print("time budget reached; re-run to continue", flush=True)
            break
        t = time.time()
        try:
            n = ingest_file(path, store, emb, None, verbose=False,
                            max_chunks=cap_for(path.name))
        except Exception as exc:
            print(f"ERROR {path.name}: {exc}", flush=True)
            done += 1
            continue
        done += 1
        status = f"+{n} chunks" if n else "skip (indexed)"
        print(f"[{done}/{len(files)}] {status:14s} {time.time()-t:6.1f}s  "
              f"{path.name}", flush=True)
    print(f"done in {time.time()-t0:.0f}s | store chunks: {store.count()}",
          flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
