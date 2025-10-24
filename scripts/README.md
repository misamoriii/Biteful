# スクリプトの使い方

このディレクトリは、食材データ（`data/ingredients.jsonl`）の検証と重複チェック用ツールを提供します。

## 前提
- Python 3.8+ が利用可能であること
- データは JSON Lines 形式（1行=1レコード）

## 検証: スキーマ最低限チェックと整合性

```
python3 scripts/validate_ingredients.py [data/ingredients.jsonl] [--strict-mvp]
```

- 必須キー: `names.ja`, `taxonomy.primary`, `nutrition.basis`, `sources[0].id`
- 整合性: マクロ合計の範囲、Atwater法によるエネルギーの乖離（±15%超は警告）
- `--strict-mvp`: 下記をエラーとして必須化
  - `nutrition.energy_kcal` と `macros.{protein_g,fat_g,carb_g}`（数値）
  - `goals` 非空
  - `benefits` 非空（各 `evidence.grade` は A/B/C）
- 終了コード: エラーがあると `1` を返します

## 重複チェック: 名称/別名/スラッグの正規化重なり

```
python3 scripts/dedupe_ingredients.py [data/ingredients.jsonl]
```

- 全角/半角/記号を正規化後、同一トークンを共有する行を候補として表示
- 参考指標であり、自動結合は行いません

## データ
- 例の初期データ: `data/ingredients.jsonl`（トマト）
- スキーマ参考: `docs/schemas/ingredient.schema.json`

## CSVインポート: MVP必須項目の一括更新

テンプレ: `data/updates/mvp_template.csv`

```
python3 scripts/import_mvp_csv.py data/updates/your_file.csv \
  --source-id=src_jp_std_table_2020 \
  --source-citation="日本食品標準成分表2020年版(八訂)"
```

- キー: 行ごとに `slug` または `ja_name` のどちらかで既存レコードにマッチ
- 栄養: `energy_kcal`, `protein_g`, `fat_g`, `carb_g`（数値）。空欄は更新しない
- 目的: `goals`（カンマ/セミコロン/パイプいずれの区切りも可）
- ベネフィット: `benefit1_*`〜`benefit3_*` をサポート
- `--source-*` を指定すると、sources[] に無い場合のみ追加

## 一括チェック

```
bash scripts/check_all.sh
```

- MVPゲート: `python3 scripts/validate_ingredients.py --strict-mvp`

## 今後の拡張案
- 本格的な JSON Schema バリデーション（`jsonschema`導入）
- Jaro-Winkler 類似度による高度な重複検出
- 単位変換/調理後重量の換算ヘルパ
