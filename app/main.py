import sys


def main():
    while True:
        cmd = input("$ ")
        available_commands = []
        if cmd not in available_commands:
            print(f"{cmd}: command not found")

if __name__ == "__main__":
    main()
