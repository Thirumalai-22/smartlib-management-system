"""
AuditLog, ActivityLog SQLAlchemy Models
"""
import json
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, ForeignKey, Text, JSON, Index
from sqlalchemy.orm import relationship
from app.extensions import db


class AuditLog(db.Model):
    """Comprehensive audit trail for all admin/librarian actions."""
    __tablename__ = 'audit_logs'
    __table_args__ = (
        Index('ix_audit_logs_user_id', 'user_id'),
        Index('ix_audit_logs_action', 'action'),
        Index('ix_audit_logs_created_at', 'created_at'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    user_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='SET NULL'), nullable=True)
    action = Column(String(50), nullable=False)  # ADDED, EDITED, DELETED, ISSUED, RETURNED, WAIVED, etc.
    target_table = Column(String(100))
    target_id = Column(BigInteger().with_variant(Integer, 'sqlite'))
    target_description = Column(String(500))  # Human-readable description
    old_value_json = Column(JSON)
    new_value_json = Column(JSON)
    ip_address = Column(String(45))
    user_agent = Column(String(300))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship('Member', foreign_keys=[user_id])
    
    def __repr__(self):
        return f'<AuditLog #{self.id}: {self.action} on {self.target_table}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.full_name if self.user else 'System',
            'user_role': self.user.role.name if self.user and self.user.role else None,
            'action': self.action,
            'target_table': self.target_table,
            'target_id': self.target_id,
            'target_description': self.target_description,
            'old_value': self.old_value_json,
            'new_value': self.new_value_json,
            'ip_address': self.ip_address,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'created_at_formatted': self.created_at.strftime('%d-%b-%Y %H:%M:%S') if self.created_at else None
        }


class DemandForecast(db.Model):
    """Demand forecast cache for books."""
    __tablename__ = 'demand_forecasts'
    __table_args__ = (
        Index('ix_demand_forecasts_book_id', 'book_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    book_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('books.id', ondelete='CASCADE'), nullable=False)
    forecast_month = Column(String(7))  # YYYY-MM
    predicted_borrows = Column(Integer, default=0)
    confidence_score = Column(Integer, default=50)  # 0-100
    generated_at = Column(DateTime, default=datetime.utcnow)
    
    book = relationship('Book')
    
    def __repr__(self):
        return f'<DemandForecast: Book {self.book_id} for {self.forecast_month}>'
