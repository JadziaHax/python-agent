import argparse
import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import available_functions, call_function
from prompts import system_prompt


def get_genai_client():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    return genai.Client(api_key=api_key)


def get_args():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    return parser.parse_args()


def get_model_response(client, messages):
    return client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )


def get_messages(user_prompt):
    return [
        types.Content(
            role="user",
            parts=[
                types.Part(
                    text=user_prompt + "(keep your response brief while still complete)"
                )
            ],
        )
    ]


def get_function_call_result_list(function_calls, args):
    verbose = args.verbose
    function_call_results = []
    for call in function_calls:
        result = call_function(call, verbose=verbose)
        if result.parts is None or len(result.parts) < 1:
            raise Exception("Function result missing")
        if result.parts[0].function_response is None:
            raise Exception("Function response was type None")
        if result.parts[0].function_response.response is None:
            raise Exception("Response from function was type None")
        function_call_results.append(result.parts[0])
    return function_call_results


def build_final_output_string(response, args, function_call_list):
    verbose_prompt_string = f"User prompt: {args.user_prompt}"
    verbose_prompt_tokens = (
        f"Prompt tokens: {response.usage_metadata.prompt_token_count}"
    )
    verbose_response_tokens = (
        f"Response tokens: {response.usage_metadata.candidates_token_count}"
    )

    final_output = ""

    if args.verbose:
        final_output += "\n".join(
            (verbose_prompt_string, verbose_prompt_tokens, verbose_response_tokens, "")
        )
        if response.function_calls is not None:
            for result in function_call_list:
                final_output += f"-> {result.function_response.response}\n"

    if response.function_calls is None:
        final_output += f"Response: \n{response.text}"

    return final_output


def main():
    client = get_genai_client()
    args = get_args()

    messages = get_messages(args.user_prompt)
    for _ in range(20):
        response = get_model_response(client, messages)

        if not response.usage_metadata:
            raise RuntimeError("Response not valid")

        if response.candidates is not None and len(response.candidates) >= 1:
            for candidate in response.candidates:
                messages.append(candidate.content)

        function_call_list = []

        if response.function_calls is not None and len(response.function_calls) >= 1:
            function_call_list = get_function_call_result_list(
                response.function_calls, args
            )
            messages.append(types.Content(role="user", parts=function_call_list))

        print(build_final_output_string(response, args, function_call_list))

        if response.function_calls is None and response.text is not None:
            break

        if _ == 19:
            print("Reach maximum iterations")
            sys.exit(1)


if __name__ == "__main__":
    main()
