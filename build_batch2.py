import os

TEMPLATE_DIR = r"C:\Users\thiru\Documents\library mangement system project\LMS Project\smartlib\app\templates"

templates = {
    "analytics/dashboard.html": """{% extends 'base.html' %}
{% block title %}Full Analytics{% endblock %}
{% block page_title %}Analytics Dashboard{% endblock %}

{% block content %}
<div class="card mb-4">
  <div class="card-header bg-white pb-0 border-0 pt-4 px-4">
    <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-chart-line me-2"></i>Library Analytics</h5>
  </div>
  <div class="card-body p-4 text-center">
    <i class="fa-solid fa-chart-pie fa-4x text-muted opacity-25 mb-3"></i>
    <h4 class="text-muted">Analytics Engine Starting Up...</h4>
    <p class="text-muted">Full analytics and reports will be populated as more data is collected by the library system.</p>
    <a href="{{ url_for('members.list_members') }}" class="btn btn-primary mt-3">Return to Directory</a>
  </div>
</div>
{% endblock %}""",

    "audit/logs.html": """{% extends 'base.html' %}
{% block title %}Audit Logs{% endblock %}
{% block page_title %}System Audit Logs{% endblock %}

{% block content %}
<div class="card">
  <div class="card-header bg-white p-3 border-bottom">
    <form method="GET" action="{{ url_for('audit.audit_logs') }}" class="row g-2 align-items-center">
      <div class="col-auto">
        <select name="action" class="form-select form-select-sm">
          <option value="">All Actions</option>
          {% for a in action_types %}
          <option value="{{ a }}" {% if action_filter == a %}selected{% endif %}>{{ a }}</option>
          {% endfor %}
        </select>
      </div>
      <div class="col-auto">
        <select name="table" class="form-select form-select-sm">
          <option value="">All Tables</option>
          {% for t in table_types %}
          <option value="{{ t }}" {% if table_filter == t %}selected{% endif %}>{{ t }}</option>
          {% endfor %}
        </select>
      </div>
      <div class="col-auto">
        <input type="date" name="date_from" class="form-control form-control-sm" value="{{ date_from }}">
      </div>
      <div class="col-auto">
        <input type="date" name="date_to" class="form-control form-control-sm" value="{{ date_to }}">
      </div>
      <div class="col-auto">
        <button type="submit" class="btn btn-sm btn-primary"><i class="fa-solid fa-filter me-1"></i>Filter</button>
        <a href="{{ url_for('audit.audit_logs') }}" class="btn btn-sm btn-outline-secondary">Clear</a>
      </div>
    </form>
  </div>
  <div class="card-body p-0">
    <div class="table-responsive">
      <table class="table table-hover table-sm align-middle m-0" style="font-size: 13px;">
        <thead class="table-light">
          <tr>
            <th class="ps-3">Timestamp</th>
            <th>User</th>
            <th>Action</th>
            <th>Table</th>
            <th>Target ID</th>
            <th>Details</th>
          </tr>
        </thead>
        <tbody>
          {% for log in logs.items %}
          <tr>
            <td class="ps-3 text-muted">{{ log.created_at.strftime('%Y-%m-%d %H:%M:%S') }}</td>
            <td>
              {% if log.user %}
                <span class="fw-semibold">{{ log.user.full_name }}</span>
              {% else %}
                <span class="text-muted">System</span>
              {% endif %}
            </td>
            <td>
              <span class="badge bg-secondary-subtle text-secondary">{{ log.action }}</span>
            </td>
            <td>{{ log.target_table or '-' }}</td>
            <td>{{ log.target_id or '-' }}</td>
            <td>{{ log.details }}</td>
          </tr>
          {% else %}
          <tr>
            <td colspan="6" class="text-center py-4 text-muted">No audit logs found matching criteria.</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>
{% endblock %}""",

    "fines/pay.html": """{% extends 'base.html' %}
{% block title %}Record Payment{% endblock %}
{% block page_title %}Record Payment{% endblock %}

{% block content %}
<div class="card max-w-600 mx-auto">
  <div class="card-header bg-white pb-0 border-0 pt-4 px-4">
    <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-indian-rupee-sign me-2"></i>Record Fine Payment</h5>
  </div>
  <div class="card-body p-4">
    <div class="p-3 bg-light rounded mb-4">
      <div class="row">
        <div class="col-6">
          <small class="text-muted d-block text-uppercase fw-bold" style="font-size:11px;">Member</small>
          <span class="fw-bold text-primary">{{ fine.member.full_name }}</span> ({{ fine.member.member_code }})
        </div>
        <div class="col-6 text-end">
          <small class="text-muted d-block text-uppercase fw-bold" style="font-size:11px;">Outstanding Amount</small>
          <span class="fw-bold text-danger fs-5">₹{{ "%.2f"|format(fine.amount_outstanding) }}</span>
        </div>
      </div>
      {% if fine.loan %}
      <hr>
      <small class="text-muted d-block text-uppercase fw-bold" style="font-size:11px;">Related Book</small>
      <span class="text-dark">{{ fine.loan.book.title }}</span>
      {% endif %}
    </div>

    <form method="POST" action="{{ url_for('fines.record_payment', fine_id=fine.id) }}">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      
      <div class="mb-3">
        <label class="form-label">Payment Amount (₹)</label>
        <input type="number" step="0.01" name="amount" class="form-control" value="{{ fine.amount_outstanding }}" max="{{ fine.amount_outstanding }}" required>
      </div>
      
      <div class="mb-3">
        <label class="form-label">Payment Method</label>
        <select name="payment_method" class="form-select">
          <option value="cash">Cash</option>
          <option value="card">Credit/Debit Card</option>
          <option value="upi">UPI / Online</option>
        </select>
      </div>
      
      <div class="mb-3">
        <label class="form-label">Reference Number (Optional)</label>
        <input type="text" name="reference_number" class="form-control" placeholder="Transaction ID, Receipt No.">
      </div>
      
      <div class="mb-4">
        <label class="form-label">Notes</label>
        <textarea name="notes" class="form-control" rows="2"></textarea>
      </div>
      
      <div class="d-grid gap-2">
        <button type="submit" class="btn btn-success"><i class="fa-solid fa-check me-2"></i>Record Payment</button>
        <a href="{{ url_for('fines.list_fines') }}" class="btn btn-light">Cancel</a>
      </div>
    </form>
  </div>
</div>
{% endblock %}""",

    "loans/history.html": """{% extends 'base.html' %}
{% block title %}Loan History{% endblock %}
{% block page_title %}Loan History{% endblock %}

{% block content %}
<div class="card">
  <div class="card-header bg-white pt-4 px-4 border-0">
    <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-clock-rotate-left me-2"></i>Previously Borrowed Books</h5>
  </div>
  <div class="card-body p-0 mt-3">
    <div class="table-responsive">
      <table class="table table-hover align-middle m-0">
        <thead class="table-light">
          <tr>
            <th class="ps-4">Book</th>
            {% if not current_user.is_member %}
            <th>Member</th>
            {% endif %}
            <th>Issued On</th>
            <th>Returned On</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {% for loan in loans.items %}
          <tr>
            <td class="ps-4">
              <div class="d-flex align-items-center gap-3">
                <img src="{{ loan.book.cover_image_url or url_for('static', filename='img/book-placeholder.png') }}" alt="Cover" style="width:30px;height:45px;object-fit:cover;border-radius:4px;">
                <div>
                  <div class="fw-bold text-primary" style="font-size:14px;">{{ loan.book.title }}</div>
                  <div class="text-muted" style="font-size:12px;">{{ loan.book.author.name if loan.book.author else 'Unknown' }}</div>
                </div>
              </div>
            </td>
            {% if not current_user.is_member %}
            <td>
              <div class="fw-semibold" style="font-size:14px;">{{ loan.member.full_name }}</div>
              <div class="text-muted" style="font-size:12px;">{{ loan.member.member_code }}</div>
            </td>
            {% endif %}
            <td style="font-size:14px;">{{ loan.issue_date.strftime('%d %b %Y') }}</td>
            <td style="font-size:14px;">{{ loan.return_date.strftime('%d %b %Y') if loan.return_date else '-' }}</td>
            <td>
              <span class="badge bg-secondary-subtle text-secondary"><i class="fa-solid fa-check me-1"></i>Returned</span>
            </td>
          </tr>
          {% else %}
          <tr>
            <td colspan="{% if current_user.is_member %}4{% else %}5{% endif %}" class="text-center py-5">
              <i class="fa-solid fa-book-open fa-3x text-muted opacity-50 mb-3"></i>
              <h6 class="text-muted">No past loans found.</h6>
            </td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
  
  {% if loans.pages > 1 %}
  <div class="card-footer bg-white d-flex justify-content-center">
    <ul class="pagination pagination-sm m-0">
      <li class="page-item {% if not loans.has_prev %}disabled{% endif %}">
        <a class="page-link" href="{{ url_for('loans.loan_history', page=loans.prev_num) if loans.has_prev else '#' }}">Previous</a>
      </li>
      {% for p in loans.iter_pages(left_edge=1, right_edge=1, left_current=2, right_current=2) %}
        {% if p %}
          <li class="page-item {% if p == loans.page %}active{% endif %}">
            <a class="page-link" href="{{ url_for('loans.loan_history', page=p) }}">{{ p }}</a>
          </li>
        {% else %}
          <li class="page-item disabled"><span class="page-link">...</span></li>
        {% endif %}
      {% endfor %}
      <li class="page-item {% if not loans.has_next %}disabled{% endif %}">
        <a class="page-link" href="{{ url_for('loans.loan_history', page=loans.next_num) if loans.has_next else '#' }}">Next</a>
      </li>
    </ul>
  </div>
  {% endif %}
</div>
{% endblock %}""",

    "reservations/list.html": """{% extends 'base.html' %}
{% block title %}Waitlist{% endblock %}
{% block page_title %}Waitlist{% endblock %}

{% block content %}
<div class="card">
  <div class="card-header bg-white pt-4 px-4 border-0">
    <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-list-ol me-2"></i>Book Waitlist</h5>
  </div>
  <div class="card-body p-0 mt-3">
    <div class="table-responsive">
      <table class="table table-hover align-middle m-0">
        <thead class="table-light">
          <tr>
            <th class="ps-4">Book</th>
            {% if not current_user.is_member %}
            <th>Member</th>
            {% endif %}
            <th>Requested On</th>
            <th>Queue Position</th>
            <th>Status</th>
            <th class="text-end pe-4">Actions</th>
          </tr>
        </thead>
        <tbody>
          {% for res in reservations.items %}
          <tr>
            <td class="ps-4">
              <a href="{{ url_for('books.book_detail', book_id=res.book_id) }}" class="text-decoration-none fw-bold text-primary">{{ res.book.title }}</a>
            </td>
            {% if not current_user.is_member %}
            <td>{{ res.member.full_name }}</td>
            {% endif %}
            <td>{{ res.created_at.strftime('%d %b %Y') }}</td>
            <td><span class="badge bg-warning-subtle text-warning">#{{ res.queue_position }}</span></td>
            <td>
              {% if res.status == 'waiting' %}
                <span class="badge bg-secondary-subtle text-secondary">Waiting</span>
              {% elif res.status == 'notified' %}
                <span class="badge bg-success-subtle text-success">Available</span>
              {% else %}
                <span class="badge bg-light text-dark">{{ res.status|title }}</span>
              {% endif %}
            </td>
            <td class="text-end pe-4">
              {% if res.status in ('waiting', 'notified') %}
              <form method="POST" action="{{ url_for('reservations.cancel_reservation', reservation_id=res.id) }}" onsubmit="return confirm('Cancel this reservation?');">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                <button type="submit" class="btn btn-sm btn-outline-danger" title="Cancel Reservation"><i class="fa-solid fa-xmark"></i></button>
              </form>
              {% endif %}
            </td>
          </tr>
          {% else %}
          <tr>
            <td colspan="{% if current_user.is_member %}5{% else %}6{% endif %}" class="text-center py-5">
              <i class="fa-solid fa-bookmark fa-3x text-muted opacity-50 mb-3"></i>
              <h6 class="text-muted">No reservations found.</h6>
            </td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>
{% endblock %}"""
}

for rel_path, content in templates.items():
    full_path = os.path.join(TEMPLATE_DIR, os.path.normpath(rel_path))
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
print("Batch 2 generated.")
