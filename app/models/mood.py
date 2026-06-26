"""
Mood, MoodGenreMap, MoodLog SQLAlchemy Models
"""
import json
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, ForeignKey, Float, JSON, Text, Index
from sqlalchemy.orm import relationship
from app.extensions import db


class Mood(db.Model):
    """Mood categories for the Reading Mood Matcher feature."""
    __tablename__ = 'moods'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    emoji_code = Column(String(10))
    description = Column(String(300))
    color_hex = Column(String(7), default='#1B2B4B')
    tagline = Column(String(200))
    
    # Relationships
    genre_mappings = relationship('MoodGenreMap', back_populates='mood', lazy='select')
    logs = relationship('MoodLog', back_populates='mood', lazy='select')
    
    def __repr__(self):
        return f'<Mood {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'emoji_code': self.emoji_code,
            'description': self.description,
            'color_hex': self.color_hex,
            'tagline': self.tagline
        }


class MoodGenreMap(db.Model):
    """Mapping between moods and book categories with weights."""
    __tablename__ = 'mood_genre_map'
    __table_args__ = (
        Index('ix_mood_genre_map_mood_id', 'mood_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    mood_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('moods.id', ondelete='CASCADE'), nullable=False)
    category_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('categories.id', ondelete='CASCADE'), nullable=False)
    weight = Column(Float, default=0.5)  # 0.0 to 1.0
    
    # Relationships
    mood = relationship('Mood', back_populates='genre_mappings')
    category = relationship('Category', back_populates='mood_mappings')
    
    def __repr__(self):
        return f'<MoodGenreMap: Mood {self.mood_id} → Category {self.category_id} ({self.weight})>'


class MoodLog(db.Model):
    """Log of member mood selections and recommendations."""
    __tablename__ = 'mood_logs'
    __table_args__ = (
        Index('ix_mood_logs_member_id', 'member_id'),
        Index('ix_mood_logs_mood_id', 'mood_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=False)
    mood_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('moods.id', ondelete='CASCADE'), nullable=False)
    recommended_books_json = Column(JSON)  # List of book IDs recommended
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    member = relationship('Member', back_populates='mood_logs')
    mood = relationship('Mood', back_populates='logs')
    
    def __repr__(self):
        return f'<MoodLog #{self.id}: Member {self.member_id} → {self.mood.name if self.mood else "?"}>'
