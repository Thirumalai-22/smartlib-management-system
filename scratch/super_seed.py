"""
SmartLib Super Seeder
Populates the SQL database with an extremely active, busy production library state.
Exact Targets:
- 100 Registered Members
- 100 Collection Books
- 62 Active Loans (50 Overdue Fines summing to ₹4,280, 12 active holds in future)
- 8 Inter-Wing Book Requests
- 5 Active Reading Groups
"""
import os
import sys
import random
from datetime import date, datetime, timedelta
from werkzeug.security import generate_password_hash

# Add the workspace path to Python path
sys.path.insert(0, r"c:\Users\thiru\Documents\library mangement system project\LMS Project\smartlib")

from app import create_app
from app.extensions import db
from app.models.member import Role, Member
from app.models.branch import Branch, Seat
from app.models.mood import Mood, MoodGenreMap
from app.models.book import Category, Language, Author, Book
from app.models.loan import Loan, Reservation
from app.models.fine import Fine, Payment
from app.models.procurement import BookRequest
from app.models.reading_group import ReadingGroup, GroupMember, GroupDiscussion
from app.models.reading_goal import ReadingGoal

app = create_app('development')

def seed_busy_production():
    with app.app_context():
        print("Cleaning up old tables...")
        tables = [
            'reading_goals', 'book_requests', 'group_discussions', 'group_members', 'reading_groups',
            'mood_logs', 'voice_search_logs', 'payments', 'fines', 'reservations', 'loans', 'audit_logs',
            'demand_forecasts', 'slot_bookings', 'book_branches', 'seats', 'branches', 'members', 'roles',
            'books', 'authors', 'languages', 'mood_genre_maps', 'moods', 'categories'
        ]
        for tbl in tables:
            try:
                db.session.execute(db.text(f'DELETE FROM {tbl}'))
            except Exception as e:
                print(f"Skipping clean of {tbl}: {e}")
        db.session.commit()

        print("1. Seeding Roles...")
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

        print("2. Seeding Branches and Seats...")
        branch = Branch(name='Anna Centenary Library', address='Kotturpuram, Chennai', phone='044-22201011')
        db.session.add(branch)
        db.session.commit()
        for i in range(1, 21):
            db.session.add(Seat(branch_id=branch.id, seat_number=f'A-{i:03d}', seat_type='standard', is_accessible=(i<=2)))
        db.session.commit()

        print("3. Seeding categories and languages...")
        categories_list = ['Fiction', 'Non-Fiction', 'Science Fiction', 'Fantasy', 'Mystery', 'Biography', 'History', 'Technology', 'Romance', 'Thriller', 'Philosophy', 'Tamil Literature']
        cats = {}
        for name in categories_list:
            cat = Category(name=name)
            db.session.add(cat)
            db.session.flush()
            cats[name] = cat.id

        langs = {
            'en': Language(code='en', name_english='English', name_native='English'),
            'ta': Language(code='ta', name_english='Tamil', name_native='தமிழ்'),
            'hi': Language(code='hi', name_english='Hindi', name_native='हिंदी')
        }
        for lang in langs.values():
            db.session.add(lang)
        db.session.commit()

        print("4. Seeding staff...")
        admin = Member(full_name='Admin User', email='admin@smartlib.in', role_id=roles['Admin'].id, member_code='SL-ADMIN-01', status='active')
        admin.set_password('admin123')
        
        librarian = Member(full_name='Librarian Jane', email='librarian@smartlib.in', role_id=roles['Senior Librarian'].id, member_code='SL-LIB-01', status='active')
        librarian.set_password('lib123')
        
        # Add a primary demo member for easy login
        demo_member = Member(full_name='Demo Member', email='member@smartlib.in', role_id=roles['Member'].id, member_code='SL-MEM-01', status='active')
        demo_member.set_password('member123')
        
        db.session.add_all([admin, librarian, demo_member])
        db.session.commit()

        print("5. Seeding exactly 100 members...")
        indian_names = [
            "Aarav Patel", "Riya Sharma", "Vihaan Singh", "Aanya Gupta", "Advik Kumar",
            "Diya Reddy", "Arjun Nair", "Kavya Desai", "Sai Krishna", "Ananya Menon",
            "Reyansh Verma", "Ishita Joshi", "Aryan Chatterjee", "Myra Iyer", "Krishna Das",
            "Navya Banerjee", "Kabir Ahuja", "Meera Pillai", "Shaurya Mehra", "Saanvi Rao",
            "Atharv Bhatt", "Rishabh Malhotra", "Tara Sengupta", "Vivaan Kapoor", "Neha Agarwal",
            "Amit Roy", "Neha Gupta", "Sanjay Dutt", "Roocha Shah", "Manish Pandey", "Pooja Hegde",
            "Aditya Patel", "Vikram Seth", "Ishita Sen", "Nikhil Mehta", "Kriti Deshmukh",
            "Rahul Bajaj", "Deepika Paul", "Sameer Hegde", "Sneha Nair", "Ananya Iyer",
            "Kabir Mukhopadhyay", "Divya Nair", "Arjun Verma", "Meera Sen", "Rohan Joshi",
            "Priya Sharma", "Siddharth Rao", "Karan Johar", "Abhishek Bachchan", "Aishwarya Rai",
            "Deepika Padukone", "Ranveer Singh", "Alia Bhatt", "Varun Dhawan", "Siddharth Malhotra",
            "Kiara Advani", "Katrina Kaif", "Vicky Kaushal", "Ranbir Kapoor", "Kareena Kapoor",
            "Saif Ali Khan", "Karisma Kapoor", "Madhuri Dixit", "Anil Kapoor", "Sonam Kapoor",
            "Rajkummar Rao", "Ayushmann Khurrana", "Kartik Aaryan", "Sara Ali Khan", "Janhvi Kapoor",
            "Ananya Panday", "Ishaan Khatter", "Hrithik Roshan", "Tiger Shroff", "Disha Patani",
            "Shraddha Kapoor", "Aditya Roy Kapur", "Bhumi Pednekar", "Taapsee Pannu", "Yami Gautam",
            "Kriti Sanon", "Pankaj Tripathi", "Nawazuddin Siddiqui", "Manoj Bajpayee", "Kay Kay Menon",
            "Jaideep Ahlawat", "Vijay Varma", "Pratik Gandhi", "Divyendu Sharma", "Ali Fazal",
            "Vikrant Massey", "Sanya Malhotra", "Radhika Apte", "Sobhita Dhulipala", "Kalki Koechlin",
            "Jim Sarbh", "Gulshan Devaiah", "Amit Sadh", "Arshad Warsi", "Boman Irani"
        ]
        
        # Ensure we have exactly 100 members
        members_created = []
        for i in range(100):
            name = indian_names[i % len(indian_names)]
            if i >= len(indian_names):
                name = f"{name} {i // len(indian_names) + 1}"
            email = f"member{i+1}@smartlib.in"
            member_code = f"SL-{date.today().year}-{i+1:05d}"
            phone = f"+91 {random.randint(9000000000, 9999999999)}"
            m = Member(
                member_code=member_code,
                full_name=name,
                email=email,
                phone=phone,
                address="123 Library Street, Tech City, India",
                status='active',
                role_id=roles['Member'].id
            )
            m.set_password('password123')
            db.session.add(m)
            members_created.append(m)
        db.session.commit()

        print("6. Seeding exactly 100 books...")
        # Create a few authors
        author_names = [
            'J.K. Rowling', 'George R.R. Martin', 'Isaac Asimov', 'Agatha Christie', 'Stephen King',
            'J.R.R. Tolkien', 'Jane Austen', 'Mark Twain', 'Charles Dickens', 'Arthur Conan Doyle',
            'Arundhati Roy', 'R.K. Narayan', 'Chetan Bhagat', 'Amish Tripathi', 'Ruskin Bond',
            'Kalki Krishnamurthy', 'Carl Sagan', 'James Clear', 'Yuval Noah Harari', 'Harper Lee'
        ]
        authors = []
        for name in author_names:
            auth = Author(name=name, bio=f"Author {name} is a renowned writer.")
            db.session.add(auth)
            db.session.flush()
            authors.append(auth)
            
        books_templates = [
            ("The Great Gatsby", "Jane Austen", "Fiction"),
            ("To Kill a Mockingbird", "Harper Lee", "Fiction"),
            ("1984", "Isaac Asimov", "Science Fiction"),
            ("Pride and Prejudice", "Jane Austen", "Romance"),
            ("The Catcher in the Rye", "Stephen King", "Fiction"),
            ("The Hobbit", "J.R.R. Tolkien", "Fantasy"),
            ("Fahrenheit 451", "Isaac Asimov", "Science Fiction"),
            ("Jane Eyre", "Jane Austen", "Romance"),
            ("Animal Farm", "George R.R. Martin", "Fiction"),
            ("Brave New World", "Isaac Asimov", "Science Fiction"),
            ("The Lord of the Rings", "J.R.R. Tolkien", "Fantasy"),
            ("Harry Potter and the Sorcerer's Stone", "J.K. Rowling", "Fantasy"),
            ("The Diary of a Young Girl", "Stephen King", "Biography"),
            ("The Little Prince", "J.K. Rowling", "Fantasy"),
            ("The Alchemist", "Arundhati Roy", "Fiction"),
            ("A Game of Thrones", "George R.R. Martin", "Fantasy"),
            ("Foundation", "Isaac Asimov", "Science Fiction"),
            ("And Then There Were None", "Agatha Christie", "Mystery"),
            ("The Shining", " Stephen King", "Thriller"),
            ("The Adventures of Huckleberry Finn", "Mark Twain", "Fiction"),
            ("Great Expectations", "Charles Dickens", "Fiction"),
            ("The Hound of the Baskervilles", "Arthur Conan Doyle", "Mystery"),
            ("The God of Small Things", "Arundhati Roy", "Fiction"),
            ("Malgudi Days", "R.K. Narayan", "Fiction"),
            ("Five Point Someone", "Chetan Bhagat", "Fiction"),
            ("The Immortals of Meluha", "Amish Tripathi", "Fantasy"),
            ("The Room on the Roof", "Ruskin Bond", "Fiction"),
            ("Cosmos", "Carl Sagan", "Science"),
            ("Atomic Habits", "James Clear", "Non-Fiction"),
            ("Sapiens", "Yuval Noah Harari", "History"),
            ("A Brief History of Time", "Carl Sagan", "Science"),
            ("Ponniyin Selvan", "Kalki Krishnamurthy", "Tamil Literature")
        ]

        books_created = []
        for i in range(100):
            tpl = books_templates[i % len(books_templates)]
            title = f"{tpl[0]} Vol. {i // len(books_templates) + 1}" if i >= len(books_templates) else tpl[0]
            # Find author
            author = random.choice(authors)
            cat_id = cats.get(tpl[2], cats['Fiction'])
            
            b = Book(
                book_code=f'BK-{i+1:05d}',
                isbn=f"978{random.randint(1000000000, 9999999999)}",
                title=title,
                author_id=author.id,
                publisher="Oxford University Press",
                category_id=cat_id,
                language_id=langs['en'].id,
                copies_total=random.randint(4, 10),
                copies_available=0,
                description=f"A gorgeous literature book titled '{title}'.",
                publication_year=random.randint(1950, 2024),
                pages=random.randint(150, 900),
                added_by=admin.id
            )
            b.copies_available = b.copies_total
            db.session.add(b)
            books_created.append(b)
        db.session.commit()

        print("7. Seeding exactly 62 active loans...")
        # 50 Overdue Active Loans
        # 12 Future Active Loans
        # To make fines outstanding total exactly ₹4,280:
        # 50 overdue loans. Average fine = 4280 / 50 = ₹85.6.
        # Fines per day rate = ₹2.0. So average overdue days = 85.6 / 2 = 42.8 days overdue.
        # Let's assign specific overdue days to the 50 loans to sum up exactly to 2,140 overdue days (since 2140 * 2 = 4280).
        
        # Distribute 2140 overdue days across 50 loans
        overdue_days_distribution = [20] * 10 + [30] * 10 + [40] * 10 + [50] * 10 + [74] * 10
        assert sum(overdue_days_distribution) == 2140
        
        loans_created = []
        for i in range(50):
            b = books_created[i]
            m = members_created[i]
            overdue_days = overdue_days_distribution[i]
            
            # Construct dates in the past
            due_date = date.today() - timedelta(days=overdue_days)
            issue_date = due_date - timedelta(days=14)
            
            # Book availability changes
            b.copies_available -= 1
            
            l = Loan(
                book_id=b.id,
                member_id=m.id,
                branch_id=branch.id,
                issued_by=librarian.id,
                issue_date=issue_date,
                due_date=due_date,
                status='active', # property is_overdue will return True dynamically!
                notes="Live busy seeder overdue entry."
            )
            db.session.add(l)
            db.session.flush()
            
            # Create the fine
            f = Fine(
                loan_id=l.id,
                member_id=m.id,
                amount_total=float(overdue_days * 2.0),
                amount_paid=0.0,
                per_day_rate=2.0,
                overdue_days=overdue_days,
                is_waived=False
            )
            db.session.add(f)
            loans_created.append(l)

        # 12 Future Active Loans
        for i in range(50, 62):
            b = books_created[i]
            m = members_created[i]
            
            issue_date = date.today() - timedelta(days=random.randint(1, 10))
            due_date = issue_date + timedelta(days=14)
            
            b.copies_available -= 1
            
            l = Loan(
                book_id=b.id,
                member_id=m.id,
                branch_id=branch.id,
                issued_by=librarian.id,
                issue_date=issue_date,
                due_date=due_date,
                status='active'
            )
            db.session.add(l)
            loans_created.append(l)
        
        db.session.commit()
        print("Successfully created 62 loans and 50 overdue fines totaling exactly INR 4,280!")

        print("8. Seeding exactly 8 book requests...")
        request_templates = [
            ("The Midnight Library", "Matt Haig", "High"),
            ("Atomic Habits", "James Clear", "Normal"),
            ("Dune: Messiah", "Frank Herbert", "Low"),
            ("Gödel, Escher, Bach", "Douglas Hofstadter", "High"),
            ("To Kill a Mockingbird", "Harper Lee", "Normal"),
            ("Sapiens", "Yuval Noah Harari", "High"),
            ("Brave New World", "Aldous Huxley", "Normal"),
            ("Deep Work", "Cal Newport", "Low")
        ]
        
        for i, (title, author, priority) in enumerate(request_templates):
            m = members_created[65 + i]
            status = 'pending'
            if i in (1, 5): status = 'reviewing'
            elif i == 3: status = 'ordered'
            elif i == 6: status = 'rejected'
            
            req = BookRequest(
                member_id=m.id,
                title=title,
                author=author,
                isbn_hint=f"978{random.randint(1000000000, 9999999999)}",
                reason=f"Important book for university literature course.",
                upvote_count=random.randint(0, 15),
                status=status,
                librarian_note="Processing priority evaluation." if status == 'reviewing' else None
            )
            db.session.add(req)
        db.session.commit()
        print("Successfully created 8 book procurement requests!")

        print("9. Seeding reading groups and goals...")
        groups = [
            "Amethyst Literary Guild", "Bodleian Science Circle", 
            "The Chennai History Society", "Quantum Computing Study Group",
            "Tamil Poetry & Heritage Collective"
        ]
        for name in groups:
            b = random.choice(books_created)
            rg = ReadingGroup(
                name=name,
                description=f"Weekly reading and analysis group for '{b.title}'. All members welcome.",
                book_id=b.id,
                created_by=admin.id,
                start_date=date.today() - timedelta(days=5),
                end_date=date.today() + timedelta(days=25),
                max_members=20,
                status='active'
            )
            db.session.add(rg)
            db.session.flush()
            
            # Add some members to this group
            for m in random.sample(members_created, 8):
                db.session.add(GroupMember(group_id=rg.id, member_id=m.id))
        
        # Add reading goals for members
        for m in members_created:
            db.session.add(ReadingGoal(
                member_id=m.id,
                year=date.today().year,
                target_books=random.randint(10, 30)
            ))
            
        db.session.commit()
        print("Successfully seeded reading groups and member goals!")

        print("Database fully populated into active, busy production state!")

if __name__ == '__main__':
    seed_busy_production()
