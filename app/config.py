"""
SmartLib Configuration Classes
Supports Development, Testing, and Production environments
"""
import os
from dotenv import load_dotenv

load_dotenv()

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration with common settings."""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-me'
    
    # MySQL Database
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'smartlib_db')
    
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///smartlib2.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Pool settings only apply to non-SQLite databases (SQLite uses StaticPool)
    _db_uri = os.environ.get('DATABASE_URL') or 'sqlite:///smartlib2.db'
    if not _db_uri.startswith('sqlite'):
        SQLALCHEMY_ENGINE_OPTIONS = {
            'pool_recycle': 300,
            'pool_pre_ping': True,
            'pool_size': 10,
            'max_overflow': 20,
        }
    else:
        SQLALCHEMY_ENGINE_OPTIONS = {
            'pool_pre_ping': True,
        }
    
    # Flask-Mail Configuration
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_USERNAME')
    MAIL_DEBUG = False  # Suppress verbose SMTP protocol output
    MAIL_SUPPRESS_SEND = False  # Ensure emails are always sent
    
    # Twilio Configuration (SMS + WhatsApp)
    TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
    TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER')  # e.g., +1234567890
    TWILIO_WHATSAPP_NUMBER = os.environ.get('TWILIO_WHATSAPP_NUMBER', 'whatsapp:+14155238886')
    
    # Fast2SMS Configuration (Indian SMS Gateway)
    FAST2SMS_API_KEY = os.environ.get('FAST2SMS_API_KEY')
    
    # SMS Provider: 'fast2sms', 'twilio', or 'stub'
    SMS_PROVIDER = os.environ.get('SMS_PROVIDER', 'stub')
    
    # Notification Channels (enable/disable at system level)
    NOTIFICATION_CHANNELS_ENABLED = os.environ.get(
        'NOTIFICATION_CHANNELS', 'email,sms,whatsapp,in_app'
    ).split(',')
    
    # Application Settings
    APP_NAME = 'SmartLib'
    APP_TAGLINE = 'A next-generation library experience built for the Indian reader.'
    BOOKS_PER_PAGE = 16
    MEMBERS_PER_PAGE = 20
    LOANS_PER_PAGE = 25
    AUDIT_PER_PAGE = 50
    
    # Fine Settings
    FINE_PER_DAY = 2.00  # ₹2 per day overdue
    MAX_LOAN_DAYS = 14
    MAX_RENEWALS = 2
    
    # File Upload
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads')
    
    # Open Library API
    OPENLIBRARY_API = 'https://openlibrary.org/api/books'
    
    # APScheduler
    SCHEDULER_API_ENABLED = True
    
    @staticmethod
    def init_app(app):
        pass


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    TESTING = False
    SQLALCHEMY_ECHO = False


class TestingConfig(Config):
    """Testing configuration with SQLite."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    TESTING = False
    
    @classmethod
    def init_app(cls, app):
        Config.init_app(app)


config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
