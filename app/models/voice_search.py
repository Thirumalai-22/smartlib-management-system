"""
VoiceSearchLog SQLAlchemy Model
"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, ForeignKey, Text, Index
from sqlalchemy.orm import relationship
from app.extensions import db


class VoiceSearchLog(db.Model):
    """Log of voice search queries."""
    __tablename__ = 'voice_search_logs'
    __table_args__ = (
        Index('ix_voice_search_logs_member_id', 'member_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='SET NULL'), nullable=True)
    raw_transcript = Column(Text)
    language_detected = Column(String(10))  # ta, en, hi
    translated_text = Column(Text)
    results_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    member = relationship('Member')
    
    def __repr__(self):
        return f'<VoiceSearchLog #{self.id}: "{self.raw_transcript[:30] if self.raw_transcript else ""}">'
