"""
Voice Search Routes
"""
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models.voice_search import VoiceSearchLog

voice_bp = Blueprint('voice', __name__)


@voice_bp.route('/')
@login_required
def search_page():
    """Voice search page."""
    return render_template('voice/search.html')


@voice_bp.route('/search', methods=['POST'])
@login_required
def voice_search():
    """Process voice search query."""
    data = request.get_json()
    transcript = data.get('transcript', '')
    language = data.get('language', 'en')
    
    from app.services.voice_service import process_voice_search
    results, translated = process_voice_search(transcript, language)
    
    # Log the search
    log = VoiceSearchLog(
        member_id=current_user.id,
        raw_transcript=transcript,
        language_detected=language,
        translated_text=translated,
        results_count=len(results)
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'data': {
            'transcript': transcript,
            'translated': translated,
            'results': results,
            'count': len(results)
        }
    })
