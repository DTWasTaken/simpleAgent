import os
from dotenv import load_dotenv
from google import genai

from constants import MODEL

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

def main():
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model=MODEL, contents="Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum.")

    print(response.text)

if __name__ == "__main__":
    main()
