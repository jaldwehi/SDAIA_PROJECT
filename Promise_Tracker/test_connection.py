
import os
from dotenv import load_dotenv
from google import genai

load_dotenv(override=True)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env")

client = genai.Client(api_key=api_key)

try:
    response = client.models.generate_content(
       
        model="gemini-3.5-flash-lite",
        contents="Reply with: Promise Tracker Gemini connection successful."
    )
    print(response.text)

except Exception as error:
    print(f"Connection failed: {error}")
