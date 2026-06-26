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

books = Book.query.filter(Book.cover_image_url.like('%placehold.co%')).all()
print(f"Found {len(books)} books with placeholder covers. Fetching from OpenLibrary...")

updated_count = 0

for book in books:
    title = book.title
    encoded_title = urllib.parse.quote(title)
    cover_url = None
    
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
        print(f"OL API error for '{title.encode('ascii', 'ignore').decode('ascii')}': {e}")
        
    if cover_url:
        book.cover_image_url = cover_url
        updated_count += 1
        db.session.commit()
        print(f"Updated '{title.encode('ascii', 'ignore').decode('ascii')}'")
    else:
        print(f"No real cover found for '{title.encode('ascii', 'ignore').decode('ascii')}'")
        
    time.sleep(1) # Sleep to avoid OL rate limits

print(f"Finished updating {updated_count} books.")
