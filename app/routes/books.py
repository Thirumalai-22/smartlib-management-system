"""
Books Routes: CRUD, Search, ISBN Autofill
"""
import json
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, jsonify
from flask_login import login_required, current_user
from sqlalchemy import or_, func
from app.extensions import db
from app.models.book import Book, Author, Category, Language
from app.models.member import Member
from app.routes.auth import requires_role, log_action

books_bp = Blueprint('books', __name__)


@books_bp.route('/')
@login_required
def list_books():
    """Book catalog with search and filters."""
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()
    language_id = request.args.get('language', type=int)
    category_id = request.args.get('category', type=int)
    region = request.args.get('region', '').strip()
    availability = request.args.get('availability', '')
    # NEW: view mode — 'grid' (default) or 'shelf'
    view = request.args.get('view', 'grid').strip()
    per_page = current_app.config.get('BOOKS_PER_PAGE', 16)
    
    query = Book.query.filter_by(is_active=True)
    
    if q:
        query = query.join(Author, isouter=True).filter(
            or_(
                Book.title.ilike(f'%{q}%'),
                Book.isbn.ilike(f'%{q}%'),
                Author.name.ilike(f'%{q}%'),
                Book.publisher.ilike(f'%{q}%')
            )
        )
    
    if language_id:
        query = query.filter(Book.language_id == language_id)
    
    if category_id:
        query = query.filter(Book.category_id == category_id)
    
    if region:
        query = query.filter(Book.region_tag.ilike(f'%{region}%'))
    
    if availability == 'available':
        query = query.filter(Book.copies_available > 0)
    elif availability == 'unavailable':
        query = query.filter(Book.copies_available == 0)
    
    total = query.count()
    books = query.order_by(Book.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    categories = Category.query.order_by(Category.name).all()
    languages = Language.query.order_by(Language.name_english).all()
    
    # NEW: Build shelf_books JSON for the 3D shelf renderer
    shelf_books = []
    if view == 'shelf':
        all_books = Book.query.filter_by(is_active=True).order_by(Book.category_id, Book.title).all()
        shelf_books = [
            {
                'id': b.id,
                'title': b.title,
                'author': b.author.name if b.author else None,
                'category': b.category.name if b.category else None,
                'availability_status': b.availability_status,
                'copies_available': b.copies_available,
                'copies_total': b.copies_total,
            }
            for b in all_books
        ]
    
    return render_template('books/list.html',
        books=books,
        categories=categories,
        languages=languages,
        total=total,
        q=q,
        language_id=language_id,
        category_id=category_id,
        region=region,
        availability=availability,
        view=view,           # NEW
        shelf_books=shelf_books,  # NEW
    )


@books_bp.route('/detail/<int:book_id>')
@login_required
def book_detail(book_id):
    """Book detail page."""
    book = Book.query.get_or_404(book_id)
    
    # Check if member has active reservation
    from app.models.loan import Reservation
    has_reservation = False
    if current_user.is_member:
        has_reservation = Reservation.query.filter_by(
            book_id=book_id,
            member_id=current_user.id,
            status='waiting'
        ).first() is not None
    
    # Waitlist info
    waitlist_count = Reservation.query.filter_by(
        book_id=book_id, status='waiting'
    ).count()
    
    # Related books
    related_books = Book.query.filter(
        Book.category_id == book.category_id,
        Book.id != book.id,
        Book.is_active == True
    ).limit(4).all()
    
    # NEW: Compute genre_class for ambient background (Feature #3)
    _GENRE_CLASS_MAP = {
        'science fiction': 'genre-sci-fi',
        'sci-fi':          'genre-sci-fi',
        'scifi':           'genre-sci-fi',
        'history':         'genre-history',
        'historical':      'genre-history',
        'mystery':         'genre-mystery',
        'thriller':        'genre-mystery',
        'crime':           'genre-mystery',
        'nature':          'genre-nature',
        'environment':     'genre-nature',
        'philosophy':      'genre-philosophy',
        'philosophical':   'genre-philosophy',
        'technology':      'genre-technology',
        'tech':            'genre-technology',
        'computer':        'genre-technology',
        'fiction':         'genre-fiction',
        'novel':           'genre-fiction',
        'biography':       'genre-biography',
        'autobiography':   'genre-biography',
        'memoir':          'genre-biography',
    }
    cat_name = (book.category.name if book.category else '').lower().strip()
    genre_class = _GENRE_CLASS_MAP.get(cat_name, 'genre-default')
    # Also try substring match for compound category names
    if genre_class == 'genre-default':
        for key, cls in _GENRE_CLASS_MAP.items():
            if key in cat_name:
                genre_class = cls
                break
    
    return render_template('books/detail.html',
        book=book,
        has_reservation=has_reservation,
        waitlist_count=waitlist_count,
        related_books=related_books,
        genre_class=genre_class,   # NEW
    )


@books_bp.route('/add', methods=['GET', 'POST'])
@login_required
@requires_role('Admin', 'Senior Librarian')
def add_book():
    """Add a new book to the catalog."""
    if request.method == 'POST':
        # Extract form data
        isbn = request.form.get('isbn', '').strip()
        title = request.form.get('title', '').strip()
        author_name = request.form.get('author_name', '').strip()
        publisher = request.form.get('publisher', '').strip()
        category_id = request.form.get('category_id', type=int)
        language_id = request.form.get('language_id', type=int)
        region_tag = request.form.get('region_tag', '').strip()
        edition = request.form.get('edition', '').strip()
        copies_total = request.form.get('copies_total', 1, type=int)
        description = request.form.get('description', '').strip()
        cover_image_url = request.form.get('cover_image_url', '').strip()
        publication_year = request.form.get('publication_year', type=int)
        pages = request.form.get('pages', type=int)
        
        # Validation
        if not title:
            flash('Book title is required.', 'danger')
            return redirect(request.url)
        
        if not author_name:
            flash('Author name is required.', 'danger')
            return redirect(request.url)
        
        # Find or create author
        author = Author.query.filter(Author.name.ilike(author_name)).first()
        if not author:
            author = Author(name=author_name)
            db.session.add(author)
            db.session.flush()
        
        # Generate book code safely using MAX to prevent UNIQUE constraint errors
        from sqlalchemy import func as sql_func
        max_code = db.session.query(sql_func.max(Book.book_code)).scalar()
        if max_code:
            try:
                last_num = int(max_code.replace('BK-', ''))
                new_num = last_num + 1
            except (ValueError, AttributeError):
                new_num = Book.query.count() + 1
        else:
            new_num = 1
        book_code = f'BK-{new_num:05d}'
        
        # Create book
        book = Book(
            book_code=book_code,
            isbn=isbn or None,
            title=title,
            author_id=author.id,
            publisher=publisher or None,
            category_id=category_id or None,
            language_id=language_id or None,
            region_tag=region_tag or None,
            edition=edition or None,
            copies_total=copies_total,
            copies_available=copies_total,
            description=description or None,
            cover_image_url=cover_image_url or None,
            publication_year=publication_year,
            pages=pages,
            added_by=current_user.id
        )
        
        try:
            db.session.add(book)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Failed to add book: {e}")
            flash('Failed to add book. A book with this code may already exist. Please try again.', 'danger')
            return redirect(request.url)
        
        log_action('ADDED', 'books', book.id, f'Added book "{title}" by {author_name}',
                   new_value=book.to_dict())
        
        flash(f'Book "{title}" added successfully with code {book_code}.', 'success')
        return redirect(url_for('books.book_detail', book_id=book.id))
    
    categories = Category.query.order_by(Category.name).all()
    languages = Language.query.order_by(Language.name_english).all()
    
    return render_template('books/add.html',
        categories=categories,
        languages=languages
    )


@books_bp.route('/edit/<int:book_id>', methods=['GET', 'POST'])
@login_required
@requires_role('Admin', 'Senior Librarian')
def edit_book(book_id):
    """Edit book information."""
    book = Book.query.get_or_404(book_id)
    old_data = book.to_dict()
    
    if request.method == 'POST':
        book.title = request.form.get('title', book.title).strip()
        book.isbn = request.form.get('isbn', book.isbn)
        book.publisher = request.form.get('publisher', book.publisher)
        book.category_id = request.form.get('category_id', book.category_id, type=int)
        book.language_id = request.form.get('language_id', book.language_id, type=int)
        book.region_tag = request.form.get('region_tag', book.region_tag)
        book.edition = request.form.get('edition', book.edition)
        new_total = request.form.get('copies_total', book.copies_total, type=int)
        diff = new_total - book.copies_total
        book.copies_total = new_total
        book.copies_available = max(0, book.copies_available + diff)
        book.description = request.form.get('description', book.description)
        book.cover_image_url = request.form.get('cover_image_url', book.cover_image_url)
        book.publication_year = request.form.get('publication_year', book.publication_year, type=int)
        book.pages = request.form.get('pages', book.pages, type=int)
        
        # Update author if provided
        author_name = request.form.get('author_name', '').strip()
        if author_name:
            author = Author.query.filter(Author.name.ilike(author_name)).first()
            if not author:
                author = Author(name=author_name)
                db.session.add(author)
                db.session.flush()
            book.author_id = author.id
        
        db.session.commit()
        log_action('EDITED', 'books', book.id, f'Edited book "{book.title}"',
                   old_value=old_data, new_value=book.to_dict())
        
        flash(f'Book "{book.title}" updated successfully.', 'success')
        return redirect(url_for('books.book_detail', book_id=book.id))
    
    categories = Category.query.order_by(Category.name).all()
    languages = Language.query.order_by(Language.name_english).all()
    
    return render_template('books/edit.html',
        book=book,
        categories=categories,
        languages=languages
    )


@books_bp.route('/delete/<int:book_id>', methods=['POST'])
@login_required
@requires_role('Admin')
def delete_book(book_id):
    """Soft delete a book."""
    book = Book.query.get_or_404(book_id)
    old_data = book.to_dict()
    book.is_active = False
    db.session.commit()
    
    log_action('DELETED', 'books', book.id, f'Deleted book "{book.title}"', old_value=old_data)
    flash(f'Book "{book.title}" has been removed from the catalog.', 'success')
    return redirect(url_for('books.list_books'))


# ── NEW: Knowledge Galaxy Map (Feature #1) ────────────────
@books_bp.route('/galaxy')
@login_required
def galaxy():
    """Knowledge Galaxy Map — full-screen interactive star map of the book catalog."""
    # Fetch all active books and pass as JSON to the canvas renderer
    all_books = Book.query.filter_by(is_active=True).all()
    books_json = [
        {
            'id':                  b.id,
            'title':               b.title,
            'author':              b.author.name if b.author else None,
            'category':            b.category.name if b.category else None,
            'cover_url':           b.cover_url,
            'copies_available':    b.copies_available,
            'copies_total':        b.copies_total,
            'availability_status': b.availability_status,
        }
        for b in all_books
    ]
    return render_template('galaxy.html', books_json=books_json)
