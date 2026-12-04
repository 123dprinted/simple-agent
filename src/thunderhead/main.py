import curses
import textwrap

from thunderhead import agent

EXIT = "exit"

def color_helper(color_rgb: int) -> int:
    m = 1000 / 255

    return int(color_rgb * m)

def wrap_text(text, width):
    """ Split text on newlines, then wrap each line to width. Keeps blank lines. """
    lines = []
    for raw_line in text.split("\n"):
        # textwrap.wrap("") returns [], so keep blank lines explicitly
        lines.extend(textwrap.wrap(raw_line, width) or [""])
    return lines

def render_transcript(messages, width):
    """ Turn messages into a flat list of (label, label_attr, indent, text) rows """
    rows = []
    for message in messages:
        role = message["role"]

        if role == "assistant":
            label, attr = "th: ", curses.color_pair(2)
            content = message.get("content") or ""
        elif role == "user":
            label, attr = "user: ", curses.color_pair(1)
            content = message.get("content") or ""
        elif role == "notifier":
            label, attr = "NOTIFIER: ", curses.color_pair(3)
            content = ", ".join(
                f'{tc["function"]["name"]}({tc["function"]["arguments"]})'
                for tc in message["tool_calls"]
            )
        else:  # system / tool messages are not shown
            continue

        indent = 1 + len(label)
        # -1 so we never write into the last column (curses errors on the bottom-right cell)
        text_width = max(1, width - indent - 1)

        for i, line in enumerate(wrap_text(content, text_width)):
            # only the first row of a message gets the label
            rows.append((label if i == 0 else "", attr, indent, line))

    return rows

def draw_transcript(win, messages):
    """ Draw the screen based on the messages list, anchored to the latest message """
    win.erase()

    h, w = win.getmaxyx()
    rows = render_transcript(messages, w)

    top_margin = 1
    visible = max(0, h - top_margin)
    rows = rows[-visible:] if visible else []  # only show the last rows that fit

    for y, (label, attr, indent, line) in enumerate(rows, start=top_margin):
        if label:
            win.addstr(y, 1, label, attr)
        win.addstr(y, indent, line)

    win.noutrefresh()
    

def draw_input(win, input_buffer):
    """ Draw the user's input to the text box"""

    win.erase()
    win.border()
    win.addstr(1, 1, "> ")
    win.addstr(input_buffer)
    win.noutrefresh()

def draw_status(win):
    """ Draw status (wow) """

    win.erase()
    win.addstr(0, 0, f"Enter to send · {EXIT} to quit")
    win.noutrefresh()


def main(stdscr):
    """ Window setup """
    stdscr.clear()
    stdscr.refresh()
    curses.use_default_colors()

    curses.init_color(1, 
                      color_helper(23), 
                      color_helper(66), 
                      color_helper(47)) #user

    curses.init_color(2, 
                      color_helper(23), 
                      color_helper(37), 
                      color_helper(66)) #assistant

    curses.init_color(3,
                      color_helper(234),
                      color_helper(233),
                      color_helper(143))

    curses.init_pair(1, 1, -1) #user
    curses.init_pair(2, 2, -1) #assistant
    curses.init_pair(3, 3, -1) #notifier

    h, w = stdscr.getmaxyx() # for some reason, curses uses the (y, x) convention

    input_h = 3 # rows
    status_h = 1
    transcript_h = h - (input_h + status_h)

    transcript_win = curses.newwin(transcript_h, w, 0, 0)
    input_win = curses.newwin(input_h, w, transcript_h, 0)
    status_win = curses.newwin(status_h, w, transcript_h+input_h, 0)
    
    input_win.keypad(True)

    """ Agent setup """
    th = agent.Agent()

    """ Logic  """
    draw_transcript(transcript_win, [])
    draw_input(input_win, "")
    draw_status(status_win)
    curses.doupdate()

    messages = []
    input_buffer = ""
    
    while True:
        ch = input_win.get_wch()   # returns str for normal keys, int for special keys
        
        if ch == "\n":
            if input_buffer == EXIT: #quit
                break

            if len(input_buffer) > 0:
                draw_input(input_win, "") # force an update to immediately clear the input field
                curses.doupdate()
                
                messages.append( {"role": "user", "content": input_buffer} ) #append message so it shows on screen immediately
                
                draw_transcript(transcript_win, messages)
                curses.doupdate()

                for response in th.send_message(input_buffer):
                    if "tool_calls" in response:
                        if response["content"]:
                            messages.append({"role": "assistant", "content": response["content"]})
                        messages.append({"role": "notifier", "content": "TOOL", "tool_calls": response["tool_calls"]})


                        draw_transcript(transcript_win, messages)
                        curses.doupdate()
                    else:
                        messages.append(response)

                        draw_transcript(transcript_win, messages)
                        curses.doupdate()

                input_buffer = ""

        elif ch in (curses.KEY_BACKSPACE, "\x7f", "\b"):
            input_buffer = input_buffer[:-1]
        
        elif ch == curses.KEY_RESIZE:
            ...  # terminal was resized, so recompute the layout
        
        elif isinstance(ch, str):
            input_buffer += ch
        
        draw_transcript(transcript_win, messages)
        draw_status(status_win)
        draw_input(input_win, input_buffer)
        curses.doupdate()

def run():
    curses.wrapper(main)

if __name__ == "__main__":
    run()
