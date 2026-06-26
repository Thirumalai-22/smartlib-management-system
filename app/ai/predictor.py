"""
Smart Overdue Predictor
Uses heuristic models to predict overdue risks.
"""
from app.models.smart_features import AIPrediction
from app.extensions import db

def predict_overdue_risk(loan):
    """
    Calculate the risk of a loan becoming overdue based on member history.
    """
    member = loan.member
    
    # Simple heuristic: If member has unpaid fines or previous overdues, risk is high.
    risk_score = 10 # Base risk 10%
    
    if member.current_fine_amount > 0:
        risk_score += 40
        
    # Log prediction
    prediction = AIPrediction(
        member_id=member.id,
        book_id=loan.book_id,
        prediction_type='overdue_risk',
        score=min(risk_score, 100),
        details={'loan_id': loan.id}
    )
    db.session.add(prediction)
    db.session.commit()
    
    return risk_score
