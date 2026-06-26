import os

TEMPLATE_DIR = r"C:\Users\thiru\Documents\library mangement system project\LMS Project\smartlib\app\templates"

templates = {
    "members/list.html": """{% extends 'base.html' %}
{% block title %}Member Directory{% endblock %}
{% block page_title %}Member Directory{% endblock %}

{% block content %}
<div class="card">
  <div class="card-header d-flex justify-content-between align-items-center flex-wrap gap-3">
    <h6 class="m-0 text-primary fw-bold"><i class="fa-solid fa-users me-2"></i>Library Members</h6>
    <div class="d-flex flex-wrap gap-2">
      <form method="GET" action="{{ url_for('members.list_members') }}" class="d-flex gap-2">
        <input type="text" name="q" class="form-control form-control-sm" placeholder="Search members..." value="{{ q }}" style="width:200px;">
        <select name="role" class="form-select form-select-sm" style="width:120px;">
          <option value="">All Roles</option>
          {% for role in roles %}
          <option value="{{ role.name }}" {% if role_filter == role.name %}selected{% endif %}>{{ role.name }}</option>
          {% endfor %}
        </select>
        <select name="status" class="form-select form-select-sm" style="width:120px;">
          <option value="">All Status</option>
          <option value="active" {% if status_filter == 'active' %}selected{% endif %}>Active</option>
          <option value="suspended" {% if status_filter == 'suspended' %}selected{% endif %}>Suspended</option>
        </select>
        <button class="btn btn-sm btn-outline-secondary" type="submit"><i class="fa-solid fa-search"></i></button>
      </form>
      <a href="{{ url_for('members.add_member') }}" class="btn btn-sm btn-primary"><i class="fa-solid fa-plus me-1"></i>Add Member</a>
    </div>
  </div>
  
  <div class="card-body p-0">
    <div class="table-responsive">
      <table class="table table-hover align-middle m-0">
        <thead class="table-light">
          <tr>
            <th class="ps-4">Member Name</th>
            <th>Contact</th>
            <th>Role</th>
            <th>Status</th>
            <th class="text-end pe-4">Actions</th>
          </tr>
        </thead>
        <tbody>
          {% for member in members.items %}
          <tr>
            <td class="ps-4">
              <div class="d-flex align-items-center gap-3">
                <div style="width:40px;height:40px;border-radius:50%;background:var(--accent);color:white;display:flex;align-items:center;justify-content:center;font-weight:bold;">
                  {{ member.full_name[0]|upper }}
                </div>
                <div>
                  <div class="fw-bold text-primary">{{ member.full_name }}</div>
                  <div class="text-muted" style="font-size:12px;">{{ member.member_code }}</div>
                </div>
              </div>
            </td>
            <td>
              <div>{{ member.email }}</div>
              <div class="text-muted" style="font-size:12px;">{{ member.phone or 'N/A' }}</div>
            </td>
            <td><span class="badge bg-secondary-subtle text-secondary">{{ member.role.name }}</span></td>
            <td>
              {% if member.status == 'active' %}
                <span class="badge bg-success-subtle text-success">Active</span>
              {% else %}
                <span class="badge bg-danger-subtle text-danger">{{ member.status|title }}</span>
              {% endif %}
            </td>
            <td class="text-end pe-4">
              <a href="{{ url_for('members.member_profile', member_id=member.id) }}" class="btn btn-sm btn-outline-primary" title="View Profile"><i class="fa-solid fa-eye"></i></a>
              <a href="{{ url_for('members.edit_member', member_id=member.id) }}" class="btn btn-sm btn-outline-secondary" title="Edit"><i class="fa-solid fa-pen"></i></a>
            </td>
          </tr>
          {% else %}
          <tr>
            <td colspan="5" class="text-center py-5">
              <i class="fa-solid fa-users-slash fa-3x text-muted opacity-50 mb-3"></i>
              <h6 class="text-muted">No members found.</h6>
            </td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>
{% endblock %}""",

    "members/add.html": """{% extends 'base.html' %}
{% block title %}Add Member{% endblock %}
{% block page_title %}Add New Member{% endblock %}

{% block content %}
<div class="card max-w-800 mx-auto">
  <div class="card-header bg-white pb-0 border-0 pt-4 px-4">
    <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-user-plus me-2"></i>Member Details</h5>
  </div>
  <div class="card-body p-4">
    <form method="POST" action="{{ url_for('members.add_member') }}">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      
      <div class="row g-3 mb-4">
        <div class="col-md-6">
          <label class="form-label">Full Name <span class="text-danger">*</span></label>
          <input type="text" name="full_name" class="form-control" required>
        </div>
        <div class="col-md-6">
          <label class="form-label">Email Address <span class="text-danger">*</span></label>
          <input type="email" name="email" class="form-control" required>
        </div>
        <div class="col-md-6">
          <label class="form-label">Phone Number</label>
          <input type="text" name="phone" class="form-control">
        </div>
        <div class="col-md-6">
          <label class="form-label">Password (Default: smartlib@123)</label>
          <input type="password" name="password" class="form-control" placeholder="Leave blank for default">
        </div>
        <div class="col-12">
          <label class="form-label">Residential Address</label>
          <textarea name="address" class="form-control" rows="2"></textarea>
        </div>
      </div>
      
      <h6 class="text-primary fw-bold mb-3"><i class="fa-solid fa-sliders me-2"></i>Preferences & Settings</h6>
      <div class="row g-3 mb-4">
        <div class="col-md-4">
          <label class="form-label">Account Role</label>
          <select name="role_id" class="form-select">
            {% for role in roles %}
            <option value="{{ role.id }}" {% if role.name == 'Member' %}selected{% endif %}>{{ role.name }}</option>
            {% endfor %}
          </select>
        </div>
        <div class="col-md-4">
          <label class="form-label">Preferred Language</label>
          <select name="preferred_language_id" class="form-select">
            <option value="">Any</option>
            {% for lang in languages %}
            <option value="{{ lang.id }}">{{ lang.name_english }}</option>
            {% endfor %}
          </select>
        </div>
        <div class="col-md-4">
          <label class="form-label">Yearly Reading Goal</label>
          <input type="number" name="reading_goal_target" class="form-control" value="12">
        </div>
      </div>
      
      <div class="d-flex justify-content-end gap-2 mt-4">
        <a href="{{ url_for('members.list_members') }}" class="btn btn-light">Cancel</a>
        <button type="submit" class="btn btn-primary"><i class="fa-solid fa-save me-1"></i> Register Member</button>
      </div>
    </form>
  </div>
</div>
{% endblock %}""",

    "members/edit.html": """{% extends 'base.html' %}
{% block title %}Edit Member{% endblock %}
{% block page_title %}Edit Member{% endblock %}

{% block content %}
<div class="card max-w-800 mx-auto">
  <div class="card-header bg-white pb-0 border-0 pt-4 px-4">
    <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-pen me-2"></i>Edit {{ book.title if book else member.full_name }}</h5>
  </div>
  <div class="card-body p-4">
    <form method="POST" action="{{ url_for('members.edit_member', member_id=member.id) }}">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      
      <div class="row g-3 mb-4">
        <div class="col-md-6">
          <label class="form-label">Full Name</label>
          <input type="text" name="full_name" class="form-control" value="{{ member.full_name }}" required>
        </div>
        {% if current_user.is_admin or current_user.is_librarian %}
        <div class="col-md-6">
          <label class="form-label">Email Address</label>
          <input type="email" name="email" class="form-control" value="{{ member.email }}" required>
        </div>
        {% endif %}
        <div class="col-md-6">
          <label class="form-label">Phone Number</label>
          <input type="text" name="phone" class="form-control" value="{{ member.phone or '' }}">
        </div>
        <div class="col-md-6">
          <label class="form-label">New Password (leave blank to keep current)</label>
          <input type="password" name="new_password" class="form-control">
        </div>
        <div class="col-12">
          <label class="form-label">Residential Address</label>
          <textarea name="address" class="form-control" rows="2">{{ member.address or '' }}</textarea>
        </div>
      </div>
      
      <h6 class="text-primary fw-bold mb-3"><i class="fa-solid fa-sliders me-2"></i>Preferences & Settings</h6>
      <div class="row g-3 mb-4">
        {% if current_user.is_admin %}
        <div class="col-md-4">
          <label class="form-label">Account Role</label>
          <select name="role_id" class="form-select">
            {% for role in roles %}
            <option value="{{ role.id }}" {% if member.role_id == role.id %}selected{% endif %}>{{ role.name }}</option>
            {% endfor %}
          </select>
        </div>
        <div class="col-md-4">
          <label class="form-label">Account Status</label>
          <select name="status" class="form-select">
            <option value="active" {% if member.status == 'active' %}selected{% endif %}>Active</option>
            <option value="suspended" {% if member.status == 'suspended' %}selected{% endif %}>Suspended</option>
          </select>
        </div>
        {% endif %}
        <div class="col-md-4">
          <label class="form-label">Preferred Language</label>
          <select name="preferred_language_id" class="form-select">
            <option value="">Any</option>
            {% for lang in languages %}
            <option value="{{ lang.id }}" {% if member.preferred_language_id == lang.id %}selected{% endif %}>{{ lang.name_english }}</option>
            {% endfor %}
          </select>
        </div>
        <div class="col-md-4">
          <label class="form-label">Yearly Reading Goal</label>
          <input type="number" name="reading_goal_target" class="form-control" value="{{ member.reading_goal_target }}">
        </div>
      </div>
      
      <div class="d-flex justify-content-end gap-2 mt-4">
        <a href="{{ url_for('members.member_profile', member_id=member.id) }}" class="btn btn-light">Cancel</a>
        <button type="submit" class="btn btn-primary"><i class="fa-solid fa-save me-1"></i> Save Changes</button>
      </div>
    </form>
  </div>
</div>
{% endblock %}""",

    "books/add.html": """{% extends 'base.html' %}
{% block title %}Add Book{% endblock %}
{% block page_title %}Add New Book{% endblock %}

{% block content %}
<div class="card max-w-800 mx-auto">
  <div class="card-header bg-white pb-0 border-0 pt-4 px-4">
    <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-book-medical me-2"></i>Book Details</h5>
  </div>
  <div class="card-body p-4">
    <form method="POST" action="{{ url_for('books.add_book') }}">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      
      <div class="row g-3 mb-4">
        <div class="col-md-8">
          <label class="form-label">Book Title <span class="text-danger">*</span></label>
          <input type="text" name="title" class="form-control" required>
        </div>
        <div class="col-md-4">
          <label class="form-label">ISBN</label>
          <input type="text" name="isbn" class="form-control" placeholder="10 or 13 digit">
        </div>
        <div class="col-md-6">
          <label class="form-label">Author Name <span class="text-danger">*</span></label>
          <input type="text" name="author_name" class="form-control" required>
        </div>
        <div class="col-md-6">
          <label class="form-label">Publisher</label>
          <input type="text" name="publisher" class="form-control">
        </div>
        <div class="col-md-4">
          <label class="form-label">Category</label>
          <select name="category_id" class="form-select">
            <option value="">Select Category...</option>
            {% for cat in categories %}
            <option value="{{ cat.id }}">{{ cat.name }}</option>
            {% endfor %}
          </select>
        </div>
        <div class="col-md-4">
          <label class="form-label">Language</label>
          <select name="language_id" class="form-select">
            <option value="">Select Language...</option>
            {% for lang in languages %}
            <option value="{{ lang.id }}">{{ lang.name_english }}</option>
            {% endfor %}
          </select>
        </div>
        <div class="col-md-4">
          <label class="form-label">Total Copies</label>
          <input type="number" name="copies_total" class="form-control" value="1" min="1" required>
        </div>
        <div class="col-md-4">
          <label class="form-label">Publication Year</label>
          <input type="number" name="publication_year" class="form-control" placeholder="YYYY">
        </div>
        <div class="col-md-4">
          <label class="form-label">Pages</label>
          <input type="number" name="pages" class="form-control">
        </div>
        <div class="col-md-4">
          <label class="form-label">Edition</label>
          <input type="text" name="edition" class="form-control">
        </div>
        <div class="col-12">
          <label class="form-label">Cover Image URL</label>
          <input type="url" name="cover_image_url" class="form-control" placeholder="https://example.com/image.jpg">
        </div>
        <div class="col-12">
          <label class="form-label">Synopsis</label>
          <textarea name="description" class="form-control" rows="4"></textarea>
        </div>
      </div>
      
      <div class="d-flex justify-content-end gap-2 mt-4">
        <a href="{{ url_for('books.list_books') }}" class="btn btn-light">Cancel</a>
        <button type="submit" class="btn btn-primary"><i class="fa-solid fa-save me-1"></i> Add Book to Catalog</button>
      </div>
    </form>
  </div>
</div>
{% endblock %}""",

    "books/edit.html": """{% extends 'base.html' %}
{% block title %}Edit Book{% endblock %}
{% block page_title %}Edit Book{% endblock %}

{% block content %}
<div class="card max-w-800 mx-auto">
  <div class="card-header bg-white pb-0 border-0 pt-4 px-4 d-flex justify-content-between align-items-center">
    <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-pen me-2"></i>Edit Book Details</h5>
    <form method="POST" action="{{ url_for('books.delete_book', book_id=book.id) }}" onsubmit="return confirm('Are you sure you want to remove this book?');">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      <button type="submit" class="btn btn-sm btn-outline-danger"><i class="fa-solid fa-trash me-1"></i>Remove</button>
    </form>
  </div>
  <div class="card-body p-4">
    <form method="POST" action="{{ url_for('books.edit_book', book_id=book.id) }}">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      
      <div class="row g-3 mb-4">
        <div class="col-md-8">
          <label class="form-label">Book Title <span class="text-danger">*</span></label>
          <input type="text" name="title" class="form-control" value="{{ book.title }}" required>
        </div>
        <div class="col-md-4">
          <label class="form-label">ISBN</label>
          <input type="text" name="isbn" class="form-control" value="{{ book.isbn or '' }}">
        </div>
        <div class="col-md-6">
          <label class="form-label">Author Name <span class="text-danger">*</span></label>
          <input type="text" name="author_name" class="form-control" value="{{ book.author.name if book.author else '' }}" required>
        </div>
        <div class="col-md-6">
          <label class="form-label">Publisher</label>
          <input type="text" name="publisher" class="form-control" value="{{ book.publisher or '' }}">
        </div>
        <div class="col-md-4">
          <label class="form-label">Category</label>
          <select name="category_id" class="form-select">
            <option value="">Select Category...</option>
            {% for cat in categories %}
            <option value="{{ cat.id }}" {% if book.category_id == cat.id %}selected{% endif %}>{{ cat.name }}</option>
            {% endfor %}
          </select>
        </div>
        <div class="col-md-4">
          <label class="form-label">Language</label>
          <select name="language_id" class="form-select">
            <option value="">Select Language...</option>
            {% for lang in languages %}
            <option value="{{ lang.id }}" {% if book.language_id == lang.id %}selected{% endif %}>{{ lang.name_english }}</option>
            {% endfor %}
          </select>
        </div>
        <div class="col-md-4">
          <label class="form-label">Total Copies</label>
          <input type="number" name="copies_total" class="form-control" value="{{ book.copies_total }}" min="1" required>
        </div>
        <div class="col-md-4">
          <label class="form-label">Publication Year</label>
          <input type="number" name="publication_year" class="form-control" value="{{ book.publication_year or '' }}">
        </div>
        <div class="col-md-4">
          <label class="form-label">Pages</label>
          <input type="number" name="pages" class="form-control" value="{{ book.pages or '' }}">
        </div>
        <div class="col-md-4">
          <label class="form-label">Edition</label>
          <input type="text" name="edition" class="form-control" value="{{ book.edition or '' }}">
        </div>
        <div class="col-12">
          <label class="form-label">Cover Image URL</label>
          <input type="url" name="cover_image_url" class="form-control" value="{{ book.cover_image_url or '' }}">
        </div>
        <div class="col-12">
          <label class="form-label">Synopsis</label>
          <textarea name="description" class="form-control" rows="4">{{ book.description or '' }}</textarea>
        </div>
      </div>
      
      <div class="d-flex justify-content-end gap-2 mt-4">
        <a href="{{ url_for('books.book_detail', book_id=book.id) }}" class="btn btn-light">Cancel</a>
        <button type="submit" class="btn btn-primary"><i class="fa-solid fa-save me-1"></i> Save Changes</button>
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
print("Batch 1 generated.")
