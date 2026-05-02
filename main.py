import os
import argparse
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from constants import MODEL, MAX_API_CALLS
from prompts import system_prompt
from functions.call_function import available_functions, call_function


def main():
    # Setup argpase
    parser = argparse.ArgumentParser(description="AI Code assistant")
    parser.add_argument("user_prompt", type=str, help="Prompt to send to Gemini")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    # access API key
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    # Setup API call
    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user",parts=[types.Part(text=args.user_prompt)])]

    # Agent call loop
    for _ in range(MAX_API_CALLS):
        try:
            final_response = generate_content(client, messages, args.verbose)
            if final_response:
                print("Final response:")
                print(final_response)
                return
        except Exception as e:
            print(f"Error in generate_content: {e}")

    print(f"Agent reached maximum API calls ({MAX_API_CALLS}) or encountered an error")
    exit(1)

def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model=MODEL,
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[available_functions]
        ),
    )

    # Raise an error if usage_metadata is None
    if not response.usage_metadata:
        raise RuntimeError

    # Verbose output
    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    # Add agent's response to the messages
    if response.candidates:
        for candidate in response.candidates:
            if candidate.content:
                messages.append(candidate.content)

    # Retrun agent response if a function was not called
    if not response.function_calls:
        return response.text

    # Call any functions requested by the agent
    function_responses = []
    for function_call in response.function_calls:
        result = call_function(function_call, verbose)
        if (
            not result.parts
            or not result.parts[0].function_response
            or not result.parts[0].function_response.response
        ):
            raise RuntimeError(f"Empty function response for {function_call.name}")
        if verbose:
            print(f"-> {result.parts[0].function_response.response}")
        function_responses.append(result.parts[0])

    # Add function results to the messages
    messages.append(types.Content(role="user", parts=function_responses))

if __name__ == "__main__":
    main()
