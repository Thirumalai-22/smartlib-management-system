"""
Reservations / Waitlist Routes
"""
from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.loan import Reservation
from app.models.book import Book
from app.routes.auth import log_action

reservations_bp = Blueprint('reservations', __name__)


@reservations_bp.route('/')
@login_required
def list_reservations():
    """List reservations."""
    page = request.args.get('page', 1, type=int)
    
    if current_user.is_member:
        reservations = Reservation.query.filter_by(
            member_id=current_user.id
        ).order_by(Reservation.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    else:
        reservations = Reservation.query.filter_by(
            status='waiting'
        ).order_by(Reservation.created_at).paginate(page=page, per_page=25, error_out=False)
    
    return render_template('reservations/list.html', reservations=reservations)


@reservations_bp.route('/join/<int:book_id>', methods=['POST'])
@login_required
def join_waitlist(book_id):
    """Add member to book waitlist."""
    book = Book.query.get_or_404(book_id)
    
    # Check if book is available (shouldn't reserve if available)
    if book.copies_available > 0:
        flash('Book is currently available. You can borrow it directly.', 'info')
        return redirect(url_for('books.book_detail', book_id=book_id))
    
    # Check for duplicate reservation
    existing = Reservation.query.filter_by(
        book_id=book_id,
        member_id=current_user.id,
        status='waiting'
    ).first()
    
    if existing:
        flash('You are already on the waitlist for this book.', 'info')
        return redirect(url_for('books.book_detail', book_id=book_id))
    
    reservation = Reservation(
        book_id=book_id,
        member_id=current_user.id,
        status='waiting'
    )
    
    db.session.add(reservation)
    db.session.commit()
    
    log_action('RESERVED', 'reservations', reservation.id,
               f'{current_user.full_name} joined waitlist for "{book.title}"')
    
    position = reservation.queue_position
    flash(f'Added to waitlist for "{book.title}". Your position: #{position}', 'success')
    return redirect(url_for('books.book_detail', book_id=book_id))


@reservations_bp.route('/cancel/<int:reservation_id>', methods=['POST'])
@login_required
def cancel_reservation(reservation_id):
    """Cancel a reservation."""
    reservation = Reservation.query.get_or_404(reservation_id)
    
    if current_user.is_member and reservation.member_id != current_user.id:
        flash('Permission denied.', 'danger')
        return redirect(url_for('reservations.list_reservations'))
    
    reservation.status = 'cancelled'
    db.session.commit()
    
    log_action('CANCELLED', 'reservations', reservation.id,
               f'Reservation for "{reservation.book.title}" cancelled')
    
    flash('Reservation cancelled.', 'info')
    return redirect(url_for('reservations.list_reservations'))
