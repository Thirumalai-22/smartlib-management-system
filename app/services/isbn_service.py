"""
ISBN Service: Fetch book metadata from Open Library API
"""
import requests
from flask import current_app


def fetch_book_by_isbn(isbn: str) -> dict | None:
    """
    Fetch book metadata from Open Library API by ISBN.
    Returns a dict with book data or None if not found.
    """
    isbn = isbn.replace('-', '').replace(' ', '').strip()
    
    try:
        # Open Library Books API
        url = f"https://openlibrary.org/api/books?bibkeys=ISBN:{isbn}&format=json&jscmd=data"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        key = f"ISBN:{isbn}"
        
        if key not in data:
            return None
        
        book_data = data[key]
        
        # Extract author
        authors = book_data.get('authors', [])
        author_name = authors[0].get('name', '') if authors else ''
        
        # Extract publisher
        publishers = book_data.get('publishers', [])
        publisher = publishers[0].get('name', '') if publishers else ''
        
        # Extract publish year
        publish_date = book_data.get('publish_date', '')
        pub_year = None
        if publish_date:
            import re
            years = re.findall(r'\b(19|20)\d{2}\b', publish_date)
            if years:
                pub_year = int(years[0])
        
        # Cover image
        covers = book_data.get('cover', {})
        cover_url = covers.get('large') or covers.get('medium') or covers.get('small')
        if not cover_url:
            cover_url = f"https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg"
        
        # Subjects / categories
        subjects = book_data.get('subjects', [])
        subject_names = [s.get('name', s) if isinstance(s, dict) else str(s) for s in subjects[:5]]
        
        return {
            'isbn': isbn,
            'title': book_data.get('title', ''),
            'subtitle': book_data.get('subtitle', ''),
            'author_name': author_name,
            'publisher': publisher,
            'publish_date': publish_date,
            'publish_year': pub_year,
            'cover_image_url': cover_url,
            'description': book_data.get('notes', {}).get('value', '') if isinstance(book_data.get('notes'), dict) else str(book_data.get('notes', '')),
            'pages': book_data.get('number_of_pages'),
            'subjects': subject_names,
            'openlibrary_url': book_data.get('url', '')
        }
    
    except requests.exceptions.Timeout:
        current_app.logger.warning(f"ISBN lookup timed out for {isbn}")
        return None
    except requests.exceptions.RequestException as e:
        current_app.logger.error(f"ISBN lookup failed for {isbn}: {e}")
        return None
    except Exception as e:
        current_app.logger.error(f"Unexpected error in ISBN lookup: {e}")
        return None
