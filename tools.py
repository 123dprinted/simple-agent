import subprocess

def run_command(command: str, args: list[str]) -> str:
    try:
        temp = subprocess.Popen([command] + args, stdout = subprocess.PIPE)

        # we use the communicate function
        # to fetch the output
        output = str(temp.communicate()[0].decode())

        return output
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
    "run_command": run_command
}
