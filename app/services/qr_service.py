"""
QR Code Service: Generate QR codes for library member cards
"""
import io
import base64
from flask import current_app


def generate_member_qr(member) -> str | None:
    """
    Generate a QR code for a member and return as base64 PNG string.
    The QR encodes: member_code|full_name|expiry
    """
    try:
        import qrcode
        from PIL import Image
        
        qr_data = f"SMARTLIB|{member.member_code}|{member.full_name}|{member.membership_expiry}"
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=6,
            border=2,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="#1B2B4B", back_color="white")
        
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        b64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        return f"data:image/png;base64,{b64}"
    
    except ImportError:
        current_app.logger.warning("qrcode or Pillow not installed. Skipping QR generation.")
        return None
    except Exception as e:
        current_app.logger.error(f"QR code generation error: {e}")
        return None
