"""
Advanced Email Manager using Flask-Mail and HTML Templates
"""
from flask import current_app, render_template
from flask_mail import Message
from app.extensions import mail, db
from app.models.smart_features import NotificationLog

def log_notification(member_id, notif_type, recipient, subject, content, status, error=None):
    """Log the notification to the database."""
    try:
        log = NotificationLog(
            member_id=member_id,
            type=notif_type,
            recipient=recipient,
            subject=subject,
            content=content,
            status=status,
            error_message=str(error) if error else None
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        current_app.logger.error(f"Failed to log notification: {e}")
        db.session.rollback()

def send_smart_email(member, subject, template_name, **kwargs):
    """
    Send an HTML email using the specified template and log it.
    """
    try:
        html_body = render_template(f"emails/{template_name}", member=member, **kwargs)
        
        msg = Message(
            subject=subject,
            recipients=[member.email],
            html=html_body,
            sender=current_app.config.get('MAIL_DEFAULT_SENDER', 'noreply@smartlib.in')
        )
        
        mail.send(msg)
        current_app.logger.info(f"Smart email sent to {member.email}: {subject}")
        log_notification(member.id, 'email', member.email, subject, "HTML Content", 'sent')
        return True
    except Exception as e:
        current_app.logger.error(f"Smart email failed to {member.email}: {e}")
        log_notification(member.id, 'email', member.email, subject, "HTML Content", 'failed', e)
        return False

# Drop-in replacements for existing functions

def send_overdue_notification(member, loan):
    subject = f"[SmartLib] Overdue Book Alert: {loan.book.title}"
    return send_smart_email(member, subject, "overdue_alert.html", loan=loan)

def send_due_soon_notification(member, loan):
    subject = f"[SmartLib] Return Reminder: {loan.book.title}"
    return send_smart_email(member, subject, "due_reminder.html", loan=loan)

def send_book_available_notification(member, book):
    subject = f"[SmartLib] Book Available: {book.title}"
    return send_smart_email(member, subject, "book_available.html", book=book)

def send_fine_generated_notification(member, fine):
    subject = f"[SmartLib] Fine Generated for Overdue Book"
    return send_smart_email(member, subject, "fine_generated.html", fine=fine)

def send_book_issued_notification(member, loan):
    subject = f"[SmartLib] Book Issued: {loan.book.title}"
    return send_smart_email(member, subject, "book_issued.html", loan=loan)

def send_book_returned_notification(member, loan):
    subject = f"[SmartLib] Book Returned: {loan.book.title}"
    return send_smart_email(member, subject, "book_returned.html", loan=loan)
