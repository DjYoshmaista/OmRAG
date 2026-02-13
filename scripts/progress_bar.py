#!/usr/bin/python3
import sys
import time
from shutil import get_terminal_size

def print_progress(progress):
    terminal_width, _ = get_terminal_size()

    # Clear the line to refresh the progress bar
    if not hasattr(print_progress, 'last_line'):
        print_progress.last_line = ""

    last_line = print_progress.last_line.strip()

    while True:
        sys.stdout.write("\r" + str(progress) + " |")
        time.sleep(0.1)
        new_progress_str = f"{progress * 100:.2f}% completed"
        if len(str(new_progress_str)) >= terminal_width - (len(last_line.split()) * 8):
            # Break loop once progress bar fills up
            break
    print() # Print newline after completion

if __name__ == "__main__":
    max_value = int(sys.argv[1])
    total_steps = int(max_value / len(str(max_value)))

    for step in range(total_steps + 1):
        progress_str = f"{int((step/max_value) * 100):03d}"
        print_progress(progress_str)
