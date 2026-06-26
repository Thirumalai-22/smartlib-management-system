"""
Procurement / Book Requests Routes
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models.procurement import BookRequest, BookRequestUpvote
from app.routes.auth import requires_role, log_action

procurement_bp = Blueprint('procurement', __name__)


@procurement_bp.route('/')
@login_required
def list_requests():
    sort = request.args.get('sort', 'recent')
    status_filter = request.args.get('status', '')
    
    query = BookRequest.query
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    if sort == 'upvotes':
        query = query.order_by(BookRequest.upvote_count.desc())
    else:
        query = query.order_by(BookRequest.created_at.desc())
    
    requests = query.paginate(page=request.args.get('page', 1, type=int), per_page=20)
    
    # Get user's upvoted request IDs
    user_upvotes = set()
    if current_user.is_authenticated:
        user_upvotes = {uv.request_id for uv in BookRequestUpvote.query.filter_by(member_id=current_user.id).all()}
    
    return render_template('procurement/requests.html',
        requests=requests, user_upvotes=user_upvotes, sort=sort, status_filter=status_filter)


@procurement_bp.route('/submit', methods=['GET', 'POST'])
@login_required
def submit_request():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        isbn_hint = request.form.get('isbn_hint', '').strip()
        reason = request.form.get('reason', '').strip()
        
        if not title:
            flash('Book title is required.', 'danger')
            return redirect(request.url)
        
        book_request = BookRequest(
            member_id=current_user.id,
            title=title,
            author=author or None,
            isbn_hint=isbn_hint or None,
            reason=reason or None,
            status='pending'
        )
        db.session.add(book_request)
        db.session.commit()
        
        flash('Book request submitted successfully!', 'success')
        return redirect(url_for('procurement.list_requests'))
    
    return render_template('procurement/submit.html')


@procurement_bp.route('/upvote/<int:request_id>', methods=['POST'])
@login_required
def upvote_request(request_id):
    book_request = BookRequest.query.get_or_404(request_id)
    
    existing = BookRequestUpvote.query.filter_by(
        request_id=request_id, member_id=current_user.id
    ).first()
    
    if existing:
        db.session.delete(existing)
        book_request.upvote_count = max(0, book_request.upvote_count - 1)
        db.session.commit()
        return jsonify({'status': 'success', 'action': 'removed', 'count': book_request.upvote_count})
    
    upvote = BookRequestUpvote(request_id=request_id, member_id=current_user.id)
    db.session.add(upvote)
    book_request.upvote_count += 1
    db.session.commit()
    
    return jsonify({'status': 'success', 'action': 'added', 'count': book_request.upvote_count})


@procurement_bp.route('/review/<int:request_id>', methods=['POST'])
@login_required
@requires_role('Admin', 'Senior Librarian')
def review_request(request_id):
    book_request = BookRequest.query.get_or_404(request_id)
    status = request.form.get('status')
    note = request.form.get('librarian_note', '').strip()
    
    book_request.status = status
    book_request.librarian_note = note
    book_request.reviewed_by = current_user.id
    
    db.session.commit()
    log_action('REVIEWED', 'book_requests', request_id,
               f'Book request "{book_request.title}" marked as {status}')
    
    flash(f'Request updated to "{status}".', 'success')
    return redirect(url_for('procurement.list_requests'))
