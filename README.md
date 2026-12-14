# Personal Finance Tracker

A command-line utility for recording income and expenses with **exact money arithmetic**. Built in plain Python with no external dependencies.

## Features

- Add income and expenses with category, note and date
- Strict input validation: bad amounts, negative values and wrong date formats are rejected with a clear message
- Summary of total income, total expenses and balance, plus spending by category
- "What if I spend...?" simulation that never touches your saved data
- Data saved to a CSV file and reloaded on the next run

## Concepts demonstrated

| Concept | Where |
|:--|:--|
| Type casting and validation | `to_money()` and `to_date()` turn raw text into `Decimal` and `date` |
| Accurate arithmetic | `Decimal` instead of `float`, so `0.1 + 0.2` is exactly `0.30` |
| Shallow copy | `Tracker.view()` returns a new list that shares the same transaction dicts |
| Deep copy | `Tracker.simulate_expense()` works on a fully independent copy |
| File handling | `csv.DictWriter` and `csv.DictReader` for saving and loading |

## Run it

```bash
python finance_tracker.py
```

Requires Python 3.8 or newer. Your data is stored in `transactions.csv` next to the script.

## Run the tests

```bash
python -m unittest -v
```

## Example session

```
=== Personal Finance Tracker ===
1. Add income
2. Add expense
3. Summary
4. List transactions
5. What if I spend...? (simulation)
6. Exit

Choose an option: 3

--- Summary ---
Total income  : Rs 50,000.00
Total expenses: Rs 1,200.50
Balance       : Rs 48,799.50
```

## Project structure

```
finance_tracker.py        application code
test_finance_tracker.py   unit tests
transactions.csv          created on first run
```
