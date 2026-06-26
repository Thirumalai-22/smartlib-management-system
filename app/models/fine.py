"""
Fine and Payment SQLAlchemy Models
"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, ForeignKey, Boolean, Float, Index
from sqlalchemy.orm import relationship
from app.extensions import db


class Fine(db.Model):
    """Library fine for overdue loans."""
    __tablename__ = 'fines'
    __table_args__ = (
        Index('ix_fines_loan_id', 'loan_id'),
        Index('ix_fines_member_id', 'member_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    loan_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('loans.id', ondelete='RESTRICT'), nullable=False, unique=True)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='RESTRICT'), nullable=False)
    amount_total = Column(Float, default=0.0, nullable=False)
    amount_paid = Column(Float, default=0.0, nullable=False)
    per_day_rate = Column(Float, default=5.0, nullable=False)  # ₹5 per day
    overdue_days = Column(Integer, default=0)
    is_waived = Column(Boolean, default=False)
    waived_by = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='SET NULL'), nullable=True)
    waiver_reason = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    loan = relationship('Loan', back_populates='fine')
    member = relationship('Member', back_populates='fines', foreign_keys=[member_id])
    waiver_staff = relationship('Member', foreign_keys=[waived_by])
    payments = relationship('Payment', back_populates='fine', lazy='select')
    
    @property
    def amount_outstanding(self):
        return max(0, self.amount_total - self.amount_paid)
    
    @property
    def is_paid(self):
        return self.amount_outstanding <= 0 or self.is_waived
    
    def __repr__(self):
        return f'<Fine #{self.id}: ₹{self.amount_total:.2f} for Loan #{self.loan_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'loan_id': self.loan_id,
            'member_id': self.member_id,
            'member_name': self.member.full_name if self.member else None,
            'amount_total': self.amount_total,
            'amount_paid': self.amount_paid,
            'amount_outstanding': self.amount_outstanding,
            'per_day_rate': self.per_day_rate,
            'overdue_days': self.overdue_days,
            'is_waived': self.is_waived,
            'is_paid': self.is_paid,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Payment(db.Model):
    """Fine payment record."""
    __tablename__ = 'payments'
    __table_args__ = (
        Index('ix_payments_fine_id', 'fine_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    fine_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('fines.id', ondelete='RESTRICT'), nullable=False)
    amount = Column(Float, nullable=False)
    payment_method = Column(String(50), default='cash')  # cash, upi, card, online
    reference_number = Column(String(100))
    received_by = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='SET NULL'), nullable=True)
    notes = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    fine = relationship('Fine', back_populates='payments')
    receiver = relationship('Member', foreign_keys=[received_by])
    
    def __repr__(self):
        return f'<Payment #{self.id}: ₹{self.amount:.2f} for Fine #{self.fine_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'fine_id': self.fine_id,
            'amount': self.amount,
            'payment_method': self.payment_method,
            'reference_number': self.reference_number,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
