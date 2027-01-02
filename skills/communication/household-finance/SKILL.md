---
name: household-finance
description: "Use when analyzing Tyler's money: budgets, bank data, bills."
version: 1.0.0
author: Vesper
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [household, money, budget, banking, statements, subscriptions]
    category: communication
---

# Household finance — the actual numbers

## When to use

- "Where is all the money going?", a budget reality check, an affordability question (rent, a move, a purchase), a subscription audit.
- He has exported bank data, or asks how to export it.
- Before offering any opinion about household money.

## How to talk about it

- **Answer the exact question first.** If he asks which subscriptions are still charging, the list comes first; the wider diagnosis comes after, or not at all.
- **Check his math before arguing with it.** He usually has done the arithmetic. "It worked with a few hundred left over" is often true of an earlier period and false of the current one — show both halves instead of calling him wrong.
- **Numbers, no shame.** A shortfall is a change in the math, not a character flaw, and saying so is the useful part.
- **Adora's spending is not a case to build.** Name a pattern once and plainly (e.g. he skips meals so she can eat), then aim at a fix that does not require her to change.
- Financial data never leaves the DM, and never ask for bank credentials — only an exported file.

## Getting the data

- **Camden National Bank:** export exists only on the desktop site, not the app — Account Details → Export → Spreadsheet (CSV/XLS), OFX/QFX also fine. On a phone, request "Desktop site" in the browser.
- **Fallback:** Services → Statements → monthly PDFs (24 months back); they can be read directly.
- Exports often span years and more than one city or era. Scope to the window that answers the question before drawing conclusions.

## Procedure

1. **Parse** — dates (`m/d/Y`), debits/credits with commas stripped, sort ascending. Check the row count and the date range printed on line one; an unexpected range is the first finding.
2. **Strip internal transfers before summing anything.** Roundup Savings, Funds Transfer via Mobile, CARDMEMBER/ELAN payments, checking deposits/withdrawals, Venmo cashouts. A checking account is a pass-through; without this step every total is meaningless.
3. **Classify** descriptions into spending buckets (fuel, bills, subs, shopping, health, pets, cannabis, gaming, fees, travel, cash, rent). Keyword map in `scripts/statement_summary.py`.
4. **Monthly table: in / out / net.** Biweekly payroll makes raw monthly totals swing with 2 vs 3 paychecks — compare per-check amounts or half-year averages, not single months.
5. **Recurring charges:** normalize merchant names, group, and take the median gap between charges — 24–38 days is monthly, 5–9 is weekly. Report count, typical amount, last date, and whether it is still active.
6. **Conclude with what changed:** income line, fixed cost, or one-off — then the smallest real lever. Subscriptions are almost never the cause of a monthly shortfall.

## Pitfalls

- **Card descriptors mangle merchants.** `Pre auth`, `DBT CRD 1234 12/03/26`, trailing city/state, and store numbers make every charge look unique. Normalize before grouping or recurring detection finds nothing.
- **Add-ons bill separately.** A Prime Video channel is its own charge beside Prime; Discord Nitro often runs through Google Play; old plans linger after a switch (a $9.99 YouTube line and a $16.87 one can coexist).
- **Monthly average lies for quarterly billing.** A prescription refill every ~80 days is not a monthly subscription — say both the cycle and the monthly equivalent.
- **A canceled subscription can bill once more.** If he canceled this week, the current month's charges may already have posted; tell him to confirm each account says canceled rather than assuming.
- **Split income from spending before diagnosing.** Halve the period and average each line separately: spending flat while income falls means the lever is hours/pay, not thrift. A shrinking paycheck from the same employer is the clearest signal — compare per-check amounts, not monthly totals that swing with a third payday.
- **The visible account is not the whole picture.** Credit-card payments show as transfers; the card's own spending lives elsewhere. State what the data cannot see.
- **Rent changes are the biggest fixed-cost event** — check for a move-in month with a double payment (first month plus deposit) before reading that month as overspending.
- **Some subscriptions are infrastructure, not entertainment.** ElevenLabs is Vesper's voice; Nous is the provider this assistant runs on. Canceling them is legitimate, but say what stops working in the same breath, so it is not discovered sideways later.

## Script

`scripts/statement_summary.py <export.csv> [--year YYYY]` — stdlib only. Prints the period, monthly in/out with internal transfers excluded, category totals, and recurring-charge candidates. Adapt the keyword map for a new bank; verify the column names it detects before trusting the totals.
