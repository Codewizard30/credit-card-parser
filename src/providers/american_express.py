import re
from typing import Dict, Any, List, Optional

class AmericanExpressParser:
    """
    Parser specifically for American Express statements
    """
    
    def parse(self, text: str, pdf_path: str = None) -> Dict[str, Any]:
        """
        Parse American Express statement
        """
        return {
            'cardholder_name': self.extract_amex_cardholder(text),
            'account_number': self.extract_amex_account(text),
            'card_type': self.extract_amex_card_type(text),
            'statement_period': self.extract_amex_statement_period(text),
            'payment_due_date': self.extract_amex_due_date(text),
            'total_balance': self.extract_amex_balance(text),
            'minimum_payment': self.extract_amex_minimum_payment(text),
            'transactions': self.extract_amex_transactions(text)
        }
    
    def extract_amex_cardholder(self, text: str) -> str:
        """Extract cardholder name from AmEx statement"""
        match = re.search(r'Cardholder\s+([A-Za-z\s]+)\s*\n', text)
        return match.group(1).strip() if match else "Not Found"
    
    def extract_amex_account(self, text: str) -> str:
        """Extract account number from AmEx statement"""
        match = re.search(r'Account\s+\*{4}\s*(\d{4})', text)
        return match.group(1) if match else "Not Found"
    
    def extract_amex_card_type(self, text: str) -> str:
        """Extract card type from AmEx statement"""
        match = re.search(r'Card type\s+([A-Za-z\s]+)\s*\n', text)
        return match.group(1).strip() if match else "Not Found"
    
    def extract_amex_statement_period(self, text: str) -> Dict[str, str]:
        """Extract statement period from AmEx statement"""
        match = re.search(r'Statement Period\s+(\d{1,2}\s+\w{3}\s+\d{4})\s*-\s*(\d{1,2}\s+\w{3}\s+\d{4})', text)
        if match:
            return {'start_date': match.group(1).strip(), 'end_date': match.group(2).strip()}
        return {"start_date": "Not Found", "end_date": "Not Found"}
    
    def extract_amex_due_date(self, text: str) -> str:
        """Extract payment due date from AmEx statement"""
        match = re.search(r'Payment Due Date\s*(\d{1,2}\s+\w{3}\s+\d{4})', text)
        return match.group(1).strip() if match else "Not Found"
    
    def extract_amex_balance(self, text: str) -> float:
        """Extract total balance from AmEx statement"""
        match = re.search(r'New Balance\s+Rs\s*([\d,]+)', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return 0.0
    
    def extract_amex_minimum_payment(self, text: str) -> float:
        """Extract minimum payment from AmEx statement"""
        match = re.search(r'Minimum Pay ment Due\s+Rs\s*([\d,]+)', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return 0.0
    
    def extract_amex_transactions(self, text: str) -> List[Dict]:
        """Extract ALL transactions from AmEx statement"""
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
        
        # Process transactions until we hit "Contact us"
        i = start_index
        while i < len(lines) and 'Contact us' not in lines[i]:
            line = lines[i].strip()
            if line:
                # Try to parse transaction line
                transaction = self.parse_amex_transaction_line(line)
                if transaction:
                    transactions.append(transaction)
                # Check if next line is continuation of description
                elif i + 1 < len(lines) and lines[i + 1].strip() and not re.search(r'\d{1,2}\s+\w{3}\s+\d{4}', lines[i + 1]):
                    # This line is continuation of previous transaction description
                    if transactions:
                        last_trans = transactions[-1]
                        last_trans['description'] += ' ' + lines[i + 1].strip()
                    i += 1  # Skip the next line since we processed it
            i += 1
        
        return transactions
    
    def parse_amex_transaction_line(self, line: str) -> Optional[Dict]:
        """Parse individual transaction line for AmEx"""
        # Match date at beginning: "01 Sep 2025  Opening Balance  — — ₹12,500.00"
        date_match = re.match(r'(\d{1,2}\s+\w{3}\s+\d{4})\s+(.+?)\s+[—\-]\s+[—\-]\s+₹([\d,]+\.\d{2})', line)
        if date_match:
            return {
                'date': date_match.group(1),
                'description': date_match.group(2).strip(),
                'amount': float(date_match.group(3).replace(',', ''))
            }
        
        # Match date with amount later: "03 Sep 2025  ZOMATO ONLINE ORDER  ₹650.00  — ₹13,150.00"
        date_match2 = re.match(r'(\d{1,2}\s+\w{3}\s+\d{4})\s+(.+?)\s+₹([\d,]+\.\d{2})\s+[—\-]', line)
        if date_match2:
            return {
                'date': date_match2.group(1),
                'description': date_match2.group(2).strip(),
                'amount': float(date_match2.group(3).replace(',', ''))
            }
        
        # Simple match for any line starting with date
        date_match3 = re.match(r'(\d{1,2}\s+\w{3}\s+\d{4})\s+(.+)', line)
        if date_match3:
            # Extract amount from the end if present
            amount_match = re.search(r'₹([\d,]+\.\d{2})$', line)
            if amount_match:
                description = line[date_match3.end():-len(amount_match.group(0))].strip()
                return {
                    'date': date_match3.group(1),
                    'description': description,
                    'amount': float(amount_match.group(1).replace(',', ''))
                }
        
        return None