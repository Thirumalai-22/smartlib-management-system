import sys
from datetime import date
import random
from app import create_app
from app.extensions import db
from app.models.book import Book, Author, Category, Language
from app.models.member import Member, Role

app = create_app()
app.app_context().push()

# Find an admin to be the "added_by" user
admin_role = Role.query.filter_by(name='Admin').first()
admin_user = Member.query.filter_by(role_id=admin_role.id).first() if admin_role else None
admin_id = admin_user.id if admin_user else None

# Basic Categories
cat_names = ['Fiction', 'Non-Fiction', 'Science Fiction', 'Fantasy', 'Mystery', 'Biography', 'History', 'Technology', 'Romance', 'Thriller']
cats = {}
for name in cat_names:
    cat = Category.query.filter_by(name=name).first()
    if not cat:
        cat = Category(name=name)
        db.session.add(cat)
        db.session.flush()
    cats[name] = cat.id

# Basic Languages
lang_data = [
    ('en', 'English', 'English'),
    ('hi', 'Hindi', 'हिन्दी'),
    ('ta', 'Tamil', 'தமிழ்'),
    ('te', 'Telugu', 'తెలుగు')
]
langs = {}
for code, eng, native in lang_data:
    lang = Language.query.filter_by(code=code).first()
    if not lang:
        lang = Language(code=code, name_english=eng, name_native=native)
        db.session.add(lang)
        db.session.flush()
    langs[code] = lang.id

# Author list
author_names = [
    'J.K. Rowling', 'George R.R. Martin', 'Isaac Asimov', 'Agatha Christie', 'Stephen King',
    'J.R.R. Tolkien', 'Jane Austen', 'Mark Twain', 'Charles Dickens', 'Arthur Conan Doyle',
    'Arundhati Roy', 'R.K. Narayan', 'Chetan Bhagat', 'Amish Tripathi', 'Ruskin Bond',
    'Neil Gaiman', 'Terry Pratchett', 'Douglas Adams', 'Margaret Atwood', 'Haruki Murakami'
]
authors = {}
for name in author_names:
    author = Author.query.filter_by(name=name).first()
    if not author:
        author = Author(name=name)
        db.session.add(author)
        db.session.flush()
    authors[name] = author.id

db.session.commit()

# Books to insert (50 books)
books_data = [
    ("The Great Gatsby", "F. Scott Fitzgerald", "Fiction", "en", 1925),
    ("To Kill a Mockingbird", "Harper Lee", "Fiction", "en", 1960),
    ("1984", "George Orwell", "Science Fiction", "en", 1949),
    ("Pride and Prejudice", "Jane Austen", "Romance", "en", 1813),
    ("The Catcher in the Rye", "J.D. Salinger", "Fiction", "en", 1951),
    ("The Hobbit", "J.R.R. Tolkien", "Fantasy", "en", 1937),
    ("Fahrenheit 451", "Ray Bradbury", "Science Fiction", "en", 1953),
    ("Jane Eyre", "Charlotte Brontë", "Romance", "en", 1847),
    ("Animal Farm", "George Orwell", "Fiction", "en", 1945),
    ("Brave New World", "Aldous Huxley", "Science Fiction", "en", 1932),
    ("The Lord of the Rings", "J.R.R. Tolkien", "Fantasy", "en", 1954),
    ("Harry Potter and the Sorcerer's Stone", "J.K. Rowling", "Fantasy", "en", 1997),
    ("The Diary of a Young Girl", "Anne Frank", "Biography", "en", 1947),
    ("The Little Prince", "Antoine de Saint-Exupéry", "Fantasy", "en", 1943),
    ("The Alchemist", "Paulo Coelho", "Fiction", "en", 1988),
    ("A Game of Thrones", "George R.R. Martin", "Fantasy", "en", 1996),
    ("Foundation", "Isaac Asimov", "Science Fiction", "en", 1951),
    ("And Then There Were None", "Agatha Christie", "Mystery", "en", 1939),
    ("The Shining", "Stephen King", "Thriller", "en", 1977),
    ("The Adventures of Huckleberry Finn", "Mark Twain", "Fiction", "en", 1884),
    ("Great Expectations", "Charles Dickens", "Fiction", "en", 1861),
    ("The Hound of the Baskervilles", "Arthur Conan Doyle", "Mystery", "en", 1902),
    ("The God of Small Things", "Arundhati Roy", "Fiction", "en", 1997),
    ("Malgudi Days", "R.K. Narayan", "Fiction", "en", 1943),
    ("Five Point Someone", "Chetan Bhagat", "Fiction", "en", 2004),
    ("The Immortals of Meluha", "Amish Tripathi", "Fantasy", "en", 2010),
    ("The Room on the Roof", "Ruskin Bond", "Fiction", "en", 1956),
    ("American Gods", "Neil Gaiman", "Fantasy", "en", 2001),
    ("Good Omens", "Terry Pratchett", "Fantasy", "en", 1990),
    ("The Hitchhiker's Guide to the Galaxy", "Douglas Adams", "Science Fiction", "en", 1979),
    ("The Handmaid's Tale", "Margaret Atwood", "Science Fiction", "en", 1985),
    ("Norwegian Wood", "Haruki Murakami", "Romance", "en", 1987),
    ("Dune", "Frank Herbert", "Science Fiction", "en", 1965),
    ("Neuromancer", "William Gibson", "Science Fiction", "en", 1984),
    ("Snow Crash", "Neal Stephenson", "Science Fiction", "en", 1992),
    ("The Martian", "Andy Weir", "Science Fiction", "en", 2011),
    ("The Name of the Wind", "Patrick Rothfuss", "Fantasy", "en", 2007),
    ("Mistborn: The Final Empire", "Brandon Sanderson", "Fantasy", "en", 2006),
    ("The Way of Kings", "Brandon Sanderson", "Fantasy", "en", 2010),
    ("Gone Girl", "Gillian Flynn", "Thriller", "en", 2012),
    ("The Girl with the Dragon Tattoo", "Stieg Larsson", "Thriller", "en", 2005),
    ("The Da Vinci Code", "Dan Brown", "Thriller", "en", 2003),
    ("Sapiens: A Brief History of Humankind", "Yuval Noah Harari", "Non-Fiction", "en", 2011),
    ("Educated", "Tara Westover", "Biography", "en", 2018),
    ("Becoming", "Michelle Obama", "Biography", "en", 2018),
    ("Thinking, Fast and Slow", "Daniel Kahneman", "Non-Fiction", "en", 2011),
    ("The Power of Habit", "Charles Duhigg", "Non-Fiction", "en", 2012),
    ("Atomic Habits", "James Clear", "Non-Fiction", "en", 2018),
    ("Quiet: The Power of Introverts", "Susan Cain", "Non-Fiction", "en", 2012),
    ("Outliers: The Story of Success", "Malcolm Gladwell", "Non-Fiction", "en", 2008)
]

count_added = 0
for title, author_name, cat_name, lang_code, year in books_data:
    # Ensure author exists (if not in pre-seeded list)
    author_id = authors.get(author_name)
    if not author_id:
        author = Author.query.filter_by(name=author_name).first()
        if not author:
            author = Author(name=author_name)
            db.session.add(author)
            db.session.flush()
        author_id = author.id
        authors[author_name] = author_id

    # Check if book already exists
    existing_book = Book.query.filter_by(title=title).first()
    if not existing_book:
        count = Book.query.count() + 1
        book_code = f'BK-{count:05d}'
        
        # Add basic cover image placeholder based on category
        cover_image_url = None
        
        book = Book(
            book_code=book_code,
            isbn=f"978{random.randint(1000000000, 9999999999)}",
            title=title,
            author_id=author_id,
            publisher="Generic Publisher",
            category_id=cats.get(cat_name),
            language_id=langs.get(lang_code),
            region_tag="Global",
            edition="1st",
            copies_total=random.randint(1, 10),
            copies_available=0, # Will set this later
            description=f"A great book titled '{title}' by {author_name}.",
            cover_image_url=cover_image_url,
            publication_year=year,
            pages=random.randint(150, 800),
            added_by=admin_id
        )
        book.copies_available = book.copies_total
        db.session.add(book)
        count_added += 1

db.session.commit()
print(f"Successfully inserted {count_added} books.")
