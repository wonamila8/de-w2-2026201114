import unicodedata
import pandas as pd

ID = "2026201123"
log = []

def qeyd(addim, evvel, sonra, tesir, sebeb):
    log.append([addim, evvel, sonra, tesir, sebeb])
    pd.DataFrame(log, columns=["addim", "evvel_setir", "sonra_setir",
        "tesir_eden_setir", "sebeb"]).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")
    print(f"{addim}: {evvel} -> {sonra} (tesir: {tesir})")

orders = pd.read_csv(f"orders_{ID}.csv")
customers = pd.read_json(f"customers_{ID}.jsonl", lines=True)
print("Baslangic:", len(orders), "sifaris,", len(customers), "musteri")

# 1. Unikalliq
n = len(orders)
orders = orders.drop_duplicates()
qeyd("unikalliq_sifaris", n, len(orders), n - len(orders), "Tam tekrar setirler geliri iki defe sayir")

# 2. Tamliq
n = len(orders)
orders["amount"] = pd.to_numeric(orders["amount"], errors="coerce")
orders = orders.dropna(subset=["amount"])
qeyd("tamliq_amount", n, len(orders), n - len(orders), "N/A meblegi texmin etmek uydurma gelir yaradar")

# 3. Duzgunluk
n = len(orders)
orders = orders[orders["amount"] > 0]
qeyd("duzgunluk_menfi", n, len(orders), n - len(orders), "Sifaris meblegi menfi ola bilmez")

# 4. Vaxtinda olma
SON_TARIX = "2026-12-31"
n = len(orders)
orders["order_date"] = pd.to_datetime(orders["order_date"], format="%d.%m.%Y")
orders = orders[orders["order_date"] <= SON_TARIX]
qeyd("vaxtinda_olma", n, len(orders), n - len(orders), "Data 2026-ci ile aiddir, 2027 tarixi sehvdir")
print("13.12.2026-dan sonraki setir:", (orders["order_date"] > "2026-12-13").sum())

# 5. Ardicilliq
n = len(orders)
deyisen = (orders["status"] != orders["status"].str.lower()).sum()
orders["status"] = orders["status"].str.lower()
qeyd("ardicilliq_status", n, len(orders), int(deyisen), "Completed ve completed eyni statusdur")

SEHERLER = {"bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
            "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
            "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
            "lənkəran": "Lənkəran", "lankaran": "Lənkəran"}
n = len(customers)
kohne = customers["city"]
customers["city"] = kohne.map(lambda s: SEHERLER[unicodedata.normalize("NFC", s).strip().lower()])
qeyd("ardicilliq_seher", n, len(customers), int((kohne != customers["city"]).sum()), "Eyni seher muxtelif yazilib")

kohne = customers["phone"]
tel = kohne.str.replace(r"[^0-9+]", "", regex=True)
customers["phone"] = tel.str.replace(r"^0", "+994", regex=True)
qeyd("ardicilliq_telefon", n, len(customers), int((kohne != customers["phone"]).sum()), "Bir telefon formati")

# 6. Deqiqlik
HEDD = 2000
n = len(orders)
orders[orders["amount"] > HEDD].to_csv("outliers.csv", index=False)
orders = orders[orders["amount"] <= HEDD]
qeyd("deqiqlik_outlier", n, len(orders), n - len(orders), "969 ile 3290 arasinda bosluq var, boyukler sehv sayildi")

# 7. Birlesdirme
n = len(customers)
customers = customers.drop_duplicates(subset="customer_id")
qeyd("unikalliq_musteri", n, len(customers), n - len(customers), "Tekrar musteri sifarisi ikiqat edir")

n = len(orders)
df = orders.merge(customers, on="customer_id", how="left", validate="m:1", indicator=True)
tapilmayan = int((df["_merge"] == "left_only").sum())
df["city"] = df["city"].fillna("Namelum")
qeyd("birlesdirme", n, len(df), tapilmayan, "Musterisi tapilmayanlar saxlanildi")

# 8. Analitik cedveller
tamam = df[df["status"] == "completed"].copy()
tamam["ay"] = tamam["order_date"].dt.month
pivot = tamam.pivot_table(index="city", columns="ay", values="amount", aggfunc="sum", fill_value=0).round(2)
pivot.to_csv("pivot_city_month.csv", encoding="utf-8-sig")
print(pivot.to_string())

s = tamam[tamam["_merge"] == "both"].sort_values(["customer_id", "order_date", "order_id"]).copy()
s["no"] = s.groupby("customer_id").cumcount()
s["ferq"] = s.groupby("customer_id")["order_date"].diff().dt.days
print("Median gun:", s.loc[s["no"] == 1, "ferq"].median())

ay = tamam.groupby("ay")["amount"].sum()
seher = tamam.groupby("city")["amount"].sum()
print("En gelirli ay:", ay.idxmax(), round(ay.max(), 2))
print("En gelirli seher:", seher.idxmax(), round(seher.max(), 2))
print("Umumi gelir:", round(tamam["amount"].sum(), 2))

xam = pd.read_json(f"customers_{ID}.jsonl", lines=True)[["customer_id"]]
sisik = tamam[["customer_id", "amount"]].merge(xam, on="customer_id", how="left")
print("Dublikat musteri silinmese artiq gelir:", round(sisik["amount"].sum() - tamam["amount"].sum(), 2))
