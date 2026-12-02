import os
import json
import argparse
from openai import OpenAI
from dotenv import load_dotenv
from prompts import system_prompt
from call_function import available_functions


load_dotenv()
api_key = os.environ.get("OPENROUTER_API_KEY")
if api_key is None:
    raise RuntimeError("OPENROUTER_API_KEY env was not found.")

parser = argparse.ArgumentParser(description="lil ai bot")
parser.add_argument("prompt", type=str, help="The prompt to run.")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output.")
args = parser.parse_args()

client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)

messages = [
    {
        "role": "system",
        "content": system_prompt
    },
    {
        "role": "user",
        "content": args.prompt
    }
]

response = client.chat.completions.create(
    model="openrouter/free",
    messages=messages,
    tools=available_functions,  # pyright: ignore[reportArgumentType]
)
if args.verbose == True:
    print(f"User prompt: {args.prompt}")
    if response.usage is not None:
        print(f"\tPrompt tokens: {response.usage.prompt_tokens}")
        print(f"\tResponse tokens: {response.usage.completion_tokens}")

message = response.choices[0].message
print(f"\nAgent reponse: {message.content}")

if message.tool_calls is not None:
    print("Tool calls:")
    for tool_call in message.tool_calls:
        function_args = json.loads(tool_call.function.arguments or "{}")  # pyright: ignore[reportAttributeAccessIssue]
        print(f"\t- {tool_call.function.name}({function_args})")  # pyright: ignore[reportAttributeAccessIssue]
