"""
In-App Notification Manager
Creates and manages notifications displayed in the notification bell/center UI.
"""
from flask import current_app, url_for
from app.extensions import db
from app.models.smart_features import InAppNotification, NotificationLog


def create_notification(member, title, message, category='system', icon='fa-bell', link=None):
    """
    Create an in-app notification for a member.
    
    Args:
        member: Member model instance
        title: Notification title
        message: Notification body
        category: 'loan', 'fine', 'reservation', 'system'
        icon: FontAwesome icon class (without 'fa-' prefix is fine)
        link: Optional URL to navigate to when clicked
    """
    try:
        # Ensure icon has fa- prefix
        if icon and not icon.startswith('fa-'):
            icon = f'fa-{icon}'
        
        notification = InAppNotification(
            member_id=member.id,
            title=title,
            message=message,
            category=category,
            icon=icon,
            link=link,
            is_read=False
        )
        db.session.add(notification)
        
        # Also log to NotificationLog for unified tracking
        log = NotificationLog(
            member_id=member.id,
            type='in_app',
            recipient=f'member:{member.id}',
            subject=title,
            content=message,
            status='sent'
        )
        db.session.add(log)
        db.session.commit()
        
        current_app.logger.info(f"In-app notification created for member {member.id}: {title}")
        return True
    except Exception as e:
        current_app.logger.error(f"In-app notification failed: {e}")
        db.session.rollback()
        return False


def get_unread_count(member_id):
    """Get the count of unread notifications for a member."""
    try:
        return InAppNotification.query.filter_by(
            member_id=member_id, is_read=False
        ).count()
    except Exception:
        return 0


def get_notifications(member_id, limit=20, include_read=True):
    """
    Get notifications for a member, ordered by newest first.
    
    Args:
        member_id: Member ID
        limit: Max notifications to return
        include_read: Whether to include read notifications
    """
    try:
        query = InAppNotification.query.filter_by(member_id=member_id)
        if not include_read:
            query = query.filter_by(is_read=False)
        return query.order_by(InAppNotification.created_at.desc()).limit(limit).all()
    except Exception:
        return []


def mark_as_read(notification_id, member_id):
    """Mark a single notification as read."""
    try:
        notif = InAppNotification.query.filter_by(
            id=notification_id, member_id=member_id
        ).first()
        if notif:
            notif.is_read = True
            db.session.commit()
            return True
        return False
    except Exception as e:
        current_app.logger.error(f"Mark read failed: {e}")
        db.session.rollback()
        return False


def mark_all_read(member_id):
    """Mark all notifications as read for a member."""
    try:
        InAppNotification.query.filter_by(
            member_id=member_id, is_read=False
        ).update({'is_read': True})
        db.session.commit()
        return True
    except Exception as e:
        current_app.logger.error(f"Mark all read failed: {e}")
        db.session.rollback()
        return False


def delete_old_notifications(member_id, keep_count=100):
    """Delete old notifications keeping only the most recent ones."""
    try:
        # Get IDs to keep
        keep_ids = [n.id for n in InAppNotification.query.filter_by(
            member_id=member_id
        ).order_by(InAppNotification.created_at.desc()).limit(keep_count).all()]
        
        if keep_ids:
            InAppNotification.query.filter(
                InAppNotification.member_id == member_id,
                ~InAppNotification.id.in_(keep_ids)
            ).delete(synchronize_session='fetch')
            db.session.commit()
    except Exception as e:
        current_app.logger.error(f"Delete old notifications failed: {e}")
        db.session.rollback()


# ─── Event-Specific In-App Notification Helpers ──────────────────────

def notify_book_issued(member, loan):
    return create_notification(
        member,
        title="Book Issued",
        message=f"'{loan.book.title}' has been issued to you. Due: {loan.due_date.strftime('%d-%b-%Y')}.",
        category='loan',
        icon='fa-book',
        link=f'/loans/active'
    )

def notify_book_returned(member, loan):
    return create_notification(
        member,
        title="Book Returned",
        message=f"'{loan.book.title}' has been returned successfully.",
        category='loan',
        icon='fa-check-circle',
        link=f'/loans/history'
    )

def notify_overdue(member, loan):
    return create_notification(
        member,
        title="⚠️ Overdue Alert",
        message=f"'{loan.book.title}' is overdue by {loan.days_overdue} day(s). Please return immediately.",
        category='loan',
        icon='fa-exclamation-triangle',
        link=f'/loans/active'
    )

def notify_due_reminder(member, loan):
    return create_notification(
        member,
        title="Return Reminder",
        message=f"'{loan.book.title}' is due on {loan.due_date.strftime('%d-%b-%Y')}.",
        category='loan',
        icon='fa-clock',
        link=f'/loans/active'
    )

def notify_fine_generated(member, fine):
    return create_notification(
        member,
        title="Fine Generated",
        message=f"A fine of ₹{fine.amount_total:.2f} has been generated for overdue book(s).",
        category='fine',
        icon='fa-rupee-sign',
        link=f'/fines/'
    )

def notify_book_available(member, book):
    return create_notification(
        member,
        title="🎉 Book Available",
        message=f"'{book.title}' is now available for pickup. Collect within 48 hours.",
        category='reservation',
        icon='fa-book-open',
        link=f'/reservations/'
    )

def notify_loan_renewed(member, loan):
    return create_notification(
        member,
        title="Loan Renewed",
        message=f"'{loan.book.title}' renewed. New due date: {loan.due_date.strftime('%d-%b-%Y')}.",
        category='loan',
        icon='fa-redo',
        link=f'/loans/active'
    )
