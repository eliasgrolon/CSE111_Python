import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from datetime import datetime
from pathlib import Path

from budget_tracker import (
    append_transaction,
    export_summary_csv,
    export_to_json,
    format_summary_report,
    load_transactions,
)


def launch_gui(
    data_file: str | Path = "transactions.csv",
    monthly_limits: dict[str, float] | None = None,
) -> None:
    limits = monthly_limits or {"Food": 400.0, "Housing": 1200.0, "Transport": 200.0}
    csv_path = Path(data_file)

    root = tk.Tk()
    root.title("Personal Budget & Expense Tracker")
    root.geometry("760x560")

    form_frame = ttk.LabelFrame(root, text="New Transaction", padding=10)
    form_frame.pack(fill="x", padx=12, pady=8)

    ttk.Label(form_frame, text="Type:").grid(row=0, column=0, sticky="w", padx=4, pady=4)
    type_var = tk.StringVar(value="expense")
    type_combo = ttk.Combobox(
        form_frame, textvariable=type_var, values=["expense", "income"], state="readonly", width=14
    )
    type_combo.grid(row=0, column=1, padx=4, pady=4)

    ttk.Label(form_frame, text="Date (YYYY-MM-DD):").grid(row=0, column=2, sticky="w", padx=4, pady=4)
    date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
    ttk.Entry(form_frame, textvariable=date_var, width=16).grid(row=0, column=3, padx=4, pady=4)

    ttk.Label(form_frame, text="Category:").grid(row=1, column=0, sticky="w", padx=4, pady=4)
    category_var = tk.StringVar(value="Food")
    ttk.Entry(form_frame, textvariable=category_var, width=18).grid(row=1, column=1, padx=4, pady=4)

    ttk.Label(form_frame, text="Amount:").grid(row=1, column=2, sticky="w", padx=4, pady=4)
    amount_var = tk.StringVar()
    ttk.Entry(form_frame, textvariable=amount_var, width=16).grid(row=1, column=3, padx=4, pady=4)

    ttk.Label(form_frame, text="Description:").grid(row=2, column=0, sticky="w", padx=4, pady=4)
    desc_var = tk.StringVar()
    ttk.Entry(form_frame, textvariable=desc_var, width=48).grid(
        row=2, column=1, columnspan=3, sticky="we", padx=4, pady=4
    )

    report_frame = ttk.LabelFrame(root, text="Summary Report & Budget Alerts", padding=10)
    report_frame.pack(fill="both", expand=True, padx=12, pady=6)

    report_text = tk.Text(report_frame, wrap="word", height=16, font=("Consolas", 10))
    report_text.pack(fill="both", expand=True)

    def refresh_report() -> None:
        txs = load_transactions(csv_path)
        report_text.delete("1.0", tk.END)
        report_text.insert(tk.END, format_summary_report(txs, monthly_limits=limits))

    def on_add() -> None:
        try:
            tx = {
                "type": type_var.get(),
                "date": date_var.get(),
                "category": category_var.get(),
                "amount": float(amount_var.get()),
                "description": desc_var.get(),
            }
            append_transaction(csv_path, tx)
            amount_var.set("")
            desc_var.set("")
            refresh_report()
            messagebox.showinfo("Saved", "Transaction added successfully.")
        except Exception as exc:
            messagebox.showerror("Error", f"Could not add transaction:\n{exc}")

    def on_export_json() -> None:
        target = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            initialfile="budget_summary.json",
        )
        if target:
            txs = load_transactions(csv_path)
            export_to_json(txs, target)
            messagebox.showinfo("Exported", f"Saved JSON report to:\n{target}")

    def on_export_csv() -> None:
        target = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="category_summary.csv",
        )
        if target:
            txs = load_transactions(csv_path)
            export_summary_csv(txs, target, monthly_limits=limits)
            messagebox.showinfo("Exported", f"Saved CSV summary to:\n{target}")

    btn_frame = ttk.Frame(root, padding=(12, 4, 12, 10))
    btn_frame.pack(fill="x")

    ttk.Button(btn_frame, text="Add Transaction", command=on_add).pack(side="left", padx=4)
    ttk.Button(btn_frame, text="Refresh Report", command=refresh_report).pack(side="left", padx=4)
    ttk.Button(btn_frame, text="Export JSON", command=on_export_json).pack(side="left", padx=4)
    ttk.Button(btn_frame, text="Export Summary CSV", command=on_export_csv).pack(side="left", padx=4)

    refresh_report()
    root.mainloop()


if __name__ == "__main__":
    launch_gui()