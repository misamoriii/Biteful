# 食材データベース作成方針（LLMエージェント運用前提）

最終更新: 2025-10-03

## 1. 目的と範囲
- 目的: 「安全で根拠ある食材知識」をLLM/RAGで一貫提供できるよう、食材基盤データ（標準名・同義語・栄養・アレルゲン・用途・保存・相性・出典）を構造化し、更新容易な形で管理する。
- 利用先: LLM回答整形、検索/レコメンド、目的→食材提案、買い物連携。
- 非目標: 医療診断/個別治療助言、サプリ等の販売誘導。

## 2. エンティティと識別子
- Ingredient: 食材の正規化レコード。主キー`id`（安定・不変）と`slug`（表示用）。
- Category/Taxonomy: 階層分類（例: 食品群→サブカテゴリ）。
- Nutrient: 栄養素マスタ（ID/名称/既定単位）。
- Source: 出典（機関/ライセンス/URL/最終取得日）。
- Alias: 別名/同義語/俗称/学名/多言語名の集合（Ingredientに内包）。

識別子ポリシー:
- `id`: `ing_`/`cat_`/`nut_`/`src_`の接頭辞+ULID。例:`ing_01H9...`。
- `slug`: 日本語名からの正規化スラッグ。重複時は `-2` など連番。
- 外部ID: `externalIds.usda`, `wikidata`, `off`（Open Food Facts）等を配列で保持。

## 3. スキーマ（要約）
LLM出力とストレージの共通契約。詳細はJSONスキーマ準拠。

```json
{
  "id": "ing_...",
  "slug": "tomato",
  "names": {
    "ja": "トマト",
    "en": "Tomato",
    "kana": "トマト",
    "aliases": ["赤茄子", "フルーツトマト"],
    "scientific": "Solanum lycopersicum"
  },
  "taxonomy": {
    "paths": [["野菜", "果菜類", "トマト"], ["植物性食品", "野菜"]],
    "primary": ["野菜", "果菜類", "トマト"]
  },
  "categories": ["野菜", "果菜類"],
  "nutrition": {
    "basis": "per_100g",
    "energy_kcal": 18,
    "macros": {"protein_g": 0.7, "fat_g": 0.2, "carb_g": 4.7, "fiber_g": 1.0},
    "micros": [
      {"nutrientId": "nut_vit_c", "value": 15, "unit": "mg"},
      {"nutrientId": "nut_k", "value": 237, "unit": "mg"}
    ],
    "sourceId": "src_jp_std_table_2020",
    "confidence": 0.9
  },
  "portions": [
    {"name": "中1個", "grams": 150},
    {"name": "輪切り1枚", "grams": 20}
  ],
  "allergens": {
    "contains": [],
    "mayContain": [],
    "notes": []
  },
  "diets": {"vegan": true, "vegetarian": true, "halal": true, "kosher": true},
  "flavor": {"taste": ["酸味", "旨味"], "aroma": ["青い香り"], "texture": ["みずみずしい"]},
  "pairings": ["オリーブオイル", "バジル", "モッツァレラ"],
  "preparation": ["生食", "炒め", "ロースト", "ソース"],
  "storage": {"method": "冷蔵(野菜室)", "durationDays": 5, "notes": ["へた下保管"]},
  "seasonality": [{"region": "JP", "months": [6,7,8,9]}],
  "substitutes": ["ホールトマト缶"],
  "warnings": ["ナス科アレルギーは注意"],
  "interactions": ["ワルファリン内服者はビタミンK摂取の一貫性を保つ"],
  "goals": ["ANTIOXIDANT", "SKIN_HEALTH", "CARDIOVASCULAR"],
  "benefits": [
    {
      "goalCode": "ANTIOXIDANT",
      "labelJa": "抗酸化",
      "claim": "リコピンやビタミンCなどの抗酸化作用により酸化ストレスを軽減する可能性",
      "actives": ["リコピン", "ビタミンC"],
      "evidence": {"grade": "B", "summary": "観察・一部介入研究で抗酸化指標の改善が報告"},
      "sourceIds": ["src_review_lycopene_2017"]
    }
  ],
  "sources": [
    {"id": "src_jp_std_table_2020", "citation": "日本食品標準成分表2020年版(八訂)", "url": "https://..."}
  ],
  "externalIds": {"wikidata": ["Q23501"], "off": ["tomato"]},
  "quality": {"score": 0.86, "flags": ["nutrition: authoritative"]},
  "createdAt": "2025-10-03T00:00:00Z",
  "updatedAt": "2025-10-03T00:00:00Z",
  "version": 1
}
```

必須最小: `id`, `names.ja`, `taxonomy.primary`, `nutrition.basis`, `sources[0].id`。

## 4. 正規化・同義語ルール
- 名称: 全角/半角・旧字/新字の統一、記号削除、表記ゆれ（ひら/カタ/漢）を`aliases`へ格納。
- スラッグ: ラテン小文字+ハイフン、英訳が一般的に確立していれば英名由来、無ければローマ字。
- デデュープ: `names`と`externalIds`の重複類似度（Jaro-Winkler+トークンセット）>0.92で候補、LLMに差分確認。
- バリアント: 品種/加工品は子エンティティ（例: `トマト` ← `ミニトマト`、`ドライトマト`）。

## 5. 栄養・単位ポリシー
- 既定基準: `per_100g`。別基準（`per_portion`）は`portions`と紐づけ換算。
- 単位: SI優先（g, mg, µg, mL, IU）。エネルギーは`kcal`で統一し`kJ`は派生。
- 変換: 密度や調理減量は`conversion`メタデータで管理（信頼度付き）。
- 出典優先順位: 日本食品標準成分表 > USDA FDC > CIQUAL > Open Food Facts > その他。

## 6. アレルゲン・制約
- 日本の表示制度（特定原材料8品目+推奨20品目=計28）の語彙を公式名で管理。
- `contains`: 成分として含む（原料/加工品含む）。`mayContain`: 交差汚染の可能性。
- 宗教/食習慣: `diets`で`vegan/vegetarian/halal/kosher`等を真偽で保持。

## 7. タクソノミ設計
- 2〜4階層を推奨（例: 植物性→野菜→果菜類→トマト）。
- 1食材は複数パスを許容（調理/用途観点の補助分類）。`primary`は1つ。
- 語彙は既存標準（Wikidata/USDA FDCカテゴリ）とマッピング可能に。

## 8. 品質管理・検証
- スキーマ検証: JSON Schemaで必須/型/列挙値をチェック。
- 値域: マクロは0以上、エネルギーはAtwater係数と許容誤差±15%で矛盾検出。
- 整合性: `protein+fat+carb+fiber ≤ 100g`、Na/K等の極端値を警告。
- 出典: 各主張は`sources[].id`と`citation`必須。URLが無ければ書誌情報を詳細化。
- 信頼度: `quality.score`は0〜1（出典×一貫性×LLM確信×重複度で算出）。
- 人手審査: 重要エンティティ（トップN流通食材）はレビュー必須。

## 9. 作成パイプライン（LLM in the loop）
1) 収集: 既存公開データ（日本標準成分表, USDA, Wikidata, OFF）の該当行抽出。
2) 正規化: 名称/単位/カテゴリ整形、外部ID付与。
3) 突合: 重複候補のクラスタリング→代表選定。
4) 充足: LLMで欠損（用途/相性/保存/代替/注意）を補完。出典と不確実性を必須化。
5) 検証: スキーマと値域、出典妥当性、差分チェック。
6) 永続化: JSONL（Git管理）+ 生成インデックス。将来はDB/検索に移行可能。
7) 配信: RAGインデックス更新、アプリに露出。

## 10. LLMエージェント指示テンプレ
System（要旨）:
- あなたは食材データのキュレーター。事実は必ず出典と数値で裏付ける。不明は推測禁止で"unknown"。
- 日本語で簡潔、JSONスキーマ準拠、根拠/安全第一。

Developer:
- 入力: 既存レコード/外部資料。タスク: 正規化→差分提案→スキーマ出力。重複は指摘と解消案を提示。
- 出力: 下記`LLM出力フォーマット`に厳密準拠。閾値未満の確信は`quality.flags`に`low_confidence`。

User（例）:
- 「食材: トマト。栄養は日本標準成分表を優先。保存/相性/代替/注意も。」

## 11. LLM出力フォーマット（厳格）
- 形式: 単一JSON（もしくはJSON Linesで複数）
- 必須キー: `id|slug(新規はnull可)`, `names.ja`, `taxonomy.primary`, `nutrition`, `sources[0]`
- 制約: 未確認は`null`または`"unknown"`、推測/比喩語禁止、単位は指定リストのみ。

成功例（抜粋）:
```json
{
  "id": null,
  "slug": null,
  "names": {"ja": "トマト", "en": "Tomato", "aliases": ["赤茄子"]},
  "taxonomy": {"primary": ["野菜", "果菜類", "トマト"]},
  "nutrition": {"basis": "per_100g", "energy_kcal": 18, "macros": {"protein_g": 0.7, "fat_g": 0.2, "carb_g": 4.7}},
  "sources": [{"id": "src_jp_std_table_2020", "citation": "日本食品標準成分表2020年版(八訂)"}]
}
```

## 12. 受け入れ基準・評価
- スキーマ適合率: 100%（必須/型/列挙値）。
- 根拠率: 主要主張（栄養/安全/用途）の90%以上に出典ID付与。
- 一貫性: Atwater整合エラー < 2%、重複指摘未解消 0件。
- 実務性: 上位100食材でUIに必要フィールド充足率80%以上。

## 13. 運用・版管理
- 形式: `data/ingredients.jsonl`（1行=1食材）。レビュー済みは`approved: true`。
- 変更: 差分PR運用。`id`は不変、破壊的変更は`deprecates`フィールドで移行先を明示。
- 版: セマンティックバージョニング。スキーマ変更は`schemaVersion`更新とマイグレーション手順を添付。

## 14. 将来拡張
- 画像特徴（色/熟度）、価格レンジ、地域ブランド、加工度、環境影響（CO2/水消費）。
- 相互作用知識ベース（薬/栄養/疾患）。

## 15. 付録: CSVカラム例（最小）
- `id,slug,names.ja,names.en,taxonomy.primary,nut.energy_kcal,macro.protein_g,macro.fat_g,macro.carb_g,source.id`

---
関連: `docs/LLM_DESIGN.md`（応答設計）, `docs/prompts/tools.schema.json`（ツールI/F）。
