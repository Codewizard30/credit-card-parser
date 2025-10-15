import re
from typing import Dict, Any, List, Optional

class ICICIParser:
    """
    Parser specifically for ICICI Bank credit card statements
    """
    
    def parse(self, text: str, pdf_path: str = None) -> Dict[str, Any]:
        """
        Parse ICICI Bank statement
        """
        return {
            'cardholder_name': self.extract_icici_cardholder(text),
            'account_number': self.extract_icici_account(text),
            'card_type': self.extract_icici_card_type(text),
            'statement_period': self.extract_icici_statement_period(text),
            'payment_due_date': self.extract_icici_due_date(text),
            'total_balance': self.extract_icici_balance(text),
            'minimum_payment': self.extract_icici_minimum_payment(text),
            'transactions': self.extract_icici_transactions(text)
        }
    
    def extract_icici_cardholder(self, text: str) -> str:
        match = re.search(r'Customer Name\s+([A-Za-z\s]+)\s*\n', text)
        return match.group(1).strip() if match else "Not Found"
    
    def extract_icici_account(self, text: str) -> str:
        match = re.search(r'Card ending in\s+(\d{4})', text)
        return match.group(1) if match else "Not Found"
    
    def extract_icici_card_type(self, text: str) -> str:
        match = re.search(r'Card Type\s+([A-Za-z\s]+)\s*\n', text)
        return match.group(1).strip() if match else "Not Found"
    
    def extract_icici_statement_period(self, text: str) -> Dict[str, str]:
        match = re.search(r'Statement\s+Date\s+(\w+\s+\d{1,2},\s+\d{4})', text)
        if match:
            return {'start_date': match.group(1), 'end_date': match.group(1)}
        return {"start_date": "Not Found", "end_date": "Not Found"}
    
    def extract_icici_due_date(self, text: str) -> str:
        match = re.search(r'Due on\s+(\w+\s+\d{1,2},\s+\d{4})', text)
        return match.group(1) if match else "Not Found"
    
    def extract_icici_balance(self, text: str) -> float:
        match = re.search(r'Outstanding Balance\s+\$([\d,]+\.\d{2})', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return 0.0
    
    def extract_icici_minimum_payment(self, text: str) -> float:
        match = re.search(r'Minimum Payment\s+Due\s+\$([\d,]+\.\d{2})', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return 0.0
    
    def extract_icici_transactions(self, text: str) -> List[Dict]:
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
        while i < len(lines) and 'Contact us' not in lines[i]:
            line = lines[i].strip()
            if line:
                # Match: "Sep 05, 2025  Opening Balance  — — $523.00"
                transaction = self.parse_icici_transaction_line(line)
                if transaction:
                    transactions.append(transaction)
            i += 1
        
        return transactions
    
    def parse_icici_transaction_line(self, line: str) -> Optional[Dict]:
        # Match date at beginning with amount
        date_match = re.match(r'(\w+\s+\d{1,2},\s+\d{4})\s+(.+?)\s+[—\-]\s+[—\-]\s+\$([\d,]+\.\d{2})', line)
        if date_match:
            return {
                'date': date_match.group(1),
                'description': date_match.group(2).strip(),
                'amount': float(date_match.group(3).replace(',', ''))
            }
        
        # Match date with amount later
        date_match2 = re.match(r'(\w+\s+\d{1,2},\s+\d{4})\s+(.+?)\s+\$([\d,]+\.\d{2})\s+[—\-]', line)
        if date_match2:
            return {
                'date': date_match2.group(1),
                'description': date_match2.group(2).strip(),
                'amount': float(date_match2.group(3).replace(',', ''))
            }
        
        return None