# Password Security Implementation

This document describes the secure password handling implementation in the WFM backend system.

## Overview

The system uses industry-standard bcrypt hashing for password security, which provides:

- **One-way hashing**: Passwords cannot be decrypted
- **Salt generation**: Each password gets a unique salt
- **Adaptive cost**: Hashing becomes slower as computers get faster
- **Collision resistance**: Extremely unlikely for different passwords to produce the same hash

## Key Components

### 1. Password Utilities (`auth/utils.py`)

#### Core Functions

- `hash_password(password: str) -> str`: Hash a password using bcrypt
- `verify_password(plain_password: str, hashed_password: str) -> bool`: Verify a password against its hash
- `is_password_strong(password: str) -> tuple[bool, list[str]]`: Check password strength requirements
- `generate_secure_password(length: int = 12) -> str`: Generate a cryptographically secure random password

#### Advanced Functions

- `hash_password_with_salt(password: str, salt: str = None) -> tuple[str, str]`: Hash with custom salt
- `verify_password_with_salt(plain_password: str, hashed_password: str, salt: str) -> bool`: Verify with salt

### 2. Authentication Flow

#### Login Process

1. User submits email and password
2. System queries database for employee with matching email
3. System retrieves stored password hash
4. System verifies submitted password against stored hash
5. If verification succeeds, JWT token is generated and returned

#### Password Verification

```python
# In verify_employee_credentials function
stored_password_hash = employee.get("password")
if verify_password(password, stored_password_hash):
    # Login successful
    return employee_data
else:
    # Login failed
    return None
```

### 3. Employee Management

#### Creating Employees

- Passwords are automatically hashed before storage
- Plain text passwords are never stored in the database
- Password strength is validated during creation

#### Updating Passwords

- `update_employee_password()` function handles password updates
- Old password verification required for self-service changes
- Admin can reset any employee's password

## Security Features

### Password Requirements

- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

### Hash Storage

- Passwords are stored as bcrypt hashes
- Each hash includes a unique salt
- Hash format: `$2b$12$...` (bcrypt with cost factor 12)

### API Endpoints

#### `/auth/login`

- Accepts email and password
- Returns JWT token on successful authentication
- Logs login attempts for security monitoring

#### `/auth/change-password`

- Allows users to change their own password
- Requires current password verification
- Validates new password strength

#### `/auth/reset-password` (Admin Only)

- Allows administrators to reset employee passwords
- Requires admin role verification
- Generates secure random passwords if needed

## Database Schema

The `employees` table should include a `password` column:

```sql
ALTER TABLE employees ADD COLUMN password VARCHAR(255);
```

## Usage Examples

### Creating a New Employee

```python
from employees.services import create_employee

employee_data = {
    "name": "John Doe",
    "email": "john.doe@company.com",
    "role": "employee",
    "department": "IT",
    "password": "SecurePass123!"
}

new_employee = create_employee(employee_data)
# Password is automatically hashed and stored
```

### Verifying Login Credentials

```python
from auth.utils import verify_password

# During login
if verify_password(submitted_password, stored_hash):
    # Grant access
    pass
else:
    # Deny access
    pass
```

### Checking Password Strength

```python
from auth.utils import is_password_strong

is_strong, issues = is_password_strong("MyPassword123!")
if not is_strong:
    print(f"Password issues: {', '.join(issues)}")
```

## Testing

Run the test script to verify all password utilities:

```bash
cd backend
python test_password_utils.py
```

## Security Best Practices

1. **Never store plain text passwords**
2. **Use HTTPS for all authentication requests**
3. **Implement rate limiting on login attempts**
4. **Log security events (login attempts, password changes)**
5. **Regular security audits of password policies**
6. **Use environment variables for sensitive configuration**
7. **Implement account lockout after failed attempts**

## Migration from Plain Text

If migrating from a system with plain text passwords:

1. Add `password` column to employees table
2. Hash existing passwords using `hash_password()`
3. Update authentication logic to use hash verification
4. Remove plain text password columns
5. Force password reset on first login

## Dependencies

- `passlib[bcrypt]`: Password hashing library
- `bcrypt`: Cryptographic library for password hashing
- `secrets`: Cryptographically secure random number generation

## Performance Considerations

- bcrypt hashing is intentionally slow (cost factor 12)
- Login verification takes ~100-200ms per attempt
- This is a security feature, not a bug
- Consider implementing caching for frequently accessed user data

## Troubleshooting

### Common Issues

1. **"No password hash found"**: Employee record missing password
2. **"Password verification failed"**: Incorrect password or corrupted hash
3. **Import errors**: Ensure all dependencies are installed
4. **Database errors**: Check password column exists and is properly typed

### Debug Mode

Enable debug logging in development:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Future Enhancements

- **Multi-factor authentication (MFA)**
- **Password expiration policies**
- **Account lockout mechanisms**
- **Password history tracking**
- **Integration with enterprise SSO systems**
