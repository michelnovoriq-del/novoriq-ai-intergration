import os
import resend
from twilio.rest import Client as TwilioClient

# Initialize Resend
resend.api_key = os.getenv("RESEND_API_KEY")

# Initialize Twilio
twilio_sid = os.getenv("TWILIO_ACCOUNT_SID")
twilio_auth = os.getenv("TWILIO_AUTH_TOKEN")
twilio_from = os.getenv("TWILIO_PHONE_NUMBER")

def send_recovery_email(to_email: str, content: dict):
    """Sends the Gemini-generated recovery email via Resend."""
    try:
        if not resend.api_key:
            print("[⚠️] Resend API Key missing. Skipping email.")
            return
            
        params = {
            "from": "Novoriq <onboarding@resend.dev>", # Update this after verifying domain
            "to": [to_email],
            "subject": content.get("email_subject", "Action Required: Your Novoriq Access"),
            "text": content.get("email_body", "Please update your payment info.")
        }
        resend.Emails.send(params)
        print(f"[📧] Recovery email sent to {to_email}")
    except Exception as e:
        print(f"[❌] Resend Failure: {e}")

def send_recovery_sms(to_phone: str, content: dict):
    """Sends the Gemini-generated recovery SMS via Twilio."""
    try:
        if not twilio_sid or not twilio_auth:
            print("[⚠️] Twilio credentials missing. Skipping SMS.")
            return

        client = TwilioClient(twilio_sid, twilio_auth)
        message = client.messages.create(
            body=content.get("sms", "Payment failed. Please check your email."),
            from_=twilio_from,
            to=to_phone
        )
        print(f"[📱] Recovery SMS sent: {message.sid}")
    except Exception as e:
        print(f"[❌] Twilio Failure: {e}")
