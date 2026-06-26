"""
WhatsApp Notification Manager
Uses Twilio WhatsApp API for real message delivery.
Falls back to stub/log mode if Twilio credentials are not configured.
"""
from flask import current_app
from app.extensions import db
from app.models.smart_features import NotificationLog


def send_whatsapp_message(member, message_body):
    """
    Send a WhatsApp message via Twilio WhatsApp API.
    Falls back to stub mode if credentials aren't configured.
    
    Returns True if sent successfully, False otherwise.
    """
    phone = _get_whatsapp_phone(member)
    if phone == 'Unknown':
        current_app.logger.warning(f"WhatsApp skipped for member {member.id}: no phone number")
        return False
    
    account_sid = current_app.config.get('TWILIO_ACCOUNT_SID')
    auth_token = current_app.config.get('TWILIO_AUTH_TOKEN')
    from_whatsapp = current_app.config.get('TWILIO_WHATSAPP_NUMBER', 'whatsapp:+14155238886')
    
    success = False
    error = None
    
    if account_sid and auth_token:
        success, error = _send_via_twilio_whatsapp(
            account_sid, auth_token, from_whatsapp, phone, message_body
        )
    else:
        # Stub mode
        success = True
        current_app.logger.info(f"WhatsApp stub: Would send to {phone}: {message_body[:80]}...")
    
    # Log to database
    _log_whatsapp(member, phone, message_body, 'sent' if success else 'failed', error)
    
    return success


def _get_whatsapp_phone(member):
    """Extract and format phone number for WhatsApp."""
    phone = getattr(member, 'phone', None) or 'Unknown'
    if phone != 'Unknown':
        phone = phone.strip().replace(' ', '').replace('-', '')
        # Add +91 prefix for Indian numbers
        if len(phone) == 10 and phone.isdigit():
            phone = '+91' + phone
        elif not phone.startswith('+'):
            phone = '+' + phone
    return phone


def _send_via_twilio_whatsapp(account_sid, auth_token, from_number, to_phone, message):
    """
    Send WhatsApp message via Twilio API.
    Docs: https://www.twilio.com/docs/whatsapp/api
    """
    try:
        from twilio.rest import Client
        client = Client(account_sid, auth_token)
        
        # Ensure whatsapp: prefix on both numbers
        if not from_number.startswith('whatsapp:'):
            from_number = f'whatsapp:{from_number}'
        to_whatsapp = f'whatsapp:{to_phone}' if not to_phone.startswith('whatsapp:') else to_phone
        
        msg = client.messages.create(
            from_=from_number,
            body=message,
            to=to_whatsapp
        )
        
        current_app.logger.info(f"WhatsApp sent to {to_phone}: SID={msg.sid}")
        return True, None
    
    except ImportError:
        return False, "twilio package not installed"
    except Exception as e:
        current_app.logger.error(f"WhatsApp send error: {e}")
        return False, str(e)


def _log_whatsapp(member, phone, message, status, error=None):
    """Log WhatsApp notification to database."""
    try:
        log = NotificationLog(
            member_id=member.id,
            type='whatsapp',
            recipient=phone,
            subject='WhatsApp Alert',
            content=message[:500],
            status=status,
            error_message=str(error) if error else None
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        current_app.logger.error(f"WhatsApp log failed: {e}")
        db.session.rollback()


# ─── Event-Specific WhatsApp Helpers ─────────────────────────────────

def send_whatsapp_book_issued(member, loan):
    msg = (
        f"📚 *SmartLib — Book Issued*\n\n"
        f"Hello {member.full_name}!\n"
        f"*{loan.book.title}* has been issued to you.\n"
        f"📅 Due Date: {loan.due_date.strftime('%d-%b-%Y')}\n\n"
        f"Happy reading! 🎉"
    )
    return send_whatsapp_message(member, msg)

def send_whatsapp_book_returned(member, loan):
    msg = (
        f"✅ *SmartLib — Book Returned*\n\n"
        f"Hello {member.full_name}!\n"
        f"*{loan.book.title}* has been returned successfully.\n"
        f"Thank you for reading! 📖"
    )
    return send_whatsapp_message(member, msg)

def send_whatsapp_overdue_alert(member, loan):
    msg = (
        f"⚠️ *SmartLib — Overdue Alert*\n\n"
        f"Hello {member.full_name},\n"
        f"Your book *{loan.book.title}* is overdue by *{loan.days_overdue} day(s)*.\n"
        f"📌 Please return it immediately to avoid fines.\n"
        f"Current fine rate: ₹2/day"
    )
    return send_whatsapp_message(member, msg)

def send_whatsapp_due_reminder(member, loan):
    msg = (
        f"🔔 *SmartLib — Return Reminder*\n\n"
        f"Hello {member.full_name},\n"
        f"Your book *{loan.book.title}* is due on *{loan.due_date.strftime('%d-%b-%Y')}*.\n"
        f"Please return on time to avoid fines."
    )
    return send_whatsapp_message(member, msg)

def send_whatsapp_fine_alert(member, fine):
    msg = (
        f"💸 *SmartLib — Fine Alert*\n\n"
        f"Hello {member.full_name},\n"
        f"A fine of *₹{fine.amount_total:.2f}* has been generated for overdue book(s).\n"
        f"Please clear it at the earliest."
    )
    return send_whatsapp_message(member, msg)

def send_whatsapp_book_available(member, book):
    msg = (
        f"🎉 *SmartLib — Book Available*\n\n"
        f"Hello {member.full_name}!\n"
        f"Great news! *{book.title}* is now available for pickup.\n"
        f"📌 Please collect it within 48 hours."
    )
    return send_whatsapp_message(member, msg)

def send_whatsapp_loan_renewed(member, loan):
    msg = (
        f"🔄 *SmartLib — Loan Renewed*\n\n"
        f"Hello {member.full_name},\n"
        f"Your loan for *{loan.book.title}* has been renewed.\n"
        f"📅 New due date: *{loan.due_date.strftime('%d-%b-%Y')}*"
    )
    return send_whatsapp_message(member, msg)
