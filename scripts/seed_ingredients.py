#!/usr/bin/env python3
"""
食材DBの初期投入（MVP向け最小フィールド）。

- 既存 `data/ingredients.jsonl` を読み込み、`names.ja` の重複を避けて追記します。
- 追加される各レコードは最小必須フィールドのみ（エビデンス等は未収載）。
"""

import json
from pathlib import Path
from typing import List, Dict, Any


DATA_PATH = Path("data/ingredients.jsonl")


SEED_ITEMS: List[Dict[str, Any]] = [
    # 穀類
    {"ja": "白米", "en": "White rice", "path": ["穀類", "米", "白米"]},
    {"ja": "玄米", "en": "Brown rice", "path": ["穀類", "米", "玄米"]},
    {"ja": "小麦粉", "en": "Wheat flour", "path": ["穀類", "小麦"]},
    # 野菜（根菜・葉菜・果菜）
    {"ja": "じゃがいも", "en": "Potato", "path": ["野菜", "根菜", "じゃがいも"]},
    {"ja": "さつまいも", "en": "Sweet potato", "path": ["野菜", "根菜", "さつまいも"]},
    {"ja": "玉ねぎ", "en": "Onion", "path": ["野菜", "葉菜・他", "玉ねぎ"]},
    {"ja": "にんじん", "en": "Carrot", "path": ["野菜", "根菜", "にんじん"]},
    {"ja": "キャベツ", "en": "Cabbage", "path": ["野菜", "葉菜", "キャベツ"]},
    {"ja": "レタス", "en": "Lettuce", "path": ["野菜", "葉菜", "レタス"]},
    {"ja": "ほうれん草", "en": "Spinach", "path": ["野菜", "葉菜", "ほうれん草"]},
    {"ja": "ブロッコリー", "en": "Broccoli", "path": ["野菜", "花菜", "ブロッコリー"]},
    {"ja": "きゅうり", "en": "Cucumber", "path": ["野菜", "果菜", "きゅうり"]},
    {"ja": "なす", "en": "Eggplant", "path": ["野菜", "果菜", "なす"]},
    {"ja": "ピーマン", "en": "Green pepper", "path": ["野菜", "果菜", "ピーマン"]},
    {"ja": "かぼちゃ", "en": "Pumpkin", "path": ["野菜", "果菜", "かぼちゃ"]},
    # きのこ
    {"ja": "しいたけ", "en": "Shiitake", "path": ["きのこ", "しいたけ"]},
    {"ja": "えのきだけ", "en": "Enoki", "path": ["きのこ", "えのきだけ"]},
    {"ja": "ぶなしめじ", "en": "Shimeji", "path": ["きのこ", "ぶなしめじ"]},
    # 果物
    {"ja": "りんご", "en": "Apple", "path": ["果物", "りんご"]},
    {"ja": "バナナ", "en": "Banana", "path": ["果物", "バナナ"]},
    {"ja": "みかん", "en": "Mandarin orange", "path": ["果物", "みかん"]},
    {"ja": "いちご", "en": "Strawberry", "path": ["果物", "いちご"]},
    # 豆・大豆加工品
    {"ja": "大豆", "en": "Soybean", "path": ["豆類", "大豆"]},
    {"ja": "豆腐", "en": "Tofu", "path": ["豆類", "大豆加工品", "豆腐"]},
    {"ja": "納豆", "en": "Natto", "path": ["豆類", "大豆加工品", "納豆"]},
    # 肉類
    {"ja": "牛肉", "en": "Beef", "path": ["肉類", "牛肉"]},
    {"ja": "豚肉", "en": "Pork", "path": ["肉類", "豚肉"]},
    {"ja": "鶏むね肉", "en": "Chicken breast", "path": ["肉類", "鶏肉", "むね"]},
    {"ja": "鶏もも肉", "en": "Chicken thigh", "path": ["肉類", "鶏肉", "もも"]},
    # 魚介類
    {"ja": "鮭", "en": "Salmon", "path": ["魚介類", "魚", "鮭"]},
    {"ja": "さば", "en": "Mackerel", "path": ["魚介類", "魚", "さば"]},
    {"ja": "まぐろ", "en": "Tuna", "path": ["魚介類", "魚", "まぐろ"]},
    # 乳・卵
    {"ja": "卵", "en": "Egg", "path": ["卵・乳製品", "卵"]},
    {"ja": "牛乳", "en": "Milk", "path": ["卵・乳製品", "乳", "牛乳"]},
    {"ja": "ヨーグルト", "en": "Yogurt", "path": ["卵・乳製品", "乳", "ヨーグルト"]},
    {"ja": "チーズ", "en": "Cheese", "path": ["卵・乳製品", "乳", "チーズ"]},
    # 海藻
    {"ja": "焼きのり", "en": "Roasted nori", "path": ["海藻", "のり"]},
    {"ja": "わかめ", "en": "Wakame", "path": ["海藻", "わかめ"]},
    {"ja": "昆布", "en": "Kombu", "path": ["海藻", "昆布"]},
    # 調味料・油
    {"ja": "砂糖", "en": "Sugar", "path": ["調味料", "砂糖"]},
    {"ja": "食塩", "en": "Salt", "path": ["調味料", "塩"]},
    {"ja": "醤油", "en": "Soy sauce", "path": ["調味料", "醤油"]},
    {"ja": "味噌", "en": "Miso", "path": ["調味料", "味噌"]},
    {"ja": "みりん", "en": "Mirin", "path": ["調味料", "みりん"]},
    {"ja": "ごま油", "en": "Sesame oil", "path": ["油脂", "植物油", "ごま油"]},
    {"ja": "オリーブオイル", "en": "Olive oil", "path": ["油脂", "植物油", "オリーブオイル"]},
]


def load_existing_names(path: Path) -> set:
    names = set()
    if not path.exists():
        return names
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                ja = ((rec or {}).get("names") or {}).get("ja")
                if isinstance(ja, str) and ja:
                    names.add(ja)
            except Exception:
                continue
    return names


def make_record(item: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": None,
        "slug": None,
        "names": {"ja": item["ja"], "en": item.get("en"), "aliases": []},
        "taxonomy": {"primary": item["path"]},
        "nutrition": {"basis": "per_100g"},
        "sources": [
            {
                "id": "src_seed_placeholder_2025-10",
                "citation": "初期データ（要後日出典付与）",
                "url": None,
            }
        ],
        "version": 1,
    }


def main():
    existing = load_existing_names(DATA_PATH)
    added = 0
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

    with DATA_PATH.open("a", encoding="utf-8") as out:
        for it in SEED_ITEMS:
            if it["ja"] in existing:
                continue
            rec = make_record(it)
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            added += 1

    print(f"Seed completed: added {added} records to {DATA_PATH}")


if __name__ == "__main__":
    main()

