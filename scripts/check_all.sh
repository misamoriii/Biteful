#!/usr/bin/env bash
set -euo pipefail

echo "[1/3] validate (non-strict)"
python3 scripts/validate_ingredients.py

echo "[2/3] taxonomy"
python3 scripts/enforce_taxonomy.py

echo "[3/3] dedupe"
python3 scripts/dedupe_ingredients.py

echo "Done. For MVP gate, run: python3 scripts/validate_ingredients.py --strict-mvp"

