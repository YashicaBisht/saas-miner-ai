import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

config = types.GenerateContentConfig(
    response_mime_type="application/json",
    temperature=0.2,
)

response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Return JSON: {\"ok\":true}",
    config=config,
)

print(response.text)