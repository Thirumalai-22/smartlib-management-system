"""
Advanced Analytics and Reporting Module
Generates charts and reports data for the Smart Dashboard.
"""
from datetime import date, timedelta
from sqlalchemy import func
from app.extensions import db
from app.models.book import Book
from app.models.loan import Loan
from app.models.fine import Fine
from app.models.member import Member

def get_weekly_borrow_trends():
    """Get borrowing trends for the last 7 days."""
    today = date.today()
    week_ago = today - timedelta(days=7)
    
    daily_loans = db.session.query(
        func.date(Loan.created_at).label('date'),
        func.count(Loan.id).label('count')
    ).filter(Loan.created_at >= week_ago).group_by(func.date(Loan.created_at)).all()
    
    return [{'date': str(d.date), 'count': d.count} for d in daily_loans]

def get_fine_collection_stats():
    """Get fine collection statistics."""
    total_unpaid = db.session.query(func.sum(Fine.amount_total - Fine.amount_paid)).filter(
        Fine.is_waived == False,
        Fine.amount_total > Fine.amount_paid
    ).scalar() or 0
    
    total_paid = db.session.query(func.sum(Fine.amount_paid)).scalar() or 0
    
    return {
        'total_unpaid': total_unpaid,
        'total_paid': total_paid
    }

def get_most_borrowed_books(limit=5):
    """Get most borrowed books."""
    books = Book.query.order_by(Book.borrow_count.desc()).limit(limit).all()
    return [{'title': b.title, 'borrows': b.borrow_count} for b in books]

def get_active_members(limit=5):
    """Get most active members by loan count."""
    active_members = db.session.query(
        Member.full_name,
        func.count(Loan.id).label('loan_count')
    ).join(Loan, Loan.member_id == Member.id).group_by(Member.id).order_by(func.count(Loan.id).desc()).limit(limit).all()
    
    return [{'name': m.full_name, 'loans': m.loan_count} for m in active_members]
