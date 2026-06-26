"""
Notification Service: Email notifications via Flask-Mail
"""
from flask import current_app, render_template_string
from app.extensions import mail


def send_email(to: str, subject: str, body: str, html: str = None):
    """Send an email using Flask-Mail."""
    try:
        from flask_mail import Message
        msg = Message(
            subject=subject,
            recipients=[to],
            body=body,
            html=html,
            sender=current_app.config.get('MAIL_DEFAULT_SENDER', 'noreply@smartlib.in')
        )
        mail.send(msg)
        current_app.logger.info(f"Email sent to {to}: {subject}")
        return True
    except Exception as e:
        current_app.logger.error(f"Email send failed to {to}: {e}")
        return False


def send_overdue_notification(member, loan):
    """Send overdue book reminder email."""
    subject = f"[SmartLib] Overdue Book: {loan.book.title}"
    body = f"""Dear {member.full_name},

Your borrowed book "{loan.book.title}" was due on {loan.due_date.strftime('%d-%b-%Y')}.

Please return it at the earliest to avoid accumulating fines.
Current fine: ₹{loan.days_overdue * 2:.2f}

Member Code: {member.member_code}

— SmartLib Team
Anna Centenary Library Branch
"""
    return send_email(member.email, subject, body)


def send_due_soon_notification(member, loan):
    """Send reminder for books due soon."""
    subject = f"[SmartLib] Return Reminder: {loan.book.title}"
    body = f"""Dear {member.full_name},

This is a friendly reminder that your borrowed book "{loan.book.title}" 
is due on {loan.due_date.strftime('%d-%b-%Y')} ({loan.days_until_due} day(s) remaining).

Please return it on time to avoid fines (₹2/day).

You can also renew online if no one is waiting for this book.

— SmartLib Team
"""
    return send_email(member.email, subject, body)


def send_book_available_notification(member, book):
    """Notify member that a reserved book is now available."""
    subject = f"[SmartLib] Book Available: {book.title}"
    body = f"""Dear {member.full_name},

Great news! The book "{book.title}" you reserved is now available for pickup.

Please collect it within 48 hours or your reservation will be automatically cancelled.

Member Code: {member.member_code}

— SmartLib Team
"""
    return send_email(member.email, subject, body)


def send_password_reset_email(member, code):
    """Send password reset verification code email."""
    subject = "[SmartLib] Password Reset Verification Code"
    body = f"""Dear {member.full_name},

We received a request to reset your password for your SmartLib account.

Your verification code is: {code}

This code will expire in 10 minutes. If you did not request a password reset, please ignore this email.

— SmartLib Team
"""
    html = f"""
    <div style="background-color: #0f111a; color: #e0e0e0; font-family: 'Space Grotesk', -apple-system, sans-serif; padding: 40px; border: 2px solid #00ffff; max-width: 600px; margin: 0 auto; box-shadow: 0 0 15px rgba(0, 255, 255, 0.2);">
        <h2 style="font-family: 'Orbitron', sans-serif; color: #00ffff; text-shadow: 0 0 5px #00ffff; text-transform: uppercase; margin-top: 0;">Smart<span style="color: #fff;">Lib</span></h2>
        <p style="font-size: 14px; color: #a0a0a0; font-family: monospace;">// PASSWORD RESET SERVICE</p>
        <hr style="border: 1px solid #2c334d; margin: 20px 0;">
        <p>Dear <strong>{member.full_name}</strong>,</p>
        <p>We received a request to reset your password for your SmartLib account.</p>
        <div style="background-color: #161a26; border: 1px solid #ff00ff; padding: 20px; text-align: center; margin: 30px 0; box-shadow: 0 0 10px rgba(255, 0, 255, 0.2);">
            <p style="font-family: 'Fira Code', monospace; color: #ff00ff; font-size: 12px; margin: 0 0 10px 0; text-transform: uppercase; letter-spacing: 2px;">Verification Code</p>
            <p style="font-family: 'Orbitron', sans-serif; color: #00ffff; font-size: 32px; font-weight: 700; margin: 0; letter-spacing: 8px; text-shadow: 0 0 10px #00ffff;">{code}</p>
        </div>
        <p style="font-size: 13px; color: #8c8c8c;">This verification code will expire in <strong>10 minutes</strong>. If you did not request this, you can safely ignore this email.</p>
        <hr style="border: 1px solid #2c334d; margin: 20px 0;">
        <p style="font-size: 12px; color: #6b6b6b;">This is an automated system notification. Please do not reply directly to this message.</p>
    </div>
    """
    return send_email(member.email, subject, body, html=html)

