#!/usr/bin/env python3
"""Summarize a bank statement export.

Usage:
    python3 statement_summary.py AccountHistory.csv [--year 2026]

Expects a header with date, description, and either Debit/Credit or Amount
columns (case-insensitive). Prints:
  * coverage: rows, date range, accounts
  * a monthly table: money in / money out / net, internal transfers excluded
  * spending by category
  * recurring-charge candidates (monthly = 24-38 day median gap, weekly = 5-9)

Stdlib only. Extend CATS for a new bank; verify the detected columns before
trusting the totals.
"""
import argparse
import collections
import csv
import datetime as dt
import re
import statistics
import sys

INTERNAL = (
    "ROUNDUP SAV", "FUNDS TRANSFER", "CARDMEMBER", "ELAN ", "CHECKING DEPOSIT",
    "CHECKING WITHDRAWAL", "MOBILE CHECKING", "CASHOUT", "TRANSFER TO", "TRANSFER FROM",
)

CATS = [
    ("Rent", ("VENMO *ZACHARY", "VENMO *RYAN", "LANDLORD")),
    ("Groceries", ("WAL-MART", "WALMART", "WM SUPERCENTER", "ALBERTSONS", "SMITH", "KROGER",
                   "TRADER JOE", "WHOLE FOODS", "FOOD KING", "SAFEWAY", "SPROUT", "HANNAFORD",
                   "SAM S CLUB", "SAMS CLUB", "COSTCO", "ALDI", "SUPERMART", "MARKET")),
    ("Restaurants", ("MCDONALD", "TACO", "PIZZA", "DOMINO", "SUBWAY", "WENDY", "BURGER", "SONIC",
                     "CHICK", "ROADHOUSE", "DINER", "CAFE", "COFFEE", "STARBUCKS", "DUNKIN", "THAI",
                     "CHINESE", "BURRITO", "5GUYS", "POTBELLY", "BAGEL")),
    ("Fuel/transport", ("MAVERIK", "SHELL", "CHEVRON", "CIRCLE K", "LOVES", "PILOT", "NAM BE",
                        "NAMBA", "WHITE ROCK", "TOTAVI", "MURPHY", "SPEEDWAY", "PHILLIPS 66",
                        "AUTO ZONE", "O'REILLY", "BOOT", "AUTOZONE", "NAPA", "DISCOUNT TIRE",
                        "Uber", "LYFT", "PARKING")),
    ("Bills/utilities", ("NMGAS", "PNM", "PUBLIC SERVICE", "SPECTRUM", "COMCAST", "XFINITY",
                         "CENTURYLINK", "T-MOBILE", "VERIZON", "AT&T", "CMP", "INSURANCE",
                         "LIBERTY MUTUAL", "STATE FARM", "GEICO", "PROGRESSIVE", "WATER", "CITY OF")),
    ("Subscriptions", ("NETFLIX", "SPOTIFY", "HULU", "DISNEY", "GOOGLE", "DISCORD", "AMAZON PRIME",
                       "APPLE", "PATREON", "CRUNCHYROLL", "YOUTUBE", "PEBBLEHOST", "ELEVENLABS",
                       "OPENROUTER", "NOUS", "OPENAI", "ANTHROPIC", "ICLOUD", "DROPBOX", "AUDIBLE",
                       "MAX.COM", "PEACOCK", "PARAMOUNT")),
    ("Shopping", ("AMAZON", "AMZN", "TARGET", "BEST BUY", "EBAY", "ETSY", "HOME DEPOT", "LOWES",
                  "LOWE'S", "DOLLAR", "ROSS", "TJ MAXX", "MARSHALLS", "BIG LOTS", "BOOT BARN",
                  "WALGREENS", "CVS", "FIVE BELOW")),
    ("Health", ("PHARMACY", "CLINIC", "DENTAL", "MEDICAL", "HIMS", "HERS", "PRESCRIPTION", "LAB")),
    ("Pets", ("PETCO", "PETSMART", "CHEWY", "VET")),
    ("Cannabis", ("DISPENSARY", "CANNABIS", "ULTRA HEALTH", "RIO GRANDE", "PURPLE")),
    ("Alcohol", ("LIQUOR", "WINE", "BEER", "TOTAL WINE", "BEVMO", "BREW")),
    ("Gaming", ("STEAM", "PLAYSTATION", "XBOX", "NINTENDO", "RIOT", "EPIC GAMES", "BATTLE.NET")),
    ("Fees/interest", ("SERVICE CHARGE", "OVERDRAFT", "FEE", "INTEREST", "AFFIRM", "KLARNA", "AFTERPAY")),
    ("Travel", ("SOUTHWES", "HOTEL", "AIRBNB", "DELTA", "UNITED", "AMTRAK")),
    ("Cash", ("ATM", "WITHDRAWAL")),
]


def money(s):
    s = (s or "").strip().replace("$", "").replace(",", "")
    if not s:
        return 0.0
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    try:
        v = float(s)
    except ValueError:
        return 0.0
    return -v if neg else v


def parse_date(s):
    s = (s or "").strip()
    for fmt in ("%m/%d/%Y", "%m/%d/%y", "%Y-%m-%d", "%m-%d-%Y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def categorize(desc):
    u = desc.upper()
    for word in ("INTEREST", "FEE"):
        pass
    for name, keys in CATS:
        for k in keys:
            if k.upper() in u:
                return name
    if any(k in u for k in INTERNAL):
        return "Internal/transfer"
    return "Other"


def merchant(desc):
    s = re.sub(r"^Pre auth\s+", "", desc.strip(), flags=re.I)
    s = re.split(r"\s*(?:POS |DBT CRD|DBT|CRD |WEB PYMT|WEB|PPD|ACH|C#\d+|LOC:)", s)[0]
    s = re.sub(r"[#*]+\S*", "", s)
    s = re.sub(r"\d{2}/\d{2}/\d{2,4}", "", s)
    s = re.sub(r"\s+", " ", s).strip(" -")
    return s[:32].title()


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        cols = {c.strip().lower(): c for c in (reader.fieldnames or [])}

        def col(*names):
            for n in names:
                if n in cols:
                    return cols[n]
            return None

        date_c = col("post date", "date", "transaction date", "posted date")
        desc_c = col("description", "memo", "details", "payee")
        debit_c = col("debit", "withdrawal", "debit amount")
        credit_c = col("credit", "deposit", "credit amount")
        amount_c = col("amount")
        acct_c = col("account number", "account")
        if not (date_c and desc_c and (debit_c or credit_c or amount_c)):
            raise SystemExit(f"could not find date/description/amount columns in {reader.fieldnames}")

        rows = []
        for r in reader:
            d = parse_date(r.get(date_c, ""))
            if d is None:
                continue
            desc = (r.get(desc_c) or "").strip()
            if debit_c or credit_c:
                debit = money(r.get(debit_c)) if debit_c else 0.0
                credit = money(r.get(credit_c)) if credit_c else 0.0
            else:
                v = money(r.get(amount_c))
                debit, credit = (v, 0.0) if v < 0 else (0.0, v)
            rows.append({"date": d, "desc": desc, "debit": abs(debit), "credit": abs(credit),
                         "acct": (r.get(acct_c) if acct_c else "") or ""})
    rows.sort(key=lambda r: r["date"])
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--year", type=int, default=None)
    args = ap.parse_args()

    rows = load(args.csv)
    if not rows:
        raise SystemExit("no dated rows parsed")

    print(f"rows: {len(rows)}   period: {rows[0]['date']} -> {rows[-1]['date']}")
    accts = sorted({r["acct"] for r in rows if r["acct"]})
    if accts:
        print("accounts:", ", ".join(accts))

    year = args.year or rows[-1]["date"].year
    sel = [r for r in rows if r["date"].year == year]
    if not sel:
        raise SystemExit(f"no rows in {year}")

    months = collections.defaultdict(lambda: {"in": 0.0, "out": 0.0})
    for r in sel:
        m = months[r["date"].month]
        if r["credit"] and categorize(r["desc"]) != "Internal/transfer":
            m["in"] += r["credit"]
        if r["debit"] and categorize(r["desc"]) != "Internal/transfer":
            m["out"] += r["debit"]

    print(f"\n{year}: in / out / net (internal transfers excluded)")
    for m in sorted(months):
        i, o = months[m]["in"], months[m]["out"]
        print(f"  {m:02d}  in {i:9.2f}   out {o:9.2f}   net {i - o:9.2f}")

    cats = collections.Counter()
    for r in sel:
        if r["debit"]:
            cats[categorize(r["desc"])] += r["debit"]
    print("\nspend by category")
    for name, total in cats.most_common():
        print(f"  {total:10.2f}  {name}")

    groups = collections.defaultdict(list)
    for r in sel:
        if r["debit"] and categorize(r["desc"]) not in (
                "Internal/transfer", "Groceries", "Restaurants", "Fuel/transport", "Cash"):
            groups[merchant(r["desc"])].append((r["date"], r["debit"]))

    last_seen = rows[-1]["date"]
    rec = []
    for name, xs in groups.items():
        xs.sort()
        if len(xs) < 2:
            continue
        gaps = [(xs[i + 1][0] - xs[i][0]).days for i in range(len(xs) - 1)]
        gap = statistics.median(gaps)
        if 24 <= gap <= 38 or 5 <= gap <= 9:
            active = (last_seen - xs[-1][0]).days <= 45
            rec.append((sum(a for _, a in xs), name, len(xs), statistics.median([a for _, a in xs]),
                        gap, xs[-1][0], active))

    print("\nrecurring candidates")
    for total, name, n, typical, gap, last, active in sorted(rec, reverse=True):
        print(f"  {total:8.2f}  n={n:<2d} ~{typical:6.2f} every {gap:2.0f}d  last {last}  "
              f"{'ACTIVE' if active else 'stopped'}  {name}")


if __name__ == "__main__":
    sys.exit(main())
