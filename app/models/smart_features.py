"""
Smart Features SQLAlchemy Models
"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, ForeignKey, Text, JSON, Boolean
from sqlalchemy.orm import relationship
from app.extensions import db

class NotificationLog(db.Model):
    """Tracks sent emails, SMS, and WhatsApp messages."""
    __tablename__ = 'notification_logs'
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=True)
    type = Column(String(50), nullable=False) # email, sms, whatsapp, in_app
    recipient = Column(String(255), nullable=False)
    subject = Column(String(255))
    content = Column(Text, nullable=False)
    status = Column(String(50), default='pending') # pending, sent, failed
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    member = relationship('Member', foreign_keys=[member_id])


class InAppNotification(db.Model):
    """In-app notifications displayed in the notification center."""
    __tablename__ = 'in_app_notifications'
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(50), default='system')  # loan, fine, reservation, system
    icon = Column(String(50), default='fa-bell')  # FontAwesome icon class
    link = Column(String(500))  # optional navigation link
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    member = relationship('Member', foreign_keys=[member_id])

class AIPrediction(db.Model):
    """Stores AI predictions for overdue probabilities and recommendations."""
    __tablename__ = 'ai_predictions'
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=True)
    book_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('books.id', ondelete='CASCADE'), nullable=True)
    prediction_type = Column(String(50), nullable=False) # overdue_risk, recommendation
    score = Column(Integer) # e.g., 0-100% risk or confidence
    details = Column(JSON) # Store flexible data
    created_at = Column(DateTime, default=datetime.utcnow)

class SchedulerLog(db.Model):
    """Tracks the execution of background automation jobs."""
    __tablename__ = 'scheduler_logs'
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    job_name = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False) # success, failed
    records_processed = Column(Integer, default=0)
    details = Column(Text)
    execution_time_ms = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
