"""
Branch, Seat, SlotBooking, BookBranch SQLAlchemy Models
"""
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, ForeignKey, Boolean, Float, Date, Time, Index, Text
from sqlalchemy.orm import relationship
from app.extensions import db


class Branch(db.Model):
    """Library branch location."""
    __tablename__ = 'branches'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    address = Column(Text)
    city = Column(String(100))
    phone = Column(String(15))
    manager_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='SET NULL'), nullable=True)
    latitude = Column(Float)
    longitude = Column(Float)
    is_main_branch = Column(Boolean, default=False)
    image_url = Column(String(500))
    operating_hours = Column(String(200))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    manager = relationship('Member', foreign_keys=[manager_id])
    seats = relationship('Seat', back_populates='branch', lazy='select')
    slot_bookings = relationship('SlotBooking', back_populates='branch', lazy='select')
    loans = relationship('Loan', back_populates='branch', lazy='select')
    book_stock = relationship('BookBranch', back_populates='branch', lazy='select')
    
    def __repr__(self):
        return f'<Branch {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'city': self.city,
            'phone': self.phone,
            'is_main_branch': self.is_main_branch,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'operating_hours': self.operating_hours
        }


class BookBranch(db.Model):
    """Book stock per branch."""
    __tablename__ = 'book_branches'
    __table_args__ = (
        Index('ix_book_branches_book_id', 'book_id'),
        Index('ix_book_branches_branch_id', 'branch_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    book_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('books.id', ondelete='CASCADE'), nullable=False)
    branch_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('branches.id', ondelete='CASCADE'), nullable=False)
    copies_total = Column(Integer, default=0)
    copies_available = Column(Integer, default=0)
    
    # Relationships
    book = relationship('Book', back_populates='branch_stock')
    branch = relationship('Branch', back_populates='book_stock')
    
    def __repr__(self):
        return f'<BookBranch: Book {self.book_id} @ Branch {self.branch_id}>'


class Seat(db.Model):
    """Reading room seats."""
    __tablename__ = 'seats'
    __table_args__ = (
        Index('ix_seats_branch_id', 'branch_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    branch_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('branches.id', ondelete='CASCADE'), nullable=False)
    seat_number = Column(String(10), nullable=False)
    seat_type = Column(String(20), default='individual')  # individual, group, computer, silent
    is_accessible = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    branch = relationship('Branch', back_populates='seats')
    bookings = relationship('SlotBooking', back_populates='seat', lazy='select')
    
    def __repr__(self):
        return f'<Seat {self.seat_number} @ Branch {self.branch_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'branch_id': self.branch_id,
            'seat_number': self.seat_number,
            'seat_type': self.seat_type,
            'is_accessible': self.is_accessible
        }


class SlotBooking(db.Model):
    """Reading room slot booking."""
    __tablename__ = 'slot_bookings'
    __table_args__ = (
        Index('ix_slot_bookings_seat_id', 'seat_id'),
        Index('ix_slot_bookings_member_id', 'member_id'),
        Index('ix_slot_bookings_booking_date', 'booking_date'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    seat_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('seats.id', ondelete='CASCADE'), nullable=False)
    member_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='CASCADE'), nullable=False)
    branch_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('branches.id', ondelete='CASCADE'), nullable=False)
    booking_date = Column(Date, nullable=False)
    slot_start = Column(String(10), nullable=False)  # HH:MM
    slot_end = Column(String(10), nullable=False)
    status = Column(String(20), default='confirmed')  # confirmed, cancelled, completed
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    seat = relationship('Seat', back_populates='bookings')
    member = relationship('Member', back_populates='slot_bookings')
    branch = relationship('Branch', back_populates='slot_bookings')
    
    def __repr__(self):
        return f'<SlotBooking #{self.id}: Seat {self.seat_id} on {self.booking_date}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'seat_id': self.seat_id,
            'seat_number': self.seat.seat_number if self.seat else None,
            'member_id': self.member_id,
            'member_name': self.member.full_name if self.member else None,
            'branch_id': self.branch_id,
            'branch_name': self.branch.name if self.branch else None,
            'booking_date': self.booking_date.isoformat() if self.booking_date else None,
            'slot_start': self.slot_start,
            'slot_end': self.slot_end,
            'status': self.status
        }
