#!/usr/bin/env python3
import json
import math
from pathlib import Path
import sys


def load_jsonl(path: Path):
    with path.open("r", encoding="utf-8") as f:
        for i, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                yield i, json.loads(line)
            except json.JSONDecodeError as e:
                yield i, {"__error__": f"JSONDecodeError: {e}"}


def atwater_kcal(p, f, c):
    if any(v is None for v in (p, f, c)):
        return None
    return 4 * p + 9 * f + 4 * c


def validate_record(rec: dict, strict_mvp: bool = False):
    errors = []
    warnings = []

    # Required presence
    for key in ("names", "taxonomy", "nutrition", "sources"):
        if key not in rec:
            errors.append(f"missing key: {key}")

    # names.ja
    names = rec.get("names", {})
    if not isinstance(names.get("ja"), str) or not names.get("ja"):
        errors.append("names.ja must be non-empty string")

    # taxonomy.primary
    taxonomy = rec.get("taxonomy", {})
    primary = taxonomy.get("primary")
    if not isinstance(primary, list) or not primary:
        errors.append("taxonomy.primary must be non-empty array")

    # nutrition.basis
    nutrition = rec.get("nutrition", {})
    basis = nutrition.get("basis")
    if basis not in ("per_100g", "per_portion"):
        errors.append("nutrition.basis must be 'per_100g' or 'per_portion'")

    # sources[0].id
    sources = rec.get("sources", [])
    if not isinstance(sources, list) or not sources:
        errors.append("sources must be non-empty array")
    else:
        first = sources[0]
        if not isinstance(first, dict) or not first.get("id"):
            errors.append("sources[0].id must be present")

    # Macro/energy consistency checks (soft unless strict)
    macros = (nutrition.get("macros") or {})
    p = macros.get("protein_g")
    f = macros.get("fat_g")
    c = macros.get("carb_g")
    fiber = macros.get("fiber_g") or 0
    if strict_mvp:
        # Require energy and 3 macros in MVP
        if not isinstance(nutrition.get("energy_kcal"), (int, float)):
            errors.append("nutrition.energy_kcal is required (number)")
        for key, val in ("protein_g", p), ("fat_g", f), ("carb_g", c):
            if not isinstance(val, (int, float)):
                errors.append(f"nutrition.macros.{key} is required (number)")
    # Sum macros within plausible bounds if present
    if all(v is not None for v in (p, f, c)):
        total = p + f + c + (fiber or 0)
        if total < 0 or total > 100.0:
            warnings.append(f"macros sum out of bounds: {total:.2f} g/100g")

        kcal = nutrition.get("energy_kcal")
        est = atwater_kcal(p, f, c)
        if isinstance(kcal, (int, float)) and isinstance(est, (int, float)):
            if est > 0:
                diff = abs(kcal - est) / est
                if diff > 0.15:
                    warnings.append(
                        f"energy_kcal deviates from Atwater by {diff*100:.1f}% (calc={est:.1f}, given={kcal:.1f})"
                    )

    # Benefits/Goals validation (optional but recommended)
    allowed_grades = {"A", "B", "C"}
    tax_path = Path("docs/schemas/benefit.taxonomy.json")
    goal_codes = set()
    if tax_path.exists():
        try:
            tax = json.loads(tax_path.read_text(encoding="utf-8"))
            for c in tax.get("codes", []):
                code = c.get("code")
                if code:
                    goal_codes.add(code)
        except Exception:
            warnings.append("benefit taxonomy could not be loaded; skipping goal code check")

    # goals quick tags
    goals = rec.get("goals") or []
    if goals and goal_codes:
        for g in goals:
            if g not in goal_codes:
                warnings.append(f"unknown goal code in goals: {g}")

    # benefits detail
    benefits = rec.get("benefits") or []
    if strict_mvp and not benefits:
        errors.append("benefits must be non-empty array (MVP)")
    for i, b in enumerate(benefits):
        if not isinstance(b, dict):
            errors.append(f"benefits[{i}] must be object")
            continue
        code = b.get("goalCode")
        label = b.get("labelJa")
        evidence = (b.get("evidence") or {})
        grade = evidence.get("grade")
        if not code:
            errors.append(f"benefits[{i}].goalCode is required")
        elif goal_codes and code not in goal_codes:
            warnings.append(f"benefits[{i}].goalCode '{code}' not in taxonomy")
        if not label:
            errors.append(f"benefits[{i}].labelJa is required")
        if grade not in allowed_grades:
            errors.append(f"benefits[{i}].evidence.grade must be one of {sorted(allowed_grades)}")

    # goals required in MVP
    if strict_mvp:
        if not isinstance(goals, list) or not goals:
            errors.append("goals must be non-empty array (MVP)")

    return errors, warnings


def main():
    args = [a for a in sys.argv[1:] if a != "--strict-mvp"]
    strict = "--strict-mvp" in sys.argv[1:]
    path = Path(args[0] if len(args) > 0 else "data/ingredients.jsonl")
    if not path.exists():
        print(f"error: file not found: {path}", file=sys.stderr)
        sys.exit(2)

    total = 0
    error_count = 0
    warn_count = 0
    for ln, rec in load_jsonl(path):
        total += 1
        if isinstance(rec, dict) and "__error__" in rec:
            print(f"L{ln}: ERROR: {rec['__error__']}")
            error_count += 1
            continue

        errors, warnings = validate_record(rec, strict_mvp=strict)
        for e in errors:
            print(f"L{ln}: ERROR: {e}")
        for w in warnings:
            print(f"L{ln}: WARN: {w}")
        error_count += len(errors)
        warn_count += len(warnings)

    print(f"Checked {total} records: {error_count} errors, {warn_count} warnings")
    sys.exit(1 if error_count else 0)


if __name__ == "__main__":
    main()
