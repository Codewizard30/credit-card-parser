📋 Project Overview
A sophisticated Python-based PDF parser that automatically extracts key financial data from credit card statements across 5 major Indian banks. This solution handles both digital and scanned PDF statements with intelligent pattern recognition and OCR fallback.

🛠️ Technical Architecture
Project Structure

credit_card_parser/
├── 📁 src/
│   ├── parser.py              # Main parser orchestrator
│   ├── ocr_processor.py       # OCR for scanned PDFs
│   └── 📁 providers/          # Bank-specific parsers
│       ├── american_express.py
│       ├── hdfc.py
│       ├── icici.py
│       ├── sbi.py
│       └── axis.py
├── 📁 samples/               # Test statements (5 PDFs)
├── main.py                   # Command-line interface
├── demo.py                   # Assignment demonstration
├── requirements.txt          # Dependencies
└── README.md                # This file

Parser Workflow
PDF Input → Digital or scanned statement

Text Extraction → PyPDF2 (primary) / Tesseract OCR (fallback)

Bank Detection → Regex pattern matching

Data Extraction → Provider-specific parsers

Result Validation → Error handling & formatting

Output → Structured JSON data

Installation & Setup
Prerequisites
Python 3.8 or higher

Tesseract OCR (for scanned PDF support)

Step 1: Install Dependencies
bash
pip install -r requirements.txt
Step 2: Install Tesseract OCR (Optional)
Windows:

Download from: https://github.com/UB-Mannheim/tesseract/wiki

Install to: C:\Program Files\Tesseract-OCR\


OUTPUT
🎯 CREDIT CARD STATEMENT PARSER -
📍 Extracting 5 Key Data Points from 5 Major Banks
============================================================

🏦 American Express
----------------------------------------
✅ ALL 5 DATA POINTS EXTRACTED:
   1. Cardholder: Shraddha Gupta
   2. Account: **** 4598
   3. Statement: 15 Sep 2025 to 14 Oct 2025
   4. Balance: ₹111,565.00
   5. Transactions: 10 records

🏦 HDFC Bank
----------------------------------------
✅ ALL 5 DATA POINTS EXTRACTED:
   1. Cardholder: Rahul Mehta
   2. Account: **** 3421
   3. Statement: 10/09/2025 to 09/10/2025
   4. Balance: ₹67,455.00
   5. Transactions: 9 records

🏦 ICICI Bank
----------------------------------------
✅ ALL 5 DATA POINTS EXTRACTED:
   1. Cardholder: Neha Sharma
   2. Account: **** 2784
   3. Statement: Sep 5, 2025 to Sep 5, 2025
   4. Balance: $654.20
   5. Transactions: 9 records

🏦 SBI Bank
----------------------------------------
✅ 4/5 DATA POINTS EXTRACTED:
   1. Cardholder: Arjun Verma
   2. Account: **** 5981
   3. Statement: Not Found to Not Found
   4. Balance: ₹82,745.00
   5. Transactions: 8 records

🏦 Axis Bank
----------------------------------------
ALL 5 DATA POINTS EXTRACTED:
   1. Cardholder: Priya Singh
   2. Account: **** 8765
   3. Statement: 01/09/2025 to 30/09/2025
   4. Balance: ₹45,320.00
   5. Transactions: 7 records


📊 SUMMARY: 5/5 banks successfully parsed
