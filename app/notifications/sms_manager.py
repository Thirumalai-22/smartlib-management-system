"""
SMS Notification Manager
Supports dual-provider: Fast2SMS (primary for India) and Twilio (fallback).
Falls back to stub/log mode if no API keys are configured.
"""
import requests as http_requests
from flask import current_app
from app.extensions import db
from app.models.smart_features import NotificationLog


def send_sms(member, message_body):
    """
    Send an SMS message using the configured provider.
    Auto-routes to Fast2SMS, Twilio, or stub mode based on config.
    
    Returns True if sent successfully, False otherwise.
    """
    phone = _get_phone(member)
    if phone == 'Unknown':
        current_app.logger.warning(f"SMS skipped for member {member.id}: no phone number")
        return False
    
    provider = current_app.config.get('SMS_PROVIDER', 'stub')
    
    success = False
    error = None
    
    if provider == 'fast2sms':
        success, error = _send_via_fast2sms(phone, message_body)
        if not success:
            # Fallback to Twilio if Fast2SMS fails
            current_app.logger.warning(f"Fast2SMS failed, trying Twilio fallback: {error}")
            success, error = _send_via_twilio_sms(phone, message_body)
    elif provider == 'twilio':
        success, error = _send_via_twilio_sms(phone, message_body)
    else:
        # Stub mode — just log it
        success = True
        current_app.logger.info(f"SMS stub: Would send to {phone}: {message_body[:80]}...")
    
    # Log to database
    _log_sms(member, phone, message_body, 'sent' if success else 'failed', error)
    
    return success


def _get_phone(member):
    """Extract phone number from member, cleaning it for SMS."""
    phone = getattr(member, 'phone', None) or 'Unknown'
    if phone != 'Unknown':
        # Strip whitespace and ensure proper format
        phone = phone.strip().replace(' ', '').replace('-', '')
        # Add +91 prefix for Indian numbers if not present
        if len(phone) == 10 and phone.isdigit():
            phone = '+91' + phone
        elif not phone.startswith('+'):
            phone = '+' + phone
    return phone


def _send_via_fast2sms(phone, message):
    """
    Send SMS via Fast2SMS Quick API (India).
    Docs: https://docs.fast2sms.com/
    """
    api_key = current_app.config.get('FAST2SMS_API_KEY')
    if not api_key:
        return False, "FAST2SMS_API_KEY not configured"
    
    try:
        # Strip +91 prefix for Fast2SMS (expects 10-digit Indian numbers)
        clean_phone = phone.replace('+91', '').replace('+', '')
        
        url = "https://www.fast2sms.com/dev/bulkV2"
        headers = {
            "authorization": api_key,
            "Content-Type": "application/json"
        }
        payload = {
            "route": "q",  # Quick SMS route
            "message": message,
            "language": "english",
            "flash": 0,
            "numbers": clean_phone
        }
        
        response = http_requests.post(url, json=payload, headers=headers, timeout=10)
        data = response.json()
        
        if response.status_code == 200 and data.get('return'):
            current_app.logger.info(f"Fast2SMS sent to {clean_phone}: {data.get('message')}")
            return True, None
        else:
            error_msg = data.get('message', f'HTTP {response.status_code}')
            current_app.logger.error(f"Fast2SMS error: {error_msg}")
            return False, error_msg
    
    except Exception as e:
        current_app.logger.error(f"Fast2SMS exception: {e}")
        return False, str(e)


def _send_via_twilio_sms(phone, message):
    """
    Send SMS via Twilio.
    Docs: https://www.twilio.com/docs/sms/send-messages
    """
    account_sid = current_app.config.get('TWILIO_ACCOUNT_SID')
    auth_token = current_app.config.get('TWILIO_AUTH_TOKEN')
    from_number = current_app.config.get('TWILIO_PHONE_NUMBER')
    
    if not all([account_sid, auth_token, from_number]):
        return False, "Twilio SMS credentials not configured"
    
    try:
        from twilio.rest import Client
        client = Client(account_sid, auth_token)
        
        msg = client.messages.create(
            body=message,
            from_=from_number,
            to=phone
        )
        
        current_app.logger.info(f"Twilio SMS sent to {phone}: SID={msg.sid}")
        return True, None
    
    except ImportError:
        return False, "twilio package not installed"
    except Exception as e:
        current_app.logger.error(f"Twilio SMS error: {e}")
        return False, str(e)


def _log_sms(member, phone, message, status, error=None):
    """Log SMS notification to database."""
    try:
        log = NotificationLog(
            member_id=member.id,
            type='sms',
            recipient=phone,
            subject='SMS Alert',
            content=message[:500],
            status=status,
            error_message=str(error) if error else None
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        current_app.logger.error(f"SMS log failed: {e}")
        db.session.rollback()


# ─── Event-Specific SMS Helpers ──────────────────────────────────────

def send_sms_book_issued(member, loan):
    msg = f"SmartLib: '{loan.book.title}' has been issued to you. Due: {loan.due_date.strftime('%d-%b-%Y')}. Happy reading!"
    return send_sms(member, msg)

def send_sms_book_returned(member, loan):
    msg = f"SmartLib: '{loan.book.title}' has been returned successfully. Thank you!"
    return send_sms(member, msg)

def send_sms_overdue(member, loan):
    msg = f"SmartLib Alert: '{loan.book.title}' is overdue by {loan.days_overdue} day(s). Please return it immediately to avoid fines."
    return send_sms(member, msg)

def send_sms_due_reminder(member, loan):
    msg = f"SmartLib Reminder: '{loan.book.title}' is due on {loan.due_date.strftime('%d-%b-%Y')}. Please return on time."
    return send_sms(member, msg)

def send_sms_fine_alert(member, fine):
    msg = f"SmartLib Alert: A fine of Rs.{fine.amount_total:.2f} has been added for overdue books. Please pay soon."
    return send_sms(member, msg)

def send_sms_book_available(member, book):
    msg = f"SmartLib: Great news! '{book.title}' is now available for pickup. Collect within 48 hours."
    return send_sms(member, msg)

def send_sms_loan_renewed(member, loan):
    msg = f"SmartLib: '{loan.book.title}' has been renewed. New due date: {loan.due_date.strftime('%d-%b-%Y')}."
    return send_sms(member, msg)

def send_sms_otp(member, otp):
    msg = f"Your SmartLib OTP is {otp}. Valid for 10 minutes."
    return send_sms(member, msg)
