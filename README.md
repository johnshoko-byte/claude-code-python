# AI Coding Agent

A minimal command-line AI agent that uses [OpenRouter](https://openrouter.ai) to run an LLM with tool access. Given a prompt, it loops until the task is complete — reading files, writing files, and running shell commands as needed.

## How it works

The agent runs a loop:

1. Sends the conversation history to the model
2. If the model requests a tool, executes it and feeds the result back
3. Repeats until the model responds with no tool calls, then prints the final answer

## Tools

| Tool | Description |
|------|-------------|
| `Read` | Read the contents of a file |
| `Write` | Create or overwrite a file |
| `Bash` | Execute a shell command |

## Setup

```bash
pip install openai
export OPENROUTER_API_KEY=your_key_here
```

## Usage

```bash
python solution.py -p "your prompt here"
```

### Examples

```bash
# Read a file and answer a question about it
python solution.py -p "What is the expiry period in README.md? Number only."

# Create a file based on instructions
python solution.py -p "Read README.md and create the required file."

# Delete a file
python solution.py -p "Delete README_old.md"

# Multi-step task
python solution.py -p "Read app/main.py, fix any bugs, and save the result."
```

## Configuration

| Environment variable | Default | Description |
|----------------------|---------|-------------|
| `OPENROUTER_API_KEY` | — | Required. Your OpenRouter API key |
| `OPENROUTER_BASE_URL` | `https://openrouter.ai/api/v1` | API base URL |

The model is set to `anthropic/claude-haiku-4.5` in `solution.py`.
