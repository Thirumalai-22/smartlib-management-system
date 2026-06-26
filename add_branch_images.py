import os
from app import create_app
from app.extensions import db
from app.models.branch import Branch

app = create_app()

IMAGE_MAP = {
    "Anna Centenary Library": "https://images.unsplash.com/photo-1507842217343-583bb7270b66?auto=format&fit=crop&q=80&w=1200",
    "Downtown Central Library": "https://images.unsplash.com/photo-1568667256549-094345857637?auto=format&fit=crop&q=80&w=1200",
    "Westside Community Branch": "https://images.unsplash.com/photo-1541963463532-d68292c34b19?auto=format&fit=crop&q=80&w=1200",
    "North Hills Public Library": "https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?auto=format&fit=crop&q=80&w=1200",
    "Southside Tech & Learning Center": "https://images.unsplash.com/photo-1521587760476-6c12a4b040da?auto=format&fit=crop&q=80&w=1200",
    "East End Historical Branch": "https://images.unsplash.com/photo-1481627834876-b7833e8f5570?auto=format&fit=crop&q=80&w=1200"
}

def seed_images():
    with app.app_context():
        updated = 0
        for name, url in IMAGE_MAP.items():
            branch = Branch.query.filter_by(name=name).first()
            if not branch:
                print(f"Branch '{name}' not found. Skipping.")
                continue
                
            branch.image_url = url
            updated += 1
            print(f"Assigned image URL to {name}")
            
        if updated > 0:
            db.session.commit()
            print(f"Successfully added image covers to {updated} branches!")
        else:
            print("No branches updated.")

if __name__ == '__main__':
    seed_images()
