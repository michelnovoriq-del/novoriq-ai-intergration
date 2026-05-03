import os
import json
from google import genai

def generate_recovery_copy(customer_email: str, decline_code: str) -> dict:
    """Uses the modern Gemini SDK to write custom recovery text."""
    
    prompt = f"""
    You are the founder of a high-end software infrastructure company called Novoriq.
    Your customer ({customer_email}) just had their $10 subscription payment fail.
    The exact bank decline code is: '{decline_code}'.
    
    Write a short, highly empathetic, and professional SMS (max 160 characters) and a plain-text email.
    The goal is to get them to update their payment method without feeling embarrassed or corporate.
    Include a placeholder [MAGIC_LINK] where they need to click.
    
    Return ONLY valid JSON in this exact format, with no markdown formatting or backticks:
    {{
        "sms": "...",
        "email_subject": "...",
        "email_body": "..."
    }}
    """
    
    try:
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        # Upgraded to Gemini 2.0 Flash for SDK compatibility
        response = client.models.generate_content(
            model='gemini-2.0-flash',
            contents=prompt
        )
        
        raw_text = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(raw_text)
        
    except Exception as e:
        print(f"[❌] AI Generation Failed: {e}")
        return {
            "sms": f"Hey, it's the Novoriq team. Your recent payment failed ({decline_code}). Update here to keep your dashboard active: [MAGIC_LINK]",
            "email_subject": "Action Required: Novoriq Access",
            "email_body": f"Hi, your payment failed due to {decline_code}. Please update your billing info here: [MAGIC_LINK]"
        }
