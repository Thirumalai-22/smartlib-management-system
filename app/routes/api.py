"""
REST API Endpoints (JSON responses for jQuery AJAX)
All responses: {"status": "success"|"error", "data": {}, "message": ""}
"""
from flask import Blueprint, jsonify, request, current_app
from flask_login import login_required, current_user
from sqlalchemy import or_, func
from app.extensions import db
from app.models.book import Book, Author, Category, Language
from app.models.member import Member
from app.models.loan import Loan, Reservation
from app.models.fine import Fine
from app.models.mood import Mood

api_bp = Blueprint('api', __name__)


def api_response(data=None, message='', status='success', code=200):
    return jsonify({'status': status, 'data': data or {}, 'message': message}), code


def api_error(message, code=400):
    return jsonify({'status': 'error', 'data': {}, 'message': message}), code


# ── Books ──────────────────────────────────────────────────────────────

@api_bp.route('/books/search')
@login_required
def search_books():
    q = request.args.get('q', '').strip()
    lang = request.args.get('lang', '')
    category = request.args.get('category', '')
    mood = request.args.get('mood', '')
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 12, type=int), 50)
    
    query = Book.query.filter_by(is_active=True)
    
    if q:
        query = query.join(Author, isouter=True).filter(
            or_(
                Book.title.ilike(f'%{q}%'),
                Book.isbn.ilike(f'%{q}%'),
                Author.name.ilike(f'%{q}%')
            )
        )
    
    if lang:
        query = query.join(Language, isouter=True).filter(Language.code == lang)
    
    if category:
        try:
            query = query.filter(Book.category_id == int(category))
        except ValueError:
            pass
    
    total = query.count()
    books = query.order_by(Book.borrow_count.desc()).offset((page - 1) * per_page).limit(per_page).all()
    
    return api_response({
        'books': [b.to_dict() for b in books],
        'total': total,
        'page': page,
        'pages': (total + per_page - 1) // per_page
    })


@api_bp.route('/books/isbn/<isbn>')
@login_required
def get_isbn_data(isbn):
    """Fetch book data from Open Library API by ISBN."""
    try:
        from app.services.isbn_service import fetch_book_by_isbn
        data = fetch_book_by_isbn(isbn)
        if data:
            return api_response(data)
        return api_error('Book not found on Open Library', 404)
    except Exception as e:
        current_app.logger.error(f"ISBN lookup error: {e}")
        return api_error(f'Failed to fetch ISBN data: {str(e)}')


# ── Members ────────────────────────────────────────────────────────────

@api_bp.route('/members/<code>/profile')
@login_required
def get_member_profile(code):
    member = Member.query.filter(
        or_(Member.member_code == code, Member.full_name.ilike(f'%{code}%'))
    ).first()
    if not member:
        return api_error('Member not found', 404)
    
    return api_response({
        'member': member.to_dict(),
        'active_loans': member.active_loans_count,
        'outstanding_fines': member.current_fine_amount
    })


# ── Loans ──────────────────────────────────────────────────────────────

@api_bp.route('/loans/issue', methods=['POST'])
@login_required
def api_issue_loan():
    data = request.get_json()
    book_id = data.get('book_id')
    member_id = data.get('member_id')
    
    book = Book.query.get(book_id)
    member = Member.query.get(member_id)
    
    if not book:
        return api_error('Book not found', 404)
    if not member:
        return api_error('Member not found', 404)
    if book.copies_available <= 0:
        return api_error('No copies available')
    
    from datetime import date, timedelta
    loan_days = current_app.config.get('MAX_LOAN_DAYS', 14)
    
    loan = Loan(
        book_id=book.id,
        member_id=member.id,
        issued_by=current_user.id,
        issue_date=date.today(),
        due_date=date.today() + timedelta(days=loan_days),
        status='active'
    )
    book.copies_available -= 1
    book.borrow_count += 1
    
    db.session.add(loan)
    db.session.commit()
    
    return api_response(loan.to_dict(), 'Loan issued successfully')


@api_bp.route('/loans/return', methods=['POST'])
@login_required
def api_return_loan():
    data = request.get_json()
    loan_id = data.get('loan_id')
    
    loan = Loan.query.get(loan_id)
    if not loan:
        return api_error('Loan not found', 404)
    if loan.status in ('returned', 'lost'):
        return api_error('Loan already closed')
    
    from datetime import date
    loan.status = 'returned'
    loan.return_date = date.today()
    loan.book.copies_available += 1
    
    db.session.commit()
    
    return api_response(loan.to_dict(), 'Book returned successfully')


# ── Fines ──────────────────────────────────────────────────────────────

@api_bp.route('/fines/<int:member_id>')
@login_required
def get_member_fines(member_id):
    fines = Fine.query.filter_by(member_id=member_id, is_waived=False).filter(
        Fine.amount_total > Fine.amount_paid
    ).all()
    total = sum(f.amount_outstanding for f in fines)
    
    return api_response({
        'fines': [f.to_dict() for f in fines],
        'total_outstanding': total
    })


# ── Reservations ───────────────────────────────────────────────────────

@api_bp.route('/reservations/join', methods=['POST'])
@login_required
def api_join_waitlist():
    data = request.get_json()
    book_id = data.get('book_id')
    
    book = Book.query.get(book_id)
    if not book:
        return api_error('Book not found', 404)
    
    existing = Reservation.query.filter_by(
        book_id=book_id, member_id=current_user.id, status='waiting'
    ).first()
    if existing:
        return api_error('Already on waitlist')
    
    reservation = Reservation(
        book_id=book_id,
        member_id=current_user.id,
        status='waiting'
    )
    db.session.add(reservation)
    db.session.commit()
    
    return api_response(reservation.to_dict(), 'Added to waitlist')


# ── Mood ───────────────────────────────────────────────────────────────

@api_bp.route('/mood/<int:mood_id>/books')
@login_required
def get_mood_books(mood_id):
    from app.services.mood_service import get_mood_recommendations
    books, reasons = get_mood_recommendations(mood_id, current_user)
    
    result = []
    for book, reason in zip(books, reasons):
        d = book.to_dict()
        d['reason'] = reason
        result.append(d)
    
    return api_response({'books': result})


# ── Voice Search ───────────────────────────────────────────────────────

@api_bp.route('/voice/search', methods=['POST'])
@login_required
def api_voice_search():
    data = request.get_json()
    transcript = data.get('transcript', '')
    language = data.get('language', 'en')
    
    from app.services.voice_service import process_voice_search
    results, translated = process_voice_search(transcript, language)
    
    return api_response({
        'transcript': transcript,
        'translated': translated,
        'results': results
    })


# ── Analytics ──────────────────────────────────────────────────────────

@api_bp.route('/analytics/summary')
@login_required
def analytics_summary():
    from datetime import date, timedelta
    from app.models.book import Book
    
    today = date.today()
    year_ago = today - timedelta(days=365)
    
    total_books = Book.query.filter_by(is_active=True).count()
    total_members = Member.query.count()
    active_loans = Loan.query.filter_by(status='active').count()
    overdue_loans = Loan.query.filter_by(status='overdue').count()
    
    # Loans per month (last 12 months) — clean date subtraction approach
    from sqlalchemy import extract
    from datetime import datetime
    monthly_loans = []
    today_dt = date.today()
    for i in range(11, -1, -1):
        # Subtract months correctly
        month = today_dt.month - i
        year = today_dt.year
        while month <= 0:
            month += 12
            year -= 1
        count = Loan.query.filter(
            extract('year', Loan.created_at) == year,
            extract('month', Loan.created_at) == month
        ).count()
        import calendar
        month_label = datetime(year, month, 1).strftime('%b %Y')
        monthly_loans.append({'month': month_label, 'count': count})
    
    # Top books
    top_books = db.session.query(
        Book.title, Book.borrow_count
    ).filter_by(is_active=True).order_by(Book.borrow_count.desc()).limit(10).all()
    
    # Language distribution
    lang_dist = db.session.query(
        Language.name_english, func.count(Book.id)
    ).join(Book, Book.language_id == Language.id).filter(
        Book.is_active == True
    ).group_by(Language.name_english).all()
    
    return api_response({
        'total_books': total_books,
        'total_members': total_members,
        'active_loans': active_loans,
        'overdue_loans': overdue_loans,
        'monthly_loans': monthly_loans,
        'top_books': [{'title': t, 'count': c} for t, c in top_books],
        'language_distribution': [{'language': l, 'count': c} for l, c in lang_dist]
    })


# ── Forecast ───────────────────────────────────────────────────────────

@api_bp.route('/forecast/demand')
@login_required
def get_demand_forecast():
    from app.models.audit import DemandForecast
    from datetime import datetime
    
    # Calculate next month string
    from datetime import datetime
    now = datetime.now()
    if now.month == 12:
        next_m = f"{now.year + 1}-01"
    else:
        next_m = f"{now.year}-{now.month + 1:02d}"
    
    forecasts = DemandForecast.query.filter_by(
        forecast_month=next_m
    ).order_by(DemandForecast.predicted_borrows.desc()).limit(10).all()
    
    return api_response({
        'month': next_m,
        'forecasts': [{
            'book_id': f.book_id,
            'book_title': f.book.title if f.book else 'Unknown',
            'predicted_borrows': f.predicted_borrows,
            'confidence_score': f.confidence_score
        } for f in forecasts]
    })


# ── Slots ──────────────────────────────────────────────────────────────

@api_bp.route('/slots/book', methods=['POST'])
@login_required
def api_book_slot():
    data = request.get_json()
    from app.models.branch import SlotBooking
    from datetime import date
    
    seat_id = data.get('seat_id')
    branch_id = data.get('branch_id')
    booking_date = data.get('date', date.today().isoformat())
    slot_start = data.get('slot_start', '09:00')
    slot_end = data.get('slot_end', '13:00')
    
    booking = SlotBooking(
        seat_id=seat_id,
        member_id=current_user.id,
        branch_id=branch_id,
        booking_date=booking_date,
        slot_start=slot_start,
        slot_end=slot_end
    )
    db.session.add(booking)
    db.session.commit()
    
    return api_response(booking.to_dict(), 'Slot booked successfully')


# ── Goals ──────────────────────────────────────────────────────────────

@api_bp.route('/goals/update', methods=['POST'])
@login_required
def update_goal():
    from app.models.reading_goal import ReadingGoal
    from datetime import date
    
    data = request.get_json()
    target = data.get('target_books', 12)
    year = date.today().year
    
    goal = ReadingGoal.query.filter_by(member_id=current_user.id, year=year).first()
    if goal:
        goal.target_books = target
    else:
        goal = ReadingGoal(member_id=current_user.id, year=year, target_books=target)
        db.session.add(goal)
    
    db.session.commit()
    return api_response(goal.to_dict(), 'Goal updated')


# ── Procurement ────────────────────────────────────────────────────────

@api_bp.route('/procurement/requests')
@login_required
def get_procurement_requests():
    from app.models.procurement import BookRequest
    sort = request.args.get('sort', 'upvotes')
    
    query = BookRequest.query.filter_by(status='pending')
    if sort == 'upvotes':
        query = query.order_by(BookRequest.upvote_count.desc())
    else:
        query = query.order_by(BookRequest.created_at.desc())
    
    requests = query.limit(20).all()
    return api_response({'requests': [r.to_dict() for r in requests]})


@api_bp.route('/procurement/upvote/<int:request_id>', methods=['POST'])
@login_required
def api_upvote(request_id):
    from app.models.procurement import BookRequest, BookRequestUpvote
    
    book_request = BookRequest.query.get_or_404(request_id)
    existing = BookRequestUpvote.query.filter_by(
        request_id=request_id, member_id=current_user.id
    ).first()
    
    if existing:
        db.session.delete(existing)
        book_request.upvote_count = max(0, book_request.upvote_count - 1)
        action = 'removed'
    else:
        upvote = BookRequestUpvote(request_id=request_id, member_id=current_user.id)
        db.session.add(upvote)
        book_request.upvote_count += 1
        action = 'added'
    
    db.session.commit()
    return api_response({'count': book_request.upvote_count, 'action': action})
