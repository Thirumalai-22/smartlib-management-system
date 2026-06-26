import os
import shutil
from app import create_app
from app.extensions import db
from app.models.book import Book

app = create_app()

COVER_MAP = {
    "Attack on Titan": "cover_attack_on_titan_1780038520192.png",
    "Naruto": "cover_naruto_1780038536931.png",
    "Death Note": "cover_death_note_1780038556172.png",
    "Demon Slayer": "cover_demon_slayer_1780038574399.png",
    "Jujutsu Kaisen": "cover_jujutsu_kaisen_1780038590667.png",
    "Solo Leveling": "cover_solo_leveling_1780038608145.png",
    "One Piece": "cover_one_piece_1780038627424.png",
    "My Hero Academia": "cover_my_hero_academia_1780038643004.png",
    "Fullmetal Alchemist": "cover_fullmetal_alchemist_1780038662080.png",
    "Hunter x Hunter": "cover_hunter_x_hunter_1780038679739.png"
}

def update_covers():
    with app.app_context():
        artifact_dir = r"C:\Users\thiru\.gemini\antigravity-ide\brain\f81c7669-b72b-4f6c-8041-2a2a6954a823"
        dest_dir = os.path.join(app.static_folder, 'img', 'anime_covers')
        os.makedirs(dest_dir, exist_ok=True)

        for title, filename in COVER_MAP.items():
            # Copy file
            src_path = os.path.join(artifact_dir, filename)
            dest_path = os.path.join(dest_dir, filename)
            if os.path.exists(src_path):
                shutil.copy2(src_path, dest_path)
            
            # Update book
            book = Book.query.filter_by(title=title).first()
            if book:
                book.cover_image_url = f"/static/img/anime_covers/{filename}"
                print(f"Updated cover for {title}")
        
        db.session.commit()
        print("Done updating specific covers.")

if __name__ == '__main__':
    update_covers()
