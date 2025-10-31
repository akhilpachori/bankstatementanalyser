"""
Data models for bank statement analysis
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from enum import Enum


class TransactionType(Enum):
    """Transaction types"""
    INCOME = "Income"
    EXPENSE = "Expense"
    TRANSFER = "Transfer"


class Category(Enum):
    """Transaction categories"""
    # Income categories
    SALARY = "Salary"
    FREELANCE = "Freelance Income"
    INVESTMENT_INCOME = "Investment Income"
    REFUND = "Refund"
    OTHER_INCOME = "Other Income"

    # Expense categories
    RENT = "Rent"
    UTILITIES = "Utilities"
    GROCERIES = "Groceries"
    DINING = "Dining & Restaurants"
    TRANSPORTATION = "Transportation"
    FUEL = "Fuel"
    INSURANCE = "Insurance"
    HEALTHCARE = "Healthcare"
    ENTERTAINMENT = "Entertainment"
    SHOPPING = "Shopping"
    SUBSCRIPTIONS = "Subscriptions"
    EDUCATION = "Education"
    TRAVEL = "Travel"
    OFFICE_SUPPLIES = "Office Supplies"
    BUSINESS_EXPENSE = "Business Expense"
    TAXES = "Taxes"
    LOAN_PAYMENT = "Loan Payment"
    INVESTMENT = "Investment"
    OTHER_EXPENSE = "Other Expense"

    # Transfer
    TRANSFER_INTERNAL = "Internal Transfer"


@dataclass
class Transaction:
    """Represents a single transaction"""
    date: datetime
    description: str
    amount: float
    balance: Optional[float] = None
    transaction_type: Optional[TransactionType] = None
    category: Optional[Category] = None
    notes: Optional[str] = None

    def __post_init__(self):
        """Determine transaction type based on amount if not set"""
        if self.transaction_type is None:
            if self.amount > 0:
                self.transaction_type = TransactionType.INCOME
            elif self.amount < 0:
                self.transaction_type = TransactionType.EXPENSE
            else:
                self.transaction_type = TransactionType.TRANSFER

    def to_dict(self):
        """Convert transaction to dictionary"""
        return {
            'date': self.date.strftime('%Y-%m-%d'),
            'description': self.description,
            'amount': self.amount,
            'balance': self.balance,
            'type': self.transaction_type.value if self.transaction_type else None,
            'category': self.category.value if self.category else "Uncategorized",
            'notes': self.notes
        }


@dataclass
class PLStatement:
    """Profit & Loss Statement"""
    period_start: datetime
    period_end: datetime
    total_income: float
    total_expenses: float
    net_profit: float
    income_by_category: dict
    expenses_by_category: dict
    transactions_count: int

    def to_dict(self):
        """Convert P&L to dictionary"""
        return {
            'period': f"{self.period_start.strftime('%Y-%m-%d')} to {self.period_end.strftime('%Y-%m-%d')}",
            'total_income': round(self.total_income, 2),
            'total_expenses': round(abs(self.total_expenses), 2),
            'net_profit': round(self.net_profit, 2),
            'income_by_category': {k: round(v, 2) for k, v in self.income_by_category.items()},
            'expenses_by_category': {k: round(abs(v), 2) for k, v in self.expenses_by_category.items()},
            'transactions_count': self.transactions_count
        }
