import os

TEMPLATE_DIR = r"C:\Users\thiru\Documents\library mangement system project\LMS Project\smartlib\app\templates"

templates = {
    "reading_goal/tracker.html": """{% extends 'base.html' %}
{% block title %}Reading Goal Tracker{% endblock %}
{% block page_title %}My Reading Goal{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-md-8">
    <div class="card mb-4 h-100">
      <div class="card-header bg-white pt-4 px-4 border-0">
        <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-bullseye me-2"></i>{{ year }} Reading Goal</h5>
      </div>
      <div class="card-body p-4 text-center">
        {% if goal %}
          <div class="mb-4">
            <h1 class="display-1 fw-bold text-primary">{{ goal.books_completed }}</h1>
            <h5 class="text-muted">out of {{ goal.target_books }} books read</h5>
          </div>
          
          {% set progress = (goal.books_completed / goal.target_books * 100) if goal.target_books > 0 else 0 %}
          <div class="progress mb-3" style="height: 20px; border-radius: 10px; background-color: var(--border);">
            <div class="progress-bar bg-success" role="progressbar" style="width: {{ progress }}%;" aria-valuenow="{{ progress }}" aria-valuemin="0" aria-valuemax="100">
              {{ "%.0f"|format(progress) }}%
            </div>
          </div>
          
          <button type="button" class="btn btn-outline-primary mt-3" data-bs-toggle="modal" data-bs-toggle="modal" data-bs-target="#editGoalModal">
            Adjust Goal
          </button>
        {% else %}
          <div class="py-5">
            <i class="fa-solid fa-flag fa-3x text-muted opacity-50 mb-3"></i>
            <h4 class="text-muted mb-3">No Goal Set for {{ year }}</h4>
            <button type="button" class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#editGoalModal">
              Set Your Reading Goal
            </button>
          </div>
        {% endif %}
      </div>
    </div>
  </div>
  
  <div class="col-md-4">
    <div class="card h-100">
      <div class="card-header bg-white pt-4 px-4 border-0">
        <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-award me-2"></i>My Badges</h5>
      </div>
      <div class="card-body p-4">
        <div class="d-flex flex-wrap gap-3 justify-content-center">
          {% for member_badge in badges %}
          <div class="text-center" style="width: 80px;" title="{{ member_badge.badge.description }}">
            <div style="width: 60px; height: 60px; background: var(--accent); color: white; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 8px;">
              <i class="fa-solid fa-medal fa-2x"></i>
            </div>
            <div style="font-size: 11px; font-weight: 600; line-height: 1.2;">{{ member_badge.badge.name }}</div>
          </div>
          {% else %}
          <div class="text-center text-muted py-4">
            <p>No badges earned yet.</p>
            <small>Keep reading to unlock badges!</small>
          </div>
          {% endfor %}
        </div>
      </div>
    </div>
  </div>
</div>

<!-- Edit Goal Modal -->
<div class="modal fade" id="editGoalModal" tabindex="-1">
  <div class="modal-dialog modal-sm modal-dialog-centered">
    <div class="modal-content">
      <div class="modal-header border-0">
        <h5 class="modal-title fw-bold text-primary">Set Target for {{ year }}</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <form method="POST" action="{{ url_for('reading_goal.set_goal') }}">
        <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
        <div class="modal-body py-0">
          <label class="form-label">How many books do you want to read?</label>
          <input type="number" name="target_books" class="form-control" min="1" max="365" value="{{ goal.target_books if goal else 12 }}" required>
        </div>
        <div class="modal-footer border-0">
          <button type="submit" class="btn btn-primary w-100">Save Goal</button>
        </div>
      </form>
    </div>
  </div>
</div>
{% endblock %}""",

    "reading_goal/leaderboard.html": """{% extends 'base.html' %}
{% block title %}Reader Leaderboard{% endblock %}
{% block page_title %}Leaderboard{% endblock %}

{% block content %}
<div class="card max-w-800 mx-auto">
  <div class="card-header bg-white pt-4 px-4 border-0 text-center">
    <i class="fa-solid fa-trophy fa-3x text-accent mb-2" style="color: var(--accent);"></i>
    <h4 class="text-primary fw-bold m-0">Top Readers of {{ year }}</h4>
    <p class="text-muted mb-0">Members who have completed the most books this year.</p>
  </div>
  <div class="card-body p-0 mt-3">
    <div class="table-responsive">
      <table class="table table-hover align-middle m-0">
        <thead class="table-light">
          <tr>
            <th class="ps-4" style="width: 60px;">Rank</th>
            <th>Member</th>
            <th class="text-center">Books Read</th>
            <th class="text-center pe-4">Progress to Goal</th>
          </tr>
        </thead>
        <tbody>
          {% for g in goals %}
          <tr>
            <td class="ps-4 fw-bold {% if loop.index == 1 %}text-warning{% elif loop.index == 2 %}text-secondary{% elif loop.index == 3 %}text-danger{% else %}text-muted{% endif %}">
              #{{ loop.index }}
            </td>
            <td>
              <div class="fw-semibold">{{ g.member.full_name }}</div>
            </td>
            <td class="text-center">
              <span class="fs-5 fw-bold text-primary">{{ g.books_completed }}</span>
            </td>
            <td class="pe-4">
              {% set progress = (g.books_completed / g.target_books * 100) if g.target_books > 0 else 0 %}
              <div class="progress" style="height: 10px; border-radius: 5px; background-color: var(--border);">
                <div class="progress-bar bg-success" role="progressbar" style="width: {{ progress }}%;"></div>
              </div>
              <div class="text-center text-muted" style="font-size: 11px; margin-top: 4px;">{{ "%.0f"|format(progress) }}% of target</div>
            </td>
          </tr>
          {% else %}
          <tr>
            <td colspan="4" class="text-center py-5 text-muted">No data available for {{ year }}.</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>
{% endblock %}""",

    "reading_group/list.html": """{% extends 'base.html' %}
{% block title %}Reading Groups{% endblock %}
{% block page_title %}Reading Groups{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-4">
  <p class="text-muted m-0">Join a community of readers and discuss your favorite books.</p>
  <a href="{{ url_for('reading_group.create_group') }}" class="btn btn-primary"><i class="fa-solid fa-plus me-1"></i> Start a Group</a>
</div>

<div class="row g-4">
  {% for group in groups %}
  <div class="col-md-6 col-lg-4">
    <div class="card h-100">
      <div class="card-body p-4">
        <h5 class="fw-bold text-primary mb-2">{{ group.name }}</h5>
        <p class="text-muted small mb-3" style="display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">
          {{ group.description }}
        </p>
        
        <div class="d-flex align-items-center gap-2 mb-4">
          <i class="fa-solid fa-users text-secondary"></i>
          <span class="small text-muted">{{ group.member_count }} / {{ group.max_members }} members</span>
        </div>
        
        {% if group.book %}
        <div class="p-2 bg-light rounded d-flex align-items-center gap-2 mb-4">
          <i class="fa-solid fa-book-open text-primary"></i>
          <span class="small fw-semibold text-truncate">Reading: {{ group.book.title }}</span>
        </div>
        {% endif %}
        
        <div class="d-grid gap-2">
          <a href="{{ url_for('reading_group.group_detail', group_id=group.id) }}" class="btn btn-outline-primary">View Group</a>
          {% if group.id not in my_group_ids and group.member_count < group.max_members %}
          <form method="POST" action="{{ url_for('reading_group.join_group', group_id=group.id) }}">
            <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
            <button type="submit" class="btn btn-primary w-100">Join Group</button>
          </form>
          {% elif group.id in my_group_ids %}
          <button class="btn btn-success" disabled><i class="fa-solid fa-check me-1"></i>Joined</button>
          {% else %}
          <button class="btn btn-secondary" disabled>Group Full</button>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
  {% else %}
  <div class="col-12 text-center py-5">
    <i class="fa-solid fa-comments fa-3x text-muted opacity-50 mb-3"></i>
    <h5 class="text-muted">No reading groups found.</h5>
    <p class="text-muted mb-4">Be the first to start a discussion group!</p>
    <a href="{{ url_for('reading_group.create_group') }}" class="btn btn-primary">Start a Group</a>
  </div>
  {% endfor %}
</div>
{% endblock %}""",

    "reading_group/create.html": """{% extends 'base.html' %}
{% block title %}Start a Reading Group{% endblock %}
{% block page_title %}Start a Reading Group{% endblock %}

{% block content %}
<div class="card max-w-600 mx-auto">
  <div class="card-header bg-white pt-4 px-4 border-0">
    <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-users-viewfinder me-2"></i>Group Details</h5>
  </div>
  <div class="card-body p-4">
    <form method="POST" action="{{ url_for('reading_group.create_group') }}">
      <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
      
      <div class="mb-3">
        <label class="form-label">Group Name <span class="text-danger">*</span></label>
        <input type="text" name="name" class="form-control" required placeholder="e.g., Sci-Fi Enthusiasts">
      </div>
      
      <div class="mb-3">
        <label class="form-label">Description</label>
        <textarea name="description" class="form-control" rows="3" placeholder="What is this group about?"></textarea>
      </div>
      
      <div class="mb-3">
        <label class="form-label">Currently Reading (Optional)</label>
        <select name="book_id" class="form-select">
          <option value="">None yet</option>
          {% for book in books %}
          <option value="{{ book.id }}">{{ book.title }} by {{ book.author.name if book.author else 'Unknown' }}</option>
          {% endfor %}
        </select>
      </div>
      
      <div class="mb-4">
        <label class="form-label">Max Members</label>
        <input type="number" name="max_members" class="form-control" value="20" min="2" max="100">
      </div>
      
      <div class="d-grid gap-2">
        <button type="submit" class="btn btn-primary">Create Group</button>
        <a href="{{ url_for('reading_group.list_groups') }}" class="btn btn-light">Cancel</a>
      </div>
    </form>
  </div>
</div>
{% endblock %}""",

    "reading_group/detail.html": """{% extends 'base.html' %}
{% block title %}{{ group.name }}{% endblock %}
{% block page_title %}{{ group.name }}{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-md-4 order-md-2">
    <!-- Group Info -->
    <div class="card mb-4">
      <div class="card-body p-4">
        <h6 class="fw-bold text-primary text-uppercase mb-3" style="font-size: 12px; letter-spacing: 1px;">About this Group</h6>
        <p class="text-muted" style="font-size: 14px;">{{ group.description }}</p>
        
        <hr>
        
        <div class="d-flex justify-content-between align-items-center mb-2">
          <span class="text-muted small fw-semibold">Members</span>
          <span class="badge bg-secondary">{{ group.member_count }} / {{ group.max_members }}</span>
        </div>
        
        {% if group.book %}
        <div class="mt-4">
          <h6 class="fw-bold text-primary text-uppercase mb-3" style="font-size: 12px; letter-spacing: 1px;">Currently Reading</h6>
          <div class="d-flex gap-3 align-items-start">
            <img src="{{ group.book.cover_image_url or url_for('static', filename='img/book-placeholder.png') }}" style="width: 50px; height: 75px; object-fit: cover; border-radius: 4px;">
            <div>
              <a href="{{ url_for('books.book_detail', book_id=group.book_id) }}" class="fw-bold text-dark text-decoration-none d-block lh-sm mb-1" style="font-size: 14px;">{{ group.book.title }}</a>
              <small class="text-muted">{{ group.book.author.name if group.book.author else 'Unknown' }}</small>
            </div>
          </div>
        </div>
        {% endif %}
        
        <div class="mt-4">
          {% if is_member %}
          <button class="btn btn-success w-100" disabled><i class="fa-solid fa-check me-2"></i>You are a member</button>
          {% elif group.member_count < group.max_members %}
          <form method="POST" action="{{ url_for('reading_group.join_group', group_id=group.id) }}">
            <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
            <button type="submit" class="btn btn-primary w-100">Join Group</button>
          </form>
          {% else %}
          <button class="btn btn-secondary w-100" disabled>Group Full</button>
          {% endif %}
        </div>
      </div>
    </div>
  </div>
  
  <div class="col-md-8 order-md-1">
    <!-- Discussions -->
    <div class="card h-100">
      <div class="card-header bg-white pt-4 px-4 border-0">
        <h5 class="text-primary fw-bold m-0"><i class="fa-solid fa-comments me-2"></i>Discussion Board</h5>
      </div>
      <div class="card-body p-4">
        
        {% if is_member or current_user.is_admin %}
        <form method="POST" action="{{ url_for('reading_group.post_discussion', group_id=group.id) }}" class="mb-5">
          <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
          <div class="mb-2">
            <textarea name="message" class="form-control bg-light" rows="3" placeholder="Share your thoughts..." required style="border-radius: 8px;"></textarea>
          </div>
          <div class="text-end">
            <button type="submit" class="btn btn-primary px-4">Post</button>
          </div>
        </form>
        {% else %}
        <div class="alert alert-secondary text-center mb-5 border-0">
          Join the group to participate in the discussion.
        </div>
        {% endif %}
        
        <div class="discussions-list">
          {% for post in discussions %}
          <div class="d-flex gap-3 mb-4">
            <div style="width: 40px; height: 40px; background: var(--primary); color: white; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; flex-shrink: 0;">
              {{ post.member.full_name[0]|upper }}
            </div>
            <div class="flex-grow-1 bg-light p-3 rounded" style="position: relative;">
              <div class="d-flex justify-content-between align-items-center mb-1">
                <strong class="text-primary" style="font-size: 14px;">{{ post.member.full_name }}</strong>
                <small class="text-muted" style="font-size: 11px;">{{ post.created_at.strftime('%d %b %H:%M') }}</small>
              </div>
              <p class="m-0 text-dark" style="font-size: 14px; line-height: 1.5;">{{ post.message }}</p>
            </div>
          </div>
          {% else %}
          <div class="text-center py-5 text-muted">
            <i class="fa-regular fa-comment-dots fa-3x opacity-50 mb-3"></i>
            <p>No discussions yet. Be the first to start a conversation!</p>
          </div>
          {% endfor %}
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}""",

    "mood/results.html": """{% extends 'base.html' %}
{% block title %}Mood Matches{% endblock %}
{% block page_title %}Books for your Mood{% endblock %}

{% block content %}
<div class="text-center mb-5 mt-3">
  <div class="d-inline-flex align-items-center justify-content-center mb-3" style="width: 80px; height: 80px; background: {{ mood.color_hex or 'var(--accent)' }}; border-radius: 50%; color: white; font-size: 32px; box-shadow: 0 8px 24px rgba(0,0,0,0.15);">
    <i class="{{ mood.icon_class or 'fa-solid fa-face-smile' }}"></i>
  </div>
  <h2 class="fw-bold" style="font-family: 'Playfair Display', serif;">You're feeling <span style="color: {{ mood.color_hex or 'var(--primary)' }};">{{ mood.name }}</span></h2>
  <p class="text-muted mx-auto" style="max-width: 500px;">We've curated these perfect reads to match your current vibe.</p>
</div>

<div class="row g-4 mb-4">
  {% for book in books %}
  <div class="col-sm-6 col-lg-3">
    <div class="card h-100 border-0 shadow-sm" style="transition: transform 0.2s;">
      <a href="{{ url_for('books.book_detail', book_id=book.id) }}" class="text-decoration-none text-dark d-block p-3 text-center">
        <img src="{{ book.cover_image_url or url_for('static', filename='img/book-placeholder.png') }}" class="mb-3" style="width: 100%; aspect-ratio: 2/3; object-fit: cover; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
        <h6 class="fw-bold mb-1 text-truncate" title="{{ book.title }}">{{ book.title }}</h6>
        <p class="text-muted small mb-2">{{ book.author.name if book.author else 'Unknown' }}</p>
      </a>
      {% if loop.index0 < reasons|length %}
      <div class="card-footer bg-light border-0 px-3 py-2 text-center" style="font-size: 12px; font-style: italic; color: #666;">
        "{{ reasons[loop.index0] }}"
      </div>
      {% endif %}
    </div>
  </div>
  {% else %}
  <div class="col-12 text-center py-5">
    <p class="text-muted">Sorry, we couldn't find any books matching this mood right now.</p>
    <a href="{{ url_for('mood.matcher') }}" class="btn btn-outline-primary">Try another mood</a>
  </div>
  {% endfor %}
</div>

<div class="text-center">
  <a href="{{ url_for('mood.matcher') }}" class="btn btn-light px-4"><i class="fa-solid fa-arrow-rotate-left me-2"></i>Pick Another Mood</a>
</div>

<style>
  .card:hover { transform: translateY(-5px); box-shadow: 0 12px 24px rgba(0,0,0,0.1) !important; }
</style>
{% endblock %}"""
}

for rel_path, content in templates.items():
    full_path = os.path.join(TEMPLATE_DIR, os.path.normpath(rel_path))
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
print("Batch 3 generated.")
