import os

base = r'c:\Users\thiru\Documents\library mangement system project\LMS Project\smartlib\app\templates'
stubs = {
    'auth/register.html': ('Register','Register'),
    'dashboard/member.html': ('Dashboard','Dashboard'),
    'books/detail.html': ('Book Detail','Book Detail'),
    'books/add.html': ('Add Book','Add Book'),
    'books/edit.html': ('Edit Book','Edit Book'),
    'members/list.html': ('Members','Members'),
    'members/profile.html': ('Profile','Profile'),
    'members/add.html': ('Add Member','Add Member'),
    'members/edit.html': ('Edit Member','Edit Member'),
    'loans/active.html': ('Active Loans','Active Loans'),
    'loans/history.html': ('Loan History','Loan History'),
    'fines/list.html': ('Fines','Fines'),
    'fines/pay.html': ('Record Payment','Record Payment'),
    'reservations/list.html': ('Reservations','Reservations'),
    'mood/results.html': ('Mood Results','Mood Results'),
    'reading_group/list.html': ('Reading Groups','Reading Groups'),
    'reading_group/detail.html': ('Group Detail','Group Detail'),
    'reading_group/create.html': ('Create Group','Create Group'),
    'reading_goal/tracker.html': ('Reading Goal','Reading Goal'),
    'reading_goal/leaderboard.html': ('Leaderboard','Leaderboard'),
    'analytics/dashboard.html': ('Analytics','Analytics'),
    'procurement/requests.html': ('Book Requests','Book Requests'),
    'procurement/submit.html': ('Submit Request','Submit Request'),
    'branch/list.html': ('Branches','Branches'),
    'branch/seat_booking.html': ('Seat Booking','Seat Booking'),
    'audit/logs.html': ('Audit Logs','Audit Logs'),
}

for path, (title, page) in stubs.items():
    full = os.path.join(base, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    if not os.path.exists(full):
        with open(full, 'w', encoding='utf-8') as f:
            template = f"{{% extends 'base.html' %}}\n{{% block title %}}{title}{{% endblock %}}\n{{% block page_title %}}{page}{{% endblock %}}\n{{% block content %}}\n<div class='card'><div class='card-body'><h5>{page}</h5><p class='text-muted'>Content coming soon...</p></div></div>\n{{% endblock %}}"
            f.write(template)

print('Done creating', len(stubs), 'stub templates')
