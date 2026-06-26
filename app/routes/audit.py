"""
Audit Log Routes (Auditor/Admin only)
"""
from flask import Blueprint, render_template, request
from flask_login import login_required
from app.extensions import db
from app.models.audit import AuditLog
from app.routes.auth import requires_role

audit_bp = Blueprint('audit', __name__)


@audit_bp.route('/')
@login_required
@requires_role('Admin', 'Auditor')
def audit_logs():
    page = request.args.get('page', 1, type=int)
    action_filter = request.args.get('action', '')
    table_filter = request.args.get('table', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    query = AuditLog.query
    
    if action_filter:
        query = query.filter(AuditLog.action == action_filter)
    if table_filter:
        query = query.filter(AuditLog.target_table == table_filter)
    if date_from:
        query = query.filter(AuditLog.created_at >= date_from)
    if date_to:
        query = query.filter(AuditLog.created_at <= date_to + ' 23:59:59')
    
    logs = query.order_by(AuditLog.created_at.desc()).paginate(
        page=page, per_page=50, error_out=False
    )
    
    # Available action types for filter dropdown
    from sqlalchemy import distinct
    action_types = [row[0] for row in db.session.query(distinct(AuditLog.action)).all()]
    table_types = [row[0] for row in db.session.query(distinct(AuditLog.target_table)).filter(
        AuditLog.target_table.isnot(None)).all()]
    
    return render_template('audit/logs.html',
        logs=logs,
        action_filter=action_filter,
        table_filter=table_filter,
        date_from=date_from,
        date_to=date_to,
        action_types=sorted(action_types),
        table_types=sorted(t for t in table_types if t)
    )
