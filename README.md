# Bank Statement Analyser

An intelligent Python application that automatically classifies bank transactions and generates comprehensive Profit & Loss (P&L) statements.

## Features

- **Automatic Transaction Classification**: Intelligently categorizes transactions using keyword-based machine learning
- **Multi-Format Support**: Reads bank statements from CSV and Excel files
- **P&L Generation**: Creates detailed Profit & Loss statements with category breakdowns
- **Flexible Date Ranges**: Generate reports for custom date periods, monthly, or quarterly
- **Multiple Export Formats**: Export to Excel, JSON, and CSV
- **Beautiful Console Output**: Color-coded, formatted reports in your terminal
- **40+ Transaction Categories**: Comprehensive categorization covering income, expenses, and transfers

## Quick Start

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd bankstatementanalyser
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Basic Usage

Analyze a bank statement:
```bash
python main.py data/sample_statement.csv
```

This will:
1. Parse all transactions from the file
2. Classify each transaction into appropriate categories
3. Generate a P&L statement
4. Export results to Excel and CSV in `data/output/`

### Advanced Usage

**Specify date range:**
```bash
python main.py data/statement.csv --start-date 2024-01-01 --end-date 2024-12-31
```

**Export to JSON:**
```bash
python main.py data/statement.csv --export-json
```

**Custom output directory:**
```bash
python main.py data/statement.csv --output reports/2024
```

**View all options:**
```bash
python main.py --help
```

## Bank Statement Format

The application supports CSV and Excel files with the following columns (flexible naming):

### Required Columns:
- **Date**: `date`, `transaction date`, `posting date`, `trans date`
- **Description**: `description`, `details`, `narration`, `particulars`
- **Amount**: `amount`, `transaction amount` (or separate `debit`/`credit` columns)

### Optional Columns:
- **Balance**: `balance`, `closing balance`, `available balance`

### Example CSV Format:
```csv
Date,Description,Amount,Balance
2024-01-05,Salary - ABC Corp,5000.00,55000.00
2024-01-07,Amazon Shopping,-150.00,54850.00
2024-01-10,Electricity Bill,-80.00,54770.00
```

### Alternative Format (Separate Debit/Credit):
```csv
Date,Description,Debit,Credit,Balance
2024-01-05,Salary - ABC Corp,,5000.00,55000.00
2024-01-07,Amazon Shopping,150.00,,54850.00
```

## Transaction Categories

### Income Categories:
- Salary
- Freelance Income
- Investment Income
- Refund
- Other Income

### Expense Categories:
- Rent
- Utilities
- Groceries
- Dining & Restaurants
- Transportation
- Fuel
- Insurance
- Healthcare
- Entertainment
- Shopping
- Subscriptions
- Education
- Travel
- Office Supplies
- Business Expense
- Taxes
- Loan Payment
- Investment
- Other Expense

### Transfer Categories:
- Internal Transfer
- ATM Withdrawal

## Project Structure

```
bankstatementanalyser/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── models.py             # Data models (Transaction, PLStatement, etc.)
│   ├── parser.py             # Bank statement parser
│   ├── classifier.py         # Transaction classifier
│   └── pl_generator.py       # P&L statement generator
├── data/
│   ├── sample_statement.csv  # Sample bank statement
│   └── output/               # Generated reports
├── main.py                   # CLI entry point
├── requirements.txt          # Python dependencies
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## How It Works

### 1. Parsing
The parser reads CSV/Excel files and extracts transactions with:
- Flexible column name matching
- Multiple date format support
- Currency symbol handling
- Accounting format support (parentheses for negative amounts)

### 2. Classification
The classifier uses an intelligent keyword-based system:
- Analyzes transaction descriptions
- Matches against 40+ category keywords
- Scores multiple matches
- Validates category type (income vs expense)
- Falls back to "Other" categories when uncertain

### 3. P&L Generation
The P&L generator creates comprehensive statements:
- Aggregates transactions by category
- Calculates totals and net profit/loss
- Supports custom date ranges
- Generates monthly/quarterly breakdowns
- Exports to multiple formats

## Sample Output

```
======================================================================
                      PROFIT & LOSS STATEMENT
                   01 Jan 2024 to 30 Apr 2024
======================================================================

INCOME:
----------------------------------------------------------------------
Category                                    Amount
Salary                                      ₹20,000.00
Freelance Income                            ₹2,950.00
Investment Income                           ₹120.00
Refund                                      ₹450.00
----------------------------------------------------------------------
TOTAL INCOME:                               ₹23,520.00


EXPENSES:
----------------------------------------------------------------------
Category                                    Amount
Rent                                        ₹4,800.00
Utilities                                   ₹335.00
Groceries                                   ₹795.00
Dining & Restaurants                        ₹98.00
Transportation                              ₹46.00
Fuel                                        ₹143.00
Insurance                                   ₹550.00
Healthcare                                  ₹145.00
Entertainment                               ₹82.98
Shopping                                    ₹430.00
Office Supplies                             ₹65.00
----------------------------------------------------------------------
TOTAL EXPENSES:                             ₹7,489.98

======================================================================
NET PROFIT:                                 ₹16,030.02
======================================================================

Total Transactions: 48
```

## Customization

### Adding Custom Classification Rules

You can extend the classifier with custom rules:

```python
from src.parser import BankStatementParser
from src.classifier import TransactionClassifier
from src.models import Category

# Parse transactions
parser = BankStatementParser('statement.csv')
transactions = parser.parse()

# Add custom rules
classifier = TransactionClassifier()
classifier.add_custom_rule(Category.GROCERIES, ['costco', 'trader joes'])
classifier.add_custom_rule(Category.UTILITIES, ['comcast', 'spectrum'])

# Classify
classified = classifier.classify(transactions)
```

## Requirements

- Python 3.7+
- pandas >= 2.0.0
- openpyxl >= 3.1.0
- pyyaml >= 6.0
- python-dateutil >= 2.8.2
- tabulate >= 0.9.0
- scikit-learn >= 1.3.0
- numpy >= 1.24.0
- colorama >= 0.4.6

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or contributions, please open an issue on GitHub.