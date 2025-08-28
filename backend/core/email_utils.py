import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Email configuration from environment variables
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")

def send_mail(to, subject, body, file=None, file_name=None, cc=None):
    """
    Send email using SMTP
    
    Args:
        to: Email address(es) to send to (string or list)
        subject: Email subject
        body: Email body content
        file: Optional file path to attach
        file_name: Optional custom filename for attachment
        cc: Optional CC recipients (string or list)
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        # Check if email is configured
        if not SMTP_USER or not SMTP_PASSWORD:
            logger.error("Email configuration incomplete. Please check SMTP_USER and SMTP_PASSWORD")
            return False
            
        sent_from = SMTP_USER
        smtpserver = smtplib.SMTP("smtp.gmail.com", 587)
        smtpserver.ehlo()
        smtpserver.starttls()
        smtpserver.login(sent_from, SMTP_PASSWORD)
        
        if isinstance(to, str):
            to = [to]
        
        if cc is not None:
            if isinstance(cc, str):
                cc = [cc]
        else:
            cc = []

        if file is None:
            message = MIMEText(body, 'html')  # Use HTML for our templates
            message['From'] = sent_from
            message['To'] = ', '.join(to)
            if cc:
                message['Cc'] = ', '.join(cc)
            message['Subject'] = subject
            email_text = message.as_string()
            smtpserver.sendmail(sent_from, to + cc, email_text)
            smtpserver.quit()
        else:
            message = MIMEMultipart()
            message['From'] = sent_from
            message['To'] = ', '.join(to)
            if cc:
                message['Cc'] = ', '.join(cc)
            message['Subject'] = subject
            
            # The body and the attachments for the mail
            message.attach(MIMEText(body, 'html'))  # Use HTML for our templates
            
            attach_file_name = file
            attach_file = open(attach_file_name, 'rb')  # Open the file as binary mode
            payload = MIMEBase('application', 'octate-stream')
            payload.set_payload((attach_file).read())
            encoders.encode_base64(payload)  # encode the attachment
            
            # add payload header with filename
            if file_name is None:
                file_name = attach_file_name

            payload.add_header('Content-Disposition', 'attachment', filename=file_name)
            message.attach(payload)
            attach_file.close()

            text = message.as_string()
            smtpserver.sendmail(sent_from, to + cc, text)
            smtpserver.quit()
            
        logger.info(f"Email sent successfully to {to}")
        return True
        
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        return False

def send_otp_email(recipient_email: str, otp: str, employee_name: str) -> bool:
    """
    Send OTP email to employee
    
    Args:
        recipient_email (str): Employee's email address
        otp (str): One-time password
        employee_name (str): Employee's name
        
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        subject = "Your One-Time Password (OTP) - WFM System"
        
        # HTML email body
        body = f"""
        <html>
        <body>
            <h2>Welcome to WFM System!</h2>
            <p>Hello {employee_name},</p>
            <p>Your one-time password (OTP) for the WFM system is:</p>
            <h1 style="color: #007bff; font-size: 32px; text-align: center; padding: 20px; background-color: #f8f9fa; border-radius: 5px;">{otp}</h1>
            <p><strong>Important:</strong></p>
            <ul>
                <li>This OTP is valid for 10 minutes only</li>
                <li>Please use this password to log in to the system</li>
                <li>For security reasons, please change your password after first login</li>
                <li>Do not share this OTP with anyone</li>
            </ul>
            <p>If you did not request this OTP, please contact your system administrator immediately.</p>
            <br>
            <p>Best regards,<br>WFM System Team</p>
        </body>
        </html>
        """
        
        return send_mail(recipient_email, subject, body)
        
    except Exception as e:
        logger.error(f"Error creating OTP email: {e}")
        return False

def send_password_reset_email(recipient_email: str, otp: str, employee_name: str) -> bool:
    """
    Send new password email after password reset
    
    Args:
        recipient_email (str): Employee's email address
        otp (str): New password (using otp parameter for compatibility)
        employee_name (str): Employee's name
        
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        subject = "New Password - WFM System"
        
        # HTML email body
        body = f"""
        <html>
        <body>
            <h2>Password Reset Complete</h2>
            <p>Hello {employee_name},</p>
            <p>Your password for the WFM system has been reset successfully.</p>
            <p>Your new password is:</p>
            <h1 style="color: #28a745; font-size: 32px; text-align: center; padding: 20px; background-color: #f8f9fa; border-radius: 5px;">{otp}</h1>
            <p><strong>Important:</strong></p>
            <ul>
                <li>Use this password to log in to the system</li>
                <li>For security reasons, please change your password after first login</li>
                <li>Do not share this password with anyone</li>
                <li>If you did not request this reset, please contact your system administrator immediately</li>
            </ul>
            <p>You can now log in to the WFM system using your email address and this new password.</p>
            <br>
            <p>Best regards,<br>WFM System Team</p>
        </body>
        </html>
        """
        
        return send_mail(recipient_email, subject, body)
        
    except Exception as e:
        logger.error(f"Error creating password reset email: {e}")
        return False
