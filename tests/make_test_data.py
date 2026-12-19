"""Generates SYNTHETIC data in the format of data/cleaned_data.csv
(written by preprocessing/prepare_dominicks.py) for testing app.py only.
Not the project dataset - never analyse or submit this file.

Usage: python tests/make_test_data.py OUTPUT.csv [ROWS]
"""
import sys
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = int(sys.argv[2]) if len(sys.argv) > 2 else 200_000
cat = rng.choice(["Oatmeal", "Paper towels"], n)
upc_id = rng.integers(0, 120, n)
promo = rng.choice(["No code", "Bonus buy", "Coupon", "Price reduction"], n, p=[0.8, 0.08, 0.02, 0.1])
move = rng.poisson(8, n)
qty = np.ones(n, dtype=int)
price = np.round(rng.uniform(0.8, 4.5, n), 2)
profit_pct = np.round(rng.normal(20, 8, n) - np.where(promo == "Price reduction", 6, 0), 2)
sales = price / qty * move
df = pd.DataFrame({
    "upc": (1000000000 + upc_id * 7919 + (cat == "Oatmeal") * 13).astype(str),
    "sale": pd.Series(promo).map({"No code": "", "Bonus buy": "B", "Coupon": "C", "Price reduction": "S"}),
    "store": rng.integers(2, 140, n), "week": rng.integers(1, 400, n),
    "move": move, "qty": qty, "price": price, "profit": profit_pct, "ok": 1,
    "size": rng.choice(["16 OZ", "1 RL", "42 OZ", ""], n),
    "product": np.char.add(np.where(cat == "Oatmeal", "OATS BRAND ", "TOWEL BRAND "), upc_id.astype(str)),
    "category": cat, "promotion": promo,
    "unit_price": price / qty, "sales": sales, "gross_profit": sales * profit_pct / 100,
})
df.to_csv(sys.argv[1], index=False)
