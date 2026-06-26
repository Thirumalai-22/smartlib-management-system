"""
Database Seeder Script for SmartLib
Run with: python seed.py
"""
import os
import random
from datetime import date, timedelta
from app import create_app
from app.extensions import db
from app.models.member import Role, Member
from app.models.branch import Branch, Seat
from app.models.mood import Mood, MoodGenreMap
from app.models.book import Category, Language, Author, Book

app = create_app()

def seed_database():
    with app.app_context():
        for tbl in ['member_badges', 'reading_goals', 'book_request_upvotes', 'book_requests', 'group_discussions', 'group_members', 'reading_groups', 'mood_logs', 'voice_search_logs', 'payments', 'fines', 'reservations', 'loans', 'audit_logs', 'demand_forecasts', 'slot_bookings', 'book_branches', 'seats', 'branches', 'members', 'roles', 'books', 'authors', 'languages', 'mood_genre_maps', 'moods', 'categories']:
            try:
                db.session.execute(db.text(f'DELETE FROM {tbl}'))
            except Exception:
                pass
        db.session.commit()
        
        print("Creating roles...")
        roles = {
            'Admin': Role(name='Admin', display_name='Full system access'),
            'Senior Librarian': Role(name='Senior Librarian', display_name='Manages catalog and staff'),
            'Junior Librarian': Role(name='Junior Librarian', display_name='Circulation desk operations'),
            'Auditor': Role(name='Auditor', display_name='Read-only access to logs and reports'),
            'Member': Role(name='Member', display_name='Standard library member')
        }
        for role in roles.values():
            db.session.add(role)
        db.session.commit()
        
        print("Creating demo users...")
        users = [
            Member(full_name='Admin User', email='admin@smartlib.in', role_id=roles['Admin'].id, member_code='SL-ADMIN-01'),
            Member(full_name='Librarian Jane', email='librarian@smartlib.in', role_id=roles['Senior Librarian'].id, member_code='SL-LIB-01'),
            Member(full_name='Demo Member', email='member@smartlib.in', role_id=roles['Member'].id, member_code='SL-MEM-01')
        ]
        for user in users:
            # Set default password 'admin123', 'lib123', 'mem123'
            prefix = user.email.split('@')[0][:3]
            user.set_password(f'{prefix}123')
            if prefix == 'adm': user.set_password('admin123')
            db.session.add(user)
        db.session.commit()
        
        print("Creating branches and seats...")
        main_branch = Branch(name='Anna Centenary Library', address='Kotturpuram, Chennai', phone='044-22201011')
        db.session.add(main_branch)
        db.session.commit()
        
        for i in range(1, 21):
            db.session.add(Seat(branch_id=main_branch.id, seat_number=f'A-{i:03d}', seat_type='standard', is_accessible=(i<=2)))
        db.session.commit()

        print("Creating catalog metadata...")
        cats = {
            'Fiction': Category(name='Fiction'),
            'History': Category(name='History'),
            'Science': Category(name='Science'),
            'Philosophy': Category(name='Philosophy'),
            'Tamil Literature': Category(name='Tamil Literature')
        }
        for cat in cats.values(): db.session.add(cat)
        
        langs = {
            'en': Language(code='en', name_english='English', name_native='English'),
            'ta': Language(code='ta', name_english='Tamil', name_native='தமிழ்'),
            'hi': Language(code='hi', name_english='Hindi', name_native='हिंदी')
        }
        for lang in langs.values(): db.session.add(lang)
        db.session.commit()

        print("Creating moods...")
        moods_data = [
            {'name': 'Adventurous', 'emoji': '🏔️', 'tagline': 'Ready for a thrilling journey'},
            {'name': 'Reflective', 'emoji': '🤔', 'tagline': 'Books that make you think'},
            {'name': 'Romantic', 'emoji': '❤️', 'tagline': 'Tales of love and passion'},
            {'name': 'Curious', 'emoji': '🔍', 'tagline': 'Learn something new today'},
            {'name': 'Relaxed', 'emoji': '☕', 'tagline': 'Light, easy reads for a quiet afternoon'},
            {'name': 'Mysterious', 'emoji': '🕵️‍♂️', 'tagline': 'Solve puzzles and uncover secrets'},
            {'name': 'Inspired', 'emoji': '✨', 'tagline': 'Biographies and ideas that shape the world'},
            {'name': 'Scholarly', 'emoji': '📚', 'tagline': 'Rigorous research and academic knowledge'},
            {'name': 'Poetic', 'emoji': '✍️', 'tagline': 'Poignant tales and beautiful words'},
        ]
        moods = {}
        for m in moods_data:
            mood = Mood(name=m['name'], emoji_code=m['emoji'], tagline=m['tagline'])
            db.session.add(mood)
            moods[m['name']] = mood
        db.session.commit()
        
        # Link moods to genres
        db.session.add(MoodGenreMap(mood_id=moods['Adventurous'].id, category_id=cats['Fiction'].id, weight=0.8))
        db.session.add(MoodGenreMap(mood_id=moods['Reflective'].id, category_id=cats['Philosophy'].id, weight=0.9))
        db.session.add(MoodGenreMap(mood_id=moods['Curious'].id, category_id=cats['Science'].id, weight=0.85))
        db.session.add(MoodGenreMap(mood_id=moods['Curious'].id, category_id=cats['History'].id, weight=0.7))
        db.session.add(MoodGenreMap(mood_id=moods['Mysterious'].id, category_id=cats['Fiction'].id, weight=0.85))
        db.session.add(MoodGenreMap(mood_id=moods['Inspired'].id, category_id=cats['Philosophy'].id, weight=0.8))
        db.session.add(MoodGenreMap(mood_id=moods['Inspired'].id, category_id=cats['History'].id, weight=0.8))
        db.session.add(MoodGenreMap(mood_id=moods['Scholarly'].id, category_id=cats['Science'].id, weight=0.9))
        db.session.add(MoodGenreMap(mood_id=moods['Scholarly'].id, category_id=cats['Philosophy'].id, weight=0.7))
        db.session.add(MoodGenreMap(mood_id=moods['Poetic'].id, category_id=cats['Tamil Literature'].id, weight=0.95))
        db.session.add(MoodGenreMap(mood_id=moods['Poetic'].id, category_id=cats['Fiction'].id, weight=0.7))
        db.session.commit()

        print("Creating authors and books...")
        author1 = Author(name='Kalki Krishnamurthy', bio='Tamil writer, journalist, poet, critic and Indian independence activist.')
        author2 = Author(name='Carl Sagan', bio='American astronomer, planetary scientist, cosmologist, astrophysicist, astrobiologist, author, and science communicator.')
        author3 = Author(name='J.R.R. Tolkien', bio='English writer, poet, philologist, and academic.')
        db.session.add_all([author1, author2, author3])
        db.session.commit()
        
        books = [
            Book(book_code='BK-00001', title='Ponniyin Selvan', isbn='9788184461584', author_id=author1.id, category_id=cats['Tamil Literature'].id, language_id=langs['ta'].id, copies_total=5, copies_available=5, borrow_count=120, cover_image_url='/static/img/ps_realistic_cover.png'),
            Book(book_code='BK-00002', title='Cosmos', isbn='9780345331359', author_id=author2.id, category_id=cats['Science'].id, language_id=langs['en'].id, copies_total=3, copies_available=3, borrow_count=45, cover_image_url='https://covers.openlibrary.org/b/isbn/9780345331359-L.jpg'),
            Book(book_code='BK-00003', title='The Lord of the Rings', isbn='9780544003415', author_id=author3.id, category_id=cats['Fiction'].id, language_id=langs['en'].id, copies_total=4, copies_available=4, borrow_count=85, cover_image_url='https://covers.openlibrary.org/b/isbn/9780544003415-L.jpg'),
            Book(book_code='BK-00004', title='A Brief History of Time', isbn='9780553380163', author_id=author2.id, category_id=cats['Science'].id, language_id=langs['en'].id, copies_total=2, copies_available=2, borrow_count=60, cover_image_url='https://covers.openlibrary.org/b/isbn/9780553380163-L.jpg'),
            Book(book_code='BK-00005', title='Sapiens', isbn='9780062316097', author_id=author2.id, category_id=cats['History'].id, language_id=langs['en'].id, copies_total=6, copies_available=6, borrow_count=150, cover_image_url='https://covers.openlibrary.org/b/isbn/9780062316097-L.jpg')
        ]
        for book in books:
            db.session.add(book)
        db.session.commit()

        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_database()
