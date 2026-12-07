"""Prioritized, resumable batch ingestion of books/ (idempotent by SHA-256).

Books are ordered by strategy relevance (keyword score) then by size ascending,
so a usable corpus appears quickly. Exact duplicates (same SHA-256) and
same-size re-scans are skipped. Re-running continues where it left off.

    python3 scripts/ingest_books.py --max-files 12 [--max-chunks 1500]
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
from knowledge.ingest import SUPPORTED, ingest_file, load_manifest, sha256_file  # noqa: E402
from knowledge.store import ChromaStore, FastEmbedder  # noqa: E402

PRIORITY = [
    "price action", "candle", "technical", "chart", "trend", "breakout",
    "swing", "risk", "position", "support", "resistance", "pivot", "gap",
    "momentum", "brooks", "nison", "pring", "wilder", "elder", "weinstein",
    "schabacker", "dalhquist", "velez", "inside bar", "flag", "trendline",
    "market", "trading", "trading in the zone", "stock market legend",
]
SKIP = [
    "option", "volatility", "natural gas", "intelligent investor", "compounding",
    "subconscious", "capital returns", "greed", "tanla", "majesco", "betaglobal",
    "nifty daily", "stocks to riches", "optionbuying", "butterfly", ".mp4",
    ".xlsx", ".jpg", ".png",
]


def score(path: Path) -> int:
    name = path.name.lower()
    if any(s in name for s in SKIP):
        return -1
    return sum(2 if kw in name else 0 for kw in PRIORITY)


def collect(books_dir: Path) -> list[Path]:
    files = [p for p in books_dir.iterdir() if p.suffix.lower() in SUPPORTED]
    files = [p for p in files if score(p) >= 0]
    # exact duplicates by SHA-256
    seen_sha: dict[str, Path] = {}
    seen_size: set[int] = set()
    unique: list[Path] = []
    for p in files:
        sha = sha256_file(p)
        if sha in seen_sha:
            continue
        size = p.stat().st_size
        if size in seen_size:  # re-scan duplicate of an already-kept book
            continue
        seen_sha[sha] = p
        seen_size.add(size)
        unique.append(p)
    # breadth first: smallest books first so the corpus becomes usable quickly;
    # relevance breaks ties among same-size books.
    unique.sort(key=lambda p: (p.stat().st_size, -score(p)))
    return unique


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", default=str(paths.BOOKS))
    ap.add_argument("--max-files", type=int, default=100)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--max-chunks", type=int, default=1500,
                    help="cap chunks per book to bound very large PDFs")
    args = ap.parse_args(argv)

    books_dir = Path(args.books)
    files = collect(books_dir)
    manifest = load_manifest(books_dir)
    store = ChromaStore()
    emb = FastEmbedder(threads=4)

    print(f"eligible unique books: {len(files)} | store chunks: {store.count()}", flush=True)
    processed = 0
    t_all = time.time()
    for path in files[args.start:]:
        if processed >= args.max_files:
            break
        t = time.time()
        try:
            n = ingest_file(path, store, emb, manifest, verbose=False,
                            max_chunks=args.max_chunks)
        except Exception as exc:
            print(f"ERROR {path.name}: {exc}", flush=True)
            processed += 1
            continue
        processed += 1
        status = f"+{n} chunks" if n else "skipped (indexed)"
        print(f"[{processed}] {status:18s} {time.time()-t:6.1f}s  {path.name}",
              flush=True)
    print(f"done in {time.time()-t_all:.0f}s | store chunks: {store.count()}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
