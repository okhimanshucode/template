# Email Configuration Guide

This document explains how to configure email functionality for the WFM system, including OTP and password reset features.

## Environment Variables

Add the following environment variables to your `.env` file:

```bash
# Email Configuration for OTP and Notifications
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

## Gmail Setup (Recommended)

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password**:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate a new app password for "Mail"
   - Use this password in `SMTP_PASSWORD`

## Other Email Providers

The system is currently configured for Gmail SMTP. For other providers, you may need to modify the `send_mail` function in `core/email_utils.py`:

### Outlook/Hotmail

```python
smtpserver = smtplib.SMTP("smtp-mail.outlook.com", 587)
```

### Yahoo

```python
smtpserver = smtplib.SMTP("smtp.mail.yahoo.com", 587)
```

### Custom SMTP Server

```python
smtpserver = smtplib.SMTP("your-smtp-server.com", 587)
```

## Testing Email Configuration

1. Start the application
2. Create a new employee or use the forgot password feature
3. Check the application logs for email sending status
4. Verify emails are received in the target inbox

## Troubleshooting

### Common Issues

1. **Authentication Failed**: Check username/password and 2FA settings
2. **Connection Refused**: Verify SMTP server and port
3. **Email Not Sent**: Check application logs for detailed error messages

### Security Notes

- Never commit `.env` files to version control
- Use app passwords instead of regular passwords for Gmail
- Consider using environment-specific configurations for production

## Production Considerations

- Use dedicated email service (SendGrid, Mailgun, etc.) for production
- Implement email rate limiting
- Monitor email delivery success rates
- Set up email bounce handling

## Code Structure

The email system uses a simple `send_mail` function that:

- Accepts recipient(s), subject, body, and optional file attachments
- Automatically handles HTML formatting for OTP emails
- Supports CC recipients
- Includes comprehensive error handling
- Uses environment variables for configuration

### Example Usage

```python
from core.email_utils import send_mail

# Send simple email
send_mail("user@example.com", "Subject", "Email body")

# Send with CC
send_mail("user@example.com", "Subject", "Email body", cc="manager@example.com")

# Send with attachment
send_mail("user@example.com", "Subject", "Email body", file="path/to/file.pdf")
```
