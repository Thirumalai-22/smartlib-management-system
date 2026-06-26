"""
Member, Role, MembershipCard SQLAlchemy Models
"""
import json
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import Column, BigInteger, String, Text, Integer, DateTime, ForeignKey, Boolean, Date, JSON, Index
from sqlalchemy.orm import relationship, validates
from app.extensions import db, login_manager


class Role(db.Model):
    """User roles with permission sets."""
    __tablename__ = 'roles'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    display_name = Column(String(100))
    permissions_json = Column(JSON)
    
    # Relationships
    members = relationship('Member', back_populates='role', lazy='select')
    
    def __repr__(self):
        return f'<Role {self.name}>'
    
    def has_permission(self, permission):
        """Check if this role has a specific permission."""
        if not self.permissions_json:
            return False
        return permission in self.permissions_json
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'display_name': self.display_name,
            'permissions': self.permissions_json or []
        }


class Member(UserMixin, db.Model):
    """Library member / user model with Flask-Login integration."""
    __tablename__ = 'members'
    __table_args__ = (
        Index('ix_members_email', 'email'),
        Index('ix_members_member_code', 'member_code'),
        Index('ix_members_role_id', 'role_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    member_code = Column(String(20), unique=True, nullable=False)  # SL-YYYY-NNNNN
    full_name = Column(String(200), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    phone = Column(String(15))
    role_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('roles.id', ondelete='RESTRICT'), nullable=False)
    password_hash = Column(String(256), nullable=False)
    profile_photo_url = Column(String(500))
    address = Column(Text)
    membership_start = Column(Date, default=datetime.utcnow().date)
    membership_expiry = Column(Date)
    preferred_language_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('languages.id', ondelete='SET NULL'), nullable=True)
    reading_goal_target = Column(Integer, default=12)  # Books per year
    status = Column(String(20), default='active')  # active, suspended, expired
    last_login = Column(DateTime)
    reset_code = Column(String(10), nullable=True)
    reset_expiry = Column(DateTime, nullable=True)
    notification_preferences = Column(JSON, default=lambda: {
        'email': True, 'sms': True, 'whatsapp': False, 'in_app': True
    })
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    role = relationship('Role', back_populates='members')
    preferred_language = relationship('Language', foreign_keys=[preferred_language_id])
    loans = relationship('Loan', back_populates='member', foreign_keys='Loan.member_id', lazy='select')
    fines = relationship('Fine', back_populates='member', foreign_keys='Fine.member_id', lazy='select')
    reservations = relationship('Reservation', back_populates='member', lazy='select')
    mood_logs = relationship('MoodLog', back_populates='member', lazy='select')
    reading_goals = relationship('ReadingGoal', back_populates='member', lazy='select')
    group_memberships = relationship('GroupMember', back_populates='member', lazy='select')
    badges = relationship('MemberBadge', back_populates='member', lazy='select')
    slot_bookings = relationship('SlotBooking', back_populates='member', lazy='select')
    
    def set_password(self, password):
        """Hash and store the password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)
    
    @validates('email')
    def validate_email(self, key, email):
        if not email:
            raise ValueError("Email address is required")
        email_str = str(email).strip().lower()
        if '@' not in email_str:
            raise ValueError("Invalid email address format")
        return email_str
    
    @validates('status')
    def validate_status(self, key, value):
        allowed = ['active', 'suspended', 'expired', 'pending']
        if value not in allowed:
            raise ValueError(f"Status must be one of {allowed}")
        return value
    
    @property
    def avatar_url(self):
        """Return avatar URL with fallback to UI Avatars."""
        if self.profile_photo_url:
            return self.profile_photo_url
        name = self.full_name.replace(' ', '+')
        return f"https://ui-avatars.com/api/?name={name}&background=1B2B4B&color=D4A853&size=128"
    
    @property
    def is_admin(self):
        return self.role and self.role.name == 'Admin'
    
    @property
    def is_librarian(self):
        return self.role and self.role.name in ('Senior Librarian', 'Junior Librarian')
    
    @property
    def is_member(self):
        return self.role and self.role.name == 'Member'
    
    @property
    def is_auditor(self):
        return self.role and self.role.name == 'Auditor'
    
    @property
    def active_loans_count(self):
        from app.models.loan import Loan
        return Loan.query.filter_by(member_id=self.id, status='active').count()
    
    @property
    def current_fine_amount(self):
        from app.models.fine import Fine
        from sqlalchemy import func
        result = db.session.query(
            func.sum(Fine.amount_total - Fine.amount_paid)
        ).filter(Fine.member_id == self.id, Fine.is_waived == False).scalar()
        return float(result or 0)
    
    def __repr__(self):
        return f'<Member {self.member_code}: {self.full_name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'member_code': self.member_code,
            'full_name': self.full_name,
            'email': self.email,
            'phone': self.phone,
            'role': self.role.name if self.role else None,
            'avatar_url': self.avatar_url,
            'status': self.status,
            'membership_start': self.membership_start.isoformat() if self.membership_start else None,
            'membership_expiry': self.membership_expiry.isoformat() if self.membership_expiry else None,
            'preferred_language': self.preferred_language.name_english if self.preferred_language else None,
            'reading_goal_target': self.reading_goal_target,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@login_manager.user_loader
def load_user(user_id):
    """Flask-Login user loader callback."""
    return db.session.get(Member, int(user_id))
