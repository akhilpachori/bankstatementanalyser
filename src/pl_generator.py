"""
Profit & Loss statement generator
"""
from typing import List, Optional, Dict
from datetime import datetime, timedelta
from collections import defaultdict
import pandas as pd
from tabulate import tabulate

from .models import Transaction, PLStatement, TransactionType, Category


class PLGenerator:
    """Generate Profit & Loss statements from transactions"""

    def __init__(self, transactions: List[Transaction]):
        self.transactions = sorted(transactions, key=lambda x: x.date)

    def generate(self, start_date: Optional[datetime] = None,
                end_date: Optional[datetime] = None) -> PLStatement:
        """
        Generate P&L statement for given period

        Args:
            start_date: Start date (inclusive). If None, uses earliest transaction
            end_date: End date (inclusive). If None, uses latest transaction

        Returns:
            PLStatement object
        """
        if not self.transactions:
            raise ValueError("No transactions to generate P&L")

        # Determine date range
        if start_date is None:
            start_date = min(t.date for t in self.transactions)
        if end_date is None:
            end_date = max(t.date for t in self.transactions)

        # Filter transactions by date range
        filtered_transactions = [
            t for t in self.transactions
            if start_date <= t.date <= end_date
        ]

        if not filtered_transactions:
            raise ValueError(f"No transactions found between {start_date} and {end_date}")

        # Calculate totals and categorize
        income_by_category = defaultdict(float)
        expenses_by_category = defaultdict(float)

        for transaction in filtered_transactions:
            category_name = transaction.category.value if transaction.category else "Uncategorized"

            if transaction.transaction_type == TransactionType.INCOME:
                income_by_category[category_name] += transaction.amount
            elif transaction.transaction_type == TransactionType.EXPENSE:
                expenses_by_category[category_name] += transaction.amount

        total_income = sum(income_by_category.values())
        total_expenses = sum(expenses_by_category.values())
        net_profit = total_income + total_expenses  # expenses are negative

        return PLStatement(
            period_start=start_date,
            period_end=end_date,
            total_income=total_income,
            total_expenses=total_expenses,
            net_profit=net_profit,
            income_by_category=dict(income_by_category),
            expenses_by_category=dict(expenses_by_category),
            transactions_count=len(filtered_transactions)
        )

    def generate_monthly(self, year: Optional[int] = None) -> List[PLStatement]:
        """Generate monthly P&L statements for a year"""
        if not self.transactions:
            return []

        if year is None:
            year = self.transactions[0].date.year

        monthly_statements = []

        for month in range(1, 13):
            start_date = datetime(year, month, 1)

            # Get last day of month
            if month == 12:
                end_date = datetime(year, month, 31)
            else:
                end_date = datetime(year, month + 1, 1) - timedelta(days=1)

            try:
                pl = self.generate(start_date, end_date)
                monthly_statements.append(pl)
            except ValueError:
                # No transactions for this month
                continue

        return monthly_statements

    def generate_quarterly(self, year: Optional[int] = None) -> List[PLStatement]:
        """Generate quarterly P&L statements"""
        if not self.transactions:
            return []

        if year is None:
            year = self.transactions[0].date.year

        quarters = [
            (1, 3),   # Q1: Jan-Mar
            (4, 6),   # Q2: Apr-Jun
            (7, 9),   # Q3: Jul-Sep
            (10, 12)  # Q4: Oct-Dec
        ]

        quarterly_statements = []

        for start_month, end_month in quarters:
            start_date = datetime(year, start_month, 1)

            # Get last day of quarter
            if end_month == 12:
                end_date = datetime(year, 12, 31)
            else:
                end_date = datetime(year, end_month + 1, 1) - timedelta(days=1)

            try:
                pl = self.generate(start_date, end_date)
                quarterly_statements.append(pl)
            except ValueError:
                continue

        return quarterly_statements

    def export_to_excel(self, pl_statement: PLStatement, filename: str):
        """Export P&L statement to Excel"""
        # Create income dataframe
        income_data = [
            {'Category': cat, 'Amount': round(amt, 2)}
            for cat, amt in pl_statement.income_by_category.items()
        ]
        income_data.append({
            'Category': 'TOTAL INCOME',
            'Amount': round(pl_statement.total_income, 2)
        })
        df_income = pd.DataFrame(income_data)

        # Create expenses dataframe
        expense_data = [
            {'Category': cat, 'Amount': round(abs(amt), 2)}
            for cat, amt in pl_statement.expenses_by_category.items()
        ]
        expense_data.append({
            'Category': 'TOTAL EXPENSES',
            'Amount': round(abs(pl_statement.total_expenses), 2)
        })
        df_expenses = pd.DataFrame(expense_data)

        # Create summary dataframe
        summary_data = [
            {'Item': 'Total Income', 'Amount': round(pl_statement.total_income, 2)},
            {'Item': 'Total Expenses', 'Amount': round(abs(pl_statement.total_expenses), 2)},
            {'Item': 'Net Profit/Loss', 'Amount': round(pl_statement.net_profit, 2)}
        ]
        df_summary = pd.DataFrame(summary_data)

        # Write to Excel with multiple sheets
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df_summary.to_excel(writer, sheet_name='Summary', index=False)
            df_income.to_excel(writer, sheet_name='Income', index=False)
            df_expenses.to_excel(writer, sheet_name='Expenses', index=False)

    def print_statement(self, pl_statement: PLStatement, colored: bool = True):
        """Print P&L statement to console in a formatted way"""
        if colored:
            try:
                from colorama import Fore, Style, init
                init()
            except ImportError:
                colored = False

        print("\n" + "=" * 70)
        print(f"PROFIT & LOSS STATEMENT".center(70))
        print(f"{pl_statement.period_start.strftime('%d %b %Y')} to {pl_statement.period_end.strftime('%d %b %Y')}".center(70))
        print("=" * 70 + "\n")

        # Income section
        print("INCOME:")
        print("-" * 70)
        income_table = [[cat, f"₹{amt:,.2f}"] for cat, amt in pl_statement.income_by_category.items()]
        print(tabulate(income_table, headers=['Category', 'Amount'], tablefmt='simple'))
        print("-" * 70)

        if colored:
            print(f"{Fore.GREEN}TOTAL INCOME:{' ' * 38}₹{pl_statement.total_income:,.2f}{Style.RESET_ALL}")
        else:
            print(f"TOTAL INCOME:{' ' * 38}₹{pl_statement.total_income:,.2f}")

        print("\n")

        # Expenses section
        print("EXPENSES:")
        print("-" * 70)
        expense_table = [[cat, f"₹{abs(amt):,.2f}"] for cat, amt in pl_statement.expenses_by_category.items()]
        print(tabulate(expense_table, headers=['Category', 'Amount'], tablefmt='simple'))
        print("-" * 70)

        if colored:
            print(f"{Fore.RED}TOTAL EXPENSES:{' ' * 35}₹{abs(pl_statement.total_expenses):,.2f}{Style.RESET_ALL}")
        else:
            print(f"TOTAL EXPENSES:{' ' * 35}₹{abs(pl_statement.total_expenses):,.2f}")

        print("\n" + "=" * 70)

        # Net profit/loss
        if pl_statement.net_profit >= 0:
            if colored:
                print(f"{Fore.GREEN}NET PROFIT:{' ' * 39}₹{pl_statement.net_profit:,.2f}{Style.RESET_ALL}")
            else:
                print(f"NET PROFIT:{' ' * 39}₹{pl_statement.net_profit:,.2f}")
        else:
            if colored:
                print(f"{Fore.RED}NET LOSS:{' ' * 41}₹{abs(pl_statement.net_profit):,.2f}{Style.RESET_ALL}")
            else:
                print(f"NET LOSS:{' ' * 41}₹{abs(pl_statement.net_profit):,.2f}")

        print("=" * 70)
        print(f"\nTotal Transactions: {pl_statement.transactions_count}")
        print()
