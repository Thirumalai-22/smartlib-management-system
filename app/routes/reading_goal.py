"""
Reading Goal Tracker Routes
"""
from datetime import date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models.reading_goal import ReadingGoal, Badge, MemberBadge

reading_goal_bp = Blueprint('reading_goal', __name__)


@reading_goal_bp.route('/')
@login_required
def tracker():
    """Reading goal tracker."""
    current_year = date.today().year
    
    if current_user.is_member:
        goal = ReadingGoal.query.filter_by(
            member_id=current_user.id, year=current_year
        ).first()
        member_badges = MemberBadge.query.filter_by(member_id=current_user.id).all()
        all_badges = Badge.query.all()
        return render_template('reading_goal/tracker.html',
            goal=goal, badges=member_badges, all_badges=all_badges, year=current_year)
    else:
        # Admin view: top readers
        goals = ReadingGoal.query.filter_by(year=current_year).order_by(
            ReadingGoal.books_completed.desc()
        ).limit(20).all()
        return render_template('reading_goal/leaderboard.html', goals=goals, year=current_year)


@reading_goal_bp.route('/set', methods=['POST'])
@login_required
def set_goal():
    """Set or update reading goal."""
    target = request.form.get('target_books', 12, type=int)
    year = date.today().year
    
    goal = ReadingGoal.query.filter_by(member_id=current_user.id, year=year).first()
    if goal:
        goal.target_books = target
    else:
        goal = ReadingGoal(member_id=current_user.id, year=year, target_books=target)
        db.session.add(goal)
    
    db.session.commit()
    flash(f'Reading goal set to {target} books for {year}.', 'success')
    return redirect(url_for('reading_goal.tracker'))
