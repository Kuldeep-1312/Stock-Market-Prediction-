import csv
import json

stocks = []

with open("EQUITY_L.csv", encoding="utf-8") as f:

    reader = csv.DictReader(f)

    for row in reader:

        symbol = row["SYMBOL"]
        name = row["NAME OF COMPANY"]

        stocks.append({
            "symbol": symbol + ".NS",
            "name": name
        })

with open("static/stocks.json", "w") as f:
    json.dump(stocks, f)

print("stocks.json created")