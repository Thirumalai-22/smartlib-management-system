"""
Smart Dashboard Routes
"""
from flask import Blueprint, render_template, jsonify
from flask_login import login_required
from app.routes.auth import requires_role
from app.analytics.reporting import (
    get_weekly_borrow_trends,
    get_fine_collection_stats,
    get_most_borrowed_books,
    get_active_members
)

smart_dashboard_bp = Blueprint('smart_dashboard', __name__)

@smart_dashboard_bp.route('/smart-dashboard')
@login_required
@requires_role('Admin', 'Senior Librarian')
def dashboard():
    """Render the smart analytics dashboard."""
    fine_stats = get_fine_collection_stats()
    top_books = get_most_borrowed_books()
    active_members = get_active_members()
    
    return render_template('analytics/smart_dashboard.html',
                           fine_stats=fine_stats,
                           top_books=top_books,
                           active_members=active_members)

@smart_dashboard_bp.route('/api/smart-analytics/trends')
@login_required
@requires_role('Admin', 'Senior Librarian')
def borrow_trends_api():
    """API endpoint for chart data."""
    trends = get_weekly_borrow_trends()
    return jsonify({'status': 'success', 'data': trends})

@smart_dashboard_bp.route('/api/chatbot/ask', methods=['POST'])
@login_required
def ask_chatbot():
    """API endpoint to communicate with the AI Chatbot stub."""
    from flask import request
    from app.ai.chatbot import generate_chatbot_response
    from flask_login import current_user
    
    data = request.get_json()
    message = data.get('message', '')
    
    if not message:
        return jsonify({'status': 'error', 'message': 'No input provided'})
        
    response = generate_chatbot_response(message, current_user)
    return jsonify({'status': 'success', 'reply': response})
