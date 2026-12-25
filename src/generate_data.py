import math
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
dates = pd.date_range("2024-01-01", "2025-12-31")

# Each product has multiple pack/unit sizes (variants/SKUs).
# Bigger packs have lower price per unit weight/volume (bulk pricing) and different daily demand.
PRODUCT_CATALOG = [
    {
        "product": "Basmati Rice",
        "category": "Grains",
        "weekend_mult": 1.40,
        "season": "festive",
        "variants": [
            ("1 kg bag", 28, 95.0),
            ("5 kg bag", 20, 420.0),
            ("10 kg sack", 9, 810.0),
        ],
    },
    {
        "product": "Whole Wheat Atta",
        "category": "Grains",
        "weekend_mult": 1.35,
        "season": "steady",
        "variants": [
            ("2 kg pack", 22, 102.0),
            ("5 kg bag", 18, 240.0),
            ("10 kg sack", 12, 460.0),
        ],
    },
    {
        "product": "Sunflower Cooking Oil",
        "category": "Oils & Ghee",
        "weekend_mult": 1.40,
        "season": "festive",
        "variants": [
            ("500 ml pouch", 24, 88.0),
            ("1 L bottle", 32, 165.0),
            ("5 L jar", 8, 790.0),
        ],
    },
    {
        "product": "Cow Ghee",
        "category": "Oils & Ghee",
        "weekend_mult": 1.25,
        "season": "festive",
        "variants": [
            ("200 ml jar", 14, 145.0),
            ("500 ml jar", 10, 340.0),
            ("1 L tin", 5, 660.0),
        ],
    },
    {
        "product": "Assam Leaf Tea",
        "category": "Beverages",
        "weekend_mult": 1.15,
        "season": "winter",
        "variants": [
            ("100 g pack", 26, 58.0),
            ("250 g pack", 22, 135.0),
            ("500 g pack", 12, 260.0),
        ],
    },
    {
        "product": "Instant Coffee",
        "category": "Beverages",
        "weekend_mult": 1.20,
        "season": "winter",
        "variants": [
            ("50 g jar", 18, 115.0),
            ("100 g jar", 14, 210.0),
            ("200 g jar", 7, 395.0),
        ],
    },
    {
        "product": "Fresh Full-Cream Milk",
        "category": "Dairy",
        "weekend_mult": 1.10,
        "season": "steady",
        "variants": [
            ("500 ml pouch", 55, 32.0),
            ("1 L carton", 30, 62.0),
        ],
    },
    {
        "product": "Salted Butter",
        "category": "Dairy",
        "weekend_mult": 1.25,
        "season": "steady",
        "variants": [
            ("100 g pack", 25, 58.0),
            ("200 g block", 18, 112.0),
            ("500 g tub", 8, 265.0),
        ],
    },
    {
        "product": "Brown Sandwich Bread",
        "category": "Bakery",
        "weekend_mult": 1.20,
        "season": "steady",
        "variants": [
            ("200 g half loaf", 18, 28.0),
            ("400 g loaf", 28, 48.0),
        ],
    },
    {
        "product": "Farm Fresh Eggs",
        "category": "Dairy",
        "weekend_mult": 1.30,
        "season": "winter",
        "variants": [
            ("6 pcs pack", 22, 48.0),
            ("12 pcs tray", 26, 92.0),
            ("30 pcs crate", 9, 218.0),
        ],
    },
    {
        "product": "Toor Dal",
        "category": "Pulses",
        "weekend_mult": 1.35,
        "season": "festive",
        "variants": [
            ("500 g pouch", 20, 82.0),
            ("1 kg pouch", 24, 155.0),
            ("2 kg pack", 11, 300.0),
        ],
    },
    {
        "product": "Turmeric Powder",
        "category": "Spices",
        "weekend_mult": 1.15,
        "season": "festive",
        "variants": [
            ("100 g box", 20, 44.0),
            ("200 g pack", 14, 82.0),
            ("500 g pouch", 6, 195.0),
        ],
    },
    {
        "product": "Masala Potato Chips",
        "category": "Snacks",
        "weekend_mult": 1.65,
        "season": "summer",
        "variants": [
            ("45 g pack", 42, 15.0),
            ("90 g bag", 38, 30.0),
            ("180 g family pack", 16, 55.0),
        ],
    },
    {
        "product": "Bathing Soap",
        "category": "Personal Care",
        "weekend_mult": 1.15,
        "season": "summer",
        "variants": [
            ("1 x 125 g bar", 24, 40.0),
            ("4 x 125 g pack", 15, 148.0),
        ],
    },
    {
        "product": "Dishwash Liquid",
        "category": "Household",
        "weekend_mult": 1.12,
        "season": "steady",
        "variants": [
            ("250 ml bottle", 18, 65.0),
            ("500 ml refill", 16, 115.0),
            ("750 ml bottle", 13, 175.0),
        ],
    },
]

# Flatten catalog into unique SKUs (P001, P002, ...)
SKUS = []
sku_num = 1
for item in PRODUCT_CATALOG:
    for unit, base, unit_price in item["variants"]:
        SKUS.append(
            {
                "product_id": f"P{sku_num:03d}",
                "product": item["product"],
                "category": item["category"],
                "unit": unit,
                "base": base,
                "unit_price": unit_price,
                "weekend_mult": item["weekend_mult"],
                "season": item["season"],
            }
        )
        sku_num += 1

# Fixed holiday dates across 2024-2025 (month, day)
HOLIDAYS = {
    (1, 1),    # New Year
    (1, 26),   # Republic Day
    (3, 25),   # Holi window
    (8, 15),   # Independence Day
    (10, 2),   # Gandhi Jayanti
    (10, 31),  # Festive peak
    (11, 1),   # Festive peak
    (12, 25),  # Christmas
    (12, 31),  # New Year's Eve
}


def season_multiplier(season, month):
    if season == "winter":
        return 1.0 + 0.20 * math.cos((month - 1) * 2 * math.pi / 12)
    if season == "summer":
        return 1.0 + 0.18 * math.cos((month - 5) * 2 * math.pi / 12)
    if season == "festive":
        return 1.25 if month in (10, 11) else 1.0
    return 1.0


rows = []
total_days = len(dates)

for sku in SKUS:
    for idx, d in enumerate(dates):
        is_weekend = int(d.day_of_week >= 5)
        is_holiday = int((d.month, d.day) in HOLIDAYS)

        trend = 1.0 + 0.10 * (idx / total_days)
        weekend = sku["weekend_mult"] if is_weekend else 1.0
        season = season_multiplier(sku["season"], d.month)
        holiday = 1.35 if is_holiday else 1.0

        roll = rng.random()
        if roll < 0.04:
            discount_pct = 15
        elif roll < 0.10:
            discount_pct = 10
        elif roll < 0.18:
            discount_pct = 5
        else:
            discount_pct = 0
        promo_boost = 1.0 + (discount_pct / 100.0) * 1.8

        expected = sku["base"] * trend * weekend * season * holiday * promo_boost
        quantity = int(rng.poisson(expected))
        revenue = round(quantity * sku["unit_price"] * (1.0 - discount_pct / 100.0), 2)

        rows.append(
            (
                d.date(),
                sku["product_id"],
                sku["product"],
                sku["category"],
                sku["unit"],
                quantity,
                sku["unit_price"],
                discount_pct,
                revenue,
                is_weekend,
                is_holiday,
            )
        )

columns = [
    "date",
    "product_id",
    "product",
    "category",
    "unit",
    "quantity",
    "unit_price",
    "discount_pct",
    "revenue",
    "is_weekend",
    "is_holiday",
]
df = pd.DataFrame(rows, columns=columns)
df.to_csv("data/sales.csv", index=False)
print(
    f"{len(df)} rows written across {len(PRODUCT_CATALOG)} products "
    f"({len(SKUS)} pack-size SKUs) and {len(columns)} columns"
)
