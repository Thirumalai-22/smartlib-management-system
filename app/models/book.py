"""
Book, Category, Language, Author SQLAlchemy Models
"""
import json
from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Text, Integer, DateTime, ForeignKey, Boolean, JSON, Index
from sqlalchemy.orm import relationship, validates
from app.extensions import db


class Language(db.Model):
    """Supported languages in the library system."""
    __tablename__ = 'languages'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    code = Column(String(10), unique=True, nullable=False, index=True)
    name_english = Column(String(100), nullable=False)
    name_native = Column(String(100), nullable=False)
    
    # Relationships
    books = relationship('Book', back_populates='language', lazy='select')
    
    def __repr__(self):
        return f'<Language {self.code}: {self.name_english}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name_english': self.name_english,
            'name_native': self.name_native
        }


class Category(db.Model):
    """Book categories with hierarchical support."""
    __tablename__ = 'categories'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False, index=True)
    parent_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('categories.id', ondelete='SET NULL'), nullable=True)
    icon_class = Column(String(100), default='fa-book')
    color_hex = Column(String(7), default='#1B2B4B')
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Self-referential relationship for subcategories
    parent = relationship('Category', remote_side=[id], back_populates='children')
    children = relationship('Category', back_populates='parent')
    books = relationship('Book', back_populates='category', lazy='select')
    mood_mappings = relationship('MoodGenreMap', back_populates='category', lazy='select')
    
    def __repr__(self):
        return f'<Category {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'parent_id': self.parent_id,
            'icon_class': self.icon_class,
            'color_hex': self.color_hex
        }


class Author(db.Model):
    """Book authors."""
    __tablename__ = 'authors'
    __table_args__ = {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, index=True)
    nationality = Column(String(100))
    bio = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    books = relationship('Book', back_populates='author', lazy='select')
    
    def __repr__(self):
        return f'<Author {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'nationality': self.nationality,
            'bio': self.bio
        }


class Book(db.Model):
    """Core book model with all metadata."""
    __tablename__ = 'books'
    __table_args__ = (
        Index('ix_books_isbn', 'isbn'),
        Index('ix_books_title', 'title'),
        Index('ix_books_category_id', 'category_id'),
        Index('ix_books_language_id', 'language_id'),
        Index('ix_books_author_id', 'author_id'),
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'}
    )
    
    id = Column(BigInteger().with_variant(Integer, 'sqlite'), primary_key=True, autoincrement=True)
    book_code = Column(String(20), unique=True, nullable=False)  # BK-NNNNN format
    isbn = Column(String(20))
    title = Column(String(500), nullable=False)
    author_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('authors.id', ondelete='RESTRICT'), nullable=False)
    publisher = Column(String(300))
    category_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('categories.id', ondelete='RESTRICT'), nullable=True)
    language_id = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('languages.id', ondelete='RESTRICT'), nullable=True)
    region_tag = Column(String(100))  # "Tamil Nadu", "Kerala", etc.
    cultural_tags = Column(JSON)       # ["Sangam Literature", "Bhakti Movement"]
    edition = Column(String(50))
    publication_year = Column(Integer)
    pages = Column(Integer)
    copies_total = Column(Integer, default=1, nullable=False)
    copies_available = Column(Integer, default=1, nullable=False)
    cover_image_url = Column(String(500))
    description = Column(Text)
    added_by = Column(BigInteger().with_variant(Integer, 'sqlite'), ForeignKey('members.id', ondelete='SET NULL'), nullable=True)
    condition_photo_url = Column(String(500))
    is_active = Column(Boolean, default=True)
    borrow_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    author = relationship('Author', back_populates='books')
    category = relationship('Category', back_populates='books')
    language = relationship('Language', back_populates='books')
    loans = relationship('Loan', back_populates='book', lazy='select')
    reservations = relationship('Reservation', back_populates='book', lazy='select')
    branch_stock = relationship('BookBranch', back_populates='book', lazy='select')
    
    @validates('copies_available')
    def validate_copies(self, key, value):
        if value < 0:
            raise ValueError("Available copies cannot be negative")
        return value
    
    @property
    def cover_url(self):
        """Return cover image URL with fallback chain."""
        if self.cover_image_url:
            return self.cover_image_url
        if self.isbn:
            # OpenLibrary cover by ISBN — browser onerror handles if not found
            return f"https://covers.openlibrary.org/b/isbn/{self.isbn}-L.jpg"
        # Always-works fallback to local placeholder
        return "/static/img/book-placeholder.png"
    
    @property
    def availability_status(self):
        """Return human-readable availability status."""
        if self.copies_available == 0:
            return 'unavailable'
        elif self.copies_available == 1:
            return 'low'
        return 'available'
    
    @property
    def formatted_code(self):
        return self.book_code or f"BK-{self.id:05d}"
    
    def __repr__(self):
        return f'<Book {self.book_code}: {self.title[:50]}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'book_code': self.book_code,
            'isbn': self.isbn,
            'title': self.title,
            'author': self.author.name if self.author else None,
            'publisher': self.publisher,
            'category': self.category.name if self.category else None,
            'language': self.language.name_english if self.language else None,
            'language_native': self.language.name_native if self.language else None,
            'region_tag': self.region_tag,
            'cultural_tags': self.cultural_tags or [],
            'edition': self.edition,
            'copies_total': self.copies_total,
            'copies_available': self.copies_available,
            'cover_url': self.cover_url,
            'description': self.description,
            'availability_status': self.availability_status,
            'borrow_count': self.borrow_count,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
