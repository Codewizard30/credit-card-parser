import re
from typing import Dict, Any, List, Optional

class SBIParser:
    """
    Parser specifically for State Bank of India credit card statements
    """
    
    def parse(self, text: str, pdf_path: str = None) -> Dict[str, Any]:
        """
        Parse SBI statement
        """
        return {
            'cardholder_name': self.extract_sbi_cardholder(text),
            'account_number': self.extract_sbi_account(text),
            'card_type': self.extract_sbi_card_type(text),
            'statement_period': self.extract_sbi_statement_period(text),
            'payment_due_date': self.extract_sbi_due_date(text),
            'total_balance': self.extract_sbi_balance(text),
            'minimum_payment': self.extract_sbi_minimum_payment(text),
            'transactions': self.extract_sbi_transactions(text)
        }
    
    def extract_sbi_cardholder(self, text: str) -> str:
        match = re.search(r'Cardholder\s+([A-Za-z\s]+)\s*\n', text)
        return match.group(1).strip() if match else "Not Found"
    
    def extract_sbi_account(self, text: str) -> str:
        match = re.search(r'Account\s+\*{4}\s*XXXX\s*(\d{4})', text)
        return match.group(1) if match else "Not Found"
    
    def extract_sbi_card_type(self, text: str) -> str:
        match = re.search(r'Card Type\s+([A-Za-z\s]+)\s*\n', text)
        return match.group(1).strip() if match else "Not Found"
    
    def extract_sbi_statement_period(self, text: str) -> Dict[str, str]:
        match = re.search(r'Statement\s+From\s+(\d{4}-\d{2}-\d{2})\s+To\s+(\d{4}-\d{2}-\d{2})', text)
        if match:
            return {'start_date': match.group(1), 'end_date': match.group(2)}
        return {"start_date": "Not Found", "end_date": "Not Found"}
    
    def extract_sbi_due_date(self, text: str) -> str:
        match = re.search(r'Payment Due on\s+(\d{4}-\d{2}-\d{2})', text)
        return match.group(1) if match else "Not Found"
    
    def extract_sbi_balance(self, text: str) -> float:
        match = re.search(r'Current\s+Balance\s+₹([\d,]+)', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return 0.0
    
    def extract_sbi_minimum_payment(self, text: str) -> float:
        match = re.search(r'Min\.\s*Payment\s+₹([\d,]+)', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return 0.0
    
    def extract_sbi_transactions(self, text: str) -> List[Dict]:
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
                # Match: "2025-09-12 Opening Balance  — — ₹60,000.00"
                transaction = self.parse_sbi_transaction_line(line)
                if transaction:
                    transactions.append(transaction)
            i += 1
        
        return transactions
    
    def parse_sbi_transaction_line(self, line: str) -> Optional[Dict]:
        # Match date at beginning with amount
        date_match = re.match(r'(\d{4}-\d{2}-\d{2})\s+(.+?)\s+[—\-]\s+[—\-]\s+₹([\d,]+\.\d{2})', line)
        if date_match:
            return {
                'date': date_match.group(1),
                'description': date_match.group(2).strip(),
                'amount': float(date_match.group(3).replace(',', ''))
            }
        
        # Match date with amount later
        date_match2 = re.match(r'(\d{4}-\d{2}-\d{2})\s+(.+?)\s+₹([\d,]+\.\d{2})\s+[—\-]', line)
        if date_match2:
            return {
                'date': date_match2.group(1),
                'description': date_match2.group(2).strip(),
                'amount': float(date_match2.group(3).replace(',', ''))
            }
        
        return None