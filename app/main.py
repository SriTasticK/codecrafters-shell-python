import sys
import os
from pathlib import Path

def main():
    
    while True:
        available_commands = ["exit", "echo", "type"]
        cmd = input("$ ")
        if cmd == "exit":
            break
        if cmd[0:4] == "echo":
            args = cmd[5:]
            print(f"{args}")
            continue
        if cmd[0:4] == "type":
            args = cmd[5:]
            if args in available_commands:
                print(f"{args} is a shell builtin")
                break
            if args not in available_commands:
                path = os.environ.get("PATH", "")
                directories = path.split(":")
                for directory in directories:
                    filepath = os.path.join(directory, args)
                    if os.path.isfile(filepath) and os.access(filepath, os.X_OK):
                        print(f"{args} is {filepath}")
                        break
                else:
                    print(f"{args}: not found")
                    continue 
        else:
            print(f"{cmd}: command not found")

if __name__ == "__main__":
    main()
