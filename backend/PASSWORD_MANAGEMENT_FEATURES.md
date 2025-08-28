# Password Management Features

This document describes the comprehensive password management system implemented in the WFM system, including OTP functionality, password reset, and security features.

## Overview

The WFM system now includes a robust password management system that provides:

- **Forgot Password** functionality that generates and sends new passwords via email
- **Change Password** for authenticated users
- **Automatic password generation** for new employees
- **Password strength validation**
- **Secure password hashing** using bcrypt
- **Audit logging** for all password-related activities

## Features

### 1. Forgot Password

**Endpoint**: `POST /employees/forgot-password`

- Generates a new secure password for the employee
- Sends the new password to employee's registered email address
- Updates the employee's password in the database immediately
- Includes comprehensive error handling and validation
- No OTP verification required - user can login directly with new password

**Request**:

```json
{
  "email_address": "employee@example.com"
}
```

**Response**:

```json
{
  "status": "success",
  "code": 200,
  "message": "New password has been sent to your email address",
  "data": {
    "email": "employee@example.com"
  }
}
```

### 2. Reset Password with OTP

**Endpoint**: `POST /employees/reset-password`

- Verifies OTP and allows setting new password
- Validates password strength requirements
- Updates password in database with new hashed value
- Logs password reset activity for audit purposes

**Request**:

```json
{
  "email_address": "employee@example.com",
  "otp": "12345678",
  "new_password": "NewSecurePassword123!"
}
```

### 3. Change Password

**Endpoint**: `POST /employees/change-password`

- Allows authenticated users to change their password
- Requires current password verification
- Validates new password strength
- Logs password change activity

**Request**:

```json
{
  "current_password": "OldPassword123!",
  "new_password": "NewSecurePassword456!",
  "confirm_password": "NewSecurePassword456!"
}
```

### 4. OTP Verification

**Endpoint**: `POST /employees/verify-otp`

- Verifies OTP without resetting password
- Useful for OTP validation before proceeding with other operations
- Checks OTP expiry and format

**Request**:

```json
{
  "email_address": "employee@example.com",
  "otp": "12345678"
}
```

### 5. Password Strength Check

**Endpoint**: `POST /employees/check-password-strength`

- Analyzes password strength
- Provides specific feedback on password requirements
- Suggests improvements for weak passwords

**Request**:

```json
"password": "MyPassword123!"
```

**Response**:

```json
{
  "status": "success",
  "code": 200,
  "is_strong": true,
  "issues": [],
  "suggestions": []
}
```

### 6. Initial Password Generation

**Endpoint**: `POST /employees/generate-initial-password/{email_address}`

- Generates secure initial password for existing employees
- Sends password via email
- Useful for admin-initiated password resets

## Security Features

### Password Requirements

Passwords must meet the following criteria:

- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

### OTP Security

- **Length**: 8 digits (configurable)
- **Expiry**: 10 minutes (configurable)
- **Format**: Numeric only for user-friendliness
- **Storage**: Hashed using bcrypt in password column

### Password Hashing

- Uses bcrypt with salt for secure password storage
- Implements industry-standard hashing algorithms
- Protects against rainbow table attacks

## Database Schema

The system uses the existing `employees` table structure:

```sql
-- Password is stored in the password column
-- OTP is temporarily stored as hashed password during reset process
-- updated_at field tracks when password was last changed
```

## Email Integration

### Automatic OTP Sending

- **New Employee Creation**: Automatically generates and sends initial password
- **Forgot Password**: Sends OTP for password reset
- **Password Reset**: Sends confirmation of successful reset

### Email Templates

- Professional HTML email templates
- Clear instructions and security warnings
- Responsive design for various email clients

## Audit and Logging

All password-related activities are logged for security and compliance:

- **Password Reset**: Via OTP
- **Password Change**: By authenticated user
- **Initial Password Generation**: For new employees
- **Failed Attempts**: Invalid OTPs, expired OTPs

## Error Handling

Comprehensive error handling for various scenarios:

- **Invalid Email**: Employee not found
- **Invalid OTP**: Wrong or expired OTP
- **Weak Password**: Password doesn't meet requirements
- **Email Failure**: SMTP errors, network issues
- **Database Errors**: Connection issues, constraint violations

## Configuration

### Environment Variables

```bash
# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SENDER_EMAIL=your-email@gmail.com

# Security Configuration
OTP_LENGTH=8
OTP_EXPIRY_MINUTES=10
PASSWORD_MIN_LENGTH=8
```

### Customization

- OTP length and expiry time are configurable
- Email templates can be customized
- Password strength requirements can be adjusted
- SMTP settings support various email providers

## Usage Examples

### Frontend Integration

```javascript
// Forgot Password
const forgotPassword = async (email) => {
  const response = await fetch("/employees/forgot-password", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email_address: email }),
  });
  return response.json();
};

// Reset Password
const resetPassword = async (email, otp, newPassword) => {
  const response = await fetch("/employees/reset-password", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      email_address: email,
      otp: otp,
      new_password: newPassword,
    }),
  });
  return response.json();
};
```

### Testing

1. **Create Test Employee**: Use the create employee endpoint
2. **Test Forgot Password**: Request OTP for existing employee
3. **Verify OTP**: Use the verify OTP endpoint
4. **Reset Password**: Complete password reset process
5. **Test Login**: Verify new password works

## Best Practices

### For Users

- Use strong, unique passwords
- Don't share OTPs with anyone
- Change password after first login
- Use password manager for secure storage

### For Administrators

- Monitor audit logs regularly
- Configure appropriate email settings
- Set reasonable OTP expiry times
- Implement rate limiting if needed

### For Developers

- Never log plain text passwords
- Implement proper error handling
- Use secure communication channels
- Follow security best practices

## Troubleshooting

### Common Issues

1. **Email Not Sent**: Check SMTP configuration
2. **OTP Expired**: Request new OTP
3. **Invalid OTP**: Verify OTP format and entry
4. **Password Too Weak**: Check strength requirements

### Debug Information

- Check application logs for detailed error messages
- Verify email configuration settings
- Confirm database connectivity
- Test SMTP connection manually

## Future Enhancements

Potential improvements for future versions:

- **SMS OTP**: Alternative to email OTP
- **Biometric Authentication**: Fingerprint, face recognition
- **Multi-Factor Authentication**: Additional security layers
- **Password History**: Prevent password reuse
- **Account Lockout**: Temporary lockout after failed attempts
- **Password Expiry**: Force periodic password changes
