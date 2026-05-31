"""Minimal AI coding agent using OpenRouter."""

import argparse
import json
import os
import subprocess
import sys

from openai import OpenAI

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL",
                     default="https://openrouter.ai/api/v1")
MODEL = "anthropic/claude-haiku-4.5"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "Read",
            "description": "Read and return the contents of a file",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Path to the file"},
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "Write",
            "description": "Write content to a file, creating or overwriting it",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Path of the file to write"},
                    "content": {"type": "string", "description": "Content to write"},
                },
                "required": ["file_path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "Bash",
            "description": "Execute a shell command and return its output",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command to run"},
                },
                "required": ["command"],
            },
        },
    },
]


def execute_tool(tool_call) -> str:
    name = tool_call.function.name
    args = json.loads(tool_call.function.arguments)
    print(f"[tool] {name} {args}", file=sys.stderr)

    if name == "Read":
        with open(args["file_path"]) as f:
            return f.read()

    if name == "Write":
        path = args["file_path"]
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(path, "w") as f:
            f.write(args["content"])
        return f"Wrote {path}"

    if name == "Bash":
        proc = subprocess.run(
            args["command"], shell=True, capture_output=True, text=True)
        output = proc.stdout + proc.stderr
        if not output and proc.returncode != 0:
            output = f"Exit code {proc.returncode}"
        return output

    raise ValueError(f"Unknown tool: {name}")


def main():
    parser = argparse.ArgumentParser(
        description="Run an AI agent with a prompt.")
    parser.add_argument("-p", metavar="PROMPT",
                        required=True, help="User prompt")
    args = parser.parse_args()

    if not API_KEY:
        sys.exit("Error: OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    messages = [{"role": "user", "content": args.p}]

    while True:
        response = client.chat.completions.create(
            model=MODEL, messages=messages, tools=TOOLS)

        if not response.choices:
            sys.exit("Error: no choices in API response")

        choice = response.choices[0]
        message = choice.message
        messages.append(message)

        if not message.tool_calls or choice.finish_reason == "stop":
            print(message.content)
            break

        for tool_call in message.tool_calls:
            result = execute_tool(tool_call)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })


if __name__ == "__main__":
    main()
