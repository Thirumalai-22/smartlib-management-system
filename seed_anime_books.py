import os
import random
import shutil
from app import create_app
from app.extensions import db
from app.models.book import Book, Author, Category, Language

app = create_app()

ANIME_TITLES = [
    ("Attack on Titan", "Hajime Isayama"),
    ("Naruto", "Masashi Kishimoto"),
    ("Death Note", "Tsugumi Ohba"),
    ("Demon Slayer", "Koyoharu Gotouge"),
    ("Jujutsu Kaisen", "Gege Akutami"),
    ("Solo Leveling", "Chugong"),
    ("One Piece", "Eiichiro Oda"),
    ("My Hero Academia", "Kohei Horikoshi"),
    ("Fullmetal Alchemist", "Hiromu Arakawa"),
    ("Hunter x Hunter", "Yoshihiro Togashi"),
    ("Tokyo Ghoul", "Sui Ishida"),
    ("Dragon Ball Z", "Akira Toriyama"),
    ("Bleach", "Tite Kubo"),
    ("Sword Art Online", "Reki Kawahara"),
    ("Steins;Gate", "5pb."),
    ("Code Geass", "Ichiro Okouchi"),
    ("Neon Genesis Evangelion", "Hideaki Anno"),
    ("Cowboy Bebop", "Hajime Yatate"),
    ("Your Name", "Makoto Shinkai"),
    ("Spirited Away", "Hayao Miyazaki"),
    ("Akira", "Katsuhiro Otomo"),
    ("Ghost in the Shell", "Masamune Shirow"),
    ("Berserk", "Kentaro Miura"),
    ("JoJo's Bizarre Adventure", "Hirohiko Araki"),
    ("One Punch Man", "ONE"),
    ("Mob Psycho 100", "ONE"),
    ("Haikyuu!!", "Haruichi Furudate"),
    ("Kuroko's Basketball", "Tadatoshi Fujimaki"),
    ("Slam Dunk", "Takehiko Inoue"),
    ("Vinland Saga", "Makoto Yukimura"),
    ("Vagabond", "Takehiko Inoue"),
    ("Kingdom", "Yasuhisa Hara"),
    ("Monster", "Naoki Urasawa"),
    ("20th Century Boys", "Naoki Urasawa"),
    ("Pluto", "Naoki Urasawa"),
    ("Goodnight Punpun", "Inio Asano"),
    ("Oyasumi Punpun", "Inio Asano"),
    ("Chainsaw Man", "Tatsuki Fujimoto"),
    ("Spy x Family", "Tatsuya Endo"),
    ("Kaiju No. 8", "Naoya Matsumoto"),
    ("Blue Lock", "Muneyuki Kaneshiro"),
    ("Tokyo Revengers", "Ken Wakui"),
    ("Dr. Stone", "Riichiro Inagaki"),
    ("The Promised Neverland", "Kaiu Shirai"),
    ("Black Clover", "Yuki Tabata"),
    ("Fairy Tail", "Hiro Mashima"),
    ("Edens Zero", "Hiro Mashima"),
    ("Rave Master", "Hiro Mashima"),
    ("Seven Deadly Sins", "Nakaba Suzuki"),
    ("Fire Force", "Atsushi Ohkubo"),
]

def seed_anime():
    with app.app_context():
        # Ensure category exists
        cat_name = 'Anime & Manga'
        category = Category.query.filter_by(name=cat_name).first()
        if not category:
            category = Category(name=cat_name)
            db.session.add(category)
            db.session.commit()
            
        # Get language (default English for translation, or Japanese if exists)
        lang = Language.query.filter_by(code='en').first() or Language.query.first()
        
        # Setup image paths
        # Artifact images:
        artifact_dir = r"C:\Users\thiru\.gemini\antigravity-ide\brain\f81c7669-b72b-4f6c-8041-2a2a6954a823"
        dest_dir = os.path.join(app.static_folder, 'img', 'anime_covers')
        os.makedirs(dest_dir, exist_ok=True)
        
        cover_images = []
        for file in os.listdir(artifact_dir):
            if file.startswith("anime_cover_") and file.endswith(".png"):
                src_path = os.path.join(artifact_dir, file)
                dest_path = os.path.join(dest_dir, file)
                shutil.copy2(src_path, dest_path)
                # the URL path for web
                cover_images.append(f"/static/img/anime_covers/{file}")
                
        if not cover_images:
            print("No generated cover images found!")
            return
            
        print(f"Found {len(cover_images)} covers to use.")
        
        books_added = 0
        for title, author_name in ANIME_TITLES:
            # Check if book exists
            if Book.query.filter_by(title=title).first():
                continue
                
            # Get or create author
            author = Author.query.filter_by(name=author_name).first()
            if not author:
                author = Author(name=author_name)
                db.session.add(author)
                db.session.commit()
                
            isbn = f"ANI-{random.randint(1000000, 9999999)}"
            
            # Select random cover
            cover_url = random.choice(cover_images)
            
            book = Book(
                title=title,
                book_code=f"BK-ANI-{random.randint(1000, 9999)}-{books_added}",
                author_id=author.id,
                category_id=category.id,
                language_id=lang.id,
                isbn=isbn,
                publication_year=random.randint(1990, 2023),
                copies_total=random.randint(3, 10),
                copies_available=random.randint(1, 3),
                cover_image_url=cover_url,
                description=f"An amazing story in the {title} universe."
            )
            db.session.add(book)
            books_added += 1
            
        db.session.commit()
        print(f"Successfully added {books_added} anime books to the database!")

if __name__ == '__main__':
    seed_anime()
