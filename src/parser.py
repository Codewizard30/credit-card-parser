import os
import re
from typing import Dict, List, Optional, Any
import PyPDF2
from .ocr_processor import OCRProcessor
from .providers.american_express import AmericanExpressParser
from .providers.axis import AxisParser
from .providers.hdfc import HDFCParser
from .providers.icici import ICICIParser
from .providers.sbi import SBIParser

class CreditCardParser:
    """
    Main parser class that handles different credit card providers
    """
    
    # Supported providers mapping
    PROVIDERS = {
        'american_express': AmericanExpressParser,
        'axis': AxisParser,
        'hdfc': HDFCParser,
        'icici': ICICIParser,
        'sbi': SBIParser
    }
    
    def __init__(self, tesseract_path: str = None):
        """
        Initialize the parser
        """
        self.ocr_processor = OCRProcessor(tesseract_path)
        self.detected_provider = None
        
    def detect_provider(self, text: str) -> str:
        """
        Detect credit card provider from text - IMPROVED DETECTION
        """
        text_lower = text.lower()
        
        # More specific provider patterns
        provider_patterns = {
            'american_express': [
                r'american\s*express', 
                r'am\s*ex',
                r'american\s*exp\s*ress'  # For the space in "EXP RESS"
            ],
            'axis': [
                r'axis\s*bank', 
                r'axis\s*card',
                r'axis\s*credit'
            ],
            'hdfc': [
                r'hdfc\s*bank', 
                r'hdfc\s*credit',
                r'hdfc\s*bank\s*credit\s*card'
            ],
            'icici': [
                r'icici\s*bank', 
                r'icici\s*card',
                r'icici\s*credit'
            ],
            'sbi': [
                r'state\s*bank', 
                r'sbi\s*card',
                r'sbi\s*credit', 
                r'state\s*bank\s*of\s*india'
            ]
        }
        
        for provider, patterns in provider_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    print(f"✓ Detected {provider} using pattern: {pattern}")
                    return provider
        
        return 'generic'
    
    def parse_statement(self, pdf_path: str) -> Dict[str, Any]:
        """
        Main method to parse credit card statement
        """
        try:
            print(f"\n🔍 Parsing: {os.path.basename(pdf_path)}")
            
            # Convert PDF to text
            text = self.extract_text_from_pdf(pdf_path)
            
            if not text or len(text.strip()) < 50:
                return {
                    'error': "Could not extract sufficient text from PDF",
                    'provider': 'unknown'
                }
            
            # Detect provider
            provider = self.detect_provider(text)
            self.detected_provider = provider
            print(f"🏦 Detected Provider: {provider}")
            
            # Use specific parser if available
            if provider in self.PROVIDERS:
                parser_class = self.PROVIDERS[provider]
                parser = parser_class()
                result = parser.parse(text, pdf_path)
            else:
                # Fallback to generic parsing
                result = self.generic_parse(text)
            
            result['provider'] = provider
            result['file_name'] = os.path.basename(pdf_path)
            return result
            
        except Exception as e:
            return {
                'error': f"Failed to parse statement: {str(e)}",
                'provider': self.detected_provider or 'unknown',
                'file_name': os.path.basename(pdf_path)
            }
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from PDF using OCR if needed
        """
        # First try direct text extraction
        text = ""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text() or ""
                    text += page_text + "\n"
                
                # If we got reasonable text, return it
                if len(text.strip()) > 100:
                    print("✓ Text extracted directly from PDF")
                    return text
                else:
                    print("⚠ Limited text extracted, trying OCR...")
        except Exception as e:
            print(f"⚠ PDF text extraction failed: {e}, trying OCR...")
        
        # Fallback to OCR
        try:
            ocr_text = self.ocr_processor.pdf_to_text(pdf_path)
            return ocr_text
        except Exception as e:
            print(f"❌ OCR also failed: {e}")
            return text  # Return whatever we have
    
    def generic_parse(self, text: str) -> Dict[str, Any]:
        """
        Generic parsing for statements where provider isn't detected
        """
        return {
            'cardholder_name': self.extract_cardholder_name(text),
            'account_number': self.extract_account_number(text),
            'statement_period': self.extract_statement_period(text),
            'total_balance': self.extract_total_balance(text),
            'minimum_payment': self.extract_minimum_payment(text),
            'credit_limit': self.extract_credit_limit(text),
            'available_limit': self.extract_available_limit(text),
            'transactions': self.extract_transactions(text)
        }
    
    def extract_cardholder_name(self, text: str) -> Optional[str]:
        """Extract cardholder name using pattern matching"""
        patterns = [
            r'Cardholder\s+([A-Za-z\s]+)\s*\n',
            r'Cardholder:\s*([A-Za-z\s]+)',
            r'Customer Name\s+([A-Za-z\s]+)\s*\n',
            r'Customer Name:\s*([A-Za-z\s]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                if name and len(name) > 3 and name.lower() not in ['cardholder', 'customer', 'dear']:
                    return name
        return "Not Found"
    
    def extract_account_number(self, text: str) -> Optional[str]:
        """Extract last 4 digits of account number"""
        patterns = [
            r'Account\s+\*{4}\s*(\d{4})',
            r'Account\s+\*{4}\s*-\s*(\d{4})',
            r'Account\s+\*{4}\s*XXXX\s*(\d{4})',
            r'Card ending in\s+(\d{4})',
            r'\*{4}\s*(\d{4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return "Not Found"
    
    def extract_statement_period(self, text: str) -> Optional[Dict]:
        """Extract statement period dates"""
        patterns = [
            r'Statement Period\s+(\d{1,2}\s+\w{3}\s+\d{4})\s*-\s*(\d{1,2}\s+\w{3}\s+\d{4})',
            r'Billing Cycle\s+(\d{1,2}/\d{1,2}/\d{4})\s+to\s+(\d{1,2}/\d{1,2}/\d{4})',
            r'Statement\s+From\s+(\d{4}-\d{2}-\d{2})\s+To\s+(\d{4}-\d{2}-\d{2})',
            r'Statement\s+Date\s+(\w+\s+\d{1,2},\s+\d{4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if len(match.groups()) >= 2:
                    return {
                        'start_date': match.group(1).strip(),
                        'end_date': match.group(2).strip()
                    }
                else:
                    return {
                        'start_date': match.group(1).strip(),
                        'end_date': match.group(1).strip()
                    }
        return {"start_date": "Not Found", "end_date": "Not Found"}
    
    def extract_total_balance(self, text: str) -> Optional[float]:
        """Extract total balance amount"""
        patterns = [
            r'New Balance\s+Rs\s*([\d,]+\.?\d*)',
            r'Statement Balance\s+Rs\.\s*([\d,]+\.?\d*)',
            r'Outstanding Balance\s+\$([\d,]+\.?\d*)',
            r'Current\s+Balance\s+₹([\d,]+\.?\d*)',
            r'Total Balance\s+[₹$]?\s*([\d,]+\.?\d*)'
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
    
    def extract_minimum_payment(self, text: str) -> Optional[float]:
        """Extract minimum payment amount"""
        patterns = [
            r'Minimum Payment Due\s+Rs\s*([\d,]+\.?\d*)',
            r'Minimum Amount Due\s+Rs\.\s*([\d,]+\.?\d*)',
            r'Minimum Payment\s+Due\s+\$([\d,]+\.?\d*)',
            r'Min\.\s*Payment\s+₹([\d,]+\.?\d*)'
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
    
    def extract_credit_limit(self, text: str) -> Optional[float]:
        """Extract credit limit amount"""
        patterns = [
            r'Credit Limit\s+[₹$]?\s*([\d,]+\.?\d*)',
            r'Total Credit Limit\s+[₹$]?\s*([\d,]+\.?\d*)'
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
    
    def extract_available_limit(self, text: str) -> Optional[float]:
        """Extract available credit limit amount"""
        patterns = [
            r'Available Credit Limit\s+[₹$]?\s*([\d,]+\.?\d*)',
            r'Available Limit\s+[₹$]?\s*([\d,]+\.?\d*)'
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
    
    def extract_transactions(self, text: str) -> List[Dict]:
        """Extract transaction data"""
        transactions = []
        
        lines = text.split('\n')
        in_transaction_section = False
        
        for i, line in enumerate(lines):
            # Look for transaction table header
            if 'Date' in line and 'Description' in line:
                in_transaction_section = True
                continue
            
            if in_transaction_section:
                # Skip empty lines or section enders
                if not line.strip() or 'Contact us' in line:
                    break
                
                # Parse transaction line
                transaction = self.parse_transaction_line(line)
                if transaction:
                    transactions.append(transaction)
        
        return transactions
    
    def parse_transaction_line(self, line: str) -> Optional[Dict]:
        """Parse individual transaction line"""
        # Multiple date patterns for different formats
        date_patterns = [
            r'(\d{1,2}\s+\w{3}\s+\d{4})',      # 01 Sep 2025
            r'(\d{1,2}/\d{1,2}/\d{4})',        # 01/09/2025
            r'(\w+\s+\d{1,2},\s+\d{4})',       # Sep 05, 2025
            r'(\d{4}-\d{2}-\d{2})'             # 2025-09-12
        ]
        
        for date_pattern in date_patterns:
            date_match = re.search(date_pattern, line)
            if date_match:
                date_str = date_match.group(1)
                remaining = line[date_match.end():].strip()
                
                # Look for amount at the end (different currency symbols)
                amount_patterns = [
                    r'[₹]?\s*([-]?\d{1,3}(?:,\d{3})*\.?\d{0,2})\s*$',
                    r'Rs\.\s*([-]?\d{1,3}(?:,\d{3})*\.?\d{0,2})\s*$',
                    r'\$\s*([-]?\d{1,3}(?:,\d{3})*\.?\d{0,2})\s*$'
                ]
                
                for amount_pattern in amount_patterns:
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

    def get_supported_providers(self) -> List[str]:
        """Return list of supported providers"""
        return list(self.PROVIDERS.keys())