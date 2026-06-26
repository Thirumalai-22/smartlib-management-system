import os

TEMPLATE_DIR = r"C:\Users\thiru\Documents\library mangement system project\LMS Project\smartlib\app\templates"

templates = {
    "branch/list.html": """{% extends 'base.html' %}
{% block title %}Library Branches{% endblock %}
{% block page_title %}Our Branches{% endblock %}

{% block content %}
<div class="row g-4">
  {% for branch in branches %}
  <div class="col-md-6 col-lg-4">
    <div class="card h-100">
      {% if branch.image_url %}
      <img src="{{ branch.image_url }}" class="card-img-top" style="height: 200px; object-fit: cover;">
      {% else %}
      <div class="bg-light text-center py-5">
        <i class="fa-solid fa-building fa-3x text-muted opacity-50"></i>
      </div>
      {% endif %}
      <div class="card-body">
        <h5 class="fw-bold text-primary mb-1">{{ branch.name }}</h5>
        <p class="text-muted small mb-3"><i class="fa-solid fa-location-dot me-1"></i>{{ branch.address }}</p>
        
        <div class="d-flex justify-content-between align-items-center mb-2">
          <span class="small fw-semibold text-dark">Capacity</span>
          <span class="badge bg-secondary-subtle text-secondary">{{ branch.capacity }}</span>
        </div>
        <div class="d-flex justify-content-between align-items-center mb-4">
          <span class="small fw-semibold text-dark">Contact</span>
          <span class="small text-muted">{{ branch.contact_phone or 'N/A' }}</span>
        </div>
        
        <div class="d-grid">
          <a href="{{ url_for('branch.seat_booking', branch_id=branch.id) }}" class="btn btn-outline-primary">Book a Seat</a>
        </div>
      </div>
    </div>
  </div>
  {% else %}
  <div class="col-12 text-center py-5">
    <i class="fa-solid fa-building fa-3x text-muted opacity-50 mb-3"></i>
    <h5 class="text-muted">No branches available.</h5>
  </div>
  {% endfor %}
</div>
{% endblock %}""",

    "branch/seat_booking.html": """{% extends 'base.html' %}
{% block title %}Seat Booking{% endblock %}
{% block page_title %}Reserve a Reading Seat{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-md-4">
    <div class="card mb-4">
      <div class="card-header bg-white pt-4 px-4 border-0">
        <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-calendar-check me-2"></i>Select Details</h5>
      </div>
      <div class="card-body p-4">
        <form method="GET" action="{{ url_for('branch.seat_booking') }}" id="bookingForm">
          <div class="mb-3">
            <label class="form-label fw-semibold">Branch</label>
            <select name="branch_id" class="form-select" onchange="document.getElementById('bookingForm').submit()">
              <option value="">Select a branch...</option>
              {% for b in branches %}
              <option value="{{ b.id }}" {% if selected_branch and b.id == selected_branch.id %}selected{% endif %}>{{ b.name }}</option>
              {% endfor %}
            </select>
          </div>
          <div class="mb-3">
            <label class="form-label fw-semibold">Date</label>
            <input type="date" name="date" class="form-control" value="{{ booking_date }}" onchange="document.getElementById('bookingForm').submit()" min="{{ now().date().isoformat() if now else '' }}">
          </div>
        </form>
      </div>
    </div>
    
    {% if selected_branch %}
    <div class="card">
      <div class="card-body p-4">
        <h6 class="fw-bold text-dark mb-3">Legend</h6>
        <div class="d-flex align-items-center gap-2 mb-2">
          <div style="width: 20px; height: 20px; background: #2E7D5E; border-radius: 4px;"></div>
          <small class="text-muted">Available</small>
        </div>
        <div class="d-flex align-items-center gap-2">
          <div style="width: 20px; height: 20px; background: #E8E4DC; border-radius: 4px;"></div>
          <small class="text-muted">Booked / Unavailable</small>
        </div>
      </div>
    </div>
    {% endif %}
  </div>
  
  <div class="col-md-8">
    <div class="card h-100">
      <div class="card-header bg-white pt-4 px-4 border-0">
        <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-chair me-2"></i>Seat Layout</h5>
      </div>
      <div class="card-body p-4 bg-light rounded m-3">
        {% if selected_branch %}
          <div class="d-flex flex-wrap gap-3 justify-content-center">
            {% for seat_dict in seats_data %}
            {% set seat = seat_dict.seat %}
            {% set booked = seat_dict.is_booked %}
            
            {% if booked %}
            <div class="p-3 text-center rounded" style="background: var(--border); width: 80px; opacity: 0.7; cursor: not-allowed;" title="Seat {{ seat.seat_number }} (Booked)">
              <i class="fa-solid fa-chair fs-4 mb-2" style="color: #999;"></i>
              <div class="fw-bold" style="font-size: 12px; color: #666;">{{ seat.seat_number }}</div>
            </div>
            {% else %}
            <form method="POST" action="{{ url_for('branch.book_seat') }}" class="d-inline">
              <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
              <input type="hidden" name="branch_id" value="{{ selected_branch.id }}">
              <input type="hidden" name="seat_id" value="{{ seat.id }}">
              <input type="hidden" name="booking_date" value="{{ booking_date }}">
              
              <button type="submit" class="p-3 text-center rounded border-0" style="background: #2E7D5E; color: white; width: 80px; transition: transform 0.2s; box-shadow: 0 4px 6px rgba(46, 125, 94, 0.2);" title="Book Seat {{ seat.seat_number }}" onmouseover="this.style.transform='translateY(-2px)'" onmouseout="this.style.transform='translateY(0)'" onclick="return confirm('Confirm booking for Seat {{ seat.seat_number }}?');">
                <i class="fa-solid fa-chair fs-4 mb-2"></i>
                <div class="fw-bold" style="font-size: 12px;">{{ seat.seat_number }}</div>
              </button>
            </form>
            {% endif %}
            
            {% else %}
            <div class="text-center py-5 text-muted w-100">
              <p>No seats configured for this branch.</p>
            </div>
            {% endfor %}
          </div>
        {% else %}
          <div class="text-center py-5 text-muted">
            <i class="fa-solid fa-hand-pointer fa-3x opacity-50 mb-3"></i>
            <h6>Please select a branch and date to view available seats.</h6>
          </div>
        {% endif %}
      </div>
    </div>
  </div>
</div>
{% endblock %}""",

    "procurement/requests.html": """{% extends 'base.html' %}
{% block title %}Book Requests{% endblock %}
{% block page_title %}Book Requests{% endblock %}

{% block content %}
<div class="card mb-4">
  <div class="card-body p-4 d-flex justify-content-between align-items-center flex-wrap gap-3">
    <div>
      <h5 class="fw-bold text-primary mb-1">Suggest a Book</h5>
      <p class="text-muted small m-0">Can't find a book in our catalog? Request the library to procure it!</p>
    </div>
    <a href="{{ url_for('procurement.submit_request') }}" class="btn btn-primary"><i class="fa-solid fa-plus me-1"></i> Submit Request</a>
  </div>
</div>

<div class="card">
  <div class="card-header bg-white pt-3 px-4 border-bottom d-flex justify-content-between align-items-center">
    <h6 class="text-dark fw-bold m-0">Community Requests</h6>
    <div class="btn-group btn-group-sm">
      <a href="{{ url_for('procurement.list_requests', sort='recent', status=status_filter) }}" class="btn btn-outline-secondary {% if sort == 'recent' %}active{% endif %}">Recent</a>
      <a href="{{ url_for('procurement.list_requests', sort='upvotes', status=status_filter) }}" class="btn btn-outline-secondary {% if sort == 'upvotes' %}active{% endif %}">Top Voted</a>
    </div>
  </div>
  
  <div class="list-group list-group-flush">
    {% for req in requests.items %}
    <div class="list-group-item p-4">
      <div class="row align-items-center">
        <!-- Upvote Column -->
        <div class="col-auto text-center" style="width: 60px;">
          <form method="POST" action="{{ url_for('procurement.upvote_request', request_id=req.id) }}">
            <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
            <button type="button" class="btn btn-link text-decoration-none p-0 {% if req.id in user_upvotes %}text-primary{% else %}text-muted{% endif %}" onclick="this.form.submit()">
              <i class="fa-solid fa-caret-up fa-2x lh-1"></i>
            </button>
          </form>
          <div class="fw-bold text-dark fs-5 lh-1">{{ req.upvote_count }}</div>
        </div>
        
        <!-- Details Column -->
        <div class="col">
          <div class="d-flex align-items-center gap-2 mb-1">
            <h5 class="fw-bold text-dark m-0">{{ req.title }}</h5>
            {% if req.status == 'pending' %}
              <span class="badge bg-warning-subtle text-warning">Pending</span>
            {% elif req.status == 'approved' %}
              <span class="badge bg-success-subtle text-success">Approved</span>
            {% elif req.status == 'procured' %}
              <span class="badge bg-info-subtle text-info">Procured</span>
            {% else %}
              <span class="badge bg-danger-subtle text-danger">{{ req.status|title }}</span>
            {% endif %}
          </div>
          <p class="text-muted small mb-2">by {{ req.author or 'Unknown' }} | Requested by {{ req.member.full_name }} on {{ req.created_at.strftime('%d %b %Y') }}</p>
          <p class="text-dark small m-0">{{ req.reason or 'No reason provided.' }}</p>
          
          {% if req.librarian_note %}
          <div class="mt-3 p-2 bg-light rounded border-start border-3 border-primary small text-muted">
            <strong class="text-primary">Librarian Note:</strong> {{ req.librarian_note }}
          </div>
          {% endif %}
        </div>
        
        <!-- Admin Actions Column -->
        {% if current_user.is_admin or current_user.is_librarian %}
        <div class="col-12 col-md-auto mt-3 mt-md-0 border-start ps-4">
          <form method="POST" action="{{ url_for('procurement.review_request', request_id=req.id) }}" class="d-flex flex-column gap-2">
            <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
            <select name="status" class="form-select form-select-sm" style="width: 140px;">
              <option value="pending" {% if req.status == 'pending' %}selected{% endif %}>Pending</option>
              <option value="approved" {% if req.status == 'approved' %}selected{% endif %}>Approve</option>
              <option value="rejected" {% if req.status == 'rejected' %}selected{% endif %}>Reject</option>
              <option value="procured" {% if req.status == 'procured' %}selected{% endif %}>Mark Procured</option>
            </select>
            <input type="text" name="librarian_note" class="form-control form-control-sm" placeholder="Add note..." value="{{ req.librarian_note or '' }}">
            <button type="submit" class="btn btn-sm btn-outline-primary">Update</button>
          </form>
        </div>
        {% endif %}
      </div>
    </div>
    {% else %}
    <div class="text-center py-5">
      <i class="fa-solid fa-inbox fa-3x text-muted opacity-50 mb-3"></i>
      <h6 class="text-muted">No book requests yet.</h6>
    </div>
    {% endfor %}
  </div>
  
  {% if requests.pages > 1 %}
  <div class="card-footer bg-white d-flex justify-content-center">
    <ul class="pagination pagination-sm m-0">
      <li class="page-item {% if not requests.has_prev %}disabled{% endif %}">
        <a class="page-link" href="{{ url_for('procurement.list_requests', page=requests.prev_num) if requests.has_prev else '#' }}">Previous</a>
      </li>
      {% for p in requests.iter_pages() %}
        {% if p %}
          <li class="page-item {% if p == requests.page %}active{% endif %}">
            <a class="page-link" href="{{ url_for('procurement.list_requests', page=p) }}">{{ p }}</a>
          </li>
        {% else %}
          <li class="page-item disabled"><span class="page-link">...</span></li>
        {% endif %}
      {% endfor %}
      <li class="page-item {% if not requests.has_next %}disabled{% endif %}">
        <a class="page-link" href="{{ url_for('procurement.list_requests', page=requests.next_num) if requests.has_next else '#' }}">Next</a>
      </li>
    </ul>
  </div>
  {% endif %}
</div>
{% endblock %}""",

    "procurement/submit.html": """{% extends 'base.html' %}
{% block title %}Suggest a Book{% endblock %}
{% block page_title %}Suggest a Book{% endblock %}

{% block content %}
<div class="card max-w-600 mx-auto">
  <div class="card-header bg-white pt-4 px-4 border-0">
    <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-book-medical me-2"></i>New Book Request</h5>
  </div>
  <div class="card-body p-4">
    <form method="POST" action="{{ url_for('procurement.submit_request') }}">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      
      <div class="mb-3">
        <label class="form-label">Book Title <span class="text-danger">*</span></label>
        <input type="text" name="title" class="form-control" required placeholder="Full title of the book">
      </div>
      
      <div class="row g-3 mb-3">
        <div class="col-md-6">
          <label class="form-label">Author</label>
          <input type="text" name="author" class="form-control" placeholder="Name of author">
        </div>
        <div class="col-md-6">
          <label class="form-label">ISBN / Link</label>
          <input type="text" name="isbn_hint" class="form-control" placeholder="ISBN or Amazon link">
        </div>
      </div>
      
      <div class="mb-4">
        <label class="form-label">Why should we add this book?</label>
        <textarea name="reason" class="form-control" rows="3" placeholder="Help us understand why this would be a great addition to the library..."></textarea>
      </div>
      
      <div class="d-grid gap-2">
        <button type="submit" class="btn btn-primary">Submit Request</button>
        <a href="{{ url_for('procurement.list_requests') }}" class="btn btn-light">Cancel</a>
      </div>
    </form>
  </div>
</div>
{% endblock %}"""
}

for rel_path, content in templates.items():
    full_path = os.path.join(TEMPLATE_DIR, os.path.normpath(rel_path))
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
print("Batch 4 generated.")
