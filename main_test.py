import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found.")

client = genai.Client(api_key=api_key)

response = client.interactions.create(
    model="gemini-3.7-flash",
    input="Say hello to my first AI project in one sentence."
)

print(response.output_text)