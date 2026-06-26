"""
Reading Groups Routes
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.reading_group import ReadingGroup, GroupMember, GroupDiscussion
from app.routes.auth import log_action

reading_group_bp = Blueprint('reading_group', __name__)


@reading_group_bp.route('/')
@login_required
def list_groups():
    groups = ReadingGroup.query.filter_by(status='active').order_by(ReadingGroup.created_at.desc()).all()
    
    # Get user's group memberships
    my_group_ids = {gm.group_id for gm in GroupMember.query.filter_by(member_id=current_user.id).all()}
    
    return render_template('reading_group/list.html', groups=groups, my_group_ids=my_group_ids)


@reading_group_bp.route('/detail/<int:group_id>')
@login_required
def group_detail(group_id):
    group = ReadingGroup.query.get_or_404(group_id)
    discussions = GroupDiscussion.query.filter_by(
        group_id=group_id, parent_id=None
    ).order_by(GroupDiscussion.created_at.desc()).limit(50).all()
    
    is_member = GroupMember.query.filter_by(
        group_id=group_id, member_id=current_user.id
    ).first() is not None
    
    return render_template('reading_group/detail.html',
        group=group, discussions=discussions, is_member=is_member)


@reading_group_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_group():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        book_id = request.form.get('book_id', type=int)
        max_members = request.form.get('max_members', 20, type=int)
        
        if not name:
            flash('Group name is required.', 'danger')
            return redirect(request.url)
        
        from datetime import date
        group = ReadingGroup(
            name=name,
            description=description,
            book_id=book_id or None,
            created_by=current_user.id,
            max_members=max_members,
            status='active'
        )
        db.session.add(group)
        db.session.flush()
        
        # Add creator as member
        gm = GroupMember(group_id=group.id, member_id=current_user.id)
        db.session.add(gm)
        db.session.commit()
        
        flash(f'Reading group "{name}" created!', 'success')
        return redirect(url_for('reading_group.group_detail', group_id=group.id))
    
    from app.models.book import Book
    books = Book.query.filter_by(is_active=True).order_by(Book.title).all()
    return render_template('reading_group/create.html', books=books)


@reading_group_bp.route('/join/<int:group_id>', methods=['POST'])
@login_required
def join_group(group_id):
    group = ReadingGroup.query.get_or_404(group_id)
    
    if group.member_count >= group.max_members:
        flash('This group is full.', 'warning')
        return redirect(url_for('reading_group.group_detail', group_id=group_id))
    
    existing = GroupMember.query.filter_by(group_id=group_id, member_id=current_user.id).first()
    if existing:
        flash('You are already a member of this group.', 'info')
        return redirect(url_for('reading_group.group_detail', group_id=group_id))
    
    gm = GroupMember(group_id=group_id, member_id=current_user.id)
    db.session.add(gm)
    db.session.commit()
    
    flash(f'Joined reading group "{group.name}".', 'success')
    return redirect(url_for('reading_group.group_detail', group_id=group_id))


@reading_group_bp.route('/discuss/<int:group_id>', methods=['POST'])
@login_required
def post_discussion(group_id):
    message = request.form.get('message', '').strip()
    parent_id = request.form.get('parent_id', type=int)
    
    if not message:
        flash('Message cannot be empty.', 'danger')
        return redirect(url_for('reading_group.group_detail', group_id=group_id))
    
    # Check membership
    is_member = GroupMember.query.filter_by(group_id=group_id, member_id=current_user.id).first()
    if not is_member and not current_user.is_admin:
        flash('You must be a group member to post.', 'danger')
        return redirect(url_for('reading_group.group_detail', group_id=group_id))
    
    discussion = GroupDiscussion(
        group_id=group_id,
        member_id=current_user.id,
        message=message,
        parent_id=parent_id
    )
    db.session.add(discussion)
    db.session.commit()
    
    return redirect(url_for('reading_group.group_detail', group_id=group_id))
