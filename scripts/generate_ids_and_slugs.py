#!/usr/bin/env python3
"""
ID/スラッグ自動付与（MVP）

- `id` が無いレコードに `ing_<uuid4>` を付与
- `slug` が無いレコードに英名からスラッグ生成（lower, hyphen）
  - `names.en` が無い/空 → `names.ja` から簡易スラッグ（非ASCIIを破棄、空なら short id）
  - 既存スラッグ重複時は `-2`, `-3` を付与
  - 出力は同じファイルを上書き
"""

import json
import re
import sys
import uuid
from pathlib import Path


DATA_PATH = Path(sys.argv[1] if len(sys.argv) > 1 else "data/ingredients.jsonl")


def slugify(s: str) -> str:
    if not s:
        return ""
    s = s.strip().lower()
    # replace separators with hyphen
    s = re.sub(r"[\s_/·・、,]+", "-", s)
    # keep alnum and hyphen only (ascii)
    s = re.sub(r"[^a-z0-9-]", "", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s


def ensure_id(rec):
    if rec.get("id"):
        return rec
    rec["id"] = f"ing_{uuid.uuid4().hex}"
    return rec


def ensure_slug(rec, existing_slugs):
    if rec.get("slug"):
        existing_slugs.add(rec["slug"])
        return rec
    names = rec.get("names", {})
    base = slugify(names.get("en") or "")
    if not base:
        base = slugify(names.get("ja") or "")
    if not base:
        base = f"ing-{rec.get('id','new')[:8]}"

    slug = base
    n = 2
    while slug in existing_slugs:
        slug = f"{base}-{n}"
        n += 1
    rec["slug"] = slug
    existing_slugs.add(slug)
    return rec


def main():
    lines = []
    if not DATA_PATH.exists():
        print(f"error: not found {DATA_PATH}", file=sys.stderr)
        return 2
    # load first to resolve slug collisions
    with DATA_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            lines.append(json.loads(line))

    existing_slugs = {rec.get("slug") for rec in lines if rec.get("slug")}
    existing_slugs.discard(None)

    new_lines = []
    for rec in lines:
        ensure_id(rec)
        ensure_slug(rec, existing_slugs)
        new_lines.append(rec)

    with DATA_PATH.open("w", encoding="utf-8") as f:
        for rec in new_lines:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"Updated {len(new_lines)} records with id/slug.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

