import sys
import os
from pathlib import Path
import subprocess
import shlex

def main():
    while True:
        available_commands = ["exit", "echo", "type", "pwd"]
        cmd = input("$ ")
        
        # Split command into parts first
        try:
            parts = shlex.split(cmd, posix = True)
        except ValueError as e:
            print(f"shell: {e}")
            continue
        
        if not parts:
            continue
        
        command = parts[0]
        args = parts[1:] if len(parts) > 1 else []
        
        # Handle exit command
        if command == "exit":
            break
        
        # Handle echo command
        elif command == "echo":
            print(' '.join(args))
            continue

        # Handle pwd command
        elif command == "pwd":
            print(os.getcwd())
            continue

        # Handle cd command with absolute paths
        elif command == "cd":
            if not args:
                home = os.environ.get("HOME")
                os.chdir(home)
                continue

            path = args[0]
            if path.startswith("~"):
                path = os.environ.get("HOME")
            if os.path.isdir(path):
                os.chdir(path)
            else:
                print(f"cd: {path}: No such file or directory")
            continue

        # Handle type command
        elif command == "type":
            if not args:
                print("type: missing argument")
                continue
            
            target = args[0]
            
            if target in available_commands:
                print(f"{target} is a shell builtin")
            else:
                path = os.environ.get("PATH", "")
                directories = path.split(":")
                found = False
                for directory in directories:
                    filepath = os.path.join(directory, target)
                    if os.path.isfile(filepath) and os.access(filepath, os.X_OK):
                        print(f"{target} is {filepath}")
                        found = True
                        break
                
                if not found:
                    print(f"{target}: not found")
            continue
        
        # Handle external programs
        else:
            path = os.environ.get("PATH", "")
            directories = path.split(":")
            found = False
            
            for directory in directories:
                filepath = os.path.join(directory, command)
                if os.path.isfile(filepath) and os.access(filepath, os.X_OK):
                    # Execute with command name as argv[0], not the full path
                    # We run the filepath but pass command as the first argument
                    result = subprocess.run([command] + args, executable=filepath)
                    found = True
                    break
            
            if not found:
                print(f"{command}: command not found")

if __name__ == "__main__":
    main()
