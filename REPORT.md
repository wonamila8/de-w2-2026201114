# Hesabat (ID 2026201123)

Baslangic: 61487 sifaris. Son: 60370. Atilan: 1117.

| Olcu | Problem | Say | Ne edildi |
|---|---|---|---|
| Unikalliq | tam dublikat sifaris / musteri | 364 / 24 | silindi |
| Tamliq | bos mebleg | 206 | silindi |
| Duzgunluk | menfi mebleg | 333 | silindi |
| Vaxtinda olma | 2027 tarixi | 122 | silindi |
| Ardicilliq | status / seher / telefon formati | 15157 / 1272 / 2147 | standartlasdirildi |
| Deqiqlik | 2000-den boyuk mebleg | 92 | cixarildi, outliers.csv-de saxlanildi |

Musterisi tapilmayan sifaris: 807 (saxlanildi, seher = Namelum).

## Neticeler
- Umumi gelir (completed): 1376665.72
- En gelirli ay: 12 (119936.65)
- En gelirli seher: Sumqayit (351768.0)
- 1-ci ve 2-ci sifaris arasi median: 18 gun
- Dublikat musteriler silinmese gelir 15544.28 artiq gorunerdi

## Outlier qerari
Median mebleg 32.81-dir. Meblegler 969-dan birbasa 3290-a sicrayir, ona gore hedd 2000 goturuldu.

## pandas ve Polars (3 olcmenin ortasi)
pandas: 0.0735 s, Polars: 0.0165 s, Polars 4.5 defe suretlidir.

## Oyrendiklerim
- df.sample(15, random_state=1) faylin ortasindaki setirleri gosterdi, head() bunu etmir.
- explain() gosterdi ki, Polars mebleg filtrini CSV oxunusuna endirir (SELECTION) ve musteri faylindan yalniz 2 sutun oxuyur.

## explain()
~~~
AGGREGATE[maintain_order: false]
  [col("amount").sum()] BY [col("city"), col("order_date").dt.month().alias("ay")]
  FROM
  simple π 3/3 ["city", "order_date", "amount"]
     WITH_COLUMNS:
     [col("city").fill_null(["Namelum"])] 
      simple π 3/3 ["order_date", "amount", "city"]
        LEFT JOIN:
        LEFT PLAN ON: [col("customer_id")]
          simple π 3/3 ["order_date", "amount", ... 1 other column]
            FILTER (col("order_date") <= 2026-12-31) & (col("status") == "completed")
            FROM
              simple π 4/4 ["order_date", "amount", ... 2 other columns]
                 WITH_COLUMNS:
                 [col("order_date").str.strptime(["raise"]), col("status").str.to_lowercase()] 
                  simple π 4/4 ["customer_id", "order_date", ... 2 other columns]
                    UNIQUE[maintain_order: false, keep_strategy: Any] BY None
                      Csv SCAN [orders_2026201123.csv]
                      PROJECT */5 COLUMNS
                      SELECTION: (col("amount").is_not_null() & ((col("amount") > 0.0) & (col("amount") <= 2000.0)))
                      ESTIMATED ROWS: 80636
        RIGHT PLAN ON: [col("customer_id")]
           WITH_COLUMNS:
           [col("city").str.strip_chars([null]).str.to_lowercase().replace_strict([["bakı", "baku", … "lankaran"], ["Bakı", "Bakı", … "Lənkəran"]])] 
            UNIQUE[maintain_order: false, keep_strategy: Any] BY Some(["customer_id"])
              NDJson SCAN [customers_2026201123.jsonl]
              PROJECT 2/4 COLUMNS
        END LEFT JOIN
~~~
