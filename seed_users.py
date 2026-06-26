import sys
import random
from datetime import date, timedelta
from werkzeug.security import generate_password_hash
from app import create_app
from app.extensions import db
from app.models.member import Member, Role

app = create_app()
app.app_context().push()

# Find the standard Member role
member_role = Role.query.filter_by(name='Member').first()
if not member_role:
    print("Error: 'Member' role not found in the database.")
    sys.exit(1)

# List of 25 diverse names
names = [
    "Aarav Patel", "Riya Sharma", "Vihaan Singh", "Aanya Gupta", "Advik Kumar",
    "Diya Reddy", "Arjun Nair", "Kavya Desai", "Sai Krishna", "Ananya Menon",
    "Reyansh Verma", "Ishita Joshi", "Aryan Chatterjee", "Myra Iyer", "Krishna Das",
    "Navya Banerjee", "Kabir Ahuja", "Meera Pillai", "Shaurya Mehra", "Saanvi Rao",
    "Atharv Bhatt", "Rishabh Malhotra", "Tara Sengupta", "Vivaan Kapoor", "Neha Agarwal"
]

default_password = generate_password_hash("password123")
count_added = 0

for i, name in enumerate(names):
    email = f"{name.split()[0].lower()}.{name.split()[1].lower()}@example.com"
    
    # Check if this email already exists to prevent duplicates if run multiple times
    existing = Member.query.filter_by(email=email).first()
    if not existing:
        # Generate member code
        current_year = date.today().year
        count = Member.query.count() + 1
        member_code = f"SL-{current_year}-{count:05d}"
        
        # Random DOB between 18 and 60 years ago
        days_old = random.randint(18 * 365, 60 * 365)
        dob = date.today() - timedelta(days=days_old)
        
        phone = f"+91 {random.randint(9000000000, 9999999999)}"
        
        member = Member(
            member_code=member_code,
            full_name=name,
            email=email,
            password_hash=default_password,
            phone=phone,
            address="123 Library Street, Tech City, India",
            status='active',
            role_id=member_role.id
        )
        db.session.add(member)
        count_added += 1

db.session.commit()
print(f"Successfully added {count_added} new users to the database.")
