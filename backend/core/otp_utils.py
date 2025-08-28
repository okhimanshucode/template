import secrets
import string
from datetime import datetime, timedelta
from typing import Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OTPManager:
    """Manager for generating and validating OTPs"""
    
    def __init__(self, otp_length: int = 8, otp_expiry_minutes: int = 10):
        """
        Initialize OTP Manager
        
        Args:
            otp_length (int): Length of OTP (default: 8)
            otp_expiry_minutes (int): OTP expiry time in minutes (default: 10)
        """
        self.otp_length = otp_length
        self.otp_expiry_minutes = otp_expiry_minutes
    
    def generate_otp(self) -> str:
        """
        Generate a secure OTP
        
        Returns:
            str: Generated OTP
        """
        try:
            # Use only digits for OTP (more user-friendly)
            digits = string.digits
            otp = ''.join(secrets.choice(digits) for _ in range(self.otp_length))
            
            logger.info(f"Generated OTP of length {self.otp_length}")
            return otp
            
        except Exception as e:
            logger.error(f"Error generating OTP: {e}")
            # Fallback to a simple random OTP
            import random
            return ''.join(random.choices(string.digits, k=self.otp_length))
    
    def generate_secure_password(self, length: int = 12) -> str:
        """
        Generate a secure random password for initial setup
        
        Args:
            length (int): Length of password (default: 12)
            
        Returns:
            str: Secure random password
        """
        try:
            # Define character sets
            lowercase = string.ascii_lowercase
            uppercase = string.ascii_uppercase
            digits = string.digits
            symbols = "!@#$%^&*()_+-=[]{}|;:,.<>?"
            
            # Ensure at least one character from each set
            password = [
                secrets.choice(lowercase),
                secrets.choice(uppercase),
                secrets.choice(digits),
                secrets.choice(symbols)
            ]
            
            # Fill the rest with random characters
            all_chars = lowercase + uppercase + digits + symbols
            password.extend(secrets.choice(all_chars) for _ in range(length - 4))
            
            # Shuffle the password
            import random
            random.shuffle(password)
            
            return ''.join(password)
            
        except Exception as e:
            logger.error(f"Error generating secure password: {e}")
            # Fallback to simple random password
            import random
            chars = string.ascii_letters + string.digits + "!@#$%^&*"
            return ''.join(random.choice(chars) for _ in range(length))
    
    def is_otp_expired(self, created_at: datetime) -> bool:
        """
        Check if OTP has expired
        
        Args:
            created_at (datetime): When the OTP was created
            
        Returns:
            bool: True if OTP has expired, False otherwise
        """
        try:
            expiry_time = created_at + timedelta(minutes=self.otp_expiry_minutes)
            return datetime.utcnow() > expiry_time
            
        except Exception as e:
            logger.error(f"Error checking OTP expiry: {e}")
            return True  # Assume expired if error
    
    def get_otp_expiry_time(self) -> datetime:
        """
        Get the expiry time for a newly created OTP
        
        Returns:
            datetime: Expiry time
        """
        return datetime.utcnow() + timedelta(minutes=self.otp_expiry_minutes)
    
    def validate_otp_format(self, otp: str) -> bool:
        """
        Validate OTP format
        
        Args:
            otp (str): OTP to validate
            
        Returns:
            bool: True if OTP format is valid, False otherwise
        """
        try:
            if not otp:
                return False
            
            # Check length
            if len(otp) != self.otp_length:
                return False
            
            # Check if all characters are digits
            if not otp.isdigit():
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating OTP format: {e}")
            return False

# Global OTP manager instance
otp_manager = OTPManager()

def generate_otp() -> str:
    """Convenience function to generate OTP"""
    return otp_manager.generate_otp()

def generate_secure_password(length: int = 12) -> str:
    """Convenience function to generate secure password"""
    return otp_manager.generate_secure_password(length)

def is_otp_expired(created_at: datetime) -> bool:
    """Convenience function to check OTP expiry"""
    return otp_manager.is_otp_expired(created_at)

def get_otp_expiry_time() -> datetime:
    """Convenience function to get OTP expiry time"""
    return otp_manager.get_otp_expiry_time()

def validate_otp_format(otp: str) -> bool:
    """Convenience function to validate OTP format"""
    return otp_manager.validate_otp_format(otp)
