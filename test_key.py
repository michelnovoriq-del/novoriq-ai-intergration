import os
from dotenv import load_dotenv
from google import genai

# Load the environment variables directly
load_dotenv()
key = os.getenv("GEMINI_API_KEY")

print("-----------------------------------")
if not key or key == "your_gemini_api_key_here":
    print("[❌] ERROR: API Key is missing or still set to the placeholder in .env!")
else:
    print(f"[🔍] Key detected. Starts with: {key[:5]}... Ends with: {key[-4:]}")

try:
    print("[⚙️] Attempting to contact Gemini...")
    client = genai.Client(api_key=key)
    response = client.models.generate_content(
        model='gemini-2.0-flash',
        contents='Write a 5-word sentence about building software.'
    )
    print(f"[✅] SUCCESS! AI Response: {response.text.strip()}")
except Exception as e:
    print(f"[❌] CRITICAL FAILURE: {e}")
print("-----------------------------------")
