# MVP スコープ方針（厳格データ必須）

最終更新: 2025-10-03

## 目的
- 初期アプリ（MVP）で「見つかる・理解できる・根拠が見える」を満たすため、
  benefits/goals と栄養詳細を必須化し、検索・比較・提案の土台を厳格に整える。

## 最小必須フィールド（MVP）
- `id`, `slug`: 安定識別子とURL/共有用キー
- `names.ja`: 日本語名（正規化名）。可能なら `names.en`, `aliases`
- `taxonomy.primary`: 主要タクソノミパス（例: ["野菜", "根菜", "にんじん"]）
- `nutrition`: `basis=per_100g`, `energy_kcal`, `macros.{protein_g,fat_g,carb_g}`（数値必須）
- `goals`: 目的タグ（例: `ANTIOXIDANT`, `GUT_HEALTH`）1件以上
- `benefits[]`: 1件以上。`goalCode`, `labelJa`, `evidence.grade(A/B/C)` を必須（`claim/actives/sourceIds` は推奨）
- `sources[0]`: 出典IDと書誌（`id`, `citation`）

## 後回し（MVP後に整備）
- `micros`（微量栄養素の網羅）、相互作用の詳細、長文の解説
- 画像/価格/地域ブランド、通知/コレクションなどの拡張機能

## 運用
- 上位流通食材から順に、必須項目を満たす形で投入。
- 不確実な値は `null` とせず、確認後に投入（Atwater乖離は警告で検知）。
