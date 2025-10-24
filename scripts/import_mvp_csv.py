#!/usr/bin/env python3
"""
CSVからMVP必須項目（栄養4点/goals/benefits）を一括反映。

入力CSVカラム例（UTF-8, ヘッダ必須）:
- key: `slug` または `ja_name` のどちらか必須（行単位）。
- 栄養: `energy_kcal`, `protein_g`, `fat_g`, `carb_g`
- 目的: `goals`（カンマ区切り: 例 "ANTIOXIDANT,GUT_HEALTH"）
- ベネフィット（最大3件までのナンバリング）:
  - `benefit1_goalCode`, `benefit1_labelJa`, `benefit1_grade`, `benefit1_claim`(任意)
  - `benefit2_*`, `benefit3_*` も同様

オプション:
--source-id=<id> --source-citation=<citation>
  上記が指定された場合、存在しなければ sources[] に追加する。

使い方:
  python3 scripts/import_mvp_csv.py data/updates/sample.csv [--source-id=...] [--source-citation=...]
"""

import csv
import json
import sys
from pathlib import Path
from typing import Dict, Any, List


DATA_PATH = Path("data/ingredients.jsonl")


def parse_args(argv: List[str]):
    if not argv:
        print("usage: import_mvp_csv.py <csv> [--source-id=ID] [--source-citation=CITATION]", file=sys.stderr)
        sys.exit(2)
    csv_path = Path(argv[0])
    src_id = None
    src_cit = None
    for a in argv[1:]:
        if a.startswith("--source-id="):
            src_id = a.split("=", 1)[1]
        elif a.startswith("--source-citation="):
            src_cit = a.split("=", 1)[1]
    return csv_path, src_id, src_cit


def load_records(path: Path) -> List[Dict[str, Any]]:
    recs = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            recs.append(json.loads(line))
    return recs


def index_by_slug_and_ja(recs: List[Dict[str, Any]]):
    by_slug = {}
    by_ja = {}
    for i, r in enumerate(recs):
        if r.get("slug"):
            by_slug[r["slug"]] = i
        ja = ((r.get("names") or {}).get("ja"))
        if isinstance(ja, str) and ja:
            by_ja[ja] = i
    return by_slug, by_ja


def ensure_sources(rec: Dict[str, Any], src_id: str, src_cit: str):
    if not src_id or not src_cit:
        return
    sources = rec.get("sources") or []
    if not any(s.get("id") == src_id for s in sources if isinstance(s, dict)):
        sources.append({"id": src_id, "citation": src_cit})
        rec["sources"] = sources


def apply_row(rec: Dict[str, Any], row: Dict[str, str]):
    # Nutrition
    nutrition = rec.get("nutrition") or {"basis": "per_100g"}
    macros = nutrition.get("macros") or {}
    changed = False

    def set_float(field: str, dest: Dict[str, Any]):
        val = row.get(field)
        if val is None or val == "":
            return False
        try:
            num = float(val)
        except ValueError:
            print(f"WARN: invalid number for {field}: '{val}' (skipped)")
            return False
        dest[field] = num
        return True

    changed |= set_float("energy_kcal", nutrition)
    # map macros keys into macros
    for k in ("protein_g", "fat_g", "carb_g"):
        if set_float(k, macros):
            changed = True
    if macros:
        nutrition["macros"] = macros
    if changed:
        nutrition["basis"] = "per_100g"
        rec["nutrition"] = nutrition

    # Goals
    goals = row.get("goals")
    if goals:
        parsed = [g.strip() for g in goals.replace("|", ",").split(",") if g.strip()]
        merged = set(rec.get("goals") or [])
        merged.update(parsed)
        rec["goals"] = sorted(merged)

    # Benefits (up to 3)
    benefits = rec.get("benefits") or []
    for i in range(1, 4):
        gk = row.get(f"benefit{i}_goalCode")
        lj = row.get(f"benefit{i}_labelJa")
        gr = row.get(f"benefit{i}_grade")
        cl = row.get(f"benefit{i}_claim")
        if not (gk and lj and gr):
            continue
        b = {
            "goalCode": gk,
            "labelJa": lj,
            "claim": cl or None,
            "evidence": {"grade": gr},
        }
        benefits.append(b)
    if benefits:
        rec["benefits"] = benefits


def main():
    csv_path, src_id, src_cit = parse_args(sys.argv[1:])
    if not DATA_PATH.exists():
        print(f"error: not found {DATA_PATH}", file=sys.stderr)
        return 2
    if not csv_path.exists():
        print(f"error: not found {csv_path}", file=sys.stderr)
        return 2

    recs = load_records(DATA_PATH)
    by_slug, by_ja = index_by_slug_and_ja(recs)

    updated = 0
    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key_slug = row.get("slug", "").strip()
            key_ja = row.get("ja_name", "").strip()
            idx = None
            if key_slug and key_slug in by_slug:
                idx = by_slug[key_slug]
            elif key_ja and key_ja in by_ja:
                idx = by_ja[key_ja]
            else:
                print(f"WARN: record not found for row (slug='{key_slug}', ja='{key_ja}')")
                continue

            rec = recs[idx]
            apply_row(rec, row)
            ensure_sources(rec, src_id, src_cit)
            updated += 1

    with DATA_PATH.open("w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"Updated {updated} records from {csv_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

