import os
import argparse
import sys
from prompts import system_prompt
from google.genai import types # pyright: ignore[reportMissingImports]
from dotenv import load_dotenv # pyright: ignore[reportMissingImports]
from google import genai
from call_function import available_functions
from call_function import call_function
def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("api key missing")
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    client = genai.Client(api_key=api_key)
    for _ in range(20):
        response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt
        )
    )
        
        if response.usage_metadata is None:
            raise RuntimeError("usage_metadata not found")
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)
        if args.verbose:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
            print(f"User prompt: {args.user_prompt}")
            print("Response:")
        if response.function_calls is None:
            print(response.text)
            return
        else:
            function_responses = []
            for fc in response.function_calls:
                function_call_result = call_function(fc, args.verbose)
                if not function_call_result.parts:
                    raise Exception("types content is empty")
                if function_call_result.parts[0].function_response is None:
                    raise Exception("function_call_result.parts[0].function_response is none")
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("function_call_result.parts[0].function_response.response is none")
                function_responses.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_responses))
    else:
        print("hit limit")   
        sys.exit(1)     
if __name__ == "__main__":
    main()