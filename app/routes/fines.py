"""
Fines Routes: Fine Management, Payment Recording, Waiver
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app.extensions import db
from app.models.fine import Fine, Payment
from app.models.member import Member
from app.routes.auth import requires_role, log_action

fines_bp = Blueprint('fines', __name__)


@fines_bp.route('/')
@login_required
def list_fines():
    """List all fines."""
    page = request.args.get('page', 1, type=int)
    filter_type = request.args.get('filter', 'outstanding')
    
    if current_user.is_member:
        query = Fine.query.filter_by(member_id=current_user.id)
    else:
        q = request.args.get('q', '').strip()
        query = Fine.query
        if q:
            query = query.join(Member).filter(
                Member.full_name.ilike(f'%{q}%') |
                Member.member_code.ilike(f'%{q}%')
            )
    
    if filter_type == 'outstanding':
        query = query.filter(Fine.is_waived == False).filter(
            Fine.amount_total > Fine.amount_paid
        )
    elif filter_type == 'paid':
        query = query.filter(Fine.amount_paid >= Fine.amount_total)
    elif filter_type == 'waived':
        query = query.filter(Fine.is_waived == True)
    
    fines = query.order_by(Fine.created_at.desc()).paginate(
        page=page, per_page=25, error_out=False
    )
    
    return render_template('fines/list.html', fines=fines, filter_type=filter_type)


@fines_bp.route('/pay/<int:fine_id>', methods=['GET', 'POST'])
@login_required
@requires_role('Admin', 'Senior Librarian', 'Junior Librarian')
def record_payment(fine_id):
    """Record a fine payment."""
    fine = Fine.query.get_or_404(fine_id)
    
    if fine.is_paid:
        flash('This fine has already been paid.', 'info')
        return redirect(url_for('fines.list_fines'))
    
    if request.method == 'POST':
        amount = request.form.get('amount', type=float)
        payment_method = request.form.get('payment_method', 'cash')
        reference_number = request.form.get('reference_number', '').strip()
        notes = request.form.get('notes', '').strip()
        
        if not amount or amount <= 0:
            flash('Invalid payment amount.', 'danger')
            return redirect(request.url)
        
        if amount > fine.amount_outstanding:
            amount = fine.amount_outstanding
        
        payment = Payment(
            fine_id=fine.id,
            amount=amount,
            payment_method=payment_method,
            reference_number=reference_number or None,
            received_by=current_user.id,
            notes=notes or None
        )
        
        fine.amount_paid += amount
        
        db.session.add(payment)
        db.session.commit()
        
        log_action('PAYMENT', 'fines', fine.id,
                   f'Payment of ₹{amount:.2f} recorded for fine #{fine.id}')
        
        flash(f'Payment of ₹{amount:.2f} recorded successfully.', 'success')
        return redirect(url_for('fines.list_fines'))
    
    return render_template('fines/pay.html', fine=fine)


@fines_bp.route('/waive/<int:fine_id>', methods=['POST'])
@login_required
@requires_role('Admin', 'Senior Librarian')
def waive_fine(fine_id):
    """Waive a fine for a member."""
    fine = Fine.query.get_or_404(fine_id)
    reason = request.form.get('reason', 'Waived by librarian')
    
    old_amount = fine.amount_outstanding
    fine.is_waived = True
    fine.waived_by = current_user.id
    fine.waiver_reason = reason
    
    db.session.commit()
    
    log_action('WAIVED', 'fines', fine.id,
               f'Waived fine of ₹{old_amount:.2f} for member {fine.member.full_name}')
    
    flash(f'Fine of ₹{old_amount:.2f} waived for {fine.member.full_name}.', 'success')
    return redirect(url_for('fines.list_fines'))
