import argparse
import os
import pprint
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

why_query = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."


parser = argparse.ArgumentPar


# query = input("Say to gemini:")
# query = why_query if not query else query
query = why_query
response = client.models.generate_content(model="gemini-2.5-flash", contents=query)
if not response.usage_metadata:
    raise RuntimeError("Response not valid")
print(f"User prompt: {query}")
print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
print(f"Response: \n{response.text}")
