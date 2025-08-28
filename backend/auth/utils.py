import bcrypt
from passlib.context import CryptContext
from typing import Optional
import os

# Create password context with bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt
    
    Args:
        password (str): Plain text password
        
    Returns:
        str: Hashed password
    """
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password
    
    Args:
        plain_password (str): Plain text password to verify
        hashed_password (str): Hashed password from database
        
    Returns:
        bool: True if password matches, False otherwise
    """
    print(f"Hashed password: {hashed_password}")
    print(f"Plain password: {plain_password}")
    return pwd_context.verify(plain_password, hashed_password)

def generate_salt() -> str:
    """
    Generate a random salt for additional security
    
    Returns:
        str: Random salt string
    """
    return bcrypt.gensalt().decode('utf-8')

def hash_password_with_salt(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    """
    Hash a password with a custom salt
    
    Args:
        password (str): Plain text password
        salt (str, optional): Custom salt. If None, generates a new one
        
    Returns:
        tuple[str, str]: (hashed_password, salt)
    """
    if salt is None:
        salt = generate_salt()
    
    # Combine password and salt
    salted_password = password + salt
    hashed = hash_password(salted_password)
    
    return hashed, salt

def verify_password_with_salt(plain_password: str, hashed_password: str, salt: str) -> bool:
    """
    Verify a plain password against a hashed password with salt
    
    Args:
        plain_password (str): Plain text password to verify
        hashed_password (str): Hashed password from database
        salt (str): Salt used during hashing
        
    Returns:
        bool: True if password matches, False otherwise
    """
    salted_password = plain_password + salt
    return verify_password(salted_password, hashed_password)

def is_password_strong(password: str) -> tuple[bool, list[str]]:
    """
    Check if a password meets security requirements
    
    Args:
        password (str): Password to check
        
    Returns:
        tuple[bool, list[str]]: (is_strong, list_of_issues)
    """
    issues = []
    
    if len(password) < 8:
        issues.append("Password must be at least 8 characters long")
    
    if not any(c.isupper() for c in password):
        issues.append("Password must contain at least one uppercase letter")
    
    if not any(c.islower() for c in password):
        issues.append("Password must contain at least one lowercase letter")
    
    if not any(c.isdigit() for c in password):
        issues.append("Password must contain at least one number")
    
    if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        issues.append("Password must contain at least one special character")
    
    return len(issues) == 0, issues

def generate_secure_password(length: int = 12) -> str:
    """
    Generate a secure random password
    
    Args:
        length (int): Length of the password (default: 12)
        
    Returns:
        str: Secure random password
    """
    import secrets
    import string
    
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
