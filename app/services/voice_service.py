"""
Voice Search Service: Transcript Processing and Tamil Translation
"""
from flask import current_app
from app.models.book import Book, Author
from sqlalchemy import or_


def process_voice_search(transcript: str, language: str = 'en') -> tuple[list, str]:
    """
    Process a voice transcript and return matching books.
    Handles Tamil → English translation if language is 'ta'.
    Returns (list of book dicts, translated_text)
    """
    if not transcript:
        return [], ''
    
    translated = transcript
    
    # Translate Tamil to English if needed
    if language == 'ta':
        try:
            translated = _translate_tamil_to_english(transcript)
        except Exception as e:
            current_app.logger.warning(f"Translation failed: {e}")
            translated = transcript
    elif language == 'hi':
        try:
            translated = _translate_hindi_to_english(transcript)
        except Exception as e:
            current_app.logger.warning(f"Translation failed: {e}")
            translated = transcript
    
    # Search books
    search_term = translated.strip()
    if not search_term:
        return [], translated
        
    if search_term.lower() == 'all':
        books = Book.query.filter_by(is_active=True).order_by(Book.borrow_count.desc()).limit(50).all()
        return [b.to_dict() for b in books], translated
    
    books = Book.query.join(Author, isouter=True).filter(
        Book.is_active == True,
        or_(
            Book.title.ilike(f'%{search_term}%'),
            Author.name.ilike(f'%{search_term}%'),
            Book.isbn.ilike(f'%{search_term}%'),
            Book.description.ilike(f'%{search_term}%')
        )
    ).limit(50).all()
    
    # Also search original transcript if different
    if translated != transcript and not books:
        books = Book.query.join(Author, isouter=True).filter(
            Book.is_active == True,
            or_(
                Book.title.ilike(f'%{transcript}%'),
                Author.name.ilike(f'%{transcript}%')
            )
        ).limit(50).all()
    
    return [b.to_dict() for b in books], translated


def _translate_tamil_to_english(text: str) -> str:
    """Translate Tamil text to English using googletrans."""
    try:
        from googletrans import Translator
        translator = Translator()
        result = translator.translate(text, src='ta', dest='en')
        return result.text
    except Exception:
        # Fallback: known Tamil titles
        tamil_translations = {
            'பொன்னியின் செல்வன்': 'Ponniyin Selvan',
            'திருக்குறள்': 'Thirukkural',
            'சிலப்பதிகாரம்': 'Silapathikaram',
            'குறுந்தொகை': 'Kuruntokai',
            'மணிமேகலை': 'Manimekalai',
            'நாலடியார்': 'Naladiyar',
            'கம்பராமாயணம்': 'Kambaramayanam',
        }
        for tamil, english in tamil_translations.items():
            if tamil in text:
                return english
        return text


def _translate_hindi_to_english(text: str) -> str:
    """Translate Hindi text to English using googletrans."""
    try:
        from googletrans import Translator
        translator = Translator()
        result = translator.translate(text, src='hi', dest='en')
        return result.text
    except Exception:
        return text
