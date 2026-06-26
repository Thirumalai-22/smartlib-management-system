"""
Mood Matcher Routes
"""
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models.mood import Mood, MoodLog

mood_bp = Blueprint('mood', __name__)


@mood_bp.route('/')
@login_required
def matcher():
    """Mood matcher main page."""
    moods = Mood.query.all()
    return render_template('mood/matcher.html', moods=moods)


@mood_bp.route('/results/<int:mood_id>')
@login_required
def mood_results(mood_id):
    """Get book recommendations for a selected mood."""
    mood = Mood.query.get_or_404(mood_id)
    
    from app.services.mood_service import get_mood_recommendations
    books, reasons = get_mood_recommendations(mood_id, current_user)
    
    # Log mood selection
    mood_log = MoodLog(
        member_id=current_user.id,
        mood_id=mood_id,
        recommended_books_json=[b.id for b in books]
    )
    db.session.add(mood_log)
    db.session.commit()
    
    return render_template('mood/results.html',
        mood=mood,
        books=books,
        reasons=reasons
    )
