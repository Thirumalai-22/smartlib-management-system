import os
import sys

# Add the workspace path to Python path
sys.path.insert(0, r"c:\Users\thiru\Documents\library mangement system project\LMS Project\smartlib")

from app import create_app
from app.extensions import db
from app.models.member import Member

app = create_app('development')
with app.app_context():
    admin = Member.query.filter_by(email='admin@smartlib.in').first()
    print("Admin password 'admin123' checks out:", admin.check_password('admin123'))
    
    librarian = Member.query.filter_by(email='librarian@smartlib.in').first()
    print("Librarian password 'lib123' checks out:", librarian.check_password('lib123'))
    
    demo_member = Member.query.filter_by(email='member@smartlib.in').first()
    print("Demo member password 'member123' checks out:", demo_member.check_password('member123'))
