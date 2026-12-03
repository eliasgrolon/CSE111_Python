import csv
import json
from datetime import datetime
from pathlib import Path

FIELDNAMES = ["date", "type", "category", "amount", "description"]


def load_transactions(filepath: str | Path) -> list[dict]:
    """Load transactions from a CSV file and return a list of normalized dicts."""
    path = Path(filepath)
    if not path.exists():
        return []

    transactions: list[dict] = []
    with path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                tx_type = row["type"].strip().lower()
                if tx_type not in ("income", "expense"):
                    continue
                amount = float(row["amount"])
                if amount < 0:
                    continue
                transactions.append(
                    {
                        "date": row["date"].strip(),
                        "type": tx_type,
                        "category": row["category"].strip().title(),
                        "amount": round(amount, 2),
                        "description": row.get("description", "").strip(),
                    }
                )
            except (KeyError, ValueError, TypeError):
                # Skip malformed rows safely
                continue
    return transactions


def append_transaction(filepath: str | Path, transaction: dict) -> dict:
    """Validate and append a single transaction dictionary to a CSV file."""
    tx_type = str(transaction["type"]).strip().lower()
    if tx_type not in ("income", "expense"):
        raise ValueError("Transaction type must be 'income' or 'expense'.")

    amount = round(float(transaction["amount"]), 2)
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    date_str = str(transaction.get("date") or datetime.now().strftime("%Y-%m-%d")).strip()
    datetime.strptime(date_str, "%Y-%m-%d")

    category = str(transaction["category"]).strip().title()
    if not category:
        raise ValueError("Category cannot be empty.")

    description = str(transaction.get("description", "")).strip()

    record = {
        "date": date_str,
        "type": tx_type,
        "category": category,
        "amount": amount,
        "description": description,
    }

    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    file_exists = path.exists() and path.stat().st_size > 0

    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        writer.writerow(record)

    return record


def calculate_category_totals(
    transactions: list[dict], tx_type: str = "expense"
) -> dict[str, float]:
    """Return total amounts grouped by category for 'expense', 'income', or 'all'."""
    normalized_type = tx_type.strip().lower()
    totals: dict[str, float] = {}

    for tx in transactions:
        current_type = tx["type"].strip().lower()
        if normalized_type != "all" and current_type != normalized_type:
            continue
        category = tx["category"].strip().title()
        amount = float(tx["amount"])
        totals[category] = round(totals.get(category, 0.0) + amount, 2)

    return totals


def calculate_net_balance(transactions: list[dict]) -> dict[str, float]:
    """Calculate total income, total expenses, and net balance."""
    total_income = 0.0
    total_expenses = 0.0

    for tx in transactions:
        tx_type = tx["type"].strip().lower()
        amount = float(tx["amount"])
        if tx_type == "income":
            total_income += amount
        elif tx_type == "expense":
            total_expenses += amount

    total_income = round(total_income, 2)
    total_expenses = round(total_expenses, 2)
    net_balance = round(total_income - total_expenses, 2)

    return {
        "income": total_income,
        "expenses": total_expenses,
        "net_balance": net_balance,
    }


def check_budget_alerts(
    transactions: list[dict], monthly_limits: dict[str, float], month: str | None = None
) -> list[dict]:
    """
    Check expense totals by category (optionally filtered by 'YYYY-MM')
    against monthly budget limits and return alert records.
    """
    filtered_txs = []
    for tx in transactions:
        if tx["type"].strip().lower() != "expense":
            continue
        if month and not str(tx["date"]).startswith(month):
            continue
        filtered_txs.append(tx)

    expense_totals = calculate_category_totals(filtered_txs, tx_type="expense")
    alerts: list[dict] = []

    for category, limit in monthly_limits.items():
        norm_cat = category.strip().title()
        limit_val = round(float(limit), 2)
        spent = round(expense_totals.get(norm_cat, 0.0), 2)
        exceeded = spent > limit_val
        difference = round(spent - limit_val, 2)

        alerts.append(
            {
                "category": norm_cat,
                "spent": spent,
                "limit": limit_val,
                "exceeded": exceeded,
                "difference": difference,
            }
        )

    return alerts


def format_summary_report(
    transactions: list[dict],
    monthly_limits: dict[str, float] | None = None,
    month: str | None = None,
) -> str:
    """Generate a clean text summary report of balance, categories, and budget alerts."""
    balance = calculate_net_balance(transactions)
    expense_totals = calculate_category_totals(transactions, tx_type="expense")
    income_totals = calculate_category_totals(transactions, tx_type="income")

    lines = [
        "=" * 54,
        "PERSONAL BUDGET & EXPENSE SUMMARY REPORT",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 54,
        f"Total Income : ${balance['income']:10.2f}",
        f"Total Expense: ${balance['expenses']:10.2f}",
        f"Net Balance  : ${balance['net_balance']:10.2f}",
        "-" * 54,
        "EXPENSES BY CATEGORY:",
    ]

    if expense_totals:
        for cat, total in sorted(expense_totals.items()):
            lines.append(f"  - {cat:<20} ${total:10.2f}")
    else:
        lines.append("  (No expenses recorded)")

    lines.append("-" * 54)
    lines.append("INCOME BY CATEGORY:")
    if income_totals:
        for cat, total in sorted(income_totals.items()):
            lines.append(f"  - {cat:<20} ${total:10.2f}")
    else:
        lines.append("  (No income recorded)")

    if monthly_limits:
        lines.append("-" * 54)
        period_label = month if month else "All Time"
        lines.append(f"BUDGET ALERTS ({period_label}):")
        alerts = check_budget_alerts(transactions, monthly_limits, month=month)
        for alert in alerts:
            if alert["exceeded"]:
                status = f"OVER BUDGET (+${alert['difference']:.2f})"
            else:
                remaining = abs(alert["difference"])
                status = f"OK (${remaining:.2f} left)"
            lines.append(
                f"  - {alert['category']:<16} Spent: ${alert['spent']:8.2f} / "
                f"Limit: ${alert['limit']:8.2f} -> {status}"
            )

    lines.append("=" * 54)
    return "\n".join(lines)


def export_to_json(transactions: list[dict], output_path: str | Path) -> Path:
    """Export transactions and computed summary to a JSON file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "exported_at": datetime.now().isoformat(timespec="seconds"),
        "summary": calculate_net_balance(transactions),
        "expenses_by_category": calculate_category_totals(transactions, "expense"),
        "income_by_category": calculate_category_totals(transactions, "income"),
        "transactions": transactions,
    }
    with path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)
    return path


def export_summary_csv(
    transactions: list[dict],
    output_path: str | Path,
    monthly_limits: dict[str, float] | None = None,
) -> Path:
    """Export a category-level summary table to a CSV file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    expense_totals = calculate_category_totals(transactions, "expense")
    income_totals = calculate_category_totals(transactions, "income")
    limits = {k.strip().title(): float(v) for k, v in (monthly_limits or {}).items()}

    all_categories = sorted(set(expense_totals.keys()) | set(income_totals.keys()) | set(limits.keys()))

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["category", "income", "expense", "budget_limit", "over_budget"],
        )
        writer.writeheader()
        for cat in all_categories:
            inc = round(income_totals.get(cat, 0.0), 2)
            exp = round(expense_totals.get(cat, 0.0), 2)
            lim = limits.get(cat, "")
            over = (exp > lim) if lim != "" else False
            writer.writerow(
                {
                    "category": cat,
                    "income": inc,
                    "expense": exp,
                    "budget_limit": lim,
                    "over_budget": over,
                }
            )
    return path


def get_valid_transaction_input() -> dict:
    """Prompt the user in console for valid transaction fields and return a dict."""
    while True:
        tx_type = input("Type (income / expense): ").strip().lower()
        if tx_type in ("income", "expense"):
            break
        print("Invalid type. Please enter 'income' or 'expense'.")

    while True:
        date_str = input("Date (YYYY-MM-DD, blank for today): ").strip()
        if not date_str:
            date_str = datetime.now().strftime("%Y-%m-%d")
            break
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            break
        except ValueError:
            print("Invalid date format. Use YYYY-MM-DD.")

    while True:
        category = input("Category (e.g., Food, Rent, Salary): ").strip().title()
        if category:
            break
        print("Category cannot be empty.")

    while True:
        raw_amount = input("Amount: ").strip()
        try:
            amount = float(raw_amount)
            if amount > 0:
                break
            print("Amount must be greater than zero.")
        except ValueError:
            print("Please enter a valid number.")

    description = input("Description (optional): ").strip()

    return {
        "date": date_str,
        "type": tx_type,
        "category": category,
        "amount": round(amount, 2),
        "description": description,
    }


def main() -> None:
    data_file = Path("transactions.csv")
    default_limits = {
        "Food": 400.0,
        "Housing": 1200.0,
        "Transport": 200.0,
        "Entertainment": 150.0,
    }

    while True:
        print("\n--- Personal Budget & Expense Tracker ---")
        print("1. Add transaction")
        print("2. View summary report & budget alerts")
        print("3. Export report to JSON and CSV")
        print("4. Launch Tkinter GUI")
        print("5. Exit")

        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            try:
                tx = get_valid_transaction_input()
                append_transaction(data_file, tx)
                print("Transaction saved successfully.")
            except (ValueError, OSError) as exc:
                print(f"Error saving transaction: {exc}")

        elif choice == "2":
            txs = load_transactions(data_file)
            print("\n" + format_summary_report(txs, monthly_limits=default_limits))

        elif choice == "3":
            txs = load_transactions(data_file)
            json_path = export_to_json(txs, "exports/budget_summary.json")
            csv_path = export_summary_csv(txs, "exports/category_summary.csv", default_limits)
            print(f"Exported JSON to: {json_path}")
            print(f"Exported CSV to : {csv_path}")

        elif choice == "4":
            try:
                from budget_gui import launch_gui
                launch_gui(data_file=data_file, monthly_limits=default_limits)
            except ImportError as exc:
                print(f"Could not load GUI: {exc}")

        elif choice == "5":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please select 1-5.")


if __name__ == "__main__":
    main()