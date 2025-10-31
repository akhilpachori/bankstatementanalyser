"""
Transaction classifier - categorizes transactions using keyword matching and ML
"""
from typing import List
import re
from .models import Transaction, Category, TransactionType


class TransactionClassifier:
    """Classify transactions into categories"""

    def __init__(self):
        # Keyword mappings for each category
        self.category_keywords = {
            # Income categories
            Category.SALARY: [
                'salary', 'payroll', 'wages', 'income', 'employer', 'paycheck', 'pay day'
            ],
            Category.FREELANCE: [
                'freelance', 'consulting', 'contract', 'upwork', 'fiverr', 'client payment',
                'invoice payment', 'professional fee'
            ],
            Category.INVESTMENT_INCOME: [
                'dividend', 'interest', 'capital gain', 'stock', 'mutual fund', 'investment return',
                'portfolio', 'trading profit'
            ],
            Category.REFUND: [
                'refund', 'reimbursement', 'cashback', 'return', 'credit note', 'reversal'
            ],

            # Expense categories
            Category.RENT: [
                'rent', 'lease', 'landlord', 'housing', 'apartment', 'property payment'
            ],
            Category.UTILITIES: [
                'electricity', 'water', 'gas', 'utility', 'power bill', 'electric bill',
                'water bill', 'internet', 'broadband', 'wifi', 'phone bill', 'mobile bill'
            ],
            Category.GROCERIES: [
                'grocery', 'supermarket', 'walmart', 'target', 'costco', 'whole foods',
                'trader joe', 'safeway', 'kroger', 'food market', 'provisions'
            ],
            Category.DINING: [
                'restaurant', 'cafe', 'coffee', 'starbucks', 'mcdonald', 'burger', 'pizza',
                'dining', 'food delivery', 'ubereats', 'doordash', 'grubhub', 'zomato', 'swiggy'
            ],
            Category.TRANSPORTATION: [
                'uber', 'lyft', 'taxi', 'cab', 'metro', 'subway', 'bus', 'train', 'transit',
                'parking', 'toll', 'transport'
            ],
            Category.FUEL: [
                'gas station', 'fuel', 'petrol', 'diesel', 'shell', 'bp', 'exxon', 'chevron'
            ],
            Category.INSURANCE: [
                'insurance', 'premium', 'policy', 'health insurance', 'life insurance',
                'car insurance', 'home insurance'
            ],
            Category.HEALTHCARE: [
                'hospital', 'doctor', 'clinic', 'pharmacy', 'medical', 'health', 'dental',
                'medicine', 'prescription', 'lab test'
            ],
            Category.ENTERTAINMENT: [
                'netflix', 'spotify', 'amazon prime', 'disney', 'hulu', 'movie', 'cinema',
                'theater', 'concert', 'gaming', 'entertainment', 'streaming'
            ],
            Category.SHOPPING: [
                'amazon', 'ebay', 'shopping', 'retail', 'store', 'mall', 'purchase',
                'clothing', 'apparel', 'fashion', 'electronics'
            ],
            Category.SUBSCRIPTIONS: [
                'subscription', 'membership', 'monthly fee', 'annual fee', 'recurring'
            ],
            Category.EDUCATION: [
                'tuition', 'school', 'college', 'university', 'course', 'education',
                'training', 'books', 'study material'
            ],
            Category.TRAVEL: [
                'hotel', 'airbnb', 'flight', 'airline', 'booking', 'travel', 'vacation',
                'trip', 'tourism', 'expedia', 'kayak'
            ],
            Category.OFFICE_SUPPLIES: [
                'office', 'supplies', 'stationery', 'staples', 'office depot'
            ],
            Category.BUSINESS_EXPENSE: [
                'business', 'corporate', 'company expense', 'vendor payment', 'supplier'
            ],
            Category.TAXES: [
                'tax', 'irs', 'income tax', 'property tax', 'gst', 'vat'
            ],
            Category.LOAN_PAYMENT: [
                'loan', 'emi', 'mortgage', 'credit card payment', 'installment',
                'financing', 'debt payment'
            ],
            Category.INVESTMENT: [
                'investment', 'mutual fund purchase', 'stock purchase', 'sip', 'savings'
            ],

            # Transfer
            Category.TRANSFER_INTERNAL: [
                'transfer', 'atm withdrawal', 'cash withdrawal', 'self transfer',
                'internal transfer', 'account transfer'
            ]
        }

    def classify(self, transactions: List[Transaction]) -> List[Transaction]:
        """Classify a list of transactions"""
        for transaction in transactions:
            transaction.category = self._classify_single(transaction)
        return transactions

    def _classify_single(self, transaction: Transaction) -> Category:
        """Classify a single transaction"""
        description = transaction.description.lower()

        # First, check for transfers
        if transaction.transaction_type == TransactionType.TRANSFER or transaction.amount == 0:
            return Category.TRANSFER_INTERNAL

        # Score each category based on keyword matches
        scores = {}
        for category, keywords in self.category_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in description:
                    # Exact match gets higher score
                    if re.search(r'\b' + re.escape(keyword) + r'\b', description):
                        score += 2
                    else:
                        score += 1

            if score > 0:
                scores[category] = score

        # Return category with highest score
        if scores:
            best_category = max(scores, key=scores.get)

            # Validate category type matches transaction type
            if transaction.transaction_type == TransactionType.INCOME:
                if best_category in [Category.SALARY, Category.FREELANCE,
                                     Category.INVESTMENT_INCOME, Category.REFUND]:
                    return best_category
                else:
                    return Category.OTHER_INCOME
            elif transaction.transaction_type == TransactionType.EXPENSE:
                if best_category in [Category.SALARY, Category.FREELANCE,
                                     Category.INVESTMENT_INCOME, Category.REFUND]:
                    # Income keyword found in expense transaction - likely uncategorized
                    return Category.OTHER_EXPENSE
                else:
                    return best_category

        # Default categories
        if transaction.transaction_type == TransactionType.INCOME:
            return Category.OTHER_INCOME
        elif transaction.transaction_type == TransactionType.EXPENSE:
            return Category.OTHER_EXPENSE
        else:
            return Category.TRANSFER_INTERNAL

    def add_custom_rule(self, category: Category, keywords: List[str]):
        """Add custom classification rules"""
        if category in self.category_keywords:
            self.category_keywords[category].extend(keywords)
        else:
            self.category_keywords[category] = keywords

    def get_statistics(self, transactions: List[Transaction]) -> dict:
        """Get classification statistics"""
        total = len(transactions)
        if total == 0:
            return {}

        categorized = sum(1 for t in transactions if t.category != Category.OTHER_EXPENSE
                         and t.category != Category.OTHER_INCOME)

        category_counts = {}
        for transaction in transactions:
            cat_name = transaction.category.value if transaction.category else "Uncategorized"
            category_counts[cat_name] = category_counts.get(cat_name, 0) + 1

        return {
            'total_transactions': total,
            'categorized': categorized,
            'categorization_rate': round((categorized / total) * 100, 2),
            'category_distribution': category_counts
        }
