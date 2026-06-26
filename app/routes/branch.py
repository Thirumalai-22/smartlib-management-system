"""
Branch Routes: Multi-Branch Management, Seat Booking
"""
from datetime import date, datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models.branch import Branch, Seat, SlotBooking
from app.routes.auth import requires_role, log_action

branch_bp = Blueprint('branch', __name__)


@branch_bp.route('/')
@login_required
def list_branches():
    branches = Branch.query.filter_by(is_active=True).all()
    return render_template('branch/list.html', branches=branches)


@branch_bp.route('/seat-booking')
@login_required
def seat_booking():
    branches = Branch.query.filter_by(is_active=True).all()
    selected_branch_id = request.args.get('branch_id', type=int)
    booking_date_str = request.args.get('date')
    try:
        booking_date = datetime.strptime(booking_date_str, '%Y-%m-%d').date() if booking_date_str else date.today()
    except ValueError:
        booking_date = date.today()
    
    selected_branch = None
    seats_data = []
    
    if selected_branch_id:
        selected_branch = Branch.query.get(selected_branch_id)
        seats = Seat.query.filter_by(branch_id=selected_branch_id, is_active=True).all()
        
        # Get existing bookings for the date
        existing_bookings = SlotBooking.query.filter_by(
            branch_id=selected_branch_id,
            booking_date=booking_date,
            status='confirmed'
        ).all()
        booked_seat_ids = {b.seat_id for b in existing_bookings}
        
        for seat in seats:
            seats_data.append({
                'seat': seat,
                'is_booked': seat.id in booked_seat_ids
            })
    
    return render_template('branch/seat_booking.html',
        branches=branches,
        selected_branch=selected_branch,
        seats_data=seats_data,
        booking_date=booking_date
    )


@branch_bp.route('/book-seat', methods=['POST'])
@login_required
def book_seat():
    seat_id = request.form.get('seat_id', type=int)
    branch_id = request.form.get('branch_id', type=int)
    booking_date_str = request.form.get('booking_date')
    try:
        booking_date = datetime.strptime(booking_date_str, '%Y-%m-%d').date() if booking_date_str else date.today()
    except ValueError:
        booking_date = date.today()
    slot_start = request.form.get('slot_start', '09:00')
    slot_end = request.form.get('slot_end', '13:00')
    
    # Check for conflicts
    existing = SlotBooking.query.filter_by(
        seat_id=seat_id,
        booking_date=booking_date,
        status='confirmed'
    ).first()
    
    if existing:
        flash('This seat is already booked for that date.', 'danger')
        return redirect(url_for('branch.seat_booking', branch_id=branch_id, date=booking_date.isoformat()))
    
    booking = SlotBooking(
        seat_id=seat_id,
        member_id=current_user.id,
        branch_id=branch_id,
        booking_date=booking_date,
        slot_start=slot_start,
        slot_end=slot_end,
        status='confirmed'
    )
    db.session.add(booking)
    db.session.commit()
    
    flash('Seat booked successfully!', 'success')
    return redirect(url_for('branch.seat_booking', branch_id=branch_id, date=booking_date.isoformat()))


@branch_bp.route('/availability/<int:branch_id>')
@login_required
def branch_availability(branch_id):
    booking_date_str = request.args.get('date')
    booking_date = datetime.strptime(booking_date_str, '%Y-%m-%d').date() if booking_date_str else date.today()
    
    branch = Branch.query.get_or_404(branch_id)
    seats = Seat.query.filter_by(branch_id=branch_id, is_active=True).all()
    
    booked_seat_ids = {
        b.seat_id for b in SlotBooking.query.filter_by(
            branch_id=branch_id,
            booking_date=booking_date,
            status='confirmed'
        ).all()
    }
    
    return jsonify({
        'status': 'success',
        'data': {
            'branch': branch.name,
            'date': booking_date.isoformat(),
            'total_seats': len(seats),
            'available_seats': len([s for s in seats if s.id not in booked_seat_ids]),
            'seats': [{
                'id': s.id,
                'number': s.seat_number,
                'type': s.seat_type,
                'is_accessible': s.is_accessible,
                'is_available': s.id not in booked_seat_ids
            } for s in seats]
        }
    })
