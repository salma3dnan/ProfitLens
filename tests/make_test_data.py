"""Generates a SYNTHETIC Superstore-shaped CSV for testing app.py only.
Not the project dataset - never submit or analyse this file."""
import sys
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
n = 5000
cats = {"Furniture": ["Chairs", "Tables", "Bookcases"], "Office Supplies": ["Binders", "Paper", "Storage"],
        "Technology": ["Phones", "Machines", "Accessories"]}
rows = []
for i in range(n):
    c = rng.choice(list(cats)); sc = rng.choice(cats[c])
    sales = float(rng.gamma(2, 120)); disc = float(rng.choice([0, 0, 0.1, 0.2, 0.3, 0.5, 0.7]))
    profit = sales * (0.25 - 0.9 * disc + rng.normal(0, 0.1))
    rows.append({"Order ID": f"O-{i//2}", "Order Date": pd.Timestamp("2023-01-01") + pd.Timedelta(days=int(rng.integers(0, 1095))),
                 "Product Name": f"{sc} item {rng.integers(1, 40)}", "Category": c, "Sub-Category": sc,
                 "Region": rng.choice(["East", "West", "Central", "South"]),
                 "Segment": rng.choice(["Consumer", "Corporate", "Home Office"]),
                 "Sales": round(sales, 2), "Profit": round(profit, 2), "Discount": disc, "Quantity": int(rng.integers(1, 10))})
pd.DataFrame(rows).to_csv(sys.argv[1], index=False)
