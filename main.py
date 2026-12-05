import os
import argparse
from typing import List, Tuple
from openai import OpenAI
from dotenv import load_dotenv
from prompts import system_prompt
from openai.types.chat import ChatCompletionMessage
from call_function import available_functions, call_function


def call_agent(messages: List) -> Tuple[ChatCompletionMessage, List]:
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        tools=available_functions,  # pyright: ignore[reportArgumentType]
    )
    if args.verbose:
        print(f"User prompt: {args.prompt}")
        if response.usage is not None:
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")

    message = response.choices[0].message
    print(f"\nAgent reponse: {message.content}")

    tool_call_responses = []
    if message.tool_calls is not None:
        print("Tool calls:")
        for tool_call in message.tool_calls:
            result_message = call_function(tool_call, args.verbose)
            tool_call_responses.append(result_message)
            if result_message["content"] is None:
                raise RuntimeError("Error 'result_message[\"content\"]' is empty.")
            if args.verbose:
                print(f"-> {result_message['content']}")
    else:
        return None, None  # pyright: ignore[reportReturnType]
    
    return message, tool_call_responses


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

received_response = False
for _ in range(20):
    agent_response, tool_calls = call_agent(messages)
    if agent_response is None and tool_calls is None:
        received_response = True
        break
    messages.append(agent_response)
    messages.extend(tool_calls)

if not received_response:
    print("The agent didn't manage to generate a full response within the allowed limit.")
    exit(1)
