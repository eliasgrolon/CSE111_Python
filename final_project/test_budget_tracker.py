import pytest

from budget_tracker import (
    append_transaction,
    calculate_category_totals,
    calculate_net_balance,
    check_budget_alerts,
    format_summary_report,
    load_transactions,
)


@pytest.fixture
def sample_transactions() -> list[dict]:
    return [
        {"date": "2026-12-01", "type": "income", "category": "Salary", "amount": 2500.0, "description": "Paycheck"},
        {"date": "2026-12-02", "type": "expense", "category": "Food", "amount": 120.5, "description": "Groceries"},
        {"date": "2026-12-03", "type": "expense", "category": "Food", "amount": 320.0, "description": "Dining"},
        {"date": "2026-12-04", "type": "expense", "category": "Transport", "amount": 85.0, "description": "Transit"},
        {"date": "2026-11-15", "type": "expense", "category": "Food", "amount": 500.0, "description": "November groceries"},
    ]


def test_calculate_category_totals(sample_transactions: list[dict]) -> None:
    expense_totals = calculate_category_totals(sample_transactions, tx_type="expense")
    assert expense_totals["Food"] == pytest.approx(940.5)
    assert expense_totals["Transport"] == pytest.approx(85.0)
    assert "Salary" not in expense_totals

    income_totals = calculate_category_totals(sample_transactions, tx_type="income")
    assert income_totals == {"Salary": 2500.0}


def test_calculate_net_balance(sample_transactions: list[dict]) -> None:
    balance = calculate_net_balance(sample_transactions)
    assert balance["income"] == pytest.approx(2500.0)
    assert balance["expenses"] == pytest.approx(1025.5)
    assert balance["net_balance"] == pytest.approx(1474.5)


def test_check_budget_alerts(sample_transactions: list[dict]) -> None:
    limits = {"Food": 400.0, "Transport": 100.0, "Entertainment": 150.0}

    # December 2026 Food is 120.5 + 320.0 = 440.5 -> over limit of 400.0
    dec_alerts = {a["category"]: a for a in check_budget_alerts(sample_transactions, limits, month="2026-12")}
    assert dec_alerts["Food"]["exceeded"] is True
    assert dec_alerts["Food"]["spent"] == pytest.approx(440.5)
    assert dec_alerts["Food"]["difference"] == pytest.approx(40.5)

    assert dec_alerts["Transport"]["exceeded"] is False
    assert dec_alerts["Transport"]["spent"] == pytest.approx(85.0)

    assert dec_alerts["Entertainment"]["exceeded"] is False
    assert dec_alerts["Entertainment"]["spent"] == pytest.approx(0.0)


def test_append_and_load_csv(tmp_path) -> None:
    csv_file = tmp_path / "test_tx.csv"
    append_transaction(
        csv_file,
        {
            "date": "2026-12-03",
            "type": "expense",
            "category": "books",
            "amount": 29.99,
            "description": "Python book",
        },
    )
    loaded = load_transactions(csv_file)
    assert len(loaded) == 1
    assert loaded[0]["category"] == "Books"
    assert loaded[0]["amount"] == pytest.approx(29.99)


def test_format_summary_report(sample_transactions: list[dict]) -> None:
    report = format_summary_report(sample_transactions, monthly_limits={"Food": 400.0}, month="2026-12")
    assert "PERSONAL BUDGET & EXPENSE SUMMARY REPORT" in report
    assert "Net Balance" in report
    assert "OVER BUDGET" in report