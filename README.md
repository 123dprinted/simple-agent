# Assistant

A CLI-based AI assistant with tool-use capabilities. This project allows you to interact with a Large Language Model (LLM) via an OpenAI-compatible API, granting it the ability to perform tasks like reading and writing files or executing system commands.

## Features

- **Interactive CLI**: A simple chat interface directly in your terminal.
- **Tool Integration**: The assistant can use specific tools to interact with your local environment:
    - `read_file`: Read the contents of a file.
    - `write_file`: Write or overwrite a file.
    - `run_command`: Execute shell commands and retrieve their output.
    - `web_search`: Search the web via DuckDuckGo.
- **Rich UI**: Uses the `rich` library for formatted and colorful terminal output.

## Prerequisites

- Python 3.13 or higher.
- An OpenAI-compatible API server running (the default is configured to a local endpoint).

## Installation

This project uses `uv` for dependency management.

1. Clone the repository.
2. Install dependencies:
   ```bash
   uv sync
   ```
3. Install the package in editable mode:
   ```bash
   uv pip install -e .
   ```

## Usage

### Running the Assistant

To start the interactive chat session, run:

```bash
assistant
```

Once started, you can type your messages. Type `exit` to quit the session.

### Configuration

The assistant is currently configured to connect to:
`http://100.102.246.99:9931/v1`

If you want to use a different endpoint, you will need to modify the `client` initialization in `src/assistant/main.py`.

## Project Structure

- `src/assistant/`: Contains the core package logic.
    - `main.py`: The main entry point for the CLI application.
    - `tools.py`: Contains the implementations of the tools available to the assistant.
    - `system_prompt.txt`: The system prompt that defines the assistant's persona and rules.
    - `tool_schemas/`: JSON definitions for the tools used by the LLM.
- `pyproject.toml`: Project metadata and dependencies.

## Dependencies

- `ddgs`: For DuckDuckGo web searches.
- `openai`: For interacting with the LLM API.
- `rich`: For enhanced terminal output.

## Author

- 123dprinter ([cdiamondcello@gmail.com](mailto:cdiamondcello@gmail.com))
