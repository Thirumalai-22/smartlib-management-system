"""
Scheduler Service: APScheduler Background Jobs
"""
from datetime import date, datetime, timedelta
import logging

logger = logging.getLogger(__name__)


def check_overdue_loans(app):
    """
    Job 1: Daily at 8:00 AM
    Mark overdue loans, create/update fines, send notifications.
    """
    with app.app_context():
        from app.notifications.dispatcher import notify
        
        try:
            today = date.today()
            overdue = Loan.query.filter(
                Loan.due_date < today,
                Loan.status == 'active'
            ).all()
            
            for loan in overdue:
                loan.status = 'overdue'
                days_overdue = (today - loan.due_date).days
                fine_amount = days_overdue * app.config.get('FINE_PER_DAY', 5.0)
                
                existing_fine = Fine.query.filter_by(loan_id=loan.id).first()
                if existing_fine:
                    existing_fine.amount_total = fine_amount
                    existing_fine.overdue_days = days_overdue
                else:
                    fine = Fine(
                        loan_id=loan.id,
                        member_id=loan.member_id,
                        amount_total=fine_amount,
                        per_day_rate=app.config.get('FINE_PER_DAY', 5.0),
                        overdue_days=days_overdue
                    )
                    db.session.add(fine)
                
                # Log action
                log = AuditLog(
                    action='AUTO_OVERDUE',
                    target_table='loans',
                    target_id=loan.id,
                    target_description=f'Auto-marked loan #{loan.id} as overdue'
                )
                db.session.add(log)
                
                # Send multi-channel notifications via dispatcher
                try:
                    fine_obj = existing_fine or fine
                    notify(loan.member, 'overdue', {'loan': loan})
                    notify(loan.member, 'fine_generated', {'fine': fine_obj})
                except Exception as e:
                    logger.error(f"Failed to send overdue notification for loan {loan.id}: {e}")
            
            db.session.commit()
            logger.info(f"check_overdue_loans: Marked {len(overdue)} loans as overdue")
        
        except Exception as e:
            logger.error(f"Error in check_overdue_loans: {e}")
            db.session.rollback()


def send_due_soon_reminders(app):
    """
    Job 2: Daily at 9:00 AM
    Send reminders for loans due in next 2 days.
    """
    with app.app_context():
        from app.extensions import db
        from app.models.loan import Loan
        from app.notifications.dispatcher import notify
        
        try:
            today = date.today()
            due_threshold = today + timedelta(days=2)
            
            loans_due_soon = Loan.query.filter(
                Loan.due_date <= due_threshold,
                Loan.due_date >= today,
                Loan.status == 'active',
                (Loan.last_reminded_at.is_(None)) |
                (Loan.last_reminded_at < datetime.now() - timedelta(hours=23))
            ).all()
            
            sent_count = 0
            for loan in loans_due_soon:
                try:
                    notify(loan.member, 'due_soon', {'loan': loan})
                    loan.last_reminded_at = datetime.utcnow()
                    sent_count += 1
                except Exception as e:
                    logger.error(f"Reminder failed for loan {loan.id}: {e}")
            
            db.session.commit()
            logger.info(f"send_due_soon_reminders: Sent {sent_count} reminders")
        
        except Exception as e:
            logger.error(f"Error in send_due_soon_reminders: {e}")
            db.session.rollback()


def notify_waitlist(app):
    """
    Job 3: Every 30 minutes
    Notify next member in reservation queue for returned books.
    """
    with app.app_context():
        from app.extensions import db
        from app.models.loan import Reservation
        from app.notifications.dispatcher import notify
        
        try:
            # Find books that just became available (returned in last 30 mins)
            thirty_mins_ago = datetime.utcnow() - timedelta(minutes=30)
            from app.models.loan import Loan
            
            recent_returns = Loan.query.filter(
                Loan.status == 'returned',
                Loan.return_date >= thirty_mins_ago.date()
            ).all()
            
            notified_count = 0
            for loan in recent_returns:
                next_reservation = Reservation.query.filter_by(
                    book_id=loan.book_id,
                    status='waiting'
                ).order_by(Reservation.created_at).first()
                
                if next_reservation:
                    next_reservation.status = 'notified'
                    next_reservation.notified_at = datetime.utcnow()
                    
                    try:
                        notify(next_reservation.member, 'book_available', {'book': loan.book})
                        notified_count += 1
                    except Exception as e:
                        logger.error(f"Waitlist notification failed: {e}")
            
            db.session.commit()
            if notified_count:
                logger.info(f"notify_waitlist: Notified {notified_count} members")
        
        except Exception as e:
            logger.error(f"Error in notify_waitlist: {e}")
            db.session.rollback()


def generate_demand_forecast(app):
    """
    Job 4: 25th of each month
    Generate demand forecasts using pandas rolling averages.
    """
    with app.app_context():
        from app.extensions import db
        from app.models.book import Book
        from app.models.loan import Loan
        from app.models.audit import DemandForecast
        
        try:
            import pandas as pd
            import numpy as np
            from datetime import datetime
            
            # Get next month
            now = datetime.now()
            if now.month == 12:
                next_month = f"{now.year + 1}-01"
            else:
                next_month = f"{now.year}-{now.month + 1:02d}"
            
            # Delete old forecasts for next month
            DemandForecast.query.filter_by(forecast_month=next_month).delete()
            
            # Get all books
            books = Book.query.filter_by(is_active=True).all()
            
            for book in books:
                # Get last 12 months of borrow data
                from sqlalchemy import extract, func
                monthly_data = db.session.query(
                    extract('year', Loan.created_at).label('year'),
                    extract('month', Loan.created_at).label('month'),
                    func.count(Loan.id).label('count')
                ).filter(
                    Loan.book_id == book.id,
                    Loan.created_at >= datetime.now() - pd.DateOffset(months=12)
                ).group_by('year', 'month').all()
                
                if not monthly_data:
                    continue
                
                counts = [row.count for row in monthly_data]
                
                if len(counts) < 3:
                    predicted = int(np.mean(counts)) if counts else 0
                    confidence = 30
                else:
                    series = pd.Series(counts)
                    rolling_avg = series.rolling(window=3).mean().iloc[-1]
                    trend = (counts[-1] - counts[0]) / max(len(counts), 1)
                    predicted = max(0, int(rolling_avg + trend))
                    
                    # Confidence based on data consistency
                    std = series.std()
                    mean = series.mean()
                    cv = (std / mean) if mean > 0 else 1
                    confidence = min(95, max(20, int(100 - cv * 50)))
                
                if predicted > 0:
                    forecast = DemandForecast(
                        book_id=book.id,
                        forecast_month=next_month,
                        predicted_borrows=predicted,
                        confidence_score=confidence
                    )
                    db.session.add(forecast)
            
            db.session.commit()
            logger.info(f"generate_demand_forecast: Generated forecasts for {next_month}")
        
        except ImportError:
            logger.warning("pandas not installed. Skipping demand forecast.")
        except Exception as e:
            logger.error(f"Error in generate_demand_forecast: {e}")
            db.session.rollback()
