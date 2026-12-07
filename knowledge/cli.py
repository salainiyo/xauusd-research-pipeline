"""CLI for the knowledge layer.

    python3 -m knowledge.cli ingest [--books DIR]
    python3 -m knowledge.cli search "query" [--k 8] [--topic breakout]
    python3 -m knowledge.cli stats
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "src"))

import paths  # noqa: E402
from .search import search_books  # noqa: E402
from .store import ChromaStore, FastEmbedder  # noqa: E402


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="knowledge")
    sub = p.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("ingest")
    pi.add_argument("--books", default=str(paths.BOOKS))

    ps = sub.add_parser("search")
    ps.add_argument("query")
    ps.add_argument("--k", type=int, default=8)
    ps.add_argument("--topic", default=None)
    ps.add_argument("--book", default=None)

    sub.add_parser("stats")

    pm = sub.add_parser("mine")
    pm.add_argument("--per-topic", type=int, default=5)

    pa = sub.add_parser("autobriefs")
    pa.add_argument("--per-topic", type=int, default=1)
    pa.add_argument("--topics", nargs="+", default=None)
    pa.add_argument("--max-briefs", type=int, default=None)

    args = p.parse_args(argv)
    if args.cmd == "ingest":
        from .ingest import ingest_library

        stats = ingest_library(books_dir=paths.Path(args.books))
        print(json.dumps(stats, indent=2))
    elif args.cmd == "search":
        store, emb = ChromaStore(), FastEmbedder()
        for c in search_books(store, emb, args.query, args.k, args.book, args.topic):
            print(f"\n[{c.title} | {c.book} | ch.{c.chapter} | p.{c.page} | {c.score:.3f}]")
            print(c.text[:600].replace("\n", " "))
    elif args.cmd == "stats":
        store = ChromaStore()
        print(json.dumps({"chunks": store.count()}, indent=2))
    elif args.cmd == "mine":
        from .miner import coverage, mine

        store, emb = ChromaStore(), FastEmbedder()
        print(json.dumps(coverage(store), indent=2)[:2000])
        print(json.dumps(mine(store, emb, per_topic=args.per_topic), indent=2),
              flush=True)
    elif args.cmd == "autobriefs":
        from .miner import load_packs
        from .synth import auto_briefs, save_briefs

        briefs = auto_briefs(load_packs(), args.topics, args.per_topic,
                             max_briefs=args.max_briefs)
        written = save_briefs(briefs)
        print(json.dumps({"briefs": len(briefs), "written": len(written),
                          "dir": str(paths.BRIEFS)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
