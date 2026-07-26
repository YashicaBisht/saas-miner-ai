import os
import sys
from dotenv import load_dotenv
from google import genai

load_dotenv()

print("=" * 70)
print("PYTHON:", sys.executable)
print("GENAI:", genai.__file__)
print("GEMINI:", repr(os.getenv("GEMINI_API_KEY")))
print("GOOGLE:", repr(os.getenv("GOOGLE_API_KEY")))
print("GOOGLE_APPLICATION_CREDENTIALS:", repr(os.getenv("GOOGLE_APPLICATION_CREDENTIALS")))
print("=" * 70)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Say only OK"
)

print(response.text)