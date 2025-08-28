#!/usr/bin/env python3
"""
Test script for password management features
Run this script to test the OTP and password functionality
"""

import sys
import os
import requests
import json
from datetime import datetime

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configuration
BASE_URL = "http://localhost:8000"
TEST_EMAIL = "test@example.com"
TEST_EMPLOYEE_NAME = "Test User"

def test_password_strength():
    """Test password strength checking"""
    print("Testing password strength check...")
    
    try:
        # Test weak password
        response = requests.post(f"{BASE_URL}/employees/check-password-strength", 
                               json="weak")
        print(f"Weak password test: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Password strength: {data}")
        
        # Test strong password
        response = requests.post(f"{BASE_URL}/employees/check-password-strength", 
                               json="StrongPass123!")
        print(f"Strong password test: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Password strength: {data}")
            
    except Exception as e:
        print(f"Error testing password strength: {e}")

def test_forgot_password():
    """Test forgot password functionality"""
    print("\nTesting forgot password...")
    
    try:
        payload = {
            "email_address": TEST_EMAIL
        }
        
        response = requests.post(f"{BASE_URL}/employees/forgot-password", 
                               json=payload)
        print(f"Forgot password response: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data}")
            return data
        else:
            print(f"Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"Error testing forgot password: {e}")
        return None

def test_otp_verification(otp="12345678"):
    """Test OTP verification"""
    print(f"\nTesting OTP verification with OTP: {otp}...")
    
    try:
        payload = {
            "email_address": TEST_EMAIL,
            "otp": otp
        }
        
        response = requests.post(f"{BASE_URL}/employees/verify-otp", 
                               json=payload)
        print(f"OTP verification response: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"OTP verification result: {data}")
            return data
        else:
            print(f"Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"Error testing OTP verification: {e}")
        return None

def test_reset_password(otp="12345678", new_password="NewSecurePass123!"):
    """Test password reset"""
    print(f"\nTesting password reset with OTP: {otp}...")
    
    try:
        payload = {
            "email_address": TEST_EMAIL,
            "otp": otp,
            "new_password": new_password
        }
        
        response = requests.post(f"{BASE_URL}/employees/reset-password", 
                               json=payload)
        print(f"Password reset response: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Password reset result: {data}")
            return data
        else:
            print(f"Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"Error testing password reset: {e}")
        return None

def test_initial_password_generation():
    """Test initial password generation"""
    print("\nTesting initial password generation...")
    
    try:
        response = requests.post(f"{BASE_URL}/employees/generate-initial-password/{TEST_EMAIL}")
        print(f"Initial password generation response: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Initial password generation result: {data}")
            return data
        else:
            print(f"Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"Error testing initial password generation: {e}")
        return None

def main():
    """Main test function"""
    print("=" * 60)
    print("Password Management Features Test")
    print("=" * 60)
    print(f"Base URL: {BASE_URL}")
    print(f"Test Email: {TEST_EMAIL}")
    print(f"Timestamp: {datetime.now()}")
    print("=" * 60)
    
    # Test password strength checking
    test_password_strength()
    
    # Test forgot password (this will fail if email not configured)
    print("\n" + "=" * 60)
    print("Note: Email tests will fail if SMTP is not configured")
    print("Check EMAIL_CONFIGURATION.md for setup instructions")
    print("=" * 60)
    
    # Test forgot password
    forgot_result = test_forgot_password()
    
    if forgot_result and forgot_result.get("status") == "success":
        # Test OTP verification with a dummy OTP
        test_otp_verification()
        
        # Test password reset with a dummy OTP
        test_reset_password()
    
    # Test initial password generation
    test_initial_password_generation()
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
