import os
from app import create_app
from app.extensions import db
from app.models.branch import Branch

app = create_app()

NEW_BRANCHES = [
    {
        "name": "Downtown Central Library",
        "address": "100 Main St, Suite 1",
        "city": "Metropolis",
        "phone": "555-0101",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "operating_hours": "Mon-Fri 9AM-8PM, Sat 10AM-6PM",
        "is_main_branch": True
    },
    {
        "name": "Westside Community Branch",
        "address": "450 West Ave",
        "city": "Metropolis",
        "phone": "555-0102",
        "latitude": 40.7200,
        "longitude": -74.0100,
        "operating_hours": "Mon-Fri 10AM-6PM, Sat 10AM-4PM",
        "is_main_branch": False
    },
    {
        "name": "North Hills Public Library",
        "address": "88 North Blvd",
        "city": "Metropolis",
        "phone": "555-0103",
        "latitude": 40.7500,
        "longitude": -73.9800,
        "operating_hours": "Mon-Thu 9AM-7PM, Fri-Sat 10AM-5PM",
        "is_main_branch": False
    },
    {
        "name": "Southside Tech & Learning Center",
        "address": "300 South St",
        "city": "Metropolis",
        "phone": "555-0104",
        "latitude": 40.7000,
        "longitude": -74.0200,
        "operating_hours": "Mon-Sun 8AM-10PM",
        "is_main_branch": False
    },
    {
        "name": "East End Historical Branch",
        "address": "50 History Lane",
        "city": "Metropolis",
        "phone": "555-0105",
        "latitude": 40.7300,
        "longitude": -73.9700,
        "operating_hours": "Mon-Fri 10AM-5PM",
        "is_main_branch": False
    }
]

def seed_branches():
    with app.app_context():
        added = 0
        for b_data in NEW_BRANCHES:
            existing = Branch.query.filter_by(name=b_data["name"]).first()
            if not existing:
                branch = Branch(
                    name=b_data["name"],
                    address=b_data["address"],
                    city=b_data["city"],
                    phone=b_data["phone"],
                    latitude=b_data["latitude"],
                    longitude=b_data["longitude"],
                    operating_hours=b_data["operating_hours"],
                    is_main_branch=b_data["is_main_branch"],
                    is_active=True
                )
                db.session.add(branch)
                added += 1
        
        if added > 0:
            db.session.commit()
            print(f"Successfully added {added} new branches!")
        else:
            print("Branches already exist.")

if __name__ == '__main__':
    seed_branches()
