import sys
import urllib.parse
import urllib.request
import json
import time
from app import create_app
from app.extensions import db
from app.models.book import Book

app = create_app()
app.app_context().push()

# Get books that currently have placeholder covers
books = Book.query.filter(Book.cover_image_url.like('%placehold.co%')).all()
print(f"Found {len(books)} books with placeholder covers. Attempting to fetch real covers...")

updated_count = 0

for book in books:
    title = book.title
    encoded_title = urllib.parse.quote(title)
    
    cover_url = None
    
    # 1. Try Google Books API (Usually better for regional Indian books)
    try:
        gb_url = f"https://www.googleapis.com/books/v1/volumes?q=intitle:{encoded_title}&langRestrict=en,hi,ta,te"
        req = urllib.request.Request(gb_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            items = data.get('items', [])
            if items:
                # Look for the first item with an imageLink
                for item in items:
                    image_links = item.get('volumeInfo', {}).get('imageLinks', {})
                    if image_links:
                        # Prefer thumbnail, then smallThumbnail
                        thumb = image_links.get('thumbnail') or image_links.get('smallThumbnail')
                        if thumb:
                            # Google returns http sometimes, force https
                            thumb = thumb.replace('http://', 'https://')
                            # Remove edge=curl which adds a weird page curl effect
                            thumb = thumb.replace('&edge=curl', '')
                            cover_url = thumb
                            break
    except Exception as e:
        print(f"Google Books API error for '{title}': {e}")
        
    # 2. If Google Books failed, try OpenLibrary API as fallback
    if not cover_url:
        try:
            ol_url = f"https://openlibrary.org/search.json?title={encoded_title}&limit=1"
            req = urllib.request.Request(ol_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode('utf-8'))
                docs = data.get('docs', [])
                if docs and 'cover_i' in docs[0]:
                    cover_id = docs[0]['cover_i']
                    cover_url = f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"
        except Exception as e:
            print(f"OpenLibrary API error for '{title}': {e}")
            
    # Update book if we found a real cover
    if cover_url:
        book.cover_image_url = cover_url
        updated_count += 1
        db.session.commit()
        print(f"Updated '{title}' -> {cover_url}")
    else:
        print(f"Could not find real cover for '{title}', keeping placeholder.")
        
    time.sleep(1) # Sleep 1 second to respect Google Books rate limits without API key

print(f"Finished updating {updated_count} books with real covers.")
