"""
Loan, Reservation, Waitlist SQLAlchemy Models
"""
from datetime import datetime, date, timedelta
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, ForeignKey, Boolean, Date, Index, Enum
from sqlalchemy.orm import relationship, validates
from app.extensions import db


class Loan(db.Model):
    """Book loan/borrowing record."""
    __tablename__ = 'loans'
    __table_args__ = (
        Index('ix_loans_book_id', 'book_id'),
        Index('ix_loans_member_id', 'member_id'),
        Index('ix_loans_status', 'status'),
        Index('ix_loans_due_date', 'due_date'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    book_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('books.id', ondelete='RESTRICT'), nullable=False)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='RESTRICT'), nullable=False)
    branch_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('branches.id', ondelete='RESTRICT'), nullable=True)
    issued_by = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='SET NULL'), nullable=True)
    issue_date = Column(Date, nullable=False, default=date.today)
    due_date = Column(Date, nullable=False)
    return_date = Column(Date, nullable=True)
    renewed_count = Column(Integer, default=0)
    last_reminded_at = Column(DateTime, nullable=True)
    status = Column(String(20), default='active')  # active, returned, overdue, lost
    notes = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    book = relationship('Book', back_populates='loans')
    member = relationship('Member', back_populates='loans', foreign_keys=[member_id])
    issuer = relationship('Member', foreign_keys=[issued_by])
    branch = relationship('Branch', back_populates='loans')
    fine = relationship('Fine', back_populates='loan', uselist=False)
    
    @validates('status')
    def validate_status(self, key, value):
        allowed = ['active', 'returned', 'overdue', 'lost']
        assert value in allowed, f"Status must be one of {allowed}"
        return value
    
    @property
    def is_overdue(self):
        if self.status in ('returned', 'lost'):
            return False
        return date.today() > self.due_date
    
    @property
    def days_overdue(self):
        if not self.is_overdue:
            return 0
        end_date = self.return_date or date.today()
        return max(0, (end_date - self.due_date).days)
    
    @property
    def days_until_due(self):
        if self.status != 'active':
            return 0
        return (self.due_date - date.today()).days
    
    @property
    def can_renew(self):
        from flask import current_app
        max_renewals = current_app.config.get('MAX_RENEWALS', 2)
        return self.renewed_count < max_renewals and self.status == 'active'
    
    def __repr__(self):
        return f'<Loan #{self.id}: Book {self.book_id} → Member {self.member_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'book_id': self.book_id,
            'book_title': self.book.title if self.book else None,
            'book_cover': self.book.cover_url if self.book else None,
            'member_id': self.member_id,
            'member_name': self.member.full_name if self.member else None,
            'member_code': self.member.member_code if self.member else None,
            'issue_date': self.issue_date.isoformat() if self.issue_date else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'return_date': self.return_date.isoformat() if self.return_date else None,
            'status': self.status,
            'is_overdue': self.is_overdue,
            'days_overdue': self.days_overdue,
            'days_until_due': self.days_until_due,
            'renewed_count': self.renewed_count,
            'can_renew': self.can_renew
        }


class Reservation(db.Model):
    """Book reservation / waitlist entry."""
    __tablename__ = 'reservations'
    __table_args__ = (
        Index('ix_reservations_book_id', 'book_id'),
        Index('ix_reservations_member_id', 'member_id'),
        Index('ix_reservations_status', 'status'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    book_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('books.id', ondelete='CASCADE'), nullable=False)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=False)
    reservation_date = Column(DateTime, default=datetime.utcnow)
    notified_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)  # 48 hours to collect after notification
    status = Column(String(20), default='waiting')  # waiting, notified, fulfilled, cancelled
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    book = relationship('Book', back_populates='reservations')
    member = relationship('Member', back_populates='reservations')
    
    @validates('status')
    def validate_status(self, key, value):
        allowed = ['waiting', 'notified', 'fulfilled', 'cancelled']
        assert value in allowed, f"Status must be one of {allowed}"
        return value
    
    @property
    def queue_position(self):
        """Return this reservation's position in the waitlist."""
        return Reservation.query.filter(
            Reservation.book_id == self.book_id,
            Reservation.status == 'waiting',
            Reservation.created_at < self.created_at
        ).count() + 1
    
    def __repr__(self):
        return f'<Reservation #{self.id}: Book {self.book_id} by Member {self.member_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'book_id': self.book_id,
            'book_title': self.book.title if self.book else None,
            'member_id': self.member_id,
            'member_name': self.member.full_name if self.member else None,
            'reservation_date': self.reservation_date.isoformat() if self.reservation_date else None,
            'status': self.status,
            'queue_position': self.queue_position
        }
