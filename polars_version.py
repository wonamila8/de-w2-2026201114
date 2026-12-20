import time
import unicodedata
import pandas as pd
import polars as pl

ID = "2026201123"
SEHERLER = {"bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
            "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
            "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
            "lənkəran": "Lənkəran", "lankaran": "Lənkəran"}

def pandas_yol():
    o = pd.read_csv(f"orders_{ID}.csv").drop_duplicates()
    o["amount"] = pd.to_numeric(o["amount"], errors="coerce")
    o = o.dropna(subset=["amount"])
    o = o[(o["amount"] > 0) & (o["amount"] <= 2000)].copy()
    o["order_date"] = pd.to_datetime(o["order_date"], format="%d.%m.%Y")
    o = o[o["order_date"] <= "2026-12-31"].copy()
    o["status"] = o["status"].str.lower()
    c = pd.read_json(f"customers_{ID}.jsonl", lines=True).drop_duplicates(subset="customer_id")
    c["city"] = c["city"].map(lambda s: SEHERLER[unicodedata.normalize("NFC", s).strip().lower()])
    d = o.merge(c[["customer_id", "city"]], on="customer_id", how="left", validate="m:1")
    d["city"] = d["city"].fillna("Namelum")
    d = d[d["status"] == "completed"].copy()
    d["ay"] = d["order_date"].dt.month
    return d.groupby(["city", "ay"])["amount"].sum()

def polars_plan():
    o = (pl.scan_csv(f"orders_{ID}.csv", null_values=["N/A"], schema_overrides={"amount": pl.Float64})
         .unique()
         .filter(pl.col("amount").is_not_null() & (pl.col("amount") > 0) & (pl.col("amount") <= 2000))
         .with_columns(pl.col("order_date").str.strptime(pl.Date, "%d.%m.%Y"),
                       pl.col("status").str.to_lowercase())
         .filter(pl.col("order_date") <= pl.date(2026, 12, 31)))
    c = (pl.scan_ndjson(f"customers_{ID}.jsonl")
         .unique(subset="customer_id")
         .with_columns(pl.col("city").str.strip_chars().str.to_lowercase().replace_strict(SEHERLER))
         .select("customer_id", "city"))
    return (o.join(c, on="customer_id", how="left", validate="m:1")
            .with_columns(pl.col("city").fill_null("Namelum"))
            .filter(pl.col("status") == "completed")
            .group_by("city", pl.col("order_date").dt.month().alias("ay"))
            .agg(pl.col("amount").sum()))

def polars_yol():
    return polars_plan().collect()

def olc(f):
    vaxtlar = []
    for _ in range(3):
        t = time.perf_counter()
        f()
        vaxtlar.append(time.perf_counter() - t)
    return sum(vaxtlar) / 3

a = pandas_yol().round(2).to_dict()
b = {(r["city"], r["ay"]): round(r["amount"], 2) for r in polars_yol().iter_rows(named=True)}
assert a.keys() == b.keys() and all(abs(a[k] - b[k]) < 0.011 for k in a), "Neticeler FERQLIDIR"
print("Neticeler eynidir:", len(a), "xana")
tp, tl = olc(pandas_yol), olc(polars_yol)
print(f"pandas: {tp:.4f} s | polars: {tl:.4f} s | nisbet: {tp / tl:.1f}x")
print(polars_plan().explain(optimized=True))
