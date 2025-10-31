#!/usr/bin/env python3
"""
Bank Statement Analyser - Main CLI Application

Analyzes bank statements, classifies transactions, and generates P&L statements
"""
import argparse
import sys
from pathlib import Path
from datetime import datetime
import json

from src.parser import BankStatementParser
from src.classifier import TransactionClassifier
from src.pl_generator import PLGenerator


def analyze_statement(file_path: str, output_dir: str = "data/output",
                      start_date: str = None, end_date: str = None,
                      export_excel: bool = True, export_json: bool = False):
    """
    Main function to analyze bank statement

    Args:
        file_path: Path to bank statement file (CSV/Excel)
        output_dir: Directory to save output files
        start_date: Start date for P&L (YYYY-MM-DD format)
        end_date: End date for P&L (YYYY-MM-DD format)
        export_excel: Export to Excel
        export_json: Export to JSON
    """
    print("=" * 70)
    print("Bank Statement Analyser".center(70))
    print("=" * 70)
    print()

    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    try:
        # Step 1: Parse bank statement
        print(f"[1/4] Parsing bank statement: {file_path}")
        parser = BankStatementParser(file_path)
        transactions = parser.parse()
        print(f"      ✓ Found {len(transactions)} transactions")
        print()

        if not transactions:
            print("Error: No transactions found in the file")
            return

        # Step 2: Classify transactions
        print("[2/4] Classifying transactions...")
        classifier = TransactionClassifier()
        classified_transactions = classifier.classify(transactions)

        # Get classification statistics
        stats = classifier.get_statistics(classified_transactions)
        print(f"      ✓ Classified {stats['categorized']} transactions "
              f"({stats['categorization_rate']}% success rate)")
        print()

        # Step 3: Generate P&L statement
        print("[3/4] Generating P&L statement...")
        pl_gen = PLGenerator(classified_transactions)

        # Parse dates if provided
        start_dt = datetime.strptime(start_date, '%Y-%m-%d') if start_date else None
        end_dt = datetime.strptime(end_date, '%Y-%m-%d') if end_date else None

        pl_statement = pl_gen.generate(start_dt, end_dt)
        print("      ✓ P&L statement generated")
        print()

        # Step 4: Export results
        print("[4/4] Exporting results...")

        # Print to console
        pl_gen.print_statement(pl_statement)

        # Export to Excel
        if export_excel:
            excel_file = output_path / f"pl_statement_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            pl_gen.export_to_excel(pl_statement, str(excel_file))
            print(f"      ✓ Excel report saved: {excel_file}")

        # Export to JSON
        if export_json:
            json_file = output_path / f"pl_statement_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(json_file, 'w') as f:
                json.dump({
                    'pl_statement': pl_statement.to_dict(),
                    'transactions': [t.to_dict() for t in classified_transactions],
                    'statistics': stats
                }, f, indent=2)
            print(f"      ✓ JSON data saved: {json_file}")

        # Save classified transactions
        import pandas as pd
        transactions_file = output_path / f"classified_transactions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df = pd.DataFrame([t.to_dict() for t in classified_transactions])
        df.to_csv(transactions_file, index=False)
        print(f"      ✓ Classified transactions saved: {transactions_file}")

        print()
        print("=" * 70)
        print("Analysis completed successfully!".center(70))
        print("=" * 70)

    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Bank Statement Analyser - Classify transactions and generate P&L statements',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a CSV bank statement
  python main.py data/statement.csv

  # Analyze with specific date range
  python main.py data/statement.csv --start-date 2024-01-01 --end-date 2024-12-31

  # Export to both Excel and JSON
  python main.py data/statement.csv --export-excel --export-json

  # Specify custom output directory
  python main.py data/statement.csv --output data/reports
        """
    )

    parser.add_argument('file', help='Path to bank statement file (CSV or Excel)')

    parser.add_argument('--start-date', '-s',
                       help='Start date for P&L (YYYY-MM-DD format)')

    parser.add_argument('--end-date', '-e',
                       help='End date for P&L (YYYY-MM-DD format)')

    parser.add_argument('--output', '-o',
                       default='data/output',
                       help='Output directory for reports (default: data/output)')

    parser.add_argument('--export-excel',
                       action='store_true',
                       default=True,
                       help='Export P&L to Excel (default: True)')

    parser.add_argument('--export-json',
                       action='store_true',
                       default=False,
                       help='Export data to JSON (default: False)')

    parser.add_argument('--version', '-v',
                       action='version',
                       version='Bank Statement Analyser 1.0.0')

    args = parser.parse_args()

    # Validate file exists
    if not Path(args.file).exists():
        print(f"Error: File not found: {args.file}")
        sys.exit(1)

    # Run analysis
    analyze_statement(
        file_path=args.file,
        output_dir=args.output,
        start_date=args.start_date,
        end_date=args.end_date,
        export_excel=args.export_excel,
        export_json=args.export_json
    )


if __name__ == '__main__':
    main()
