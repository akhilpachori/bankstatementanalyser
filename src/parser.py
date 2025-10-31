"""
Bank statement parser - supports CSV and Excel formats
"""
import pandas as pd
from datetime import datetime
from typing import List, Optional
from pathlib import Path
import re

from .models import Transaction


class BankStatementParser:
    """Parse bank statements from various formats"""

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.df = None

    def parse(self) -> List[Transaction]:
        """
        Parse bank statement file and return list of transactions

        Expected columns (flexible naming):
        - Date: date, transaction date, posting date
        - Description: description, details, narration, particulars
        - Amount: amount, debit, credit (or separate debit/credit columns)
        - Balance: balance, closing balance (optional)
        """
        # Read file based on extension
        if self.file_path.suffix.lower() == '.csv':
            self.df = pd.read_csv(self.file_path)
        elif self.file_path.suffix.lower() in ['.xlsx', '.xls']:
            self.df = pd.read_excel(self.file_path)
        else:
            raise ValueError(f"Unsupported file format: {self.file_path.suffix}")

        # Normalize column names
        self.df.columns = [col.lower().strip() for col in self.df.columns]

        # Identify columns
        date_col = self._find_column(['date', 'transaction date', 'posting date', 'trans date'])
        desc_col = self._find_column(['description', 'details', 'narration', 'particulars', 'memo'])
        amount_col = self._find_column(['amount', 'transaction amount'])
        balance_col = self._find_column(['balance', 'closing balance', 'available balance'], required=False)

        # Check for separate debit/credit columns
        debit_col = self._find_column(['debit', 'withdrawal', 'withdrawals'], required=False)
        credit_col = self._find_column(['credit', 'deposit', 'deposits'], required=False)

        if not date_col or not desc_col:
            raise ValueError("Could not identify required columns (date, description)")

        # Parse transactions
        transactions = []
        for idx, row in self.df.iterrows():
            try:
                # Parse date
                date = self._parse_date(row[date_col])
                if date is None:
                    continue

                # Parse amount
                if amount_col:
                    amount = self._parse_amount(row[amount_col])
                elif debit_col and credit_col:
                    debit = self._parse_amount(row[debit_col]) if pd.notna(row[debit_col]) else 0
                    credit = self._parse_amount(row[credit_col]) if pd.notna(row[credit_col]) else 0
                    amount = credit - debit
                else:
                    raise ValueError("Could not identify amount column(s)")

                # Parse balance
                balance = None
                if balance_col and pd.notna(row[balance_col]):
                    balance = self._parse_amount(row[balance_col])

                # Create transaction
                transaction = Transaction(
                    date=date,
                    description=str(row[desc_col]).strip(),
                    amount=amount,
                    balance=balance
                )
                transactions.append(transaction)

            except Exception as e:
                print(f"Warning: Skipping row {idx}: {e}")
                continue

        return transactions

    def _find_column(self, possible_names: List[str], required: bool = True) -> Optional[str]:
        """Find column by possible names"""
        for name in possible_names:
            if name in self.df.columns:
                return name

        if required:
            raise ValueError(f"Could not find required column. Tried: {possible_names}")
        return None

    def _parse_date(self, date_str) -> Optional[datetime]:
        """Parse date from various formats"""
        if pd.isna(date_str):
            return None

        if isinstance(date_str, datetime):
            return date_str

        # Try common date formats
        formats = [
            '%Y-%m-%d',
            '%d/%m/%Y',
            '%m/%d/%Y',
            '%d-%m-%Y',
            '%Y/%m/%d',
            '%d %b %Y',
            '%d %B %Y',
            '%b %d, %Y',
            '%B %d, %Y'
        ]

        date_str = str(date_str).strip()
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue

        # Try pandas date parser as last resort
        try:
            return pd.to_datetime(date_str)
        except:
            return None

    def _parse_amount(self, amount_str) -> float:
        """Parse amount from string, handling currency symbols and formatting"""
        if pd.isna(amount_str):
            return 0.0

        if isinstance(amount_str, (int, float)):
            return float(amount_str)

        # Remove currency symbols and thousands separators
        amount_str = str(amount_str).strip()
        amount_str = re.sub(r'[₹$€£¥,\s]', '', amount_str)

        # Handle parentheses as negative (accounting format)
        if amount_str.startswith('(') and amount_str.endswith(')'):
            amount_str = '-' + amount_str[1:-1]

        try:
            return float(amount_str)
        except ValueError:
            return 0.0
