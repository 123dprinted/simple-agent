import json
import os
from pathlib import Path
from assistant import tools as ts

from rich import print
from rich.prompt import Prompt
from openai import OpenAI

# Get the directory of the current file
BASE_DIR = Path(__file__).resolve().parent

def parse_tool_schemas(path: Path, tools_list: list):
    for e in path.iterdir():
        if e.is_file() and e.suffix == ".json":
            with open(e, "r") as f:
                tools_list.append(json.loads(f.read()))
                print(f"[bold yellow]NOTIFIER: [/bold yellow]loading tool {e.name}")

def run_tool(tool_call, ts_module):
    name = tool_call.function.name
    args = json.loads(tool_call.function.arguments)

    print(f"[bold yellow]NOTIFIER: [/bold yellow]running tool {name} | [grey]{args}")
    
    try:
        return str(ts_module.tool_list[name](**args))
    except Exception as e:
        return f"Error: {e}"

def main():
    # Configuration
    sys_prompt_path = BASE_DIR / "system_prompt.txt"
    tool_schemas_path = BASE_DIR / "tool_schemas"
    
    if not sys_prompt_path.exists():
        print(f"[red]Error: system_prompt.txt not found at {sys_prompt_path}[/red]")
        return

    with open(sys_prompt_path, "r") as f:
        sys_prompt = f.read()

    client = OpenAI(base_url="http://100.102.246.99:9931/v1", api_key="not-needed")
    
    messages = [{"role": "system", "content": sys_prompt}]
    tools_list = []

    parse_tool_schemas(tool_schemas_path, tools_list)

    while True:
        user = Prompt.ask("[bold blue]user[/bold blue]")
        
        if user.lower() in ["exit", "quit"]:
            break

        messages.append({"role": "user", "content": user})
        
        while True:
            completion = client.chat.completions.create(
                model="unsloth/gemma-4-26B-A4B-it-GGUF:Q4_K_XL",
                messages=messages,
                tools=tools_list
            )

            message = completion.choices[0].message
            messages.append(message)

            if not message.tool_calls:
                print(f"[bold magenta]gemma:[/bold magenta] {message.content}")
                break

            for tool_call in message.tool_calls:
                result = run_tool(tool_call, ts)
                messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result})

if __name__ == "__main__":
    main()
