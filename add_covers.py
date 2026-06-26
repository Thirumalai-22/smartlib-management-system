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

books = Book.query.all()
updated_count = 0

for book in books:
    # Always try to fetch if we don't have a valid real cover
    if not book.cover_image_url or "placehold.co" in book.cover_image_url:
        title = book.title
        encoded_title = urllib.parse.quote(title)
        
        # Default placeholder
        fallback_url = f"https://placehold.co/400x600/1B2B4B/FFFFFF.png?font=playfair-display&text={encoded_title}"
        
        try:
            url = f"https://openlibrary.org/search.json?title={encoded_title}&limit=1"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode('utf-8'))
                docs = data.get('docs', [])
                if docs and 'cover_i' in docs[0]:
                    cover_id = docs[0]['cover_i']
                    book.cover_image_url = f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"
                else:
                    book.cover_image_url = fallback_url
        except Exception as e:
            print(f"Error fetching cover for '{title}': {e}")
            book.cover_image_url = fallback_url
            
        updated_count += 1
        db.session.commit()
        print(f"Updated '{title}' -> {book.cover_image_url}")
        time.sleep(0.5) # respect API rate limits

print(f"Finished updating {updated_count} books.")
