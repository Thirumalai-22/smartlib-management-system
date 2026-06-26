"""
ReadingGroup, GroupMember, GroupDiscussion SQLAlchemy Models
"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, ForeignKey, Boolean, Date, Text, Index
from sqlalchemy.orm import relationship
from app.extensions import db


class ReadingGroup(db.Model):
    """Book reading club / group."""
    __tablename__ = 'reading_groups'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    book_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('books.id', ondelete='SET NULL'), nullable=True)
    created_by = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='SET NULL'), nullable=True)
    start_date = Column(Date)
    end_date = Column(Date)
    max_members = Column(Integer, default=20)
    cover_image_url = Column(String(500))
    status = Column(String(20), default='active')  # active, completed, cancelled
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    book = relationship('Book')
    creator = relationship('Member', foreign_keys=[created_by])
    members = relationship('GroupMember', back_populates='group', lazy='select')
    discussions = relationship('GroupDiscussion', back_populates='group', lazy='select')
    
    @property
    def member_count(self):
        return len(self.members)
    
    def __repr__(self):
        return f'<ReadingGroup {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'book_id': self.book_id,
            'book_title': self.book.title if self.book else None,
            'member_count': self.member_count,
            'max_members': self.max_members,
            'status': self.status,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None
        }


class GroupMember(db.Model):
    """Reading group membership."""
    __tablename__ = 'group_members'
    __table_args__ = (
        Index('ix_group_members_group_id', 'group_id'),
        Index('ix_group_members_member_id', 'member_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    group_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('reading_groups.id', ondelete='CASCADE'), nullable=False)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow)
    has_borrowed = Column(Boolean, default=False)
    has_finished = Column(Boolean, default=False)
    
    # Relationships
    group = relationship('ReadingGroup', back_populates='members')
    member = relationship('Member', back_populates='group_memberships')
    
    def __repr__(self):
        return f'<GroupMember: Member {self.member_id} in Group {self.group_id}>'


class GroupDiscussion(db.Model):
    """Discussion thread within a reading group."""
    __tablename__ = 'group_discussions'
    __table_args__ = (
        Index('ix_group_discussions_group_id', 'group_id'),
        Index('ix_group_discussions_member_id', 'member_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    group_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('reading_groups.id', ondelete='CASCADE'), nullable=False)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=False)
    message = Column(Text, nullable=False)
    parent_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('group_discussions.id', ondelete='CASCADE'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    group = relationship('ReadingGroup', back_populates='discussions')
    member = relationship('Member')
    parent = relationship('GroupDiscussion', remote_side=[id])
    replies = relationship('GroupDiscussion', back_populates='parent')
    
    def __repr__(self):
        return f'<GroupDiscussion #{self.id} in Group {self.group_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'group_id': self.group_id,
            'member_id': self.member_id,
            'member_name': self.member.full_name if self.member else None,
            'member_avatar': self.member.avatar_url if self.member else None,
            'message': self.message,
            'parent_id': self.parent_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
