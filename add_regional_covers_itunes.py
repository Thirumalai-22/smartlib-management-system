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
print(f"Found {len(books)} books with placeholder covers. Fetching from iTunes API...")

updated_count = 0

for book in books:
    title = book.title
    encoded_title = urllib.parse.quote(title)
    cover_url = None
    
    try:
        url = f"https://itunes.apple.com/search?term={encoded_title}&entity=ebook&limit=1"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))
            results = data.get('results', [])
            if results and 'artworkUrl100' in results[0]:
                cover_url = results[0]['artworkUrl100'].replace('100x100bb.jpg', '600x600bb.jpg')
    except Exception as e:
        print(f"iTunes API error for '{title.encode('ascii', 'ignore').decode('ascii')}': {e}")
        
    if cover_url:
        book.cover_image_url = cover_url
        updated_count += 1
        db.session.commit()
        print(f"Updated '{title.encode('ascii', 'ignore').decode('ascii')}'")
    else:
        # Fallback to a high quality abstract/texture image if nothing is found
        # We will use a reliable picsum seed based on the book id to ensure it's always the same image for the same book
        book.cover_image_url = f"https://picsum.photos/seed/book{book.id}/400/600"
        db.session.commit()
        print(f"Fallback to picsum for '{title.encode('ascii', 'ignore').decode('ascii')}'")
        updated_count += 1
        
    time.sleep(1) # Be nice to iTunes API

print(f"Finished updating {updated_count} books.")
