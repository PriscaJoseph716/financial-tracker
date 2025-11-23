import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import pandas as pd
from collections import defaultdict
import os


class FinancialTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Personal Financial Tracker")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')

        # Data storage
        self.transactions = []
        self.budget_limits = {}
        self.categories = [
            "Food & Dining", "Transportation", "Shopping", "Entertainment",
            "Bills & Utilities", "Healthcare", "Education", "Travel",
            "Investments", "Salary", "Freelance", "Other Income", "Other Expense"
        ]

        # Load existing data
        self.load_data()

        # Create UI
        self.create_ui()

        # Update displays
        self.update_transaction_list()
        self.update_summary()
        self.update_charts()

    def create_ui(self):
        # Create main frames
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left panel - Input and controls
        left_frame = ttk.LabelFrame(main_frame, text="Transaction Management", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        # Right panel - Visualization and summary
        right_frame = ttk.LabelFrame(main_frame, text="Financial Overview", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # Transaction input form
        input_frame = ttk.Frame(left_frame)
        input_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(input_frame, text="Type:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.transaction_type = tk.StringVar(value="Expense")
        type_combo = ttk.Combobox(input_frame, textvariable=self.transaction_type,
                                  values=["Income", "Expense"], state="readonly", width=15)
        type_combo.grid(row=0, column=1, sticky=tk.W, pady=5)
        type_combo.bind('<<ComboboxSelected>>', self.on_type_change)

        ttk.Label(input_frame, text="Amount:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5))
        self.amount_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.amount_var, width=15).grid(row=1, column=1, sticky=tk.W, pady=5)

        ttk.Label(input_frame, text="Category:").grid(row=2, column=0, sticky=tk.W, padx=(0, 5))
        self.category_var = tk.StringVar(value=self.categories[0])
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var,
                                           values=self.categories, state="readonly", width=15)
        self.category_combo.grid(row=2, column=1, sticky=tk.W, pady=5)

        ttk.Label(input_frame, text="Description:").grid(row=3, column=0, sticky=tk.W, padx=(0, 5))
        self.description_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.description_var, width=15).grid(row=3, column=1, sticky=tk.W, pady=5)

        ttk.Label(input_frame, text="Date:").grid(row=4, column=0, sticky=tk.W, padx=(0, 5))
        self.date_var = tk.StringVar(value=datetime.datetime.now().strftime("%Y-%m-%d"))
        ttk.Entry(input_frame, textvariable=self.date_var, width=15).grid(row=4, column=1, sticky=tk.W, pady=5)

        # Buttons
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=10)

        ttk.Button(button_frame, text="Add Transaction",
                   command=self.add_transaction).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Set Budget Alert",
                   command=self.set_budget_alert).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Generate Report",
                   command=self.generate_monthly_report).pack(side=tk.LEFT, padx=(5, 0))

        # Transaction list
        list_frame = ttk.LabelFrame(left_frame, text="Recent Transactions")
        list_frame.pack(fill=tk.BOTH, expand=True)

        # Treeview for transactions
        columns = ("Date", "Type", "Category", "Description", "Amount")
        self.transaction_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)

        for col in columns:
            self.transaction_tree.heading(col, text=col)
            self.transaction_tree.column(col, width=100)

        self.transaction_tree.pack(fill=tk.BOTH, expand=True)

        # Delete transaction button
        ttk.Button(list_frame, text="Delete Selected",
                   command=self.delete_transaction).pack(pady=5)

        # Summary section in right panel
        summary_frame = ttk.Frame(right_frame)
        summary_frame.pack(fill=tk.X, pady=(0, 10))

        self.summary_text = tk.Text(summary_frame, height=8, width=50)
        self.summary_text.pack(fill=tk.BOTH, expand=True)

        # Charts frame
        charts_frame = ttk.Frame(right_frame)
        charts_frame.pack(fill=tk.BOTH, expand=True)

        # Create matplotlib figure
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, charts_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def on_type_change(self, event=None):
        # Update categories based on transaction type
        if self.transaction_type.get() == "Income":
            income_categories = [cat for cat in self.categories if "Income" in cat or cat in ["Salary", "Freelance"]]
            self.category_combo['values'] = income_categories
            if self.category_var.get() not in income_categories:
                self.category_var.set(income_categories[0])
        else:
            expense_categories = [cat for cat in self.categories if
                                  "Income" not in cat and cat not in ["Salary", "Freelance"]]
            self.category_combo['values'] = expense_categories
            if self.category_var.get() not in expense_categories:
                self.category_var.set(expense_categories[0])

    def add_transaction(self):
        try:
            amount = float(self.amount_var.get())
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be positive")
                return

            transaction = {
                'date': self.date_var.get(),
                'type': self.transaction_type.get(),
                'category': self.category_var.get(),
                'description': self.description_var.get(),
                'amount': amount,
                'timestamp': datetime.datetime.now().isoformat()
            }

            self.transactions.append(transaction)
            self.save_data()
            self.update_transaction_list()
            self.update_summary()
            self.update_charts()
            self.check_budget_alerts()

            # Clear form
            self.amount_var.set("")
            self.description_var.set("")

            messagebox.showinfo("Success", "Transaction added successfully!")

        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

    def delete_transaction(self):
        selected = self.transaction_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a transaction to delete")
            return

        if messagebox.askyesno("Confirm", "Are you sure you want to delete this transaction?"):
            index = int(selected[0]) - 1
            if 0 <= index < len(self.transactions):
                del self.transactions[index]
                self.save_data()
                self.update_transaction_list()
                self.update_summary()
                self.update_charts()

    def update_transaction_list(self):
        # Clear existing items
        for item in self.transaction_tree.get_children():
            self.transaction_tree.delete(item)

        # Add transactions (show latest first)
        for i, transaction in enumerate(reversed(self.transactions[-50:]), 1):
            amount = f"${transaction['amount']:.2f}"
            if transaction['type'] == 'Expense':
                amount = f"-${transaction['amount']:.2f}"

            self.transaction_tree.insert("", "end", values=(
                transaction['date'],
                transaction['type'],
                transaction['category'],
                transaction['description'],
                amount
            ), iid=str(i))

    def update_summary(self):
        current_month = datetime.datetime.now().strftime("%Y-%m")
        monthly_income = 0
        monthly_expenses = 0

        for transaction in self.transactions:
            if transaction['date'].startswith(current_month):
                if transaction['type'] == 'Income':
                    monthly_income += transaction['amount']
                else:
                    monthly_expenses += transaction['amount']

        total_balance = monthly_income - monthly_expenses

        summary_text = f"""
=== FINANCIAL SUMMARY ({current_month}) ===

Total Income: ${monthly_income:,.2f}
Total Expenses: ${monthly_expenses:,.2f}
Net Balance: ${total_balance:,.2f}

Budget Status:
"""

        # Add budget alerts status
        for category, limit in self.budget_limits.items():
            category_spent = sum(t['amount'] for t in self.transactions
                                 if t['category'] == category and t['type'] == 'Expense'
                                 and t['date'].startswith(current_month))
            remaining = limit - category_spent
            status = "✅ Within budget" if remaining >= 0 else f"❌ Over budget by ${abs(remaining):.2f}"
            summary_text += f"{category}: ${category_spent:.2f} / ${limit:.2f} - {status}\n"

        self.summary_text.delete(1.0, tk.END)
        self.summary_text.insert(1.0, summary_text)

    def update_charts(self):
        self.fig.clear()

        # Get current month data
        current_month = datetime.datetime.now().strftime("%Y-%m")
        month_data = [t for t in self.transactions if t['date'].startswith(current_month)]

        if not month_data:
            ax = self.fig.add_subplot(111)
            ax.text(0.5, 0.5, 'No data available', ha='center', va='center', transform=ax.transAxes)
            self.canvas.draw()
            return

        # Expense by category pie chart
        expense_data = [t for t in month_data if t['type'] == 'Expense']
        if expense_data:
            expense_by_category = defaultdict(float)
            for transaction in expense_data:
                expense_by_category[transaction['category']] += transaction['amount']

            if expense_by_category:
                ax1 = self.fig.add_subplot(121)
                categories = list(expense_by_category.keys())
                amounts = list(expense_by_category.values())

                ax1.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
                ax1.set_title('Expenses by Category')

        # Monthly trend (income vs expenses)
        ax2 = self.fig.add_subplot(122)

        # Get last 6 months data
        months = []
        income_data = []
        expense_data = []

        for i in range(6):
            month = (datetime.datetime.now() - datetime.timedelta(days=30 * i)).strftime("%Y-%m")
            months.insert(0, month)

            month_income = sum(t['amount'] for t in self.transactions
                               if t['date'].startswith(month) and t['type'] == 'Income')
            month_expense = sum(t['amount'] for t in self.transactions
                                if t['date'].startswith(month) and t['type'] == 'Expense')

            income_data.insert(0, month_income)
            expense_data.insert(0, month_expense)

        x = range(len(months))
        width = 0.35

        ax2.bar([i - width / 2 for i in x], income_data, width, label='Income', color='green', alpha=0.7)
        ax2.bar([i + width / 2 for i in x], expense_data, width, label='Expenses', color='red', alpha=0.7)

        ax2.set_xlabel('Month')
        ax2.set_ylabel('Amount ($)')
        ax2.set_title('Income vs Expenses (Last 6 Months)')
        ax2.set_xticks(x)
        ax2.set_xticklabels([m[5:] for m in months])  # Show only month number
        ax2.legend()

        self.fig.tight_layout()
        self.canvas.draw()

    def set_budget_alert(self):
        category = simpledialog.askstring("Set Budget Alert",
                                          "Enter category for budget alert:",
                                          initialvalue=self.category_var.get())
        if category:
            try:
                limit = simpledialog.askfloat("Set Budget Alert",
                                              f"Enter monthly budget limit for {category}:")
                if limit is not None and limit > 0:
                    self.budget_limits[category] = limit
                    self.save_data()
                    self.update_summary()
                    messagebox.showinfo("Success", f"Budget alert set for {category}: ${limit:.2f}")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount")

    def check_budget_alerts(self):
        current_month = datetime.datetime.now().strftime("%Y-%m")

        for category, limit in self.budget_limits.items():
            category_spent = sum(t['amount'] for t in self.transactions
                                 if t['category'] == category and t['type'] == 'Expense'
                                 and t['date'].startswith(current_month))

            if category_spent > limit:
                messagebox.showwarning(
                    "Budget Alert!",
                    f"You have exceeded your budget for {category}!\n"
                    f"Spent: ${category_spent:.2f}\n"
                    f"Budget: ${limit:.2f}\n"
                    f"Over by: ${(category_spent - limit):.2f}"
                )

    def generate_monthly_report(self):
        if not self.transactions:
            messagebox.showinfo("Info", "No transactions to generate report")
            return

        # Ask for month
        month = simpledialog.askstring("Monthly Report",
                                       "Enter month (YYYY-MM):",
                                       initialvalue=datetime.datetime.now().strftime("%Y-%m"))
        if not month:
            return

        # Filter transactions for the month
        month_transactions = [t for t in self.transactions if t['date'].startswith(month)]

        if not month_transactions:
            messagebox.showinfo("Info", f"No transactions found for {month}")
            return

        # Calculate totals
        total_income = sum(t['amount'] for t in month_transactions if t['type'] == 'Income')
        total_expenses = sum(t['amount'] for t in month_transactions if t['type'] == 'Expense')
        net_balance = total_income - total_expenses

        # Generate report text
        report = f"MONTHLY FINANCIAL REPORT - {month}\n"
        report += "=" * 50 + "\n\n"
        report += f"Total Income: ${total_income:,.2f}\n"
        report += f"Total Expenses: ${total_expenses:,.2f}\n"
        report += f"Net Balance: ${net_balance:,.2f}\n\n"

        # Expenses by category
        report += "EXPENSES BY CATEGORY:\n"
        report += "-" * 30 + "\n"
        expenses_by_category = defaultdict(float)
        for transaction in month_transactions:
            if transaction['type'] == 'Expense':
                expenses_by_category[transaction['category']] += transaction['amount']

        for category, amount in sorted(expenses_by_category.items(), key=lambda x: x[1], reverse=True):
            percentage = (amount / total_expenses * 100) if total_expenses > 0 else 0
            report += f"{category}: ${amount:,.2f} ({percentage:.1f}%)\n"

        # Budget analysis
        report += "\nBUDGET ANALYSIS:\n"
        report += "-" * 30 + "\n"
        for category, limit in self.budget_limits.items():
            spent = expenses_by_category.get(category, 0)
            remaining = limit - spent
            status = "Within budget" if remaining >= 0 else "OVER BUDGET"
            report += f"{category}: ${spent:,.2f} / ${limit:,.2f} - {status}\n"

        # Show report
        report_window = tk.Toplevel(self.root)
        report_window.title(f"Monthly Report - {month}")
        report_window.geometry("600x700")

        text_widget = tk.Text(report_window, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(report_window, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)

        text_widget.insert(1.0, report)
        text_widget.config(state=tk.DISABLED)

        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Save to file option
        def save_report():
            filename = f"financial_report_{month}.txt"
            with open(filename, 'w') as f:
                f.write(report)
            messagebox.showinfo("Success", f"Report saved as {filename}")

        ttk.Button(report_window, text="Save Report", command=save_report).pack(pady=10)

    def save_data(self):
        data = {
            'transactions': self.transactions,
            'budget_limits': self.budget_limits
        }
        with open('financial_data.json', 'w') as f:
            json.dump(data, f, indent=2)

    def load_data(self):
        try:
            if os.path.exists('financial_data.json'):
                with open('financial_data.json', 'r') as f:
                    data = json.load(f)
                    self.transactions = data.get('transactions', [])
                    self.budget_limits = data.get('budget_limits', {})
        except Exception as e:
            print(f"Error loading data: {e}")
            self.transactions = []
            self.budget_limits = {}


def main():
    root = tk.Tk()
    app = FinancialTracker(root)
    root.mainloop()


if __name__ == "__main__":
    main()