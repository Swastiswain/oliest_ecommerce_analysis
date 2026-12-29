"""Downloads the 8 Olist CSV files this project uses into data/raw/.

Source: Olist's official GitHub repository (MIT licence), the same data as the
Kaggle "Brazilian E-Commerce Public Dataset by Olist".
Run from the project folder:   python scripts/download_data.py
"""
from pathlib import Path
from urllib.request import urlretrieve

BASE = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"
FILES = ["olist_orders_dataset.csv", "olist_customers_dataset.csv", "olist_order_items_dataset.csv",
         "olist_order_payments_dataset.csv", "olist_order_reviews_dataset.csv", "olist_products_dataset.csv",
         "olist_sellers_dataset.csv", "product_category_name_translation.csv"]
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for f in FILES:
        if (RAW / f).exists():
            print(f"already have {f}"); continue
        print(f"downloading {f} ...", end=" ", flush=True)
        urlretrieve(BASE + f, RAW / f)
        print("done")
