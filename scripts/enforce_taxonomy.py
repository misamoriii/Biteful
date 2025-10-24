#!/usr/bin/env python3
"""
taxonomy.vocab に基づき、`taxonomy.primary` が定義済みパスかを検査。

WARN: 未定義のルート/パス
"""

import json
import sys
from pathlib import Path


DATA_PATH = Path(sys.argv[1] if len(sys.argv) > 1 else "data/ingredients.jsonl")
VOCAB_PATH = Path(sys.argv[2] if len(sys.argv) > 2 else "data/taxonomy.vocab.json")


def main():
    if not VOCAB_PATH.exists():
        print(f"error: vocab not found: {VOCAB_PATH}", file=sys.stderr)
        return 2
    vocab = json.loads(VOCAB_PATH.read_text(encoding="utf-8"))
    roots = set(vocab.get("roots", []))
    paths = {tuple(p) for p in vocab.get("paths", [])}

    if not DATA_PATH.exists():
        print(f"error: data not found: {DATA_PATH}", file=sys.stderr)
        return 2

    total = 0
    warns = 0
    with DATA_PATH.open("r", encoding="utf-8") as f:
        for ln, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            total += 1
            rec = json.loads(line)
            prim = ((rec.get("taxonomy") or {}).get("primary")) or []
            if not prim:
                print(f"L{ln}: WARN: taxonomy.primary missing")
                warns += 1
                continue
            if prim[0] not in roots:
                print(f"L{ln}: WARN: unknown root '{prim[0]}' in taxonomy.primary")
                warns += 1
                continue
            if tuple(prim) not in paths:
                print(f"L{ln}: WARN: primary path not in vocab: {prim}")
                warns += 1

    print(f"Checked {total} records: {warns} taxonomy warnings")
    return 0


if __name__ == "__main__":
    sys.exit(main())

