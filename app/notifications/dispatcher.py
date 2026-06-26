"""
Unified Notification Dispatcher
Central routing engine for all SmartLib notifications.

All notification triggers should call `notify()` — it routes to the correct
channels (email, SMS, WhatsApp, in-app) based on member preferences and system config.
"""
from flask import current_app


# ─── Event → Channel Function Mappings ───────────────────────────────

def _get_email_handler(event_type):
    """Return the email handler function for a given event type."""
    from app.notifications.email_manager import (
        send_book_issued_notification,
        send_book_returned_notification,
        send_overdue_notification,
        send_due_soon_notification,
        send_fine_generated_notification,
        send_book_available_notification,
    )
    
    handlers = {
        'book_issued': lambda member, ctx: send_book_issued_notification(member, ctx['loan']),
        'book_returned': lambda member, ctx: send_book_returned_notification(member, ctx['loan']),
        'overdue': lambda member, ctx: send_overdue_notification(member, ctx['loan']),
        'due_soon': lambda member, ctx: send_due_soon_notification(member, ctx['loan']),
        'fine_generated': lambda member, ctx: send_fine_generated_notification(member, ctx['fine']),
        'book_available': lambda member, ctx: send_book_available_notification(member, ctx['book']),
        'loan_renewed': lambda member, ctx: _send_renewal_email(member, ctx['loan']),
    }
    return handlers.get(event_type)


def _get_sms_handler(event_type):
    """Return the SMS handler function for a given event type."""
    from app.notifications.sms_manager import (
        send_sms_book_issued,
        send_sms_book_returned,
        send_sms_overdue,
        send_sms_due_reminder,
        send_sms_fine_alert,
        send_sms_book_available,
        send_sms_loan_renewed,
    )
    
    handlers = {
        'book_issued': lambda member, ctx: send_sms_book_issued(member, ctx['loan']),
        'book_returned': lambda member, ctx: send_sms_book_returned(member, ctx['loan']),
        'overdue': lambda member, ctx: send_sms_overdue(member, ctx['loan']),
        'due_soon': lambda member, ctx: send_sms_due_reminder(member, ctx['loan']),
        'fine_generated': lambda member, ctx: send_sms_fine_alert(member, ctx['fine']),
        'book_available': lambda member, ctx: send_sms_book_available(member, ctx['book']),
        'loan_renewed': lambda member, ctx: send_sms_loan_renewed(member, ctx['loan']),
    }
    return handlers.get(event_type)


def _get_whatsapp_handler(event_type):
    """Return the WhatsApp handler function for a given event type."""
    from app.notifications.whatsapp_manager import (
        send_whatsapp_book_issued,
        send_whatsapp_book_returned,
        send_whatsapp_overdue_alert,
        send_whatsapp_due_reminder,
        send_whatsapp_fine_alert,
        send_whatsapp_book_available,
        send_whatsapp_loan_renewed,
    )
    
    handlers = {
        'book_issued': lambda member, ctx: send_whatsapp_book_issued(member, ctx['loan']),
        'book_returned': lambda member, ctx: send_whatsapp_book_returned(member, ctx['loan']),
        'overdue': lambda member, ctx: send_whatsapp_overdue_alert(member, ctx['loan']),
        'due_soon': lambda member, ctx: send_whatsapp_due_reminder(member, ctx['loan']),
        'fine_generated': lambda member, ctx: send_whatsapp_fine_alert(member, ctx['fine']),
        'book_available': lambda member, ctx: send_whatsapp_book_available(member, ctx['book']),
        'loan_renewed': lambda member, ctx: send_whatsapp_loan_renewed(member, ctx['loan']),
    }
    return handlers.get(event_type)


def _get_in_app_handler(event_type):
    """Return the in-app handler function for a given event type."""
    from app.notifications.in_app_manager import (
        notify_book_issued,
        notify_book_returned,
        notify_overdue,
        notify_due_reminder,
        notify_fine_generated,
        notify_book_available,
        notify_loan_renewed,
    )
    
    handlers = {
        'book_issued': lambda member, ctx: notify_book_issued(member, ctx['loan']),
        'book_returned': lambda member, ctx: notify_book_returned(member, ctx['loan']),
        'overdue': lambda member, ctx: notify_overdue(member, ctx['loan']),
        'due_soon': lambda member, ctx: notify_due_reminder(member, ctx['loan']),
        'fine_generated': lambda member, ctx: notify_fine_generated(member, ctx['fine']),
        'book_available': lambda member, ctx: notify_book_available(member, ctx['book']),
        'loan_renewed': lambda member, ctx: notify_loan_renewed(member, ctx['loan']),
    }
    return handlers.get(event_type)


# ─── Main Dispatcher ─────────────────────────────────────────────────

def notify(member, event_type, context):
    """
    Unified notification dispatcher.
    Routes notifications to all configured channels based on member preferences.
    
    Args:
        member: Member model instance
        event_type: str - one of:
            'book_issued', 'book_returned', 'overdue', 'due_soon',
            'fine_generated', 'book_available', 'loan_renewed'
        context: dict - event-specific data, e.g.:
            {'loan': loan_obj}
            {'fine': fine_obj}
            {'book': book_obj}
            {'loan': loan_obj, 'fine': fine_obj}
    
    Returns:
        dict: Results per channel {'email': True, 'sms': False, ...}
    """
    results = {}
    
    # Get system-level enabled channels
    enabled_channels = current_app.config.get(
        'NOTIFICATION_CHANNELS_ENABLED', ['email', 'sms', 'whatsapp', 'in_app']
    )
    
    # Get member preferences (default to email + in_app if not set)
    member_prefs = getattr(member, 'notification_preferences', None) or {
        'email': True, 'sms': True, 'whatsapp': False, 'in_app': True
    }
    
    # Channel dispatch table
    channel_handlers = {
        'email': _get_email_handler(event_type),
        'sms': _get_sms_handler(event_type),
        'whatsapp': _get_whatsapp_handler(event_type),
        'in_app': _get_in_app_handler(event_type),
    }
    
    for channel, handler in channel_handlers.items():
        # Skip if channel not enabled at system level
        if channel not in enabled_channels:
            results[channel] = 'disabled'
            continue
        
        # Skip if member opted out (except in_app which is always on for overdue/fine)
        is_critical = event_type in ('overdue', 'fine_generated')
        member_wants = member_prefs.get(channel, False)
        
        if not member_wants and not (channel == 'in_app' and is_critical):
            results[channel] = 'opted_out'
            continue
        
        # Skip if no handler exists for this event
        if not handler:
            results[channel] = 'no_handler'
            continue
        
        # Dispatch
        try:
            success = handler(member, context)
            results[channel] = 'sent' if success else 'failed'
        except Exception as e:
            current_app.logger.error(
                f"Notification dispatch error [{channel}][{event_type}] "
                f"for member {member.id}: {e}"
            )
            results[channel] = 'error'
    
    # Log the dispatch summary
    channel_summary = ', '.join(f'{k}={v}' for k, v in results.items())
    current_app.logger.info(
        f"Notification dispatched: event={event_type}, member={member.id}, {channel_summary}"
    )
    
    return results


# ─── Helper for missing email templates ──────────────────────────────

def _send_renewal_email(member, loan):
    """Send loan renewal confirmation email (no dedicated template — use generic)."""
    from app.notifications.email_manager import send_smart_email
    subject = f"[SmartLib] Loan Renewed: {loan.book.title}"
    return send_smart_email(member, subject, "book_issued.html", loan=loan)
