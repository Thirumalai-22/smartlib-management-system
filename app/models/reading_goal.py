"""
ReadingGoal, GoalProgress, Badge, MemberBadge SQLAlchemy Models
"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, ForeignKey, Boolean, Text, Index, Float
from sqlalchemy.orm import relationship
from app.extensions import db


class ReadingGoal(db.Model):
    """Annual reading goal for a member."""
    __tablename__ = 'reading_goals'
    __table_args__ = (
        Index('ix_reading_goals_member_id', 'member_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=False)
    year = Column(Integer, nullable=False)
    target_books = Column(Integer, default=12)
    books_completed = Column(Integer, default=0)
    current_streak = Column(Integer, default=0)  # consecutive months with at least 1 book
    longest_streak = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    member = relationship('Member', back_populates='reading_goals')
    
    @property
    def progress_percentage(self):
        if not self.target_books:
            return 0
        return min(100, int((self.books_completed / self.target_books) * 100))
    
    @property
    def books_remaining(self):
        return max(0, self.target_books - self.books_completed)
    
    def __repr__(self):
        return f'<ReadingGoal: Member {self.member_id}, {self.year}: {self.books_completed}/{self.target_books}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'member_id': self.member_id,
            'year': self.year,
            'target_books': self.target_books,
            'books_completed': self.books_completed,
            'progress_percentage': self.progress_percentage,
            'books_remaining': self.books_remaining,
            'current_streak': self.current_streak,
            'longest_streak': self.longest_streak
        }


class Badge(db.Model):
    """Achievement badges that members can earn."""
    __tablename__ = 'badges'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(300))
    icon_class = Column(String(100), default='fa-award')
    icon_emoji = Column(String(10))
    color_hex = Column(String(7), default='#D4A853')
    criteria_type = Column(String(50))  # books_read, genre_completed, streak_days
    criteria_value = Column(Integer, default=1)
    
    # Relationships
    member_badges = relationship('MemberBadge', back_populates='badge', lazy='select')
    
    def __repr__(self):
        return f'<Badge {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon_class': self.icon_class,
            'icon_emoji': self.icon_emoji,
            'color_hex': self.color_hex,
            'criteria_type': self.criteria_type,
            'criteria_value': self.criteria_value
        }


class MemberBadge(db.Model):
    """Badge awarded to a member."""
    __tablename__ = 'member_badges'
    __table_args__ = (
        Index('ix_member_badges_member_id', 'member_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=False)
    badge_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('badges.id', ondelete='CASCADE'), nullable=False)
    awarded_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    member = relationship('Member', back_populates='badges')
    badge = relationship('Badge', back_populates='member_badges')
    
    def __repr__(self):
        return f'<MemberBadge: Member {self.member_id} → {self.badge.name if self.badge else "?"}>'
