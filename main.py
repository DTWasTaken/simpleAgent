import os
from dotenv import load_dotenv
from google import genai

from constants import MODEL

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

def main():
    client = genai.Client(api_key=api_key)
    prompt = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
    response = client.models.generate_content(model=MODEL, contents=prompt)

    if not response.usage_metadata:
        raise RuntimeError

    prompt_token_count = response.usage_metadata.prompt_token_count
    candidates_token_count = response.usage_metadata.candidates_token_count

    print(f"User prompt: {prompt}")

    print(f"Prompt tokens: {prompt_token_count}")
    print(f"Response tokens: {candidates_token_count}")

    print(f"Response:\n{response.text}")

if __name__ == "__main__":
    main()
