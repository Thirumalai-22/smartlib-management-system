"""
SmartLib Flask Application Factory
Initializes the Flask app with all extensions, blueprints, and configurations.
"""
import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask
from .config import config
from .extensions import db, login_manager, mail, migrate, csrf, scheduler


def create_app(config_name='development'):
    """
    Application factory pattern.
    Creates and configures the Flask application instance.
    """
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    
    # Ensure upload folder exists
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'static/uploads'), exist_ok=True)
    
    # Register blueprints
    _register_blueprints(app)
    
    # Register custom Jinja2 filters
    _register_jinja_filters(app)
    
    # Setup logging
    _setup_logging(app)
    
    # Check and dynamically patch schema columns if missing
    _check_and_update_schema(app)
    
    # Start background scheduler (only in non-testing mode)
    if not app.config.get('TESTING'):
        _setup_scheduler(app)
    
    # Register shell context
    @app.shell_context_processor
    def make_shell_context():
        from app.models.book import Book, Category, Language, Author
        from app.models.member import Member, Role
        from app.models.loan import Loan, Reservation
        from app.models.fine import Fine, Payment
        return {
            'db': db,
            'Book': Book,
            'Category': Category,
            'Language': Language,
            'Author': Author,
            'Member': Member,
            'Role': Role,
            'Loan': Loan,
            'Reservation': Reservation,
            'Fine': Fine,
            'Payment': Payment,
        }
    
    return app


def _register_blueprints(app):
    """Register all application blueprints."""
    from app.routes.auth import auth_bp
    from app.routes.books import books_bp
    from app.routes.members import members_bp
    from app.routes.loans import loans_bp
    from app.routes.fines import fines_bp
    from app.routes.reservations import reservations_bp
    from app.routes.mood import mood_bp
    from app.routes.voice import voice_bp
    from app.routes.reading_group import reading_group_bp
    from app.routes.reading_goal import reading_goal_bp
    from app.routes.analytics import analytics_bp
    from app.routes.procurement import procurement_bp
    from app.routes.branch import branch_bp
    from app.routes.audit import audit_bp
    from app.routes.api import api_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(books_bp, url_prefix='/books')
    app.register_blueprint(members_bp, url_prefix='/members')
    app.register_blueprint(loans_bp, url_prefix='/loans')
    app.register_blueprint(fines_bp, url_prefix='/fines')
    app.register_blueprint(reservations_bp, url_prefix='/reservations')
    app.register_blueprint(mood_bp, url_prefix='/mood')
    app.register_blueprint(voice_bp, url_prefix='/voice')
    app.register_blueprint(reading_group_bp, url_prefix='/groups')
    app.register_blueprint(reading_goal_bp, url_prefix='/goals')
    app.register_blueprint(analytics_bp, url_prefix='/analytics')
    app.register_blueprint(procurement_bp, url_prefix='/procurement')
    app.register_blueprint(branch_bp, url_prefix='/branches')
    app.register_blueprint(audit_bp, url_prefix='/audit')
    app.register_blueprint(api_bp, url_prefix='/api')
    
    from app.routes.smart_dashboard import smart_dashboard_bp
    app.register_blueprint(smart_dashboard_bp, url_prefix='/smart')
    
    from app.routes.notifications import notifications_bp
    app.register_blueprint(notifications_bp, url_prefix='/notifications')
    
    # Main/home redirect
    from flask import redirect, url_for
    from flask_login import current_user
    
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            return redirect(url_for('analytics.dashboard'))
        return redirect(url_for('auth.login'))
        
    @app.context_processor
    def inject_now():
        from datetime import datetime
        return {'now': datetime.now}

def _register_jinja_filters(app):
    """Register custom Jinja2 template filters."""
    from datetime import datetime
    
    @app.template_filter('format_date')
    def format_date(value, fmt='%d-%b-%Y'):
        """Format datetime as DD-MMM-YYYY."""
        if value is None:
            return '—'
        if isinstance(value, str):
            try:
                value = datetime.strptime(value, '%Y-%m-%d')
            except ValueError:
                return value
        return value.strftime(fmt)
    
    @app.template_filter('format_datetime')
    def format_datetime(value):
        """Format datetime with time."""
        if value is None:
            return '—'
        return value.strftime('%d-%b-%Y %H:%M')
    
    @app.template_filter('currency_inr')
    def currency_inr(value):
        """Format number as Indian Rupee."""
        if value is None:
            return '₹0.00'
        return f'₹{float(value):,.2f}'
    
    @app.template_filter('pluralize')
    def pluralize(count, singular='', plural='s'):
        """Return pluralized string."""
        return singular if count == 1 else plural
    
    @app.template_filter('truncate_text')
    def truncate_text(text, length=100):
        """Truncate text to specified length."""
        if not text:
            return ''
        return text[:length] + '...' if len(text) > length else text


def _setup_logging(app):
    """Configure application logging."""
    if not app.debug:
        logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
        os.makedirs(logs_dir, exist_ok=True)
        
        file_handler = RotatingFileHandler(
            os.path.join(logs_dir, 'smartlib.log'),
            maxBytes=10240000,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
    
    app.logger.setLevel(logging.INFO)
    app.logger.info('SmartLib startup')


def _setup_scheduler(app):
    """Configure and start APScheduler background jobs."""
    from app.services.scheduler_service import (
        check_overdue_loans,
        send_due_soon_reminders,
        notify_waitlist,
        generate_demand_forecast
    )
    
    # Daily at 8:00 AM IST
    scheduler.add_job(
        func=check_overdue_loans,
        args=[app],
        trigger='cron',
        hour=8,
        minute=0,
        id='check_overdue_loans',
        replace_existing=True
    )
    
    # Daily at 9:00 AM IST
    scheduler.add_job(
        func=send_due_soon_reminders,
        args=[app],
        trigger='cron',
        hour=9,
        minute=0,
        id='send_due_soon_reminders',
        replace_existing=True
    )
    
    # Every 30 minutes
    scheduler.add_job(
        func=notify_waitlist,
        args=[app],
        trigger='interval',
        minutes=30,
        id='notify_waitlist',
        replace_existing=True
    )
    
    # 25th of each month at midnight
    scheduler.add_job(
        func=generate_demand_forecast,
        args=[app],
        trigger='cron',
        day=25,
        hour=0,
        minute=0,
        id='generate_demand_forecast',
        replace_existing=True
    )
    
    if not scheduler.running:
        scheduler.start()


def _check_and_update_schema(app):
    """Automatically add password reset columns to the members table if they do not exist."""
    with app.app_context():
        try:
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            if 'members' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('members')]
                
                if 'reset_code' not in columns:
                    app.logger.info("Adding 'reset_code' column to members table...")
                    with db.engine.begin() as conn:
                        conn.execute(db.text("ALTER TABLE members ADD COLUMN reset_code VARCHAR(10) NULL"))
                
                if 'reset_expiry' not in columns:
                    app.logger.info("Adding 'reset_expiry' column to members table...")
                    with db.engine.begin() as conn:
                        conn.execute(db.text("ALTER TABLE members ADD COLUMN reset_expiry DATETIME NULL"))
                
                if 'notification_preferences' not in columns:
                    app.logger.info("Adding 'notification_preferences' column to members table...")
                    with db.engine.begin() as conn:
                        conn.execute(db.text("ALTER TABLE members ADD COLUMN notification_preferences JSON NULL"))
            
            # Auto-create newly added tables if they don't exist
            if 'in_app_notifications' not in inspector.get_table_names():
                app.logger.info("Creating 'in_app_notifications' table...")
                db.create_all()
                
        except Exception as e:
            app.logger.error(f"Error dynamically updating schema: {e}")

