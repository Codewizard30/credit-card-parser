import re
from typing import Dict, Any, List, Optional

class AxisParser:
    """
    Parser specifically for Axis Bank credit card statements
    """
    
    def parse(self, text: str, pdf_path: str = None) -> Dict[str, Any]:
        """
        Parse Axis Bank statement
        """
        return {
            'cardholder_name': self.extract_axis_cardholder(text),
            'account_number': self.extract_axis_account(text),
            'card_type': self.extract_axis_card_type(text),
            'statement_period': self.extract_axis_statement_period(text),
            'payment_due_date': self.extract_axis_due_date(text),
            'total_balance': self.extract_axis_balance(text),
            'minimum_payment': self.extract_axis_minimum_payment(text),
            'credit_limit': self.extract_axis_credit_limit(text),
            'available_limit': self.extract_axis_available_limit(text),
            'transactions': self.extract_axis_transactions(text)
        }
    
    def extract_axis_cardholder(self, text: str) -> str:
        """Extract cardholder name from Axis statement"""
        patterns = [
            r'Cardholder\s*Name\s*:\s*([A-Za-z\s]+)',
            r'Customer\s*Name\s*:\s*([A-Za-z\s]+)',
            r'Name\s*:\s*([A-Za-z\s]+)',
            r'Dear\s+([A-Za-z\s]+),'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                if name and name not in ["Cardholder", "Customer"]:
                    return name
        return "Not Found"
    
    def extract_axis_account(self, text: str) -> str:
        """Extract account number from Axis statement"""
        patterns = [
            r'Card\s*No\.?\s*[:x\*]+\s*(\d{4})',
            r'Account\s*No\.?\s*[:x\*]+\s*(\d{4})',
            r'\*{8,12}(\d{4})',
            r'Credit\s*Card\s*No\.?\s*(\d{4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return "Not Found"
    
    def extract_axis_card_type(self, text: str) -> str:
        """Extract card type from Axis statement"""
        patterns = [
            r'Card\s*Type\s*:\s*([A-Za-z\s]+)',
            r'Product\s*:\s*([A-Za-z\s]+)',
            r'Credit\s*Card\s*:\s*([A-Za-z\s]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return "Not Found"
    
    def extract_axis_statement_period(self, text: str) -> Dict[str, str]:
        """Extract statement period from Axis statement"""
        patterns = [
            r'Statement\s*Period\s*:\s*(\d{1,2}-\w{3}-\d{4})\s*to\s*(\d{1,2}-\w{3}-\d{4})',
            r'Billing\s*Cycle\s*:\s*(\d{1,2}-\w{3}-\d{4})\s*to\s*(\d{1,2}-\w{3}-\d{4})',
            r'Period\s*:\s*(\d{1,2}/\d{1,2}/\d{4})\s*-\s*(\d{1,2}/\d{1,2}/\d{4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return {
                    'start_date': match.group(1).strip(),
                    'end_date': match.group(2).strip()
                }
        return {"start_date": "Not Found", "end_date": "Not Found"}
    
    def extract_axis_due_date(self, text: str) -> str:
        """Extract payment due date from Axis statement"""
        patterns = [
            r'Payment\s*Due\s*Date\s*:\s*(\d{1,2}-\w{3}-\d{4})',
            r'Due\s*Date\s*:\s*(\d{1,2}-\w{3}-\d{4})',
            r'Last\s*Date\s*for\s*Payment\s*:\s*(\d{1,2}-\w{3}-\d{4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return "Not Found"
    
    def extract_axis_balance(self, text: str) -> float:
        """Extract total balance from Axis statement"""
        patterns = [
            r'Total\s*Amount\s*Due\s*[₹]?\s*([\d,]+\.?\d*)',
            r'New\s*Balance\s*[₹]?\s*([\d,]+\.?\d*)',
            r'Current\s*Balance\s*[₹]?\s*([\d,]+\.?\d*)',
            r'Outstanding\s*Amount\s*[₹]?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount = match.group(1).replace(',', '')
                try:
                    return float(amount)
                except ValueError:
                    continue
        return 0.0
    
    def extract_axis_minimum_payment(self, text: str) -> float:
        """Extract minimum payment from Axis statement"""
        patterns = [
            r'Minimum\s*Amount\s*Due\s*[₹]?\s*([\d,]+\.?\d*)',
            r'Min\s*Due\s*[₹]?\s*([\d,]+\.?\d*)',
            r'Minimum\s*Payment\s*[₹]?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount = match.group(1).replace(',', '')
                try:
                    return float(amount)
                except ValueError:
                    continue
        return 0.0
    
    def extract_axis_credit_limit(self, text: str) -> float:
        """Extract credit limit from Axis statement"""
        patterns = [
            r'Credit\s*Limit\s*[₹]?\s*([\d,]+\.?\d*)',
            r'Total\s*Credit\s*Limit\s*[₹]?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount = match.group(1).replace(',', '')
                try:
                    return float(amount)
                except ValueError:
                    continue
        return 0.0
    
    def extract_axis_available_limit(self, text: str) -> float:
        """Extract available credit limit from Axis statement"""
        patterns = [
            r'Available\s*Credit\s*Limit\s*[₹]?\s*([\d,]+\.?\d*)',
            r'Available\s*Limit\s*[₹]?\s*([\d,]+\.?\d*)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount = match.group(1).replace(',', '')
                try:
                    return float(amount)
                except ValueError:
                    continue
        return 0.0
    
    def extract_axis_transactions(self, text: str) -> List[Dict]:
        """Extract transactions from Axis statement"""
        transactions = []
        
        lines = text.split('\n')
        in_transaction_section = False
        
        for i, line in enumerate(lines):
            # Look for transaction table header
            if any(keyword in line for keyword in ['Date', 'Description', 'Amount', 'Transaction', 'Debit', 'Credit']):
                if 'Date' in line and ('Description' in line or 'Particulars' in line):
                    in_transaction_section = True
                    continue
            
            if in_transaction_section:
                # Skip empty lines or section enders
                if not line.strip() or any(keyword in line for keyword in ['Total', 'Subtotal', 'Page', 'Summary']):
                    continue
                
                # Parse transaction line
                transaction = self.parse_axis_transaction_line(line)
                if transaction:
                    transactions.append(transaction)
        
        return transactions
    
    def parse_axis_transaction_line(self, line: str) -> Optional[Dict]:
        """Parse individual transaction line for Axis Bank"""
        # Axis date patterns: dd-mmm-yyyy or dd/mm/yyyy
        date_patterns = [
            r'^(\d{1,2}-\w{3}-\d{4})',
            r'^(\d{1,2}/\d{1,2}/\d{4})'
        ]
        
        for date_pattern in date_patterns:
            date_match = re.search(date_pattern, line)
            if date_match:
                date_str = date_match.group(1)
                remaining = line[date_match.end():].strip()
                
                # Look for amount at the end
                amount_pattern = r'[₹]?\s*([-]?\d{1,3}(?:,\d{3})*\.?\d{0,2})\s*$'
                amount_match = re.search(amount_pattern, remaining)
                
                if amount_match:
                    amount_str = amount_match.group(1)
                    description = remaining[:amount_match.start()].strip()
                    
                    try:
                        amount = float(amount_str.replace(',', ''))
                        return {
                            'date': date_str,
                            'description': description,
                            'amount': amount
                        }
                    except ValueError:
                        pass
        
        return None