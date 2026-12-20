import sys
import pandas as pd

ID = sys.argv[1]
orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)

for name, df in [("ORDERS", orders), ("CUSTOMERS", customers)]:
    print(f"\n===== {name} | ID={ID} =====")
    print("shape:", df.shape)
    df.info()
    print(df.isna().sum())
    print("Tam dublikat:", df.duplicated().sum())
    for col in df.columns:
        print(df[col].value_counts(dropna=False).head(10))
    print(df.sample(15, random_state=1).to_string())
