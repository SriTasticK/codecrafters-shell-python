import sys


def main():
    cmd = input("Please Enter a command to execute: ")
    available_commands = []
    if cmd not in available_commands:
        print(f"{cmd}: command not found")

if __name__ == "__main__":
    main()
