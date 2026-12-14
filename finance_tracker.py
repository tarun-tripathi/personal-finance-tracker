"""Personal Finance Tracker.

A command-line utility for recording income and expenses with accurate
money arithmetic.

Concepts practised:
  * strict type casting and validation of user input (str -> Decimal / date)
  * Decimal arithmetic instead of float, so totals are exact to the paisa
  * shallow vs deep copy (see ``Tracker.view`` and ``Tracker.simulate_expense``)
  * file handling with the csv module
"""
import copy
import csv
import os
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

DATA_FILE = "transactions.csv"
FIELDS = ["date", "kind", "category", "amount", "note"]
TWO_PLACES = Decimal("0.01")
KINDS = ("income", "expense")


# ---------------------------------------------------------------- casting --
def to_money(value):
    """Cast any user-supplied value to a positive Decimal rounded to 2 places."""
    if isinstance(value, bool):
        raise TypeError("Amount cannot be a boolean")
    try:
        amount = Decimal(str(value).strip().replace(",", ""))
    except InvalidOperation:
        raise ValueError(f"'{value}' is not a valid amount") from None
    if not amount.is_finite():
        raise ValueError(f"'{value}' is not a valid amount")
    amount = amount.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")
    return amount


def to_date(value=None):
    """Cast a 'YYYY-MM-DD' string (or date) to a date. None means today."""
    if value is None or value == "":
        return date.today()
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"'{value}' is not a date in YYYY-MM-DD format") from None


def make_transaction(kind, amount, category, note="", when=None):
    """Build a validated transaction dictionary with correctly typed fields."""
    kind = str(kind).strip().lower()
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    category = str(category).strip().title()
    if not category:
        raise ValueError("category cannot be empty")
    return {
        "date": to_date(when),
        "kind": kind,
        "category": category,
        "amount": to_money(amount),
        "note": str(note).strip(),
    }


# ---------------------------------------------------------------- tracker --
class Tracker:
    def __init__(self, filename=DATA_FILE):
        self.filename = filename
        self.transactions = []
        self.load()

    # -- core operations
    def add(self, kind, amount, category, note="", when=None):
        txn = make_transaction(kind, amount, category, note, when)
        self.transactions.append(txn)
        self.save()
        return txn

    def total(self, kind):
        return sum((t["amount"] for t in self.transactions if t["kind"] == kind), Decimal("0.00"))

    def balance(self, transactions=None):
        txns = self.transactions if transactions is None else transactions
        income = sum((t["amount"] for t in txns if t["kind"] == "income"), Decimal("0.00"))
        expense = sum((t["amount"] for t in txns if t["kind"] == "expense"), Decimal("0.00"))
        return income - expense

    def by_category(self, kind="expense"):
        totals = {}
        for t in self.transactions:
            if t["kind"] == kind:
                totals[t["category"]] = totals.get(t["category"], Decimal("0.00")) + t["amount"]
        return dict(sorted(totals.items(), key=lambda item: item[1], reverse=True))

    # -- copy semantics
    def view(self):
        """Shallow copy: a new list, but the SAME transaction dicts inside.

        Safe for sorting/filtering the list; editing a dict would change the
        original data too.
        """
        return copy.copy(self.transactions)

    def simulate_expense(self, amount, category):
        """Deep copy: what would my balance be after this expense?

        The deep copy is completely independent, so the real data is untouched.
        """
        sandbox = copy.deepcopy(self.transactions)
        sandbox.append(make_transaction("expense", amount, category))
        return self.balance(sandbox)

    # -- persistence
    def save(self):
        with open(self.filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            for t in self.transactions:
                row = dict(t)
                row["date"] = t["date"].isoformat()
                row["amount"] = str(t["amount"])
                writer.writerow(row)

    def load(self):
        self.transactions = []
        if not os.path.exists(self.filename):
            return
        with open(self.filename, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                self.transactions.append(
                    make_transaction(row["kind"], row["amount"], row["category"], row["note"], row["date"])
                )


# -------------------------------------------------------------------- CLI --
def money(value):
    return f"Rs {value:,.2f}"


def print_summary(tracker):
    print("\n--- Summary ---")
    print(f"Total income  : {money(tracker.total('income'))}")
    print(f"Total expenses: {money(tracker.total('expense'))}")
    print(f"Balance       : {money(tracker.balance())}")
    breakdown = tracker.by_category()
    if breakdown:
        print("\nSpending by category:")
        for category, amount in breakdown.items():
            print(f"  {category:<15} {money(amount)}")


def print_transactions(tracker):
    print("\n--- Transactions (newest first) ---")
    rows = sorted(tracker.view(), key=lambda t: t["date"], reverse=True)
    if not rows:
        print("No transactions yet.")
    for t in rows:
        sign = "+" if t["kind"] == "income" else "-"
        print(f"{t['date']}  {sign}{money(t['amount']):>14}  {t['category']:<14} {t['note']}")


def ask_transaction(tracker, kind):
    try:
        amount = input("Amount: ")
        category = input("Category (e.g. Salary, Food, Rent): ")
        note = input("Note (optional): ")
        when = input("Date YYYY-MM-DD (blank = today): ")
        txn = tracker.add(kind, amount, category, note, when)
        print(f"Saved {kind}: {money(txn['amount'])} under {txn['category']}.")
    except (ValueError, TypeError) as err:
        print(f"Could not save: {err}")


def main():
    tracker = Tracker()
    menu = (
        "\n=== Personal Finance Tracker ===\n"
        "1. Add income\n2. Add expense\n3. Summary\n4. List transactions\n"
        "5. What if I spend...? (simulation)\n6. Exit\n"
    )
    while True:
        print(menu)
        choice = input("Choose an option: ").strip()
        if choice == "1":
            ask_transaction(tracker, "income")
        elif choice == "2":
            ask_transaction(tracker, "expense")
        elif choice == "3":
            print_summary(tracker)
        elif choice == "4":
            print_transactions(tracker)
        elif choice == "5":
            try:
                result = tracker.simulate_expense(input("Planned amount: "), input("Category: "))
                print(f"Balance after that expense would be {money(result)} (nothing was saved).")
            except (ValueError, TypeError) as err:
                print(f"Could not simulate: {err}")
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
