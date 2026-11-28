"""Stock and component cost of the board at JLCPCB, from production/bom-jlcpcb.csv.

usage: python prices.py [boards]
"""
import csv
import json
import sys
import time
import urllib.request
from pathlib import Path

URL = ("https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/"
       "smtGood/selectSmtComponentList")
BOM = Path(__file__).parent.parent / "production" / "bom-jlcpcb.csv"


def lookup(code):
    body = json.dumps({"keyword": code, "currentPage": 1, "pageSize": 10}).encode()
    request = urllib.request.Request(
        URL, data=body, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    data = json.load(urllib.request.urlopen(request, timeout=30))
    for row in data["data"]["componentPageInfo"]["list"] or []:
        if row["componentCode"] == code:
            return row


def unit_price(row, quantity):
    tiers = sorted(row.get("componentPrices") or [], key=lambda t: t["startNumber"])
    price = tiers[0]["productPrice"] if tiers else 0
    for tier in tiers:
        if quantity >= tier["startNumber"]:
            price = tier["productPrice"]
    return price


def main():
    boards = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    total, extended, short = 0.0, 0, []
    with open(BOM, newline="") as f:
        for line in csv.DictReader(f):
            code, n = line["LCSC Part #"], len(line["Designator"].split(","))
            row = lookup(code)
            if not row:
                short.append(f"{code} {line['Comment']}: not found")
                continue
            price = unit_price(row, n * boards)
            total += price * n
            extended += row["componentLibraryType"] != "base"
            if row["stockCount"] < 20 * n * boards:
                short.append(f"{code} {line['Comment']}: stock {row['stockCount']}")
            if price * n > 0.15:
                print(f"{line['Comment']:22s} {code:10s} {n} x {price:.3f} USD")
            time.sleep(0.3)
    print(f"\ncomponents per board: {total:.2f} USD (at {boards} boards)")
    print(f"extended parts (feeder fee each): {extended}")
    print("low or missing stock:", short or "none")


if __name__ == "__main__":
    main()
