import json, os

from pathlib import Path
from thunderhead import tools as ts
from rich import print
from rich.prompt import Prompt
from openai import OpenAI

class Agent():
    def __init__(self):
        self.URL = "http://100.102.246.99:9931/v1"
        self.MODEL = "unsloth/gemma-4-26B-A4B-it-GGUF:Q4_K_XL"

        self.BASE_DIR = Path(__file__).resolve().parent
        self.SYS_PROMPT_PATH = self.BASE_DIR / "system_prompt.txt"
        self.TOOL_SCHEMAS_PATH = self.BASE_DIR / "tool_schemas"
        self.SYS_PROMPT = open(self.SYS_PROMPT_PATH, "r").read()

        self.tools = []
        self.messages = []
    

        """ Parse tool schemas """

        for file in self.TOOL_SCHEMAS_PATH.iterdir():
            if file.is_file() and file.suffix == ".json":
                with open(file, "r") as schema:
                    self.tools.append(json.loads(schema.read()))
                    
                    # print(f"[bold yellow]NOTIFIER: [/bold yellow]loading tool {file.name}")
        
        self.client = OpenAI(base_url=self.URL, api_key="not-needed")

        self.messages.append({"role": "system", "content": self.SYS_PROMPT})

    def __run_tool(self, tool_call):
        name = tool_call.function.name
        args = json.loads(tool_call.function.arguments)

        # print(f"[bold yellow]NOTIFIER: [/bold yellow]running tool {name} | [grey]{args}")

        try:
            return str(ts.tool_list[name](**args))
        except Exception as e:
            return f"Error: {e}"

    # returning the list of messages makes the tui implementation much easier
    def send_message(self, message: str) -> list[str]:
        self.messages.append({"role": "user", "content": message})

        while True:
            completion = self.client.chat.completions.create(
                model="unsloth/gemma-4-26B-A4B-it-GGUF:Q4_K_XL",
                messages=self.messages,
                tools=self.tools
            )

            #testing new method

            message = completion.choices[0].message
            #self.messages.append(message)
            
            msg = {"role": "assistant", "content": message.content or ""}
            if message.tool_calls:
                msg["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                }

                for tc in message.tool_calls
            ]
                
                yield msg

            self.messages.append(msg)

            if not message.tool_calls:
                yield msg

                break

            for tool_call in message.tool_calls:
                result = self.__run_tool(tool_call)
                self.messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result})
