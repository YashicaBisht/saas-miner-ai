"""
Standalone test for Google GenAI SDK authentication.
Diagnoses 401 UNAUTHENTICATED / ACCESS_TOKEN_TYPE_UNSUPPORTED errors.
"""
import os
import sys

# First check the key format
key = os.getenv("GEMINI_API_KEY", "")
if not key:
    key = "your gemini key"

print(f"=== Gemini Auth Diagnostic ===")
print(f"SDK Version: ", end="")
try:
    import google.genai
    print(google.genai.__version__)
except Exception as e:
    print(f"NOT INSTALLED: {e}")
    sys.exit(1)

print(f"Key length: {len(key)} chars")
print(f"Key prefix: {key[:8]}...")
print(f"Key suffix: ...{key[-4:]}")
print(f"Starts with 'AIza': {key.startswith('AIza')}")
print(f"Starts with 'AQ.': {key.startswith('AQ.')}")
print(f"Starts with 'ya29.': {key.startswith('ya29.')}")

# Try to create client
from google import genai

print(f"\n--- Test 1: Client creation ---")
try:
    client = genai.Client(api_key=key)
    print("Client created: OK")
except Exception as e:
    print(f"Client creation FAILED: {e}")
    sys.exit(1)

# Test 2: Simple generate call
print(f"\n--- Test 2: Simple generate_content ---")
try:
    model = "gemini-3.5-flash"
    print(f"Calling model: {model}")
    response = client.models.generate_content(
        model=model,
        contents="Hello, respond with just the word OK."
    )
    print(f"Response text: {response.text}")
    print("AUTHENTICATION: SUCCESS")
except Exception as e:
    error_str = str(e)
    print(f"AUTHENTICATION FAILED: {error_str}")
    
    # Analyze error
    if "401" in error_str:
        print("\n>>> DIAGNOSIS: HTTP 401 UNAUTHORIZED")
        if "ACCESS_TOKEN_TYPE_UNSUPPORTED" in error_str:
            print(">>> Root cause: The API key format 'AQ...' is being interpreted as an OAuth access token")
            print(">>> but the server does not support this token type for the Gemini API.")
            print(">>> SOLUTION: This key is NOT a valid Gemini API key.")
            print(">>> Gemini API keys start with 'AIza...' (from Google AI Studio / MakerSuite).")
            print(">>> The 'AQ.' prefix suggests this is a different type of credential.")
            print(">>> Go to https://aistudio.google.com/apikey to generate a correct key.")
    elif "403" in error_str:
        print("\n>>> DIAGNOSIS: HTTP 403 FORBIDDEN")
        if "API_KEY_INVALID" in error_str:
            print(">>> The API key exists but is invalid or revoked.")
        elif "API_KEY_SERVICE_BLOCKED" in error_str:
            print(">>> The Gemini API is not enabled for this project.")
    elif "429" in error_str:
        print("\n>>> DIAGNOSIS: HTTP 429 RATE LIMIT")
    else:
        print(f"\n>>> Raw error for further diagnosis: {error_str}")

# Test 3: Try with an empty/fake key to verify client behavior
print(f"\n--- Test 3: Test with SDK internals ---")
try:
    # Check what auth method the SDK is using
    from google.genai import _common
    print(f"Client API key field exists: {hasattr(client, '_api_key')}")
    if hasattr(client, '_api_key'):
        k = client._api_key
        print(f"Internal key prefix: {k[:8]}..." if k else "Internal key: None")
except Exception as e:
    print(f"SDK introspection failed: {e}")

print(f"\n=== Diagnostic Complete ===")