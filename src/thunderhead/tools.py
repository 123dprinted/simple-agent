from ddgs import DDGS
from ddgs.exceptions import DDGSException

import subprocess
import time

def web_search(query: str, max_results: int = 5) -> list[dict] | str:
    """Search the web via DuckDuckGo (no API key required).

    Returns a list of {"title", "url", "snippet"} dicts, or an error string.
    """
    # ddgs intermittently raises "No results found." when a backend is
    # throttled, so retry a few times before reporting failure.
    last_err = None
    for attempt in range(3):
        try:
            results = DDGS().text(query, max_results=max_results)
            break
        except DDGSException as e:
            last_err = e
            time.sleep(1 + attempt)
        except Exception as e:
            return f"Web search failed: {e}"
    else:
        return f"Web search failed after 3 attempts: {last_err}"

    pages = [
        {
            "title": r.get("title", ""),
            "url": r.get("href", ""),
            "snippet": r.get("body", ""),
        }
        for r in results
    ]

    return pages

def run_command(command: str, args: list[str]) -> str:
    try:
        # Capture stdout AND stderr, and give the child no stdin / no
        # controlling terminal, so nothing it does can write into (or read
        # from) the curses TUI.
        result = subprocess.run(
            [command] + args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,  # merge stderr into the captured output
            start_new_session=True,    # detach from the terminal (blocks /dev/tty prompts)
            timeout=120,
            text=True,
            errors="replace",
        )

        return result.stdout
    except subprocess.TimeoutExpired:
        return "Command timed out after 120 seconds."
    except Exception as e:
        return f"An exception occured: {e}"

def read_file(path: str) -> str:
    try:
        file = open(path, "r")

        return file.read()
    except FileNotFoundError as e:
        return "File not found."

def write_file(path: str, contents: str) -> str:
    try:
        file = open(path, "w")
        file.write(contents)

        return "File written successfully."
    except Exception as e:
        return e

tool_list = {
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command,
    "web_search": web_search
}
