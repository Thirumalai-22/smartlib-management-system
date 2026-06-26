"""
Notification Routes: API endpoints for the notification bell and center UI.
"""
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app.notifications.in_app_manager import (
    get_unread_count,
    get_notifications,
    mark_as_read,
    mark_all_read
)

notifications_bp = Blueprint('notifications', __name__)


@notifications_bp.route('/')
@login_required
def notification_center():
    """Full notification center page."""
    category = request.args.get('category', 'all')
    notifications = get_notifications(current_user.id, limit=50)
    
    if category != 'all':
        notifications = [n for n in notifications if n.category == category]
    
    unread_count = get_unread_count(current_user.id)
    
    return render_template('notifications/center.html',
                           notifications=notifications,
                           unread_count=unread_count,
                           active_category=category)


@notifications_bp.route('/api/unread-count')
@login_required
def api_unread_count():
    """JSON API: Get unread notification count for the bell badge."""
    count = get_unread_count(current_user.id)
    return jsonify({'status': 'success', 'count': count})


@notifications_bp.route('/api/latest')
@login_required
def api_latest():
    """JSON API: Get latest 5 notifications for the dropdown."""
    notifications = get_notifications(current_user.id, limit=5)
    data = []
    for n in notifications:
        data.append({
            'id': n.id,
            'title': n.title,
            'message': n.message,
            'category': n.category,
            'icon': n.icon,
            'link': n.link,
            'is_read': n.is_read,
            'created_at': n.created_at.strftime('%d-%b-%Y %H:%M') if n.created_at else ''
        })
    return jsonify({'status': 'success', 'notifications': data})


@notifications_bp.route('/api/<int:notif_id>/read', methods=['POST'])
@login_required
def api_mark_read(notif_id):
    """Mark a single notification as read."""
    success = mark_as_read(notif_id, current_user.id)
    return jsonify({'status': 'success' if success else 'error'})


@notifications_bp.route('/api/mark-all-read', methods=['POST'])
@login_required
def api_mark_all_read():
    """Mark all notifications as read."""
    success = mark_all_read(current_user.id)
    return jsonify({'status': 'success' if success else 'error'})
