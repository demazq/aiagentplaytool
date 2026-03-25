import os, argparse, sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import *

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    client = genai.Client(api_key=api_key)

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):
        response = generate_content(client, messages)
    
        func_calls = handle_response(response, args.verbose, messages)

        if response.candidates is not None: 
            for candidate in response.candidates:
                messages.append(candidate)
        messages.append(types.Content(role="user", parts=func_calls))

        if len(func_calls) == 0:
            print(f"****Final response****:\n{response.text}")
            break
        if _ == 19:
            sys.exit(1)
        
    


def generate_content(client, messages):


    response = client.models.generate_content(
        model='gemini-3.1-pro-preview', 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        )
    )

    

    if response.usage_metadata == None: raise RuntimeError("usage_metadata is None. request has been failed")
    return response

def handle_response(response, is_verbose, messages):
    if is_verbose:
        print(f"User prompt: {messages}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}\nResponse tokens: {response.usage_metadata.candidates_token_count}")
    results = []

    if response.function_calls is not None:
        for call in response.function_calls:

            function_call_result = call_function(types.FunctionCall(args = call.args, name = call.name), is_verbose)

            if function_call_result.parts is None:
                raise Exception(f"ERROR: call_result len is None;")
            elif len(function_call_result.parts) == 0:
                raise Exception(f"ERROR: call_result len is 0;")
            elif not isinstance(function_call_result.parts[0].function_response, types.FunctionResponse):
                raise Exception(f"ERROR: function_response is NOT FunctionResponse;")
            elif function_call_result.parts[0].function_response.response is None:
                raise Exception(f"ERROR: function_response.response is None;")
            
            
            results.append(function_call_result.parts[0])
            if is_verbose == True:
                print(f"-> {function_call_result.parts[0].function_response.response}")
            print(f"Calling function: {call.name}({call.args})")
            
    #print(f"Response:\n{response.text}")
    return results

if __name__ == "__main__":
    main()