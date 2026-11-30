import json
import tools as ts

from rich import print
from openai import OpenAI

CLIENT = OpenAI(base_url="http://100.102.246.99:9931/v1", api_key="not-needed")
SYS_PROMPT = open("SYSTEM.txt", "r").read()

READ_FILE = open("tools/read_file.json", "r").read()
WRITE_FILE = open("tools/write_file.json", "r").read()
RUN_COMMAND= open("tools/run_command.json", "r").read()

messages = [ {"role": "system", "content": SYS_PROMPT} ]
tools = [json.loads(READ_FILE), json.loads(WRITE_FILE), json.loads(RUN_COMMAND)]

def run_tool(tool_call):
    name = tool_call.function.name
    args = json.loads(tool_call.function.arguments)

    print(f"[bold yellow]NOTIFIER: [/bold yellow]running tool {name}")

    try:
        return str(ts.tool_list[name](**args))
    except Exception as e:
        return f"Error: {e}"

while True:
    user = input("user: ")
    
    if user == "exit":
        break

    messages.append( {"role": "user", "content": user} )
    
    while True:
        completion = CLIENT.chat.completions.create(
            model="unsloth/gemma-4-26B-A4B-it-GGUF:Q4_K_XL",
            messages=messages,
            tools=tools
        )

        message = completion.choices[0].message
        messages.append(message)

        if not message.tool_calls:
            print(f"[bold magenta]gemma:[/bold magenta] {completion.choices[0].message.content}")
            break

        for tool_call in message.tool_calls:
            result = run_tool(tool_call)
        
            messages.append( {"role": "tool", "content": result} )


