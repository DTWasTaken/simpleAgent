import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types

from constants import MODEL, MAX_API_CALLS
from prompts import system_prompt
from functions.call_function import available_functions, call_function

# access API key
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

def generate_content(client, messages):
    return client.models.generate_content(
        model=MODEL,
        contents=messages,
        config=types.GenerateContentConfig(system_instruction=system_prompt,
                                           temperature=0,
                                           tools=[available_functions]
                                           ),
        )

def main():
    # Setup argpase
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    # Setup API call
    client = genai.Client(api_key=api_key)

    messages = [
        types.Content(
            role="user",
            parts=[
                types.Part(
                    text=args.user_prompt
                    )
            ]
        )
    ]

    for _ in range(MAX_API_CALLS):
        response = generate_content(client, messages)

        if len(response.candidates) > 0:
            for candidate in response.candidates:
                messages.append(candidate)

        # Raise an error if usage_metadata is None
        if not response.usage_metadata:
            raise RuntimeError

        # Verbose output
        if args.verbose:
            prompt_token_count = response.usage_metadata.prompt_token_count
            candidates_token_count = response.usage_metadata.candidates_token_count
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {prompt_token_count}")
            print(f"Response tokens: {candidates_token_count}")

        # Print response text
        if response.function_calls:
            called_function_responses = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, args.verbose)
                if not function_call_result.parts:
                    raise Exception("Something went wrong when the agent tried to call a function")
                if not function_call_result.parts[0].function_response:
                    raise Exception("Something went wrong when the agent tried to call a function, function_response is None")
                if not function_call_result.parts[0].function_response.response:
                    raise Exception("Something went wrong when the agent tried to call a function, response is None")
                called_function_responses.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")

            messages.append(types.Content(role="user", parts=called_function_responses))
            continue

        else:
            print(f"Response:\n{response.text}")
            break

        print(f"Agent reached maximum amount of allowed calls ({MAX_API_CALLS})")
        exit(1)

if __name__ == "__main__":
    main()
