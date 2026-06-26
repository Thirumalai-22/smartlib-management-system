import os
import requests
import time
from urllib.parse import quote
from app import create_app
from app.extensions import db
from app.models.book import Book

app = create_app()

REMAINING_TITLES = [
    "Tokyo Ghoul",
    "Dragon Ball Z",
    "Bleach",
    "Sword Art Online",
    "Steins;Gate",
    "Code Geass",
    "Neon Genesis Evangelion",
    "Cowboy Bebop",
    "Your Name",
    "Spirited Away",
    "Akira",
    "Ghost in the Shell",
    "Berserk",
    "JoJo's Bizarre Adventure",
    "One Punch Man",
    "Mob Psycho 100",
    "Haikyuu!!",
    "Kuroko's Basketball",
    "Slam Dunk",
    "Vinland Saga",
    "Vagabond",
    "Kingdom",
    "Monster",
    "20th Century Boys",
    "Pluto",
    "Goodnight Punpun",
    "Oyasumi Punpun",
    "Chainsaw Man",
    "Spy x Family",
    "Kaiju No. 8",
    "Blue Lock",
    "Tokyo Revengers",
    "Dr. Stone",
    "The Promised Neverland",
    "Black Clover",
    "Fairy Tail",
    "Edens Zero",
    "Rave Master",
    "Seven Deadly Sins",
    "Fire Force"
]

def fetch_covers():
    with app.app_context():
        dest_dir = os.path.join(app.static_folder, 'img', 'anime_covers')
        os.makedirs(dest_dir, exist_ok=True)
        
        for title in REMAINING_TITLES:
            book = Book.query.filter_by(title=title).first()
            if not book:
                continue
                
            # Skip if already has unique cover
            if book.cover_image_url and 'anime_cover_' not in book.cover_image_url:
                print(f"Skipping {title}, already has unique cover.")
                continue
                
            try:
                # Use Jikan API (MyAnimeList)
                search_url = f"https://api.jikan.moe/v4/manga?q={quote(title)}&limit=1"
                response = requests.get(search_url, timeout=10)
                
                if response.status_code == 200:
                    data = response.json().get('data', [])
                    if data:
                        img_url = data[0].get('images', {}).get('jpg', {}).get('large_image_url')
                        if img_url:
                            img_response = requests.get(img_url, timeout=15)
                            if img_response.status_code == 200:
                                safe_title = title.replace(' ', '_').replace(':', '').replace(';', '').replace('!', '').lower()
                                filename = f"cover_{safe_title}.jpg"
                                file_path = os.path.join(dest_dir, filename)
                                
                                with open(file_path, 'wb') as f:
                                    f.write(img_response.content)
                                    
                                book.cover_image_url = f"/static/img/anime_covers/{filename}"
                                db.session.commit()
                                print(f"Successfully fetched Jikan cover for {title}")
                            else:
                                print(f"Failed to download image for {title}")
                        else:
                            print(f"No image URL found for {title}")
                    else:
                        print(f"No manga found for {title}")
                elif response.status_code == 429:
                    print("Hit Jikan rate limit. Pausing...")
                    time.sleep(5)
                else:
                    print(f"API Error for {title}: {response.status_code}")
                    
            except Exception as e:
                print(f"Error fetching {title}: {e}")
                
            # Jikan limit is 3 requests/second, but we sleep 2s to be safe
            time.sleep(2)
            
        print("Finished fetching all remaining covers.")

if __name__ == '__main__':
    fetch_covers()
