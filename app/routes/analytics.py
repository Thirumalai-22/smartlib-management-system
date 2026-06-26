"""
Analytics Dashboard Routes
"""
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app.extensions import db
from app.routes.auth import requires_role

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/')
@analytics_bp.route('/dashboard')
@login_required
def dashboard():
    """Main analytics dashboard."""
    if current_user.is_member:
        return _member_dashboard()
    return _admin_dashboard()


def _admin_dashboard():
    """Admin/Librarian dashboard with full analytics."""
    from app.models.book import Book
    from app.models.member import Member
    from app.models.loan import Loan
    from app.models.fine import Fine
    from datetime import date
    from sqlalchemy import func
    
    # Key metrics
    total_books = Book.query.filter_by(is_active=True).count()
    total_members = Member.query.filter(Member.role.has(name='Member')).count()
    active_loans = Loan.query.filter_by(status='active').count()
    overdue_loans = Loan.query.filter_by(status='overdue').count()
    
    # New today
    today = date.today()
    books_today = Book.query.filter(
        func.date(Book.created_at) == today
    ).count()
    members_today = Member.query.filter(
        func.date(Member.created_at) == today
    ).count()
    
    # Recent loans
    recent_loans = Loan.query.order_by(Loan.created_at.desc()).limit(10).all()
    
    # Outstanding fines
    outstanding_fines = db.session.query(func.sum(Fine.amount_total - Fine.amount_paid)).filter(
        Fine.is_waived == False,
        Fine.amount_total > Fine.amount_paid
    ).scalar() or 0
    
    # Demand forecasts
    from app.models.audit import DemandForecast
    from datetime import datetime
    next_month = datetime.now().strftime('%Y-%m')
    high_demand = DemandForecast.query.filter(
        DemandForecast.forecast_month == next_month,
        DemandForecast.confidence_score >= 70
    ).order_by(DemandForecast.predicted_borrows.desc()).limit(5).all()
    
    return render_template('dashboard/admin.html',
        now=datetime.now(),
        total_books=total_books,
        total_members=total_members,
        active_loans=active_loans,
        overdue_loans=overdue_loans,
        books_today=books_today,
        members_today=members_today,
        recent_loans=recent_loans,
        outstanding_fines=outstanding_fines,
        high_demand_books=high_demand
    )


def _member_dashboard():
    """Member self-service dashboard."""
    from app.models.loan import Loan, Reservation
    from app.models.fine import Fine
    from app.models.reading_goal import ReadingGoal
    from datetime import date
    from sqlalchemy import extract as sql_extract
    
    current_year = date.today().year
    member_id = current_user.id
    
    active_loans = Loan.query.filter_by(member_id=member_id, status='active').all()
    overdue_loans = Loan.query.filter_by(member_id=member_id, status='overdue').all()
    reservations = Reservation.query.filter_by(member_id=member_id, status='waiting').all()
    
    outstanding_fines = Fine.query.filter_by(
        member_id=member_id, is_waived=False
    ).filter(Fine.amount_total > Fine.amount_paid).all()
    total_fine = sum(f.amount_outstanding for f in outstanding_fines)
    
    reading_goal = ReadingGoal.query.filter_by(
        member_id=member_id, year=current_year
    ).first()
    
    # Book recommendations based on preferred language
    from app.models.book import Book
    base_query = Book.query.filter(
        Book.is_active == True,
        Book.copies_available > 0
    )
    if current_user.preferred_language_id:
        recommended_books = base_query.filter(
            Book.language_id == current_user.preferred_language_id
        ).order_by(Book.borrow_count.desc()).limit(6).all()
        # Fall back to popular books across all languages if none found
        if not recommended_books:
            recommended_books = base_query.order_by(Book.borrow_count.desc()).limit(6).all()
    else:
        recommended_books = base_query.order_by(Book.borrow_count.desc()).limit(6).all()
    
    return render_template('dashboard/member.html',
        active_loans=active_loans,
        overdue_loans=overdue_loans,
        reservations=reservations,
        outstanding_fines=outstanding_fines,
        total_fine=total_fine,
        reading_goal=reading_goal,
        recommended_books=recommended_books
    )


@analytics_bp.route('/full')
@login_required
@requires_role('Admin', 'Senior Librarian')
def full_analytics():
    """Dedicated analytics page with all charts."""
    return render_template('analytics/dashboard.html')
