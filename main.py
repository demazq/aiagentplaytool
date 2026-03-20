import os, argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    client = genai.Client(api_key=api_key)

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    response = generate_content(client, messages)
    print_response(response, args.verbose, messages)


def generate_content(client, messages):
    response = client.models.generate_content(
        model='gemini-3-flash-preview', contents=messages
    )

    if response.usage_metadata == None: raise RuntimeError("usage_metadata is None. request has been failed")
    return response

def print_response(response, is_verbose, messages):
    if is_verbose:
        print(f"User prompt: {messages}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}\nResponse tokens: {response.usage_metadata.candidates_token_count}")
    print(f"Response:\n{response.text}")

if __name__ == "__main__":
    main()