#!/usr/bin/env python3
import json
import sys
from pathlib import Path
import unicodedata


def normalize(s: str) -> str:
    if s is None:
        return ""
    s = unicodedata.normalize("NFKC", s)
    s = s.strip().lower()
    # remove common punctuation/spaces
    for ch in [" ", "-", "_", "·", "・", "・", "、", ",", ".", "／", "/"]:
        s = s.replace(ch, "")
    return s


def tokens(rec):
    names = rec.get("names", {})
    toks = set()
    for field in [names.get("ja"), names.get("en"), names.get("kana"), rec.get("slug")]:
        if isinstance(field, str):
            toks.add(normalize(field))
    for a in names.get("aliases", []) or []:
        toks.add(normalize(a))
    return {t for t in toks if t}


def load(path: Path):
    with path.open("r", encoding="utf-8") as f:
        for i, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                yield i, json.loads(line)
            except Exception as e:
                yield i, {"__error__": str(e)}


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "data/ingredients.jsonl")
    records = list(load(path))
    index = {}
    dup_groups = []

    # Build inverted index of tokens -> line numbers
    for ln, rec in records:
        if "__error__" in rec:
            continue
        for t in tokens(rec):
            index.setdefault(t, []).append(ln)

    # Any token mapping to multiple lines indicates potential duplicate cluster
    seen_pairs = set()
    for t, lines in index.items():
        if len(lines) > 1:
            # report pairs
            lines = sorted(set(lines))
            for i in range(len(lines)):
                for j in range(i + 1, len(lines)):
                    pair = (lines[i], lines[j])
                    if pair not in seen_pairs:
                        dup_groups.append((t, pair))
                        seen_pairs.add(pair)

    if not dup_groups:
        print("No potential duplicates found.")
        return 0

    print("Potential duplicates (by normalized token overlap):")
    for t, (a, b) in dup_groups:
        print(f"  token='{t}' -> lines {a} & {b}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

