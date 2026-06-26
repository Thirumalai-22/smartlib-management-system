"""
Quick test: Send a test email using Flask-Mail to verify SMTP credentials.
"""
import sys
sys.path.insert(0, r"c:\Users\thiru\Documents\library mangement system project\LMS Project\smartlib")

from app import create_app
from flask_mail import Message
from app.extensions import mail

app = create_app('development')

with app.app_context():
    # Print config for debugging (mask password)
    print("=== Mail Configuration ===")
    print(f"  MAIL_SERVER   : {app.config['MAIL_SERVER']}")
    print(f"  MAIL_PORT     : {app.config['MAIL_PORT']}")
    print(f"  MAIL_USE_TLS  : {app.config['MAIL_USE_TLS']}")
    print(f"  MAIL_USERNAME : {app.config['MAIL_USERNAME']}")
    pwd = app.config.get('MAIL_PASSWORD', '')
    print(f"  MAIL_PASSWORD : {'*' * len(pwd) if pwd else '(not set)'}")
    print(f"  MAIL_DEFAULT_SENDER : {app.config.get('MAIL_DEFAULT_SENDER')}")
    print()

    # Send a test email to the same address
    try:
        msg = Message(
            subject="[SmartLib] Test Email - Mail Function Verification",
            recipients=["thirumalait180@gmail.com"],
            body="Hello!\n\nThis is a test email from SmartLib to verify that the mail function is working correctly.\n\n— SmartLib System",
            html="""
            <div style="background-color: #0f111a; color: #e0e0e0; font-family: sans-serif; padding: 40px; border: 2px solid #00ffff; max-width: 600px; margin: 0 auto;">
                <h2 style="color: #00ffff;">Smart<span style="color: #fff;">Lib</span></h2>
                <p style="color: #a0a0a0; font-family: monospace;">// MAIL FUNCTION TEST</p>
                <hr style="border: 1px solid #2c334d;">
                <p>Hello! 👋</p>
                <p>This is a <strong style="color: #00ffff;">test email</strong> from SmartLib to verify that the mail function is working correctly.</p>
                <div style="background-color: #161a26; border: 1px solid #00ff88; padding: 15px; margin: 20px 0; text-align: center;">
                    <p style="color: #00ff88; font-size: 20px; font-weight: bold; margin: 0;">✅ Mail is Working!</p>
                </div>
                <hr style="border: 1px solid #2c334d;">
                <p style="font-size: 12px; color: #6b6b6b;">SmartLib Mail System Test</p>
            </div>
            """,
            sender=app.config.get('MAIL_DEFAULT_SENDER', 'noreply@smartlib.in')
        )
        mail.send(msg)
        print("✅ SUCCESS: Test email sent to thirumalait180@gmail.com")
        print("   Check your inbox (and spam folder) for the test email.")
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
