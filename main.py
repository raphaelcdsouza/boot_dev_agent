import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key == None:
    raise RuntimeError("GEMINI_API_KEY environment variable not set")

parser = argparse.ArgumentParser(description="Boot.dev AI Agent")
parser.add_argument('user_prompt', type=str, help='The prompt to send to the AI model')
parser.add_argument('--verbose', action='store_true', help='Enable verbose output')
args = parser.parse_args()

client = genai.Client(api_key=api_key)

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

for _ in range(20):
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[available_functions]
        ),
    )

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        if response.usage_metadata != None:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    if response.candidates != None and len(response.candidates) > 0:
        for candidate in response.candidates:
            if candidate.content != None:
                messages.append(candidate.content)

    function_results = []

    if response.function_calls == None or len(response.function_calls) == 0:
        break

    if response.function_calls != None:
        for call in response.function_calls:
            function_call_response = call_function(call, verbose=args.verbose)

            if function_call_response.parts == None or len(function_call_response.parts) == 0:
                raise Exception("No parts in function call response")

            result = function_call_response.parts[0]

            if result.function_response == None:
                raise Exception("No function response in function call response part")

            if result.function_response.response == None:
                raise Exception("No response in function response")

            function_results.append(function_call_response.parts[0])

            if args.verbose:
                print(f"-> {result.function_response.response}")

        messages.append(types.Content(role="user", parts=function_results))

boot_message = messages[-1]

if boot_message.role == 'model' and boot_message.parts != None and len(boot_message.parts) > 0:
    for part in boot_message.parts:
        if part.text != None:
            print(f"\nAI Agent:\n{part.text}\n")
    exit(0)
else:
    print("No response from AI agent.")
    exit(1)
