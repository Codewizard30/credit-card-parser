import os
import json
from src.parser import CreditCardParser

def main():
    """
    Main function to demonstrate the credit card parser
    """
    print("=" * 60)
    print("💳 CREDIT CARD STATEMENT PARSER")
    print("=" * 60)
    
    # Initialize parser
    parser = CreditCardParser()
    
    # Check if OCR is available
    if not parser.ocr_processor.is_ocr_available():
        print("⚠ Warning: Tesseract OCR not available.")
        print("   Scanned PDFs will not be processed.")
        print("   Please install Tesseract OCR for full functionality.")
        print("   Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print()
    
    # Sample directory containing statements
    sample_dir = "samples"
    
    if not os.path.exists(sample_dir):
        print(f"❌ Sample directory '{sample_dir}' not found.")
        print("Please create a 'samples' folder and add your PDF statements.")
        return
    
    # Get all PDF files
    pdf_files = [f for f in os.listdir(sample_dir) if f.lower().endswith('.pdf')]
    
    if not pdf_files:
        print(f"❌ No PDF files found in '{sample_dir}' directory.")
        print("Please add your credit card statement PDFs to the samples folder.")
        return
    
    print(f"📁 Found {len(pdf_files)} PDF file(s) in samples directory")
    
    # Process all PDF files
    results = {}
    
    for filename in pdf_files:
        file_path = os.path.join(sample_dir, filename)
        
        try:
            result = parser.parse_statement(file_path)
            results[filename] = result
            
            # Display results
            display_results(result, filename)
            
        except Exception as e:
            error_result = {'error': str(e), 'provider': 'unknown'}
            results[filename] = error_result
            display_results(error_result, filename)
    
    # Save results to JSON file
    with open('parsing_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Results saved to 'parsing_results.json'")
    
    # Generate summary report
    generate_summary_report(results)

def display_results(result: dict, filename: str):
    """Display parsing results in a formatted way"""
    print(f"\n📄 File: {filename}")
    print(f"🏦 Provider: {result.get('provider', 'Unknown')}")
    
    if 'error' in result:
        print(f"❌ Error: {result['error']}")
        return
    
    print("✅ Extracted Data:")
    print(f"   👤 Cardholder: {result.get('cardholder_name', 'N/A')}")
    print(f"   🔢 Account (last 4): {result.get('account_number', 'N/A')}")
    
    balance = result.get('total_balance', 0)
    if balance:
        print(f"   💰 Total Balance: ₹{balance:,.2f}")
    else:
        print(f"   💰 Total Balance: N/A")
    
    stmt_period = result.get('statement_period', {})
    if isinstance(stmt_period, dict):
        start = stmt_period.get('start_date', 'N/A')
        end = stmt_period.get('end_date', 'N/A')
        print(f"   📅 Statement Period: {start} to {end}")
    
    due_date = result.get('payment_due_date', 'N/A')
    if due_date != 'N/A':
        print(f"   📋 Payment Due Date: {due_date}")
    
    min_payment = result.get('minimum_payment', 0)
    if min_payment:
        print(f"   💵 Minimum Payment Due: ₹{min_payment:,.2f}")
    
    transactions = result.get('transactions', [])
    print(f"   💳 Transactions Found: {len(transactions)}")
    
    # Show first 3 transactions as sample
    for i, transaction in enumerate(transactions[:3]):
        print(f"     {i+1}. {transaction.get('date', 'N/A')} - {transaction.get('description', 'N/A')} - ₹{transaction.get('amount', 0):.2f}")

def generate_summary_report(results: dict):
    """Generate a summary report of all parsing results"""
    print("\n" + "=" * 60)
    print("📊 PARSING SUMMARY REPORT")
    print("=" * 60)
    
    successful = 0
    total_files = len(results)
    
    for filename, result in results.items():
        if 'error' not in result:
            successful += 1
            provider = result.get('provider', 'Unknown')
            balance = result.get('total_balance', 0)
            transactions = len(result.get('transactions', []))
            print(f"✅ {filename}:")
            print(f"   Provider: {provider} | Balance: ₹{balance:,.2f} | Transactions: {transactions}")
        else:
            print(f"❌ {filename}: {result['error']}")
    
    success_rate = (successful / total_files * 100) if total_files > 0 else 0
    print(f"\n🎯 Success Rate: {successful}/{total_files} ({success_rate:.1f}%)")
    
    if successful > 0:
        print("🚀 Parser is working successfully!")
    else:
        print("💡 Check your PDF files and ensure Tesseract OCR is installed correctly.")

if __name__ == "__main__":
    main()