"""
Mood Service: Mood → Genre → Book Recommendation Algorithm
"""
from app.extensions import db
from app.models.mood import Mood, MoodGenreMap
from app.models.book import Book
from app.models.loan import Loan


def get_mood_recommendations(mood_id: int, member) -> tuple[list, list]:
    """
    Return top 6 books for a given mood and member.
    Algorithm:
    1. Get genre weights for the mood
    2. Query available books in those genres
    3. Score each book based on:
       - Genre weight (primary)
       - Member hasn't read it (+0.2)
       - Language preference matches (+0.15)
       - High borrow count (+0.1)
    4. Return top 6 with reason texts
    """
    # Get genre mappings ordered by weight
    genre_mappings = MoodGenreMap.query.filter_by(mood_id=mood_id).order_by(
        MoodGenreMap.weight.desc()
    ).limit(3).all()
    
    if not genre_mappings:
        # Fallback: return popular books
        books = Book.query.filter_by(is_active=True).filter(
            Book.copies_available > 0
        ).order_by(Book.borrow_count.desc()).limit(6).all()
        reasons = ["Popular in our collection"] * len(books)
        return books, reasons
    
    category_ids = [gm.category_id for gm in genre_mappings]
    weight_map = {gm.category_id: gm.weight for gm in genre_mappings}
    
    # Get books the member has already read
    read_book_ids = set()
    if member and member.is_authenticated:
        read_loans = Loan.query.filter_by(
            member_id=member.id, status='returned'
        ).with_entities(Loan.book_id).all()
        read_book_ids = {l.book_id for l in read_loans}
    
    # Fetch candidate books
    candidates = Book.query.filter(
        Book.category_id.in_(category_ids),
        Book.is_active == True,
        Book.copies_available > 0
    ).all()
    
    if not candidates:
        # Widen search
        candidates = Book.query.filter_by(
            is_active=True
        ).filter(Book.copies_available > 0).order_by(Book.borrow_count.desc()).limit(20).all()
    
    # Score each book
    scored = []
    max_borrows = max((b.borrow_count for b in candidates), default=1) or 1
    
    for book in candidates:
        score = weight_map.get(book.category_id, 0.3)
        
        # Bonus: member hasn't read this book
        if book.id not in read_book_ids:
            score += 0.2
        
        # Bonus: matches member's language preference
        if member and member.is_authenticated and member.preferred_language_id:
            if book.language_id == member.preferred_language_id:
                score += 0.15
        
        # Bonus: high borrow count (popularity)
        if max_borrows > 0:
            score += 0.1 * (book.borrow_count / max_borrows)
        
        scored.append((score, book))
    
    # Sort by score descending
    scored.sort(key=lambda x: x[0], reverse=True)
    top_books = [book for _, book in scored[:6]]
    
    # Generate reason texts
    mood = Mood.query.get(mood_id)
    mood_name = mood.name if mood else 'your mood'
    reasons = []
    
    for score, book in scored[:6]:
        if book.category and book.category_id in weight_map:
            weight = weight_map[book.category_id]
            if weight >= 0.8:
                reason = f"Perfect for when you're feeling {mood_name.lower()} — this {book.category.name} book is a top pick"
            elif weight >= 0.6:
                reason = f"Great {mood_name.lower()} companion — a {book.category.name} that many readers enjoyed"
            else:
                reason = f"A lighter suggestion for your {mood_name.lower()} mood — might be a pleasant surprise"
        elif book.id in read_book_ids:
            reason = "A classic that might be worth revisiting"
        else:
            reason = "Highly popular in our community — worth discovering"
        reasons.append(reason)
    
    return top_books, reasons
