import pandas as pd
ID = "2026201123"
o = pd.read_csv(f"orders_{ID}.csv")
c = pd.read_json(f"customers_{ID}.jsonl", lines=True)
for ad, df, sutun in [("ORDERS", o, "status"), ("CUSTOMERS", c, "city")]:
    print(f"== {ad} == shape: {df.shape}, tam dublikat: {df.duplicated().sum()}")
    df.info(memory_usage=False)
    print("isna:", df.isna().sum().to_dict())
    print(df[sutun].value_counts().to_string())
