"""
Authentication Routes: Login, Logout, Register
"""
import functools
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models.member import Member, Role
from app.models.audit import AuditLog

auth_bp = Blueprint('auth', __name__)


def requires_role(*role_names):
    """Decorator to restrict route access to specific roles."""
    def decorator(func):
        @functools.wraps(func)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login'))
            if current_user.role.name not in role_names:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('analytics.dashboard'))
            return func(*args, **kwargs)
        return decorated_function
    return decorator


def log_action(action, target_table=None, target_id=None, target_desc=None, old_value=None, new_value=None):
    """Helper function to write audit log entries."""
    try:
        user_id = current_user.id if current_user.is_authenticated else None
        ip = request.remote_addr if request else None
        agent = request.headers.get('User-Agent', '')[:300] if request else ''
        
        log = AuditLog(
            user_id=user_id,
            action=action,
            target_table=target_table,
            target_id=target_id,
            target_description=target_desc,
            old_value_json=old_value,
            new_value_json=new_value,
            ip_address=ip,
            user_agent=agent
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        current_app.logger.error(f"Failed to write audit log: {e}")


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('analytics.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        if not email or not password:
            flash('Please enter both email and password.', 'danger')
            return render_template('auth/login.html')
        
        member = Member.query.filter_by(email=email).first()
        
        if not member or not member.check_password(password):
            flash('Invalid email or password. Please try again.', 'danger')
            return render_template('auth/login.html')
        
        if member.status == 'suspended':
            flash('Your account has been suspended. Please contact the library.', 'danger')
            return render_template('auth/login.html')
        
        login_user(member, remember=bool(remember))
        member.last_login = datetime.utcnow()
        db.session.commit()
        
        log_action('LOGIN', 'members', member.id, f'User {member.full_name} logged in')
        
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        return redirect(url_for('analytics.dashboard'))
    
    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    log_action('LOGOUT', 'members', current_user.id, f'User {current_user.full_name} logged out')
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Self-registration for new members."""
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        errors = []
        if not full_name:
            errors.append('Full name is required.')
        if not email or '@' not in email:
            errors.append('Valid email is required.')
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != confirm_password:
            errors.append('Passwords do not match.')
        if Member.query.filter_by(email=email).first():
            errors.append('Email already registered.')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('auth/register.html')
        
        # Get Member role
        member_role = Role.query.filter_by(name='Member').first()
        if not member_role:
            flash('Registration is currently unavailable. Please contact the library.', 'danger')
            return render_template('auth/register.html')
        
        # Generate member code
        from datetime import date
        from sqlalchemy import func
        year = date.today().year
        
        # Get the highest existing member code for this year to prevent unique constraint failures
        max_code = db.session.query(func.max(Member.member_code)).filter(Member.member_code.like(f'SL-{year}-%')).scalar()
        if max_code:
            # Parse the last 5 digits from SL-YYYY-NNNNN
            try:
                last_num = int(max_code.split('-')[-1])
                count = last_num + 1
            except ValueError:
                count = Member.query.count() + 1
        else:
            count = 1
            
        member_code = f'SL-{year}-{count:05d}'
        
        # Create member
        from datetime import timedelta
        new_member = Member(
            member_code=member_code,
            full_name=full_name,
            email=email,
            phone=phone,
            role_id=member_role.id,
            membership_start=date.today(),
            membership_expiry=date.today().replace(year=date.today().year + 3),
            status='active'
        )
        new_member.set_password(password)
        
        try:
            db.session.add(new_member)
            db.session.commit()
            
            log_action('REGISTERED', 'members', new_member.id, f'New member {full_name} registered')
            
            flash(f'Welcome to SmartLib, {full_name}! Your member code is {member_code}.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Registration failed: {e}")
            flash('Registration failed. The email address might already be registered or is invalid.', 'danger')
            return render_template('auth/register.html')
    
    return render_template('auth/register.html')


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('analytics.dashboard'))
        
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        if not email:
            flash('Please enter your email address.', 'danger')
            return render_template('auth/forgot_password.html')
            
        member = Member.query.filter_by(email=email).first()
        if not member:
            flash('No account found with that email address.', 'danger')
            return render_template('auth/forgot_password.html')
            
        # Generate a random 6-digit numeric verification code
        import random
        from datetime import timedelta
        code = f"{random.randint(100000, 999999)}"
        
        member.reset_code = code
        member.reset_expiry = datetime.utcnow() + timedelta(minutes=10)
        db.session.commit()
        
        # Send reset code email
        from app.services.notification_service import send_password_reset_email
        if send_password_reset_email(member, code):
            flash('A verification code has been sent to your email address.', 'success')
            return redirect(url_for('auth.reset_password', email=email))
        else:
            # Fallback warning in console, and let's still show a message so local developer knows the code!
            current_app.logger.warning(f"Failed to send reset email. Local verification code for {email} is: {code}")
            flash(f'Verification code generated: {code} (SMTP delivery failed, displayed for local debugging).', 'info')
            return redirect(url_for('auth.reset_password', email=email))
            
    return render_template('auth/forgot_password.html')


@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if current_user.is_authenticated:
        return redirect(url_for('analytics.dashboard'))
        
    email = request.args.get('email', '') or request.form.get('email', '')
    
    if request.method == 'POST':
        code = request.form.get('code', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if not email or not code or not password or not confirm_password:
            flash('All fields are required.', 'danger')
            return render_template('auth/reset_password.html', email=email)
            
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/reset_password.html', email=email)
            
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('auth/reset_password.html', email=email)
            
        member = Member.query.filter_by(email=email).first()
        if not member:
            flash('Invalid email address.', 'danger')
            return render_template('auth/reset_password.html', email=email)
            
        if not member.reset_code or member.reset_code != code:
            flash('Invalid verification code.', 'danger')
            return render_template('auth/reset_password.html', email=email)
            
        if not member.reset_expiry or datetime.utcnow() > member.reset_expiry:
            flash('Verification code has expired. Please request a new one.', 'danger')
            return render_template('auth/reset_password.html', email=email)
            
        # Success!
        member.set_password(password)
        member.reset_code = None
        member.reset_expiry = None
        db.session.commit()
        
        log_action('RESET_PASSWORD', 'members', member.id, f'User {member.full_name} reset their password')
        flash('Your password has been successfully reset. You can now sign in.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/reset_password.html', email=email)

