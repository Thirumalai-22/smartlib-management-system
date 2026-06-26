"""
Members Routes: CRUD, Profile, ID Card
"""
from datetime import date, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, send_file
from flask_login import login_required, current_user
from sqlalchemy import or_
from app.extensions import db
from app.models.member import Member, Role
from app.models.loan import Loan
from app.models.fine import Fine
from app.models.reading_goal import ReadingGoal
from app.routes.auth import requires_role, log_action

members_bp = Blueprint('members', __name__)


@members_bp.route('/')
@login_required
@requires_role('Admin', 'Senior Librarian', 'Junior Librarian')
def list_members():
    """Member directory with search."""
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()
    role_filter = request.args.get('role', '')
    status_filter = request.args.get('status', '')
    per_page = current_app.config.get('MEMBERS_PER_PAGE', 20)
    
    query = Member.query
    
    if q:
        query = query.filter(
            or_(
                Member.full_name.ilike(f'%{q}%'),
                Member.member_code.ilike(f'%{q}%'),
                Member.email.ilike(f'%{q}%'),
                Member.phone.ilike(f'%{q}%')
            )
        )
    
    if role_filter:
        query = query.join(Role).filter(Role.name == role_filter)
    
    if status_filter:
        query = query.filter(Member.status == status_filter)
    
    members = query.order_by(Member.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    roles = Role.query.all()
    
    return render_template('members/list.html',
        members=members,
        roles=roles,
        q=q,
        role_filter=role_filter,
        status_filter=status_filter
    )


@members_bp.route('/profile/<int:member_id>')
@login_required
def member_profile(member_id):
    """Member profile page."""
    # Members can only view their own profile
    if current_user.is_member and current_user.id != member_id:
        flash('You can only view your own profile.', 'danger')
        return redirect(url_for('members.member_profile', member_id=current_user.id))
    
    member = Member.query.get_or_404(member_id)
    
    # Get current year reading goal
    current_year = date.today().year
    reading_goal = ReadingGoal.query.filter_by(
        member_id=member_id, year=current_year
    ).first()
    
    # Count books read this year
    from sqlalchemy import extract
    books_read_this_year = Loan.query.filter(
        Loan.member_id == member_id,
        Loan.status == 'returned',
        extract('year', Loan.return_date) == current_year
    ).count()
    
    # Active loans
    active_loans = Loan.query.filter_by(
        member_id=member_id, status='active'
    ).order_by(Loan.due_date).all()
    
    # Overdue loans
    overdue_loans = Loan.query.filter_by(
        member_id=member_id, status='overdue'
    ).all()
    
    # Recent loan history
    loan_history = Loan.query.filter(
        Loan.member_id == member_id,
        Loan.status.in_(['returned', 'active', 'overdue'])
    ).order_by(Loan.created_at.desc()).limit(20).all()
    
    # Outstanding fines
    outstanding_fines = Fine.query.filter_by(
        member_id=member_id,
        is_waived=False
    ).filter(Fine.amount_total > Fine.amount_paid).all()
    total_fine = sum(f.amount_outstanding for f in outstanding_fines)
    
    # Badges
    from app.models.reading_goal import MemberBadge
    badges = MemberBadge.query.filter_by(member_id=member_id).all()
    
    # Generate QR code for library card
    qr_data = None
    try:
        from app.services.qr_service import generate_member_qr
        qr_data = generate_member_qr(member)
    except Exception as e:
        current_app.logger.error(f"QR generation failed: {e}")
    
    return render_template('members/profile.html',
        member=member,
        reading_goal=reading_goal,
        books_read_this_year=books_read_this_year,
        active_loans=active_loans,
        overdue_loans=overdue_loans,
        loan_history=loan_history,
        outstanding_fines=outstanding_fines,
        total_fine=total_fine,
        badges=badges,
        qr_data=qr_data
    )


@members_bp.route('/add', methods=['GET', 'POST'])
@login_required
@requires_role('Admin', 'Senior Librarian')
def add_member():
    """Add a new library member."""
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        role_id = request.form.get('role_id', type=int)
        password = request.form.get('password', '')
        address = request.form.get('address', '').strip()
        membership_years = request.form.get('membership_years', 3, type=int)
        preferred_language_id = request.form.get('preferred_language_id', type=int)
        reading_goal_target = request.form.get('reading_goal_target', 12, type=int)

        # Validation
        if not full_name:
            flash('Full name is required.', 'danger')
            return redirect(request.url)
        if not email or '@' not in email:
            flash('Valid email is required.', 'danger')
            return redirect(request.url)
        if Member.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(request.url)
        if not password:
            password = 'smartlib@123'  # Default password

        # Generate member code safely using MAX to prevent UNIQUE constraint errors
        from sqlalchemy import func
        year = date.today().year
        max_code = db.session.query(func.max(Member.member_code)).filter(
            Member.member_code.like(f'SL-{year}-%')
        ).scalar()
        if max_code:
            try:
                last_num = int(max_code.split('-')[-1])
                count = last_num + 1
            except (ValueError, IndexError):
                count = Member.query.count() + 1
        else:
            count = 1
        member_code = f'SL-{year}-{count:05d}'

        # Determine role_id safely — avoid AttributeError if 'Member' role is missing
        if not role_id:
            default_role = Role.query.filter_by(name='Member').first()
            if not default_role:
                flash('Default "Member" role not found. Please contact the administrator.', 'danger')
                return redirect(request.url)
            role_id = default_role.id

        new_member = Member(
            member_code=member_code,
            full_name=full_name,
            email=email,
            phone=phone,
            role_id=role_id,
            address=address,
            membership_start=date.today(),
            membership_expiry=date.today().replace(year=date.today().year + membership_years),
            preferred_language_id=preferred_language_id or None,
            reading_goal_target=reading_goal_target,
            status='active'
        )
        new_member.set_password(password)

        try:
            db.session.add(new_member)
            db.session.flush()

            # Create initial reading goal
            reading_goal = ReadingGoal(
                member_id=new_member.id,
                year=date.today().year,
                target_books=reading_goal_target
            )
            db.session.add(reading_goal)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Failed to add member: {e}")
            flash('Failed to add member. The email or member code may already be in use. Please try again.', 'danger')
            return redirect(request.url)

        log_action('ADDED', 'members', new_member.id, f'Added member {full_name} ({member_code})',
                   new_value=new_member.to_dict())

        flash(f'Member "{full_name}" added with code {member_code}. Default password: smartlib@123', 'success')
        return redirect(url_for('members.member_profile', member_id=new_member.id))
    
    roles = Role.query.all()
    from app.models.book import Language
    languages = Language.query.all()
    
    return render_template('members/add.html', roles=roles, languages=languages)


@members_bp.route('/edit/<int:member_id>', methods=['GET', 'POST'])
@login_required
def edit_member(member_id):
    """Edit member information."""
    # Members can only edit their own profile
    if current_user.is_member and current_user.id != member_id:
        flash('Permission denied.', 'danger')
        return redirect(url_for('members.member_profile', member_id=current_user.id))
    
    member = Member.query.get_or_404(member_id)
    old_data = member.to_dict()
    
    if request.method == 'POST':
        member.full_name = request.form.get('full_name', member.full_name).strip()
        member.phone = request.form.get('phone', member.phone)
        member.address = request.form.get('address', member.address)
        member.preferred_language_id = request.form.get('preferred_language_id', type=int)
        member.reading_goal_target = request.form.get('reading_goal_target', member.reading_goal_target, type=int)
        
        # Admin-only fields
        if current_user.is_admin or current_user.is_librarian:
            new_email = request.form.get('email', '').strip().lower()
            if new_email and new_email != member.email:
                if Member.query.filter_by(email=new_email).first():
                    flash('Email already in use.', 'danger')
                    return redirect(request.url)
                member.email = new_email
            
            if not current_user.is_member:
                role_id = request.form.get('role_id', type=int)
                if role_id:
                    member.role_id = role_id
                status = request.form.get('status')
                if status:
                    member.status = status
        
        # Password change
        new_password = request.form.get('new_password', '').strip()
        if new_password:
            if len(new_password) < 6:
                flash('Password must be at least 6 characters.', 'danger')
                return redirect(request.url)
            member.set_password(new_password)
        
        db.session.commit()
        log_action('EDITED', 'members', member.id, f'Edited member {member.full_name}',
                   old_value=old_data, new_value=member.to_dict())
        
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('members.member_profile', member_id=member.id))
    
    roles = Role.query.all()
    from app.models.book import Language
    languages = Language.query.all()
    
    return render_template('members/edit.html', member=member, roles=roles, languages=languages)


@members_bp.route('/card/<int:member_id>/download')
@login_required
def download_card(member_id):
    """Download member library card as PDF."""
    member = Member.query.get_or_404(member_id)
    
    # Permission check
    if current_user.is_member and current_user.id != member_id:
        flash('Permission denied.', 'danger')
        return redirect(url_for('members.member_profile', member_id=current_user.id))
    
    try:
        from app.services.pdf_service import generate_member_card_pdf
        pdf_path = generate_member_card_pdf(member)
        return send_file(pdf_path, as_attachment=True,
                        download_name=f'SmartLib_Card_{member.member_code}.pdf',
                        mimetype='application/pdf')
    except Exception as e:
        current_app.logger.error(f"PDF generation failed: {e}")
        flash('Failed to generate PDF card. Please try again.', 'danger')
        return redirect(url_for('members.member_profile', member_id=member_id))


@members_bp.route('/notification-preferences', methods=['POST'])
@login_required
def update_notification_preferences():
    """Update member notification preferences."""
    try:
        member = Member.query.get(current_user.id)
        
        # Get current prefs or default
        prefs = member.notification_preferences or {
            'email': True, 'sms': True, 'whatsapp': False, 'in_app': True
        }
        
        # Update based on form data (checkboxes only send if checked)
        prefs['email'] = 'email' in request.form
        prefs['sms'] = 'sms' in request.form
        prefs['whatsapp'] = 'whatsapp' in request.form
        prefs['in_app'] = 'in_app' in request.form
        
        # Update JSON column (need to reassign for SQLAlchemy to detect change)
        member.notification_preferences = prefs
        
        from sqlalchemy.orm.attributes import flag_modified
        flag_modified(member, 'notification_preferences')
        
        db.session.commit()
        
        log_action('EDITED', 'members', member.id, 'Updated notification preferences')
        flash('Notification preferences updated successfully.', 'success')
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to update notification preferences: {e}")
        flash('Failed to update preferences.', 'danger')
        
    return redirect(url_for('members.member_profile', member_id=current_user.id))
