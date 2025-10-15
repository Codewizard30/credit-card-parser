import re
from typing import Dict, Any, List, Optional

class HDFCParser:
    """
    Parser specifically for HDFC Bank credit card statements
    """
    
    def parse(self, text: str, pdf_path: str = None) -> Dict[str, Any]:
        """
        Parse HDFC Bank statement
        """
        return {
            'cardholder_name': self.extract_hdfc_cardholder(text),
            'account_number': self.extract_hdfc_account(text),
            'card_type': self.extract_hdfc_card_type(text),
            'statement_period': self.extract_hdfc_statement_period(text),
            'payment_due_date': self.extract_hdfc_due_date(text),
            'total_balance': self.extract_hdfc_balance(text),
            'minimum_payment': self.extract_hdfc_minimum_payment(text),
            'transactions': self.extract_hdfc_transactions(text)
        }
    
    def extract_hdfc_cardholder(self, text: str) -> str:
        match = re.search(r'Cardholder\s+([A-Za-z\s]+)\s*\n', text)
        return match.group(1).strip() if match else "Not Found"
    
    def extract_hdfc_account(self, text: str) -> str:
        match = re.search(r'Account\s+\*{4}\s*-\s*(\d{4})', text)
        return match.group(1) if match else "Not Found"
    
    def extract_hdfc_card_type(self, text: str) -> str:
        match = re.search(r'Card Variant\s+([A-Za-z\s]+)\s*\n', text)
        return match.group(1).strip() if match else "Not Found"
    
    def extract_hdfc_statement_period(self, text: str) -> Dict[str, str]:
        match = re.search(r'Billing Cycle\s+(\d{1,2}/\d{1,2}/\d{4})\s+to\s+(\d{1,2}/\d{1,2}/\d{4})', text)
        if match:
            return {'start_date': match.group(1), 'end_date': match.group(2)}
        return {"start_date": "Not Found", "end_date": "Not Found"}
    
    def extract_hdfc_due_date(self, text: str) -> str:
        match = re.search(r'Due Date\s+(\d{1,2}/\d{1,2}/\d{4})', text)
        return match.group(1) if match else "Not Found"
    
    def extract_hdfc_balance(self, text: str) -> float:
        match = re.search(r'Statement Balance\s+Rs\.\s*([\d,]+)', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return 0.0
    
    def extract_hdfc_minimum_payment(self, text: str) -> float:
        match = re.search(r'Minimum Amount Due\s+Rs\.\s*([\d,]+)', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return 0.0
    
    def extract_hdfc_transactions(self, text: str) -> List[Dict]:
        transactions = []
        lines = text.split('\n')
        
        # Find transaction section
        start_index = -1
        for i, line in enumerate(lines):
            if 'Date' in line and 'Description' in line:
                start_index = i + 1
                break
        
        if start_index == -1:
            return transactions
        
        # Process ALL transactions
        i = start_index
        current_transaction = None
        
        while i < len(lines) and 'Contact us' not in lines[i]:
            line = lines[i].strip()
            
            if line:
                # Check if line starts with date (new transaction)
                date_match = re.match(r'(\d{1,2}/\d{1,2}/\d{4})\s+(.+)', line)
                if date_match:
                    # Save previous transaction if exists
                    if current_transaction:
                        transactions.append(current_transaction)
                    
                    # Extract amount from this line if present
                    amount_match = re.search(r'Rs\.\s*([\d,]+\.?\d{0,2})\s*$', line)
                    if amount_match:
                        description = line[date_match.end():-len(amount_match.group(0))].strip()
                        current_transaction = {
                            'date': date_match.group(1),
                            'description': description,
                            'amount': float(amount_match.group(1).replace(',', ''))
                        }
                    else:
                        current_transaction = {
                            'date': date_match.group(1),
                            'description': date_match.group(2).strip(),
                            'amount': 0.0
                        }
                elif current_transaction:
                    # This is continuation of description
                    current_transaction['description'] += ' ' + line
            
            i += 1
        
        # Add the last transaction
        if current_transaction:
            transactions.append(current_transaction)
        
        return transactions