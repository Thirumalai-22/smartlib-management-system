import os
from app import create_app
from app.extensions import db
from app.models.mood import Mood, MoodGenreMap
from app.models.book import Category

app = create_app()

def map_anime_to_moods():
    with app.app_context():
        # Get the Anime & Manga category
        category = Category.query.filter_by(name='Anime & Manga').first()
        if not category:
            print("Category 'Anime & Manga' not found.")
            return

        # Define moods and weights for Anime & Manga
        mood_weights = {
            'Adventurous': 0.9,
            'Mysterious': 0.8,
            'Inspired': 0.7,
            'Romantic': 0.4,
            'Curious': 0.6
        }
        
        added = 0
        for mood_name, weight in mood_weights.items():
            mood = Mood.query.filter_by(name=mood_name).first()
            if mood:
                # Check if mapping already exists
                existing_map = MoodGenreMap.query.filter_by(mood_id=mood.id, category_id=category.id).first()
                if not existing_map:
                    new_map = MoodGenreMap(
                        mood_id=mood.id,
                        category_id=category.id,
                        weight=weight
                    )
                    db.session.add(new_map)
                    added += 1
                    
        if added > 0:
            db.session.commit()
            print(f"Successfully mapped 'Anime & Manga' to {added} moods!")
        else:
            print("Category was already mapped to these moods.")

if __name__ == '__main__':
    map_anime_to_moods()
