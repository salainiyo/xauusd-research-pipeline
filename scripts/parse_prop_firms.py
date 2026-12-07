"""Parse the per-firm rulebooks in ``prop-firms/`` into machine-readable JSON.

Each ``prop-firms/<firm>.md`` carries one ```json``` "backtest preset" block
whose schema is documented in ``prop-firms/README.md``. This script extracts
those presets verbatim (no interpretation, no invented numbers) into
``config/prop_firms/<firm>.json`` and records the source file's SHA-256 plus
its verification tags.

    python3 scripts/parse_prop_firms.py
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_ROOT / "src"))

import paths  # noqa: E402

SRC_DIR = paths.ROOT / "prop-firms"
OUT_DIR = paths.CONFIG / "prop_firms"
TAGS = ("RESOLVED", "ESTIMATE", "PARTIAL", "VERSIONED", "CONFLICTING",
        "NOT PUBLISHED", "UNVERIFIED", "VARIES")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(path: Path) -> dict:
    text = path.read_text()
    blocks = re.findall(r"```json\s*(.*?)```", text, re.S)
    if not blocks:
        raise SystemExit(f"no json preset block in {path}")
    preset = json.loads(blocks[0])
    tags = sorted({t for t in TAGS if re.search(rf"\b{t}\b", text)})
    preset["_source_file"] = str(path.relative_to(paths.ROOT))
    preset["_source_sha256"] = _sha(path)
    preset["_verification_tags_present"] = tags
    preset["_programs_key"] = ("ten_k_programs" if "ten_k_programs" in preset
                               else "programs")
    return preset


def main() -> int:
    if not SRC_DIR.is_dir():
        raise SystemExit(f"missing {SRC_DIR}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    index = {}
    for md in sorted(SRC_DIR.glob("*.md")):
        if md.name.lower() == "readme.md":
            continue
        preset = extract(md)
        firm = preset["firm"]
        out = OUT_DIR / f"{firm}.json"
        out.write_text(json.dumps(preset, indent=2))
        key = preset["_programs_key"]
        index[firm] = {
            "file": str(out.relative_to(paths.ROOT)),
            "source_file": preset["_source_file"],
            "source_sha256": preset["_source_sha256"],
            "as_of": preset.get("as_of"),
            "account_size": preset.get("account_size"),
            "programs": sorted(preset[key]),
            "verification_tags_present": preset["_verification_tags_present"],
        }
        print(f"{firm:26s} {len(preset[key]):2d} programs -> {out.name}")
    (OUT_DIR / "index.json").write_text(json.dumps(index, indent=2))
    print(f"wrote {OUT_DIR/'index.json'} ({len(index)} firms)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
