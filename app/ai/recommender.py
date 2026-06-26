"""
Smart Book Recommender
"""
from app.models.book import Book
from app.models.loan import Loan

def get_smart_recommendations(member, limit=5):
    """
    Recommend books based on what the member has previously borrowed.
    """
    # Simple heuristic: find categories member borrowed most
    past_loans = Loan.query.filter_by(member_id=member.id).all()
    if not past_loans:
        # Fallback to popular books
        return Book.query.order_by(Book.borrow_count.desc()).limit(limit).all()
        
    category_counts = {}
    for loan in past_loans:
        cat_id = loan.book.category_id
        category_counts[cat_id] = category_counts.get(cat_id, 0) + 1
        
    if category_counts:
        top_cat = max(category_counts, key=category_counts.get)
        # Recommend from this category
        recommendations = Book.query.filter_by(category_id=top_cat).order_by(Book.borrow_count.desc()).limit(limit).all()
        if recommendations:
            return recommendations
            
    return Book.query.order_by(Book.borrow_count.desc()).limit(limit).all()
