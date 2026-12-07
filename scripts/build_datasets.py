"""Build the research datasets from Dukascopy (AGENTS.md section 2).

    npx dukascopy-node -i xauusd -from 2016-01-01 -to 2026-11-01 -t h1  -f csv -v
    npx dukascopy-node -i xauusd -from 2016-01-01 -to 2026-11-01 -t m15 -f csv -v

This is a large network download (~1.2GB combined, one-time). Run explicitly:

    python3 scripts/build_datasets.py [--force]

The resulting files are data/XAU_H1.csv (64,074 bars) and data/XAU_M15.csv
(256,004 bars), columns Date,Open,High,Low,Close,Volume, UTC.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "src"))
import paths  # noqa: E402

FROM = "2016-01-01"
TO = "2026-11-01"


def build(timeframe: str, out_path: Path, force: bool = False) -> None:
    if out_path.exists() and not force:
        print(f"exists, skipping: {out_path} (use --force to rebuild)")
        return
    if shutil.which("npx") is None:
        raise SystemExit("npx not found — install Node.js to use dukascopy-node")
    paths.DATA.mkdir(parents=True, exist_ok=True)
    tmpdir = paths.DATA / f"_tmp_{timeframe}"
    cmd = [
        "npx", "dukascopy-node", "-i", "xauusd",
        "-from", FROM, "-to", TO, "-t", timeframe, "-f", "csv", "-v",
        "-dir", str(tmpdir),
    ]
    print("running:", " ".join(cmd))
    subprocess.run(cmd, check=True)
    produced = sorted(tmpdir.glob("*.csv"))
    if not produced:
        raise SystemExit(f"dukascopy-node produced no csv in {tmpdir}")
    shutil.move(str(produced[0]), out_path)
    shutil.rmtree(tmpdir, ignore_errors=True)
    print(f"wrote {out_path}")


def main(argv: list[str]) -> int:
    force = "--force" in argv
    build("h1", paths.H1_CSV, force)
    build("m15", paths.M15_CSV, force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
