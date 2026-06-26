"""
Loans Routes: Issue, Return, Renew
"""
from datetime import date, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from sqlalchemy import or_
from app.extensions import db
from app.models.loan import Loan
from app.models.book import Book
from app.models.member import Member
from app.models.fine import Fine
from app.routes.auth import requires_role, log_action

loans_bp = Blueprint('loans', __name__)


@loans_bp.route('/active')
@login_required
def active_loans():
    """List all active loans."""
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()
    filter_type = request.args.get('filter', 'all')
    
    if current_user.is_member:
        # Members see only their own loans
        query = Loan.query.filter(
            Loan.member_id == current_user.id,
            Loan.status.in_(['active', 'overdue'])
        )
    else:
        query = Loan.query.filter(Loan.status.in_(['active', 'overdue']))
        if q:
            query = query.join(Member, isouter=True).join(Book, isouter=True).filter(
                or_(
                    Member.full_name.ilike(f'%{q}%'),
                    Member.member_code.ilike(f'%{q}%'),
                    Book.title.ilike(f'%{q}%')
                )
            )
        if filter_type == 'overdue':
            query = query.filter(Loan.status == 'overdue')
        elif filter_type == 'due_soon':
            two_days = date.today() + timedelta(days=2)
            query = query.filter(
                Loan.due_date <= two_days,
                Loan.status == 'active'
            )
    
    loans = query.order_by(Loan.due_date).paginate(
        page=page, per_page=current_app.config.get('LOANS_PER_PAGE', 25), error_out=False
    )
    
    return render_template('loans/active.html',
        loans=loans, q=q, filter_type=filter_type)


@loans_bp.route('/history')
@login_required
def loan_history():
    """Loan history (returned loans)."""
    page = request.args.get('page', 1, type=int)
    
    if current_user.is_member:
        query = Loan.query.filter_by(member_id=current_user.id, status='returned')
    else:
        query = Loan.query.filter_by(status='returned')
    
    loans = query.order_by(Loan.return_date.desc()).paginate(
        page=page, per_page=current_app.config.get('LOANS_PER_PAGE', 25), error_out=False
    )
    
    return render_template('loans/history.html', loans=loans)


@loans_bp.route('/issue', methods=['GET', 'POST'])
@login_required
@requires_role('Admin', 'Senior Librarian', 'Junior Librarian')
def issue_loan():
    """Issue a book to a member."""
    if request.method == 'POST':
        book_id = request.form.get('book_id', type=int)
        member_id = request.form.get('member_id', type=int)
        loan_days = request.form.get('loan_days', 14, type=int)
        notes = request.form.get('notes', '').strip()
        
        # Validate inputs
        book = Book.query.get(book_id)
        member = Member.query.get(member_id)
        
        if not book:
            flash('Book not found.', 'danger')
            return redirect(request.url)
        
        if not member:
            flash('Member not found.', 'danger')
            return redirect(request.url)
        
        if member.status != 'active':
            flash(f'Member account is {member.status}. Cannot issue books.', 'danger')
            return redirect(request.url)
        
        if book.copies_available <= 0:
            flash(f'No copies of "{book.title}" are available.', 'danger')
            return redirect(request.url)
        
        # Check if member already has this book
        existing = Loan.query.filter_by(
            book_id=book_id,
            member_id=member_id,
            status='active'
        ).first()
        if existing:
            flash(f'Member already has "{book.title}" borrowed.', 'danger')
            return redirect(request.url)
        
        # Check for unpaid fines above threshold
        outstanding_fine = member.current_fine_amount
        if outstanding_fine > 50:
            flash(f'Member has outstanding fines of ₹{outstanding_fine:.2f}. Please clear fines first.', 'warning')
            return redirect(request.url)
        
        # Create loan
        loan = Loan(
            book_id=book.id,
            member_id=member.id,
            issued_by=current_user.id,
            issue_date=date.today(),
            due_date=date.today() + timedelta(days=loan_days),
            status='active',
            notes=notes
        )
        
        book.copies_available -= 1
        book.borrow_count += 1
        
        db.session.add(loan)
        db.session.commit()
        
        # Cancel any reservation for this member+book
        from app.models.loan import Reservation
        reservation = Reservation.query.filter_by(
            book_id=book_id, member_id=member_id, status='notified'
        ).first()
        if reservation:
            reservation.status = 'fulfilled'
            db.session.commit()
        
        log_action('ISSUED', 'loans', loan.id,
                   f'Issued "{book.title}" to {member.full_name} ({member.member_code})',
                   new_value=loan.to_dict())
        
        # Send multi-channel notification
        try:
            from app.notifications.dispatcher import notify
            notify(member, 'book_issued', {'loan': loan})
        except Exception as e:
            current_app.logger.error(f"Book issued notification failed: {e}")
        
        flash(f'"{book.title}" issued to {member.full_name}. Due: {loan.due_date.strftime("%d-%b-%Y")}.', 'success')
        return redirect(url_for('members.member_profile', member_id=member.id))
    
    prefill_book = None
    if request.args.get('book_id'):
        prefill_book = Book.query.get(request.args.get('book_id', type=int))
    return render_template('loans/issue.html', prefill_book=prefill_book)


@loans_bp.route('/return/<int:loan_id>', methods=['POST'])
@login_required
@requires_role('Admin', 'Senior Librarian', 'Junior Librarian')
def return_loan(loan_id):
    """Return a borrowed book."""
    loan = Loan.query.get_or_404(loan_id)
    
    if loan.status in ('returned', 'lost'):
        flash('This loan is already closed.', 'warning')
        return redirect(url_for('loans.active_loans'))
    
    # Capture overdue state BEFORE changing status (is_overdue returns False after status='returned')
    was_overdue = loan.is_overdue or loan.status == 'overdue'
    days_late = loan.days_overdue  # capture now before return_date changes the calculation
    
    # Update loan
    loan.status = 'returned'
    loan.return_date = date.today()
    
    # Return book copy
    loan.book.copies_available += 1
    
    # Calculate and update fine if overdue
    if was_overdue:
        per_day_rate = current_app.config.get('FINE_PER_DAY', 2.0)
        fine_amount = days_late * per_day_rate
        
        existing_fine = Fine.query.filter_by(loan_id=loan_id).first()
        if existing_fine:
            existing_fine.amount_total = fine_amount
            existing_fine.overdue_days = days_late
        elif fine_amount > 0:
            fine = Fine(
                loan_id=loan.id,
                member_id=loan.member_id,
                amount_total=fine_amount,
                per_day_rate=per_day_rate,
                overdue_days=days_late
            )
            db.session.add(fine)
    
    db.session.commit()
    
    # Send multi-channel notifications
    try:
        from app.notifications.dispatcher import notify
        notify(loan.member, 'book_returned', {'loan': loan})
    except Exception as e:
        current_app.logger.error(f"Book returned notification failed: {e}")
    
    # Send fine generated notification via all channels if overdue
    if was_overdue:
        try:
            from app.notifications.dispatcher import notify
            fine_obj = Fine.query.filter_by(loan_id=loan_id).first()
            if fine_obj:
                notify(loan.member, 'fine_generated', {'fine': fine_obj})
        except Exception as e:
            current_app.logger.error(f"Fine notification failed: {e}")
    
    # Update reading goal
    _update_reading_goal(loan.member_id)
    
    # Notify waitlist
    from app.models.loan import Reservation
    next_reservation = Reservation.query.filter_by(
        book_id=loan.book_id, status='waiting'
    ).order_by(Reservation.created_at).first()
    
    if next_reservation:
        next_reservation.status = 'notified'
        from datetime import datetime
        next_reservation.notified_at = datetime.utcnow()
        db.session.commit()
        
        # Send multi-channel notification
        try:
            from app.notifications.dispatcher import notify
            notify(next_reservation.member, 'book_available', {'book': loan.book})
        except Exception as e:
            current_app.logger.error(f"Notification failed: {e}")
    
    log_action('RETURNED', 'loans', loan.id,
               f'Returned "{loan.book.title}" from {loan.member.full_name}')
    
    if was_overdue:
        flash(f'"{loan.book.title}" returned. Fine of ₹{(days_late * current_app.config.get("FINE_PER_DAY", 2)):.2f} generated.', 'warning')
    else:
        flash(f'"{loan.book.title}" returned successfully.', 'success')
    
    return redirect(url_for('loans.active_loans'))


@loans_bp.route('/renew/<int:loan_id>', methods=['POST'])
@login_required
def renew_loan(loan_id):
    """Renew a book loan."""
    loan = Loan.query.get_or_404(loan_id)
    
    # Permission check
    if current_user.is_member and loan.member_id != current_user.id:
        flash('Permission denied.', 'danger')
        return redirect(url_for('loans.active_loans'))
    
    if not loan.can_renew:
        flash('This loan cannot be renewed (maximum renewals reached or already returned).', 'danger')
        return redirect(url_for('loans.active_loans'))
    
    # Check no active reservation exists
    from app.models.loan import Reservation
    has_waitlist = Reservation.query.filter_by(
        book_id=loan.book_id, status='waiting'
    ).first()
    if has_waitlist:
        flash('Cannot renew - members are waiting for this book.', 'warning')
        return redirect(url_for('loans.active_loans'))
    
    loan_days = current_app.config.get('MAX_LOAN_DAYS', 14)
    loan.due_date = date.today() + timedelta(days=loan_days)
    loan.renewed_count += 1
    loan.status = 'active'
    
    db.session.commit()
    
    # Send multi-channel renewal notification
    try:
        from app.notifications.dispatcher import notify
        notify(loan.member, 'loan_renewed', {'loan': loan})
    except Exception as e:
        current_app.logger.error(f"Renewal notification failed: {e}")
    
    log_action('RENEWED', 'loans', loan.id,
               f'Renewed "{loan.book.title}" for {loan.member.full_name}')
    
    flash(f'Loan renewed. New due date: {loan.due_date.strftime("%d-%b-%Y")}.', 'success')
    return redirect(url_for('loans.active_loans'))


def _update_reading_goal(member_id):
    """Update reading goal progress when a book is returned."""
    from app.models.reading_goal import ReadingGoal, Badge, MemberBadge
    from sqlalchemy import extract
    
    current_year = date.today().year
    goal = ReadingGoal.query.filter_by(member_id=member_id, year=current_year).first()
    
    if not goal:
        member = Member.query.get(member_id)
        if member:
            goal = ReadingGoal(
                member_id=member_id,
                year=current_year,
                target_books=member.reading_goal_target or 12
            )
            db.session.add(goal)
    
    if goal:
        books_count = Loan.query.filter(
            Loan.member_id == member_id,
            Loan.status == 'returned',
            extract('year', Loan.return_date) == current_year
        ).count()
        goal.books_completed = books_count
        db.session.commit()
        
        # Check badge eligibility
        _check_and_award_badges(member_id, books_count)


def _check_and_award_badges(member_id, books_read):
    """Award badges based on reading milestones."""
    from app.models.reading_goal import Badge, MemberBadge
    
    badges = Badge.query.filter(
        Badge.criteria_type == 'books_read',
        Badge.criteria_value <= books_read
    ).all()
    
    for badge in badges:
        existing = MemberBadge.query.filter_by(
            member_id=member_id, badge_id=badge.id
        ).first()
        if not existing:
            new_badge = MemberBadge(member_id=member_id, badge_id=badge.id)
            db.session.add(new_badge)
    
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
