"""
BookRequest, ProcurementOrder SQLAlchemy Models
"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, ForeignKey, Boolean, Text, Index
from sqlalchemy.orm import relationship
from app.extensions import db


class BookRequest(db.Model):
    """Member book purchase/procurement request."""
    __tablename__ = 'book_requests'
    __table_args__ = (
        Index('ix_book_requests_member_id', 'member_id'),
        Index('ix_book_requests_status', 'status'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='SET NULL'), nullable=True)
    title = Column(String(500), nullable=False)
    author = Column(String(200))
    isbn_hint = Column(String(20))
    reason = Column(Text)
    upvote_count = Column(Integer, default=0)
    status = Column(String(20), default='pending')  # pending, reviewing, ordered, rejected
    librarian_note = Column(Text)
    reviewed_by = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='SET NULL'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    requester = relationship('Member', foreign_keys=[member_id])
    reviewer = relationship('Member', foreign_keys=[reviewed_by])
    upvoters = relationship('BookRequestUpvote', back_populates='request', lazy='select')
    
    def __repr__(self):
        return f'<BookRequest #{self.id}: {self.title[:50]}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'author': self.author,
            'isbn_hint': self.isbn_hint,
            'reason': self.reason,
            'upvote_count': self.upvote_count,
            'status': self.status,
            'librarian_note': self.librarian_note,
            'requester': self.requester.full_name if self.requester else 'Anonymous',
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class BookRequestUpvote(db.Model):
    """Tracks who upvoted a book request (to prevent duplicates)."""
    __tablename__ = 'book_request_upvotes'
    __table_args__ = (
        Index('ix_book_request_upvotes_request_id', 'request_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    request_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('book_requests.id', ondelete='CASCADE'), nullable=False)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    request = relationship('BookRequest', back_populates='upvoters')
    member = relationship('Member')
