import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

print("API KEY EXISTS:", bool(api_key))
print("MODEL:", model)

client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model=model,
    contents='Return only valid JSON: {"message":"hello"}'
)

print(response.text)