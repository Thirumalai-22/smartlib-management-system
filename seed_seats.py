import os
from app import create_app
from app.extensions import db
from app.models.branch import Branch, Seat

app = create_app()

def seed_seats():
    with app.app_context():
        # Get all branches
        branches = Branch.query.all()
        
        total_seats_added = 0
        
        for branch in branches:
            # Check if branch already has seats
            existing_seats = Seat.query.filter_by(branch_id=branch.id).count()
            if existing_seats > 0:
                print(f"Branch '{branch.name}' already has {existing_seats} seats. Skipping.")
                continue
                
            print(f"Configuring seats for branch '{branch.name}'...")
            
            # Create a standard layout:
            # 10 Individual Seats (A1-A10)
            # 5 Group Seats (B1-B5)
            # 5 Computer Seats (C1-C5)
            # 4 Silent Reading Seats (D1-D4)
            
            seat_configs = [
                ('A', 10, 'individual'),
                ('B', 5, 'group'),
                ('C', 5, 'computer'),
                ('D', 4, 'silent')
            ]
            
            branch_seats_added = 0
            for prefix, count, s_type in seat_configs:
                for i in range(1, count + 1):
                    seat_num = f"{prefix}{i}"
                    # Make every 5th seat accessible
                    is_accessible = (i % 5 == 0)
                    
                    seat = Seat(
                        branch_id=branch.id,
                        seat_number=seat_num,
                        seat_type=s_type,
                        is_accessible=is_accessible,
                        is_active=True
                    )
                    db.session.add(seat)
                    branch_seats_added += 1
                    total_seats_added += 1
            
            print(f"Added {branch_seats_added} seats to '{branch.name}'.")
            
        if total_seats_added > 0:
            db.session.commit()
            print(f"Successfully configured a total of {total_seats_added} new seats across the branches!")
        else:
            print("All branches already have seat configurations.")

if __name__ == '__main__':
    seed_seats()
