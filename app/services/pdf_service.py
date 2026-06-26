"""
PDF Service: Generate member library cards as PDF
"""
import os
import io
import tempfile
from flask import current_app


def generate_member_card_pdf(member) -> str:
    """
    Generate a PDF library card for a member.
    Returns the file path of the generated PDF.
    """
    try:
        from fpdf import FPDF
        
        pdf = FPDF(orientation='L', unit='mm', format=(54, 86))  # ID card size
        pdf.add_page()
        pdf.set_auto_page_break(False)
        
        # Background color (deep navy)
        pdf.set_fill_color(27, 43, 75)  # #1B2B4B
        pdf.rect(0, 0, 86, 54, 'F')
        
        # Header bar (gold)
        pdf.set_fill_color(212, 168, 83)  # #D4A853
        pdf.rect(0, 0, 86, 10, 'F')
        
        # Library name in header
        pdf.set_font('Helvetica', 'B', 8)
        pdf.set_text_color(27, 43, 75)
        pdf.set_xy(2, 2)
        pdf.cell(50, 6, 'SmartLib - Library Card', ln=False)
        
        # Member name
        pdf.set_font('Helvetica', 'B', 10)
        pdf.set_text_color(248, 246, 241)  # #F8F6F1
        pdf.set_xy(2, 14)
        pdf.cell(60, 6, member.full_name[:30], ln=True)
        
        # Member code
        pdf.set_font('Courier', '', 8)
        pdf.set_text_color(212, 168, 83)
        pdf.set_xy(2, 21)
        pdf.cell(60, 5, member.member_code, ln=True)
        
        # Role
        pdf.set_font('Helvetica', '', 7)
        pdf.set_text_color(200, 200, 200)
        pdf.set_xy(2, 27)
        role_name = member.role.name if member.role else 'Member'
        pdf.cell(60, 5, role_name, ln=True)
        
        # Validity
        pdf.set_font('Helvetica', '', 7)
        pdf.set_text_color(248, 246, 241)
        pdf.set_xy(2, 33)
        expiry = member.membership_expiry.strftime('%d-%b-%Y') if member.membership_expiry else 'N/A'
        pdf.cell(60, 5, f'Valid Until: {expiry}', ln=True)
        
        # Email
        pdf.set_xy(2, 39)
        pdf.cell(60, 5, member.email[:35], ln=True)
        
        # Footer bar
        pdf.set_fill_color(212, 168, 83)
        pdf.rect(0, 48, 86, 6, 'F')
        pdf.set_font('Helvetica', 'I', 6)
        pdf.set_text_color(27, 43, 75)
        pdf.set_xy(2, 49)
        pdf.cell(82, 4, 'A next-generation library experience built for the Indian reader.', align='C')
        
        # Save to temp file
        temp_dir = current_app.config.get('UPLOAD_FOLDER', tempfile.gettempdir())
        os.makedirs(temp_dir, exist_ok=True)
        pdf_path = os.path.join(temp_dir, f'card_{member.member_code}.pdf')
        pdf.output(pdf_path)
        
        return pdf_path
    
    except ImportError:
        current_app.logger.warning("fpdf2 not installed. Cannot generate PDF.")
        raise
    except Exception as e:
        current_app.logger.error(f"PDF generation error: {e}")
        raise
