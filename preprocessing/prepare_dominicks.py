"""Prepare the two Dominick's categories listed in data/README.md."""

from pathlib import Path
from zipfile import ZipFile
import json

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
KEY = ["upc", "store", "week"]
CATEGORIES = {"oat": "Oatmeal", "ptw": "Paper towels"}


def read_csv(source):
    frame = pd.read_csv(source, encoding="cp1252", dtype=str)
    frame.columns = frame.columns.str.strip().str.lower()
    return frame


def read_movement(folder, code):
    csv = folder / f"w{code}.csv"
    if csv.is_file():
        return read_csv(csv)
    with ZipFile(folder / f"w{code}.zip") as archive:
        members = [name for name in archive.namelist()
                   if Path(name).name.lower() == csv.name]
        if len(members) != 1:
            raise ValueError(f"Expected exactly one {csv.name} in the archive.")
        with archive.open(members[0]) as source:
            return read_csv(source)


def clean_category(folder, code, category):
    movement = read_movement(folder, code)
    catalog = read_csv(folder / f"upc{code}.csv")
    if "qty" not in movement and "qu" in movement:
        movement = movement.rename(columns={"qu": "qty"})
    required_numbers = ["store", "week", "move", "qty", "price", "profit", "ok"]
    data = movement[["upc", "sale", *required_numbers]].copy()
    data["upc"] = data["upc"].str.strip()
    data["sale"] = data["sale"].fillna("").str.strip().str.upper()
    data[required_numbers] = data[required_numbers].apply(pd.to_numeric, errors="coerce")
    audit = {"input_rows": len(data), "movement_columns": len(movement.columns),
             "catalog_rows": len(catalog), "catalog_columns": len(catalog.columns)}

    # These filters are sequential, so exclusions reconcile to the input count.
    invalid = (~np.isfinite(data[required_numbers]).all(axis=1)
               | ~data["upc"].str.fullmatch(r"[0-9]+", na=False))
    audit["missing_or_invalid_key_or_number"] = int(invalid.sum())
    data = data.loc[~invalid].copy()
    audit["suspect_source_flag"] = int(data["ok"].ne(1).sum())
    data = data.loc[data["ok"].eq(1)].copy()
    counts = data[["store", "week", "move", "qty"]]
    invalid = ((counts % 1 != 0).any(axis=1) | data["store"].le(0)
               | data["week"].le(0) | data["move"].lt(0) | data["qty"].le(0)
               | data["price"].le(0) | data["profit"].gt(100))
    audit["invalid_business_values"] = int(invalid.sum())
    data = data.loc[~invalid].copy()
    audit["exact_duplicates"] = int(data.duplicated().sum())
    data = data.drop_duplicates()
    conflicts = data.duplicated(KEY, keep=False)
    audit["conflicting_keys_excluded"] = int(conflicts.sum())
    data = data.loc[~conflicts].copy()
    data[["store", "week", "move", "qty"]] = data[["store", "week", "move", "qty"]].astype(int)

    catalog = catalog[["upc", "descrip", "size"]].copy()
    catalog["upc"] = catalog["upc"].str.strip()
    for field in ("descrip", "size"):
        catalog[field] = catalog[field].fillna("").str.strip().str.replace(r"\s+", " ", regex=True)
    catalog = catalog.dropna(subset=["upc"]).drop_duplicates()
    ambiguous = catalog.duplicated("upc", keep=False)
    audit["ambiguous_catalog_upcs"] = int(catalog.loc[ambiguous, "upc"].nunique())
    data = data.merge(catalog.loc[~ambiguous], on="upc", how="left", validate="many_to_one")
    audit["missing_product_descriptions"] = int(data["descrip"].fillna("").eq("").sum())
    data["product"] = data.pop("descrip").replace("", pd.NA).fillna("UPC " + data["upc"])
    data["size"] = data["size"].fillna("")
    data["category"] = category
    data["promotion"] = data["sale"].map({"": "No code", "B": "Bonus buy",
                                           "C": "Coupon", "S": "Price reduction"}).fillna("Unknown code")
    audit["unknown_promotion_codes"] = int(data["promotion"].eq("Unknown code").sum())
    data["unit_price"] = data["price"] / data["qty"]
    data["sales"] = data["unit_price"] * data["move"]
    data["gross_profit"] = data["sales"] * data["profit"] / 100
    audit["zero_units_retained"] = int(data["move"].eq(0).sum())
    audit["output_rows"] = len(data)
    removed = sum(audit[field] for field in ("missing_or_invalid_key_or_number",
        "suspect_source_flag", "invalid_business_values", "exact_duplicates", "conflicting_keys_excluded"))
    if audit["input_rows"] - removed != len(data) or data.duplicated(KEY).any():
        raise ValueError(f"{category}: row reconciliation failed.")
    return data, audit


def prepare(root=ROOT):
    frames = []
    audit = {}
    for code, category in CATEGORIES.items():
        frame, audit[category] = clean_category(root / "data" / "raw", code, category)
        if frame.empty:
            raise ValueError(f"No valid rows remain for {category}.")
        frames.append(frame)
    return pd.concat(frames, ignore_index=True), audit


if __name__ == "__main__":
    cleaned, quality = prepare()
    cleaned.to_csv(ROOT / "data" / "cleaned_data.csv", index=False)
    (ROOT / "data" / "quality_summary.json").write_text(json.dumps(quality, indent=2), encoding="utf-8")
    print(json.dumps(quality, indent=2))
