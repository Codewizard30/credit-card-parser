# debug_transactions.py
import os
import PyPDF2
import re  # ADD THIS IMPORT

def debug_pdf_transactions(pdf_path):
    """Debug transaction extraction for a specific PDF"""
    print(f"\n{'='*80}")
    print(f"DEBUG TRANSACTIONS: {os.path.basename(pdf_path)}")
    print(f"{'='*80}")
    
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            lines = text.split('\n')
            
            # Find transaction section
            in_transactions = False
            print("TRANSACTION LINES:")
            print("-" * 40)
            
            for i, line in enumerate(lines):
                line = line.strip()
                
                if 'Date' in line and 'Description' in line:
                    in_transactions = True
                    print(f"HEADER: {line}")
                    continue
                
                if in_transactions and ('Contact us' in line or 'PO Box' in line):
                    break
                
                if in_transactions and line:
                    print(f"LINE {i}: '{line}'")
                    
                    # Show what patterns match
                    if 'AMERICAN EXPRESS' in pdf_path:
                        date_match = re.search(r'(\d{1,2}\s+\w{3}\s+\d{4})', line)
                        amount_match = re.search(r'₹([\d,]+\.\d{2})', line)
                    elif 'hdfc' in pdf_path.lower():
                        date_match = re.search(r'(\d{1,2}/\d{1,2}/\d{4})', line)
                        amount_match = re.search(r'Rs\.\s*([\d,]+\.\d{2})', line)
                    elif 'ICICI' in pdf_path:
                        date_match = re.search(r'(\w+\s+\d{1,2},\s+\d{4})', line)
                        amount_match = re.search(r'\$([\d,]+\.\d{2})', line)
                    elif 'SBI' in pdf_path:
                        date_match = re.search(r'(\d{4}-\d{2}-\d{2})', line)
                        amount_match = re.search(r'₹([\d,]+\.\d{2})', line)
                    
                    if date_match:
                        print(f"  → DATE: '{date_match.group(1)}'")
                    if amount_match:
                        print(f"  → AMOUNT: '{amount_match.group(1)}'")
            
    except Exception as e:
        print(f"Error: {e}")

# Debug all PDFs
sample_dir = "samples"
if os.path.exists(sample_dir):
    for filename in os.listdir(sample_dir):
        if filename.lower().endswith('.pdf'):
            debug_pdf_transactions(os.path.join(sample_dir, filename))